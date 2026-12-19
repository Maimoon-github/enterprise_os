"""Unit tests for the Redis 7 Streams event bus and consumer primitives."""

from __future__ import annotations

import json
from typing import Any

import pytest
from pydantic import ValidationError
from redis.exceptions import ResponseError

from events import (
    ACTIVE_STREAM_MAXLEN,
    CG_COS_ROUTER,
    CG_DLQ_MONITOR,
    CLAIM_MIN_IDLE_MS,
    DLQ_STREAM_MAXLEN,
    MAX_DELIVERIES,
    REDIS_URL,
    STREAM_DLQ,
    STREAM_INBOUND,
    StreamEvent,
    ack_event,
    build_redis_client,
    domain_consumer_group,
    domain_stream,
    ensure_consumer_group,
    handle_delivery_failure,
    process_batch_with_handler,
    publish_event,
    publish_to_dlq,
    reclaim_stale_events,
)


class FakeRedis:
    """Minimal in-memory Redis Streams test double matching redis-py 5 signatures."""

    def __init__(self) -> None:
        self.streams: dict[str, list[tuple[str, dict[str, str]]]] = {}
        self.groups: dict[str, dict[str, dict[str, Any]]] = {}
        self.xadd_calls: list[dict[str, Any]] = []
        self.xack_calls: list[tuple[str, str, tuple[str, ...]]] = []
        self.xautoclaim_calls: list[dict[str, Any]] = []
        self._seq = 0

    def _next_id(self) -> str:
        self._seq += 1
        return f"1700000000000-{self._seq}"

    def xgroup_create(
        self,
        name: str,
        groupname: str,
        id: str = "$",
        mkstream: bool = False,
        entries_read: int | None = None,
    ) -> bool:
        if mkstream and name not in self.streams:
            self.streams[name] = []
        stream_groups = self.groups.setdefault(name, {})
        if groupname in stream_groups:
            raise ResponseError("BUSYGROUP Consumer Group name already exists")
        stream_groups[groupname] = {
            "last_id": id,
            "pending": {},  # message_id -> {"consumer": str, "times_delivered": int, "idle": int}
        }
        return True

    def xadd(
        self,
        name: str,
        fields: dict[str, str],
        id: str = "*",
        maxlen: int | None = None,
        approximate: bool = True,
        nomkstream: bool = False,
        minid: str | None = None,
        limit: int | None = None,
    ) -> str:
        self.xadd_calls.append(
            {
                "name": name,
                "fields": dict(fields),
                "maxlen": maxlen,
                "approximate": approximate,
            }
        )
        msg_id = self._next_id() if id == "*" else id
        entries = self.streams.setdefault(name, [])
        entries.append((msg_id, {str(k): str(v) for k, v in fields.items()}))
        if maxlen is not None and len(entries) > maxlen:
            del entries[: len(entries) - maxlen]
        return msg_id

    def xreadgroup(
        self,
        groupname: str,
        consumername: str,
        streams: dict[str, str],
        count: int | None = None,
        block: int | None = None,
        noack: bool = False,
    ) -> list[list[Any]]:
        results: list[list[Any]] = []
        for stream_name, cursor in streams.items():
            group_state = self.groups.get(stream_name, {}).get(groupname)
            if group_state is None:
                continue
            entries = self.streams.get(stream_name, [])
            delivered: list[tuple[str, dict[str, str]]] = []
            if cursor == ">":
                already_seen = set(group_state.get("delivered_ids", set()))
                for msg_id, fields in entries:
                    if msg_id in already_seen:
                        continue
                    delivered.append((msg_id, dict(fields)))
                    already_seen.add(msg_id)
                    if not noack:
                        group_state["pending"][msg_id] = {
                            "consumer": consumername,
                            "times_delivered": 1,
                            "idle": 0,
                        }
                    if count is not None and len(delivered) >= count:
                        break
                group_state["delivered_ids"] = already_seen
            if delivered:
                results.append([stream_name, delivered])
        return results

    def xack(self, name: str, groupname: str, *ids: str) -> int:
        self.xack_calls.append((name, groupname, ids))
        group_state = self.groups.get(name, {}).get(groupname)
        if group_state is None:
            return 0
        acked = 0
        for msg_id in ids:
            if msg_id in group_state["pending"]:
                del group_state["pending"][msg_id]
                acked += 1
        return acked

    def xpending_range(
        self,
        name: str,
        groupname: str,
        min: str,
        max: str,
        count: int,
        consumername: str | None = None,
        idle: int | None = None,
    ) -> list[dict[str, Any]]:
        group_state = self.groups.get(name, {}).get(groupname)
        if group_state is None:
            return []
        out: list[dict[str, Any]] = []
        for msg_id, meta in group_state["pending"].items():
            if min != "-" and msg_id < min:
                continue
            if max != "+" and msg_id > max:
                continue
            if consumername is not None and meta["consumer"] != consumername:
                continue
            if idle is not None and meta["idle"] < idle:
                continue
            out.append(
                {
                    "message_id": msg_id,
                    "consumer": meta["consumer"],
                    "time_since_delivered": meta["idle"],
                    "times_delivered": meta["times_delivered"],
                }
            )
            if len(out) >= count:
                break
        return out

    def xautoclaim(
        self,
        name: str,
        groupname: str,
        consumername: str,
        min_idle_time: int,
        start_id: str = "0-0",
        count: int | None = None,
        justid: bool = False,
    ) -> list[Any]:
        self.xautoclaim_calls.append(
            {
                "name": name,
                "groupname": groupname,
                "consumername": consumername,
                "min_idle_time": min_idle_time,
                "start_id": start_id,
                "count": count,
            }
        )
        group_state = self.groups.get(name, {}).get(groupname)
        if group_state is None:
            return ["0-0", [], []]
        entries_by_id = dict(self.streams.get(name, []))
        claimed: list[tuple[str, dict[str, str]]] = []
        for msg_id, meta in group_state["pending"].items():
            if meta["idle"] >= min_idle_time and msg_id >= start_id:
                meta["consumer"] = consumername
                meta["times_delivered"] += 1
                meta["idle"] = 0
                if msg_id in entries_by_id:
                    claimed.append((msg_id, dict(entries_by_id[msg_id])))
                if count is not None and len(claimed) >= count:
                    break
        return ["0-0", claimed, []]


def _make_event(**overrides: Any) -> StreamEvent:
    base = {
        "event_id": "evt-001",
        "parent_id": None,
        "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
        "idempotency_key": "idem-001",
        "source": "adapter:openbooks",
        "event_type": "invoice.created",
        "taint_level": "trusted_internal",
        "timestamp": "2026-12-19T12:00:00Z",
        "payload": {"invoice_id": "inv-42", "amount": 199.5},
    }
    base.update(overrides)
    return StreamEvent(**base)


def test_contract_constants() -> None:
    assert STREAM_INBOUND == "cos:events:inbound"
    assert STREAM_DLQ == "cos:dlq"
    assert domain_stream("openbooks") == "cos:events:domain:openbooks"
    assert CG_COS_ROUTER == "cg:cos:router"
    assert CG_DLQ_MONITOR == "cg:cos:dlq-monitor"
    assert domain_consumer_group("openbooks") == "cg:adapter:openbooks"
    assert ACTIVE_STREAM_MAXLEN == 10000
    assert DLQ_STREAM_MAXLEN == 50000
    assert CLAIM_MIN_IDLE_MS == 60000
    assert MAX_DELIVERIES == 5
    assert REDIS_URL == "redis://127.0.0.1:16379/0"

    client = build_redis_client()
    kwargs = client.connection_pool.connection_kwargs
    assert kwargs["host"] == "127.0.0.1"
    assert kwargs["port"] == 16379
    assert kwargs["db"] == 0
    assert kwargs["decode_responses"] is True


def test_stream_event_round_trip() -> None:
    event = _make_event(parent_id="evt-000", taint_level="untrusted_external")
    fields = event.to_redis_fields()
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in fields.items())
    assert json.loads(fields["payload"]) == {"invoice_id": "inv-42", "amount": 199.5}

    restored = StreamEvent.from_redis_fields(fields)
    assert restored == event

    no_parent = _make_event(parent_id=None)
    assert "parent_id" not in no_parent.to_redis_fields()
    assert StreamEvent.from_redis_fields(no_parent.to_redis_fields()) == no_parent

    with pytest.raises(ValidationError):
        _make_event(taint_level="invalid_taint")


def test_ensure_consumer_group_busygroup_idempotent() -> None:
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    assert CG_COS_ROUTER in redis.groups[STREAM_INBOUND]

    class ErrorRedis(FakeRedis):
        def xgroup_create(self, *args: Any, **kwargs: Any) -> bool:
            raise ResponseError("ERR syntax error")

    with pytest.raises(ResponseError, match="ERR syntax error"):
        ensure_consumer_group(ErrorRedis(), STREAM_INBOUND, CG_COS_ROUTER)


def test_publish_event_approximate_maxlen() -> None:
    redis = FakeRedis()
    event = _make_event()
    msg_id = publish_event(redis, STREAM_INBOUND, event)

    assert msg_id
    assert len(redis.xadd_calls) == 1
    call = redis.xadd_calls[0]
    assert call["name"] == STREAM_INBOUND
    assert call["maxlen"] == 10000
    assert call["approximate"] is True
    assert StreamEvent.from_redis_fields(call["fields"]) == event


def test_process_batch_with_handler_post_commit_xack() -> None:
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    event = _make_event()
    msg_id = publish_event(redis, STREAM_INBOUND, event)

    ack_count_during_handler: list[int] = []
    seen_events: list[tuple[str, StreamEvent]] = []

    def handler(entry_id: str, received: StreamEvent) -> None:
        ack_count_during_handler.append(len(redis.xack_calls))
        seen_events.append((entry_id, received))

    summary = process_batch_with_handler(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        "worker-1",
        handler,
    )

    assert ack_count_during_handler == [0]
    assert seen_events == [(msg_id, event)]
    assert summary == {"processed": 1, "acked": 1, "retried": 0, "dlq": 0}
    assert len(redis.xack_calls) == 1
    assert redis.xack_calls[0] == (STREAM_INBOUND, CG_COS_ROUTER, (msg_id,))
    assert redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"] == {}


def test_handler_failure_leaves_pending_when_below_max_deliveries() -> None:
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    msg_id = publish_event(redis, STREAM_INBOUND, _make_event())

    def failing_handler(_entry_id: str, _event: StreamEvent) -> None:
        raise RuntimeError("transient db timeout")

    summary = process_batch_with_handler(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        "worker-1",
        failing_handler,
    )

    assert summary == {"processed": 1, "acked": 0, "retried": 1, "dlq": 0}
    assert redis.xack_calls == []
    assert msg_id in redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"]
    assert STREAM_DLQ not in redis.streams

    # Explicit check with 4 deliveries (< MAX_DELIVERIES=5)
    redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"][msg_id]["times_delivered"] = 4
    outcome = handle_delivery_failure(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        msg_id,
        _make_event().to_redis_fields(),
        "retry #4",
    )
    assert outcome == "retry"
    assert redis.xack_calls == []


def test_handler_failure_routes_to_dlq_and_acks_at_max_deliveries() -> None:
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    event = _make_event()
    msg_id = publish_event(redis, STREAM_INBOUND, event)

    # Deliver once via xreadgroup, then simulate 5th delivery attempt
    redis.xreadgroup(CG_COS_ROUTER, "worker-1", {STREAM_INBOUND: ">"}, count=1)
    redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"][msg_id]["times_delivered"] = 5

    outcome = handle_delivery_failure(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        msg_id,
        event.to_redis_fields(),
        "permanent schema mismatch",
    )

    assert outcome == "dlq"
    assert redis.xack_calls == [(STREAM_INBOUND, CG_COS_ROUTER, (msg_id,))]
    assert redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"] == {}
    assert len(redis.streams[STREAM_DLQ]) == 1

    _dlq_id, dlq_fields = redis.streams[STREAM_DLQ][0]
    assert dlq_fields["original_stream"] == STREAM_INBOUND
    assert dlq_fields["original_message_id"] == msg_id
    assert dlq_fields["reason"] == "permanent schema mismatch"
    assert dlq_fields["deliveries"] == "5"
    assert json.loads(dlq_fields["payload"]) == event.to_redis_fields()


def test_process_batch_with_handler_routes_to_dlq_at_max_deliveries() -> None:
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    event = _make_event()
    msg_id = publish_event(redis, STREAM_INBOUND, event)

    def failing_handler(_entry_id: str, _event: StreamEvent) -> None:
        raise ValueError("unrecoverable payload")

    summary = process_batch_with_handler(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        "worker-1",
        failing_handler,
        max_deliveries=1,
    )

    assert summary == {"processed": 1, "acked": 0, "retried": 0, "dlq": 1}
    assert redis.xack_calls == [(STREAM_INBOUND, CG_COS_ROUTER, (msg_id,))]
    assert len(redis.streams[STREAM_DLQ]) == 1


def test_reclaim_stale_events_invokes_xautoclaim_with_60000ms() -> None:
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)
    event = _make_event()
    msg_id = publish_event(redis, STREAM_INBOUND, event)

    redis.xreadgroup(CG_COS_ROUTER, "dead-worker", {STREAM_INBOUND: ">"}, count=1)
    redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"][msg_id]["idle"] = 65000

    reclaimed = reclaim_stale_events(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        "healthy-worker",
    )

    assert len(redis.xautoclaim_calls) == 1
    call = redis.xautoclaim_calls[0]
    assert call["name"] == STREAM_INBOUND
    assert call["groupname"] == CG_COS_ROUTER
    assert call["consumername"] == "healthy-worker"
    assert call["min_idle_time"] == 60000
    assert call["start_id"] == "0-0"

    assert len(reclaimed) == 1
    assert reclaimed[0][0] == msg_id
    assert StreamEvent.from_redis_fields(reclaimed[0][1]) == event
    assert redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"][msg_id]["consumer"] == "healthy-worker"


def test_process_batch_with_handler_handles_malformed_events() -> None:
    """Poison-pill entry in a batch does not abort valid entries and routes to DLQ at deliveries >= 5."""
    redis = FakeRedis()
    ensure_consumer_group(redis, STREAM_INBOUND, CG_COS_ROUTER)

    malformed_fields = {
        "event_id": "evt-bad",
        "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
        "idempotency_key": "idem-bad",
        "source": "adapter:openbooks",
        "event_type": "invoice.created",
        "taint_level": "trusted_internal",
        "timestamp": "2026-12-19T12:00:00Z",
        "payload": "{bad",
    }
    malformed_msg_id = redis.xadd(STREAM_INBOUND, malformed_fields)

    valid_event = _make_event()
    valid_msg_id = publish_event(redis, STREAM_INBOUND, valid_event)

    handled: list[tuple[str, StreamEvent]] = []

    def record_handler(entry_id: str, event: StreamEvent) -> None:
        handled.append((entry_id, event))

    # First delivery (deliveries=1 < 5): poison-pill retries, valid entry is still handled & ACKed
    summary = process_batch_with_handler(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        "worker-1",
        record_handler,
        max_deliveries=5,
    )

    assert summary == {"processed": 2, "acked": 1, "retried": 1, "dlq": 0}
    assert handled == [(valid_msg_id, valid_event)]
    assert redis.xack_calls == [(STREAM_INBOUND, CG_COS_ROUTER, (valid_msg_id,))]
    assert malformed_msg_id in redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"]
    assert STREAM_DLQ not in redis.streams

    # Once deliveries >= 5, poison-pill routes to "dlq" and is ACKed
    redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"][malformed_msg_id]["times_delivered"] = 5
    outcome = handle_delivery_failure(
        redis,
        STREAM_INBOUND,
        CG_COS_ROUTER,
        malformed_msg_id,
        malformed_fields,
        reason="malformed_event: invalid json",
        max_deliveries=5,
    )
    assert outcome == "dlq"
    assert redis.groups[STREAM_INBOUND][CG_COS_ROUTER]["pending"] == {}
    assert len(redis.streams[STREAM_DLQ]) == 1
    _dlq_id, dlq_fields = redis.streams[STREAM_DLQ][0]
    assert dlq_fields["original_message_id"] == malformed_msg_id
    assert dlq_fields["deliveries"] == "5"
    assert dlq_fields["reason"].startswith("malformed_event:")
