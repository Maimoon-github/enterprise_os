"""Redis 7 Streams constants, canonical event envelope, and producer/DLQ helpers."""

import json
import os
from typing import Any, Literal, Mapping, Optional

from pydantic import BaseModel
from redis import Redis
from redis.exceptions import ResponseError

STREAM_INBOUND = "cos:events:inbound"
STREAM_DLQ = "cos:dlq"
DOMAIN_STREAM_PREFIX = "cos:events:domain:"
CG_COS_ROUTER = "cg:cos:router"
CG_DLQ_MONITOR = "cg:cos:dlq-monitor"


def domain_stream(domain: str) -> str:
    """Return the domain-scoped outbound stream name."""
    return f"{DOMAIN_STREAM_PREFIX}{domain}"


def domain_consumer_group(domain: str) -> str:
    """Return the per-domain adapter consumer group name."""
    return f"cg:adapter:{domain}"


ACTIVE_STREAM_MAXLEN = 10000
DLQ_STREAM_MAXLEN = 50000
CLAIM_MIN_IDLE_MS = 60000
MAX_DELIVERIES = 5
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:16379/0")


class StreamEvent(BaseModel):
    """Canonical Redis Streams envelope matching STATE_AND_MEMORY_CONTRACT."""

    event_id: str
    parent_id: Optional[str] = None
    traceparent: str
    idempotency_key: str
    source: str
    event_type: str
    taint_level: Literal["trusted_internal", "untrusted_external"]
    timestamp: str
    payload: dict[str, Any]

    def to_redis_fields(self) -> dict[str, str]:
        """Serialize the event to flat string fields for Redis XADD."""
        fields: dict[str, str] = {
            "event_id": self.event_id,
            "traceparent": self.traceparent,
            "idempotency_key": self.idempotency_key,
            "source": self.source,
            "event_type": self.event_type,
            "taint_level": self.taint_level,
            "timestamp": self.timestamp,
            "payload": json.dumps(self.payload),
        }
        if self.parent_id is not None:
            fields["parent_id"] = self.parent_id
        return fields

    @classmethod
    def from_redis_fields(cls, fields: Mapping[str, str]) -> "StreamEvent":
        """Deserialize a StreamEvent from Redis stream entry fields."""
        parent_id = fields.get("parent_id") or None
        raw_payload = fields.get("payload", "{}")
        payload = json.loads(raw_payload) if isinstance(raw_payload, str) else raw_payload
        return cls(
            event_id=fields["event_id"],
            parent_id=parent_id,
            traceparent=fields["traceparent"],
            idempotency_key=fields["idempotency_key"],
            source=fields["source"],
            event_type=fields["event_type"],
            taint_level=fields["taint_level"],
            timestamp=fields["timestamp"],
            payload=payload,
        )


def build_redis_client(url: Optional[str] = None) -> Redis:
    """Build a Redis client configured for UTF-8 string responses."""
    target_url = url or os.getenv("REDIS_URL", REDIS_URL)
    return Redis.from_url(target_url, decode_responses=True)


def ensure_consumer_group(client: Redis, stream: str, group: str, start_id: str = "0") -> None:
    """Create a consumer group idempotently, ignoring BUSYGROUP errors."""
    try:
        client.xgroup_create(stream, group, id=start_id, mkstream=True)
    except ResponseError as exc:
        if "BUSYGROUP" not in str(exc):
            raise


def publish_event(
    client: Redis,
    stream: str,
    event: StreamEvent,
    maxlen: int = ACTIVE_STREAM_MAXLEN,
) -> str:
    """Publish a StreamEvent via XADD with approximate stream trimming."""
    return client.xadd(stream, event.to_redis_fields(), maxlen=maxlen, approximate=True)


def publish_to_dlq(
    client: Redis,
    original_stream: str,
    message_id: str,
    fields: Mapping[str, str],
    reason: str,
    deliveries: int,
    maxlen: int = DLQ_STREAM_MAXLEN,
) -> str:
    """Publish a dead-lettered message to cos:dlq preserving diagnostic metadata."""
    dlq_fields: dict[str, str] = {
        "original_stream": original_stream,
        "original_message_id": message_id,
        "reason": reason,
        "deliveries": str(deliveries),
        "payload": json.dumps(dict(fields)),
    }
    return client.xadd(STREAM_DLQ, dlq_fields, maxlen=maxlen, approximate=True)
