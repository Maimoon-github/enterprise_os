import re
import secrets
import threading
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Traceparent constants and functions
TRACEPARENT_RE = re.compile(r"^00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$")


def validate_traceparent(tp: str) -> str:
    """Validate W3C traceparent format and reject all-zero trace or span IDs."""
    if not isinstance(tp, str) or not TRACEPARENT_RE.match(tp):
        raise ValueError("Invalid traceparent format")

    trace_id = tp[3:35]
    span_id = tp[36:52]
    if trace_id == "0" * 32 or span_id == "0" * 16:
        raise ValueError("Traceparent cannot have all-zero trace_id or span_id")

    return tp


def _non_zero_hex(n_bytes: int) -> str:
    zero = "0" * (n_bytes * 2)
    while True:
        val = secrets.token_hex(n_bytes)
        if val != zero:
            return val


def generate_traceparent() -> str:
    """Generate a new W3C traceparent header value."""
    trace_id = _non_zero_hex(16)
    span_id = _non_zero_hex(8)
    return f"00-{trace_id}-{span_id}-01"


def child_traceparent(parent_tp: str) -> str:
    """Generate a child traceparent preserving the parent trace_id and flags."""
    validated = validate_traceparent(parent_tp)
    trace_id = validated[3:35]
    flags = validated[53:55]
    span_id = _non_zero_hex(8)
    return f"00-{trace_id}-{span_id}-{flags}"


class EventEnvelope(BaseModel):
    """Canonical event envelope for integration layer events."""

    model_config = ConfigDict(extra="forbid")

    event_id: str
    parent_id: Optional[str] = None
    traceparent: str
    idempotency_key: str
    source: str
    taint_level: Literal["trusted_internal", "untrusted_external"]
    timestamp: str  # ISO-8601 format
    payload: Dict[str, Any]

    @field_validator("traceparent")
    @classmethod
    def _validate_traceparent(cls, value: str) -> str:
        return validate_traceparent(value)

    @field_validator("timestamp")
    @classmethod
    def _validate_timestamp(cls, value: str) -> str:
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("Invalid ISO-8601 timestamp format") from exc
        return value


class AdapterHealth(BaseModel):
    """Adapter health status."""

    status: Literal["healthy", "unhealthy", "degraded"]
    details: Dict[str, Any] = Field(default_factory=dict)


class AdapterCapabilities(BaseModel):
    """Adapter capabilities."""

    supported_actions: List[str] = Field(default_factory=list)
    withheld_actions: List[str] = Field(default_factory=list)
    supports_polling: bool = True
    supports_metrics: bool = True


class AdapterResult(BaseModel):
    """Result of adapter execution."""

    ok: bool
    status: str = "ok"
    data: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    retryable: bool = False
    metrics: Dict[str, Any] = Field(default_factory=dict)

class AgentAdapter(ABC):
    """Abstract base class for agent adapters."""
    
    @abstractmethod
    def health(self) -> AdapterHealth:
        pass
    
    @abstractmethod
    def capabilities(self) -> AdapterCapabilities:
        pass
    
    @abstractmethod
    def execute_command(
        self, 
        action: str, 
        params: Dict[str, Any], 
        *, 
        idempotency_key: str, 
        traceparent: str
    ) -> AdapterResult:
        pass
    
    @abstractmethod
    def poll_events(self, cursor: Optional[str] = None, *, limit: int = 100) -> Tuple[List[EventEnvelope], Optional[str]]:
        pass
    
    @abstractmethod
    def fetch_metrics(self) -> Dict[str, Any]:
        pass

class InMemoryIdempotencyStore:
    """Thread-safe in-memory idempotency store."""

    def __init__(self) -> None:
        self._store: Dict[str, float] = {}
        self._lock = threading.Lock()

    def check_and_record(self, key: str, ttl_seconds: int = 86400) -> bool:
        """Check if key exists and record it with TTL.

        Returns True if new (not duplicate), False if already seen within TTL.
        Raises ValueError for invalid parameters.
        """
        if ttl_seconds < 86400:
            raise ValueError("ttl_seconds must be at least 86400 seconds")

        if not key or not key.strip():
            raise ValueError("Key cannot be empty")

        now = time.monotonic()

        with self._lock:
            recorded_at = self._store.get(key)
            if recorded_at is not None and (now - recorded_at) < ttl_seconds:
                return False

            self._store[key] = now
            return True