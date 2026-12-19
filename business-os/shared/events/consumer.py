"""Redis 7 Streams consumer helpers with post-commit XACK, XAUTOCLAIM, and DLQ routing."""

from typing import Any, Callable, Mapping

from redis import Redis

from .streams import (
    CLAIM_MIN_IDLE_MS,
    MAX_DELIVERIES,
    StreamEvent,
    publish_to_dlq,
)


def read_raw_group_entries(
    client: Redis,
    stream: str,
    group: str,
    consumer: str,
    count: int = 10,
    block_ms: int = 1000,
) -> list[tuple[str, dict[str, str]]]:
    """Read new raw entries for a consumer group."""
    result = client.xreadgroup(
        groupname=group,
        consumername=consumer,
        streams={stream: ">"},
        count=count,
        block=block_ms,
    )
    entries: list[tuple[str, dict[str, str]]] = []
    for _stream_name, messages in (result or []):
        for message_id, fields in messages:
            entries.append((message_id, dict(fields)))
    return entries


def read_group_events(
    client: Redis,
    stream: str,
    group: str,
    consumer: str,
    count: int = 10,
    block_ms: int = 1000,
) -> list[tuple[str, StreamEvent]]:
    """Read new events for a consumer group and deserialize each into StreamEvent."""
    raw_entries = read_raw_group_entries(
        client,
        stream,
        group,
        consumer,
        count=count,
        block_ms=block_ms,
    )
    return [
        (message_id, StreamEvent.from_redis_fields(fields))
        for message_id, fields in raw_entries
    ]


def ack_event(client: Redis, stream: str, group: str, message_id: str) -> int:
    """Acknowledge a message after durable state commit."""
    return client.xack(stream, group, message_id)


def reclaim_stale_events(
    client: Redis,
    stream: str,
    group: str,
    consumer: str,
    min_idle_ms: int = CLAIM_MIN_IDLE_MS,
    count: int = 10,
) -> list[tuple[str, dict[str, str]]]:
    """Reclaim stale pending entries via XAUTOCLAIM."""
    result = client.xautoclaim(
        name=stream,
        groupname=group,
        consumername=consumer,
        min_idle_time=min_idle_ms,
        start_id="0-0",
        count=count,
    )
    if not result or len(result) < 2 or not result[1]:
        return []
    return [(message_id, dict(fields)) for message_id, fields in result[1]]


def handle_delivery_failure(
    client: Redis,
    stream: str,
    group: str,
    message_id: str,
    fields: Mapping[str, str],
    reason: str,
    max_deliveries: int = MAX_DELIVERIES,
) -> str:
    """Route exhausted deliveries to cos:dlq and ACK, or leave pending for retry."""
    pending_range = client.xpending_range(
        stream,
        group,
        min=message_id,
        max=message_id,
        count=1,
    )
    times_delivered = int(pending_range[0]["times_delivered"]) if pending_range else 1

    if times_delivered >= max_deliveries:
        publish_to_dlq(client, stream, message_id, fields, reason, times_delivered)
        ack_event(client, stream, group, message_id)
        return "dlq"
    return "retry"


def process_batch_with_handler(
    client: Redis,
    stream: str,
    group: str,
    consumer: str,
    handler: Callable[[str, StreamEvent], Any],
    *,
    count: int = 10,
    block_ms: int = 0,
    max_deliveries: int = MAX_DELIVERIES,
) -> dict[str, int]:
    """Read a batch, invoke handler, and ACK strictly post-commit on success."""
    raw_entries = read_raw_group_entries(
        client,
        stream,
        group,
        consumer,
        count=count,
        block_ms=block_ms,
    )
    counts = {"processed": 0, "acked": 0, "retried": 0, "dlq": 0}

    for message_id, fields in raw_entries:
        counts["processed"] += 1
        try:
            event = StreamEvent.from_redis_fields(fields)
        except Exception as exc:
            outcome = handle_delivery_failure(
                client,
                stream,
                group,
                message_id,
                fields,
                reason=f"malformed_event: {exc}",
                max_deliveries=max_deliveries,
            )
            if outcome == "dlq":
                counts["dlq"] += 1
            else:
                counts["retried"] += 1
            continue

        try:
            handler(message_id, event)
        except Exception as exc:
            outcome = handle_delivery_failure(
                client,
                stream,
                group,
                message_id,
                event.to_redis_fields(),
                str(exc),
                max_deliveries=max_deliveries,
            )
            if outcome == "dlq":
                counts["dlq"] += 1
            else:
                counts["retried"] += 1
        else:
            ack_event(client, stream, group, message_id)
            counts["acked"] += 1

    return counts
