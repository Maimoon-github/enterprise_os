"""Chattermate support adapter isolated behind HTTP/MCP (AGPL-3.0 boundary)."""

import os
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
)

_ACTION_ROUTES: Dict[str, Tuple[str, str, bool]] = {
    "qdrant.knowledge_upsert": ("qdrant.knowledge_upsert", "/api/v1/knowledge", True),
    "knowledge.upsert": ("qdrant.knowledge_upsert", "/api/v1/knowledge", True),
    "knowledge.query": ("qdrant.knowledge_upsert", "/api/v1/knowledge", True),
    "sql.query": ("qdrant.knowledge_upsert", "/api/v1/knowledge", True),
    "work_queue": ("work_queue", "/api/v1/tickets/webhooks/alerts", False),
    "tickets.alert": ("work_queue", "/api/v1/tickets/webhooks/alerts", False),
    "tickets.webhook_alert": ("work_queue", "/api/v1/tickets/webhooks/alerts", False),
    "tickets.webhooks.alerts": ("work_queue", "/api/v1/tickets/webhooks/alerts", False),
    "shopify.refund": ("shopify.refund", "/api/v1/tickets/webhooks/alerts", False),
    "billing.refund": ("shopify.refund", "/api/v1/tickets/webhooks/alerts", False),
    "refund": ("shopify.refund", "/api/v1/tickets/webhooks/alerts", False),
}


class ChattermateAdapter(AgentAdapter):
    """HTTP-only adapter for Chattermate preserving process isolation."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:18201",
        service_jwt: Optional[SecretValue] = None,
        api_key: Optional[SecretValue] = None,
        mcp_stdio_enabled: bool = False,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = True,
        transport: Optional[httpx.BaseTransport] = None,
        idempotency_store: Optional[InMemoryIdempotencyStore] = None,
    ) -> None:
        env_stdio = os.environ.get("MCP_STDIO_ENABLED", "").strip().lower()
        if mcp_stdio_enabled or env_stdio in {"1", "true", "yes"}:
            raise ValueError("MCP_STDIO_ENABLED must be false for ChattermateAdapter")
        self.mcp_stdio_enabled: bool = False

        self.base_url = base_url.rstrip("/")
        resolved_secret = service_jwt if service_jwt is not None else api_key
        self.api_key: SecretValue = (
            resolved_secret
            if resolved_secret is not None
            else load_secret("CHATTERMATE_SERVICE_JWT", required=True)  # type: ignore[assignment]
        )
        self.service_jwt: SecretValue = self.api_key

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
        """Check Chattermate service health via GET /health."""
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
        """Declare supported T0/T1/T3 capabilities and withheld T4 actions."""
        return AdapterCapabilities(
            supported_actions=[
                "qdrant.knowledge_upsert",
                "work_queue",
                "tickets.alert",
                "shopify.refund",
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
        """Evaluate risk tier, enforce row_scope & idempotency, and dispatch command."""
        payload_params = dict(params)
        gate_action, endpoint, requires_row_scope = _ACTION_ROUTES.get(
            action, (action, "/api/v1/tickets/webhooks/alerts", False)
        )
        if "knowledge" in action.lower() or "sql" in action.lower():
            requires_row_scope = True

        if requires_row_scope:
            row_scope = payload_params.get("row_scope")
            if not isinstance(row_scope, str) or not row_scope.strip():
                return AdapterResult(
                    ok=False,
                    status="denied",
                    error="row_scope is required for knowledge/SQL operations",
                    retryable=False,
                )

        eff_approval = (
            approval_status
            if approval_status is not None
            else payload_params.get("approval_status")
        )
        eff_expired = approval_expired or bool(payload_params.get("approval_expired", False))

        decision = evaluate_action(
            gate_action,
            idempotency_key=idempotency_key,
            traceparent=traceparent,
            approval_status=eff_approval,
            approval_expired=eff_expired,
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
                f"{self.base_url}{endpoint}",
                json={"action": action, "params": payload_params},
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
        return AdapterResult(ok=True, status="ok", data=payload)

    def poll_events(
        self, cursor: Optional[str] = None, *, limit: int = 100
    ) -> Tuple[List[EventEnvelope], Optional[str]]:
        """Poll Chattermate events and normalize into untrusted_external EventEnvelopes."""
        query_params: Dict[str, Any] = {"limit": limit}
        if cursor is not None:
            query_params["cursor"] = cursor

        response = self._http_client.get(
            f"{self.base_url}/api/v1/events",
            params=query_params,
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()

        envelopes = [
            EventEnvelope(
                event_id=item["event_id"],
                parent_id=item.get("parent_id"),
                traceparent=item["traceparent"],
                idempotency_key=item["idempotency_key"],
                source="support.chattermate",
                taint_level="untrusted_external",
                timestamp=item["timestamp"],
                payload=item.get("payload", {}),
            )
            for item in data.get("items", [])
        ]
        next_cursor = data.get("next_cursor") if "next_cursor" in data else data.get("cursor")
        return envelopes, next_cursor

    def fetch_metrics(self) -> Dict[str, Any]:
        """Fetch summary metrics from Chattermate via GET /api/v1/analytics/summary."""
        response = self._http_client.get(
            f"{self.base_url}/api/v1/analytics/summary",
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object from /api/v1/analytics/summary")
        return data
