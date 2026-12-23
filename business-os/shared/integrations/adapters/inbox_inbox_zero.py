"""InboxZero adapter isolated behind HTTP/MCP (AGPL-3.0 + DEC-02 boundary)."""

from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse

import httpx

from integrations.base import (
    AdapterCapabilities,
    AdapterHealth,
    AdapterResult,
    AgentAdapter,
    EventEnvelope,
    InMemoryIdempotencyStore,
)
from integrations.security import (
    SSRFError,
    SafeHttpClient,
    SecretValue,
    evaluate_action,
    load_secret,
    sanitize_and_spotlight,
)


class InboxZeroAdapter(AgentAdapter):
    """HTTP-only adapter for InboxZero preserving AGPL-3.0 + DEC-02 boundary."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:18600",
        api_key: Optional[SecretValue] = None,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = True,
        transport: Optional[httpx.BaseTransport] = None,
        idempotency_store: Optional[InMemoryIdempotencyStore] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key: SecretValue = (
            api_key
            if api_key is not None
            else load_secret("INBOX_ZERO_API_KEY", required=True)  # type: ignore[assignment]
        )
        parsed = urlparse(self.base_url)
        if allowed_hosts is None:
            self.allowed_hosts: Optional[Set[str]] = (
                {parsed.hostname} if parsed.hostname else None
            )
        else:
            self.allowed_hosts = set(allowed_hosts)
        self.allow_private = allow_private
        self.idempotency_store = (
            idempotency_store
            if idempotency_store is not None
            else InMemoryIdempotencyStore()
        )
        self._http_client = SafeHttpClient(
            allowed_hosts=self.allowed_hosts,
            allow_private=self.allow_private,
            transport=transport,
        )

    def _auth_headers(self) -> Dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key.reveal()}"}

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http_client.close()

    def health(self) -> AdapterHealth:
        """Check InboxZero service health via GET /health."""
        try:
            response = self._http_client.get(f"{self.base_url}/health")
            if 200 <= response.status_code < 300:
                details: Dict[str, Any] = {}
                if response.content:
                    parsed = response.json()
                    details = parsed if isinstance(parsed, dict) else {"raw": parsed}
                return AdapterHealth(status="healthy", details=details)
            return AdapterHealth(
                status="unhealthy",
                details={"status_code": response.status_code},
            )
        except Exception as exc:
            return AdapterHealth(status="unhealthy", details={"error": str(exc)})

    def capabilities(self) -> AdapterCapabilities:
        """Declare supported T0/T1/T2/T3 capabilities and withheld T4 actions."""
        return AdapterCapabilities(
            supported_actions=[
                "MAIL_EXECUTE",
                "inbox_zero.send",
                "analytics/summary",
                "healthchecks",
            ],
            withheld_actions=[
                "db.ddl",
            ],
            supports_polling=True,
            supports_metrics=True,
        )

    def execute_command(
        self,
        action: str,
        params: Dict[str, Any],
        *,
        idempotency_key: str,
        traceparent: str,
        approval_status: Optional[str] = None,
        approval_expired: bool = False,
    ) -> AdapterResult:
        """Evaluate risk tier, enforce idempotency, and dispatch command via POST /mcp."""
        # Determine approval level based on action
        if action == "MAIL_EXECUTE":
            # Gate MAIL_EXECUTE with inbox_zero.send when send or operation==send
            # Otherwise gate with work_queue (T1)
            if params.get("send") or params.get("operation") == "send":
                decision = evaluate_action(
                    "inbox_zero.send",
                    idempotency_key=idempotency_key,
                    traceparent=traceparent,
                    approval_status=approval_status,
                    approval_expired=approval_expired,
                )
            else:
                decision = evaluate_action(
                    "work_queue",
                    idempotency_key=idempotency_key,
                    traceparent=traceparent,
                    approval_status=approval_status,
                    approval_expired=approval_expired,
                )
        else:
            # For other actions, use normal evaluation
            decision = evaluate_action(
                action,
                idempotency_key=idempotency_key,
                traceparent=traceparent,
                approval_status=approval_status,
                approval_expired=approval_expired,
            )

        if not decision.allowed:
            return AdapterResult(
                ok=False,
                status=decision.status,
                error=decision.reason,
                retryable=False,
            )

        if not self.idempotency_store.check_and_record(idempotency_key):
            return AdapterResult(
                ok=True,
                status="deduplicated",
                data={"idempotency_key": idempotency_key},
            )

        headers = {
            **self._auth_headers(),
            "Idempotency-Key": idempotency_key,
            "traceparent": traceparent,
        }

        try:
            response = self._http_client.post(
                f"{self.base_url}/mcp",
                json={"action": action, "params": params},
                headers=headers,
            )
        except httpx.TimeoutException as exc:
            return AdapterResult(
                ok=False,
                status="timeout",
                error=str(exc),
                retryable=True,
            )
        except SSRFError as exc:
            return AdapterResult(
                ok=False,
                status="ssrf_blocked",
                error=str(exc),
                retryable=False,
            )
        except httpx.HTTPError as exc:
            return AdapterResult(
                ok=False,
                status="transport_error",
                error=str(exc),
                retryable=True,
            )

        if response.status_code == 429:
            return AdapterResult(
                ok=False,
                status="rate_limited",
                error="Upstream rate limit exceeded (HTTP 429)",
                retryable=True,
            )
        if response.status_code >= 500:
            return AdapterResult(
                ok=False,
                status="server_error",
                error=f"Upstream server error (HTTP {response.status_code})",
                retryable=True,
            )
        if response.status_code >= 400:
            return AdapterResult(
                ok=False,
                status="client_error",
                error=f"Upstream client error (HTTP {response.status_code})",
                retryable=False,
            )

        payload: Dict[str, Any] = {}
        if response.content:
            parsed = response.json()
            payload = parsed if isinstance(parsed, dict) else {"result": parsed}
            
        # Spotlight any inbound email fields for MAIL_EXECUTE action
        if action == "MAIL_EXECUTE":
            # Sanitize and spotlight fields in the payload
            for field in ["subject", "body", "text", "snippet", "email_text"]:
                if field in payload and isinstance(payload[field], str):
                    payload[field] = sanitize_and_spotlight(
                        payload[field],
                        source="inbox.inbox_zero",
                        taint_level="untrusted_external"
                    )
                
        return AdapterResult(ok=True, status="ok", data=payload)

    def poll_events(
        self, cursor: Optional[str] = None, *, limit: int = 100
    ) -> Tuple[List[EventEnvelope], Optional[str]]:
        """Poll InboxZero change-feed and normalize into untrusted_external EventEnvelopes."""
        query_params: Dict[str, Any] = {"limit": limit}
        if cursor is not None:
            query_params["cursor"] = cursor

        response = self._http_client.get(
            f"{self.base_url}/v1/events",
            params=query_params,
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()

        envelopes = []
        for item in data.get("items", []):
            # Sanitize and spotlight string fields in payload
            payload = item.get("payload", {})
            for field in ["subject", "body", "text", "snippet"]:
                if field in payload and isinstance(payload[field], str):
                    payload[field] = sanitize_and_spotlight(
                        payload[field],
                        source="inbox.inbox_zero",
                        taint_level="untrusted_external"
                    )
            
            envelope = EventEnvelope(
                event_id=item["event_id"],
                parent_id=item.get("parent_id"),
                traceparent=item["traceparent"],
                idempotency_key=item["idempotency_key"],
                source="inbox.inbox_zero",
                taint_level="untrusted_external",
                timestamp=item["timestamp"],
                payload=payload,
            )
            envelopes.append(envelope)
            
        next_cursor = data.get("next_cursor") if "next_cursor" in data else data.get("cursor")
        return envelopes, next_cursor

    def fetch_metrics(self) -> Dict[str, Any]:
        """Fetch summary metrics from InboxZero via GET /v1/metrics/summary."""
        response = self._http_client.get(
            f"{self.base_url}/v1/metrics/summary",
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object from /v1/metrics/summary")
        return data