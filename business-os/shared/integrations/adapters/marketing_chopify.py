"""Chopify marketing adapter isolated behind HTTP/MCP."""

import uuid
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


class ChopifyAdapter(AgentAdapter):
    """HTTP-only adapter for Chopify with strict spoke isolation."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:18410",
        api_key: Optional[SecretValue] = None,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = True,
        transport: Optional[httpx.BaseTransport] = None,
        idempotency_store: Optional[InMemoryIdempotencyStore] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key: Optional[SecretValue] = (
            api_key
            if api_key is not None
            else load_secret("CHOPIFY_API_KEY", required=False)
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
        if self.api_key is not None:
            return {"Authorization": f"Bearer {self.api_key.reveal()}"}
        return {}

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http_client.close()

    def health(self) -> AdapterHealth:
        """Check Chopify service health via GET /health."""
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
        """Declare supported T0/T1 capabilities and withheld T4 actions."""
        return AdapterCapabilities(
            supported_actions=[
                "chopify.local_render",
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
        """Evaluate risk tier, attach UUID workdir on render, and dispatch."""
        payload_params = dict(params)
        eff_approval = (
            approval_status
            if approval_status is not None
            else payload_params.get("approval_status")
        )
        eff_expired = approval_expired or bool(payload_params.get("approval_expired", False))

        decision = evaluate_action(
            action,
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

        if action == "chopify.local_render":
            raw_workdir = payload_params.get("workdir")
            if raw_workdir is None or (isinstance(raw_workdir, str) and not raw_workdir.strip()):
                payload_params["workdir"] = str(uuid.uuid4())
            else:
                try:
                    payload_params["workdir"] = str(uuid.UUID(str(raw_workdir)))
                except ValueError as exc:
                    return AdapterResult(
                        ok=False,
                        status="denied",
                        error=f"Invalid UUID workdir: {exc}",
                        retryable=False,
                    )
            endpoint = "/render"
            body: Dict[str, Any] = payload_params
        else:
            endpoint = "/mcp"
            body = {"action": action, "params": payload_params}

        try:
            response = self._http_client.post(
                f"{self.base_url}{endpoint}",
                json=body,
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
        """Poll Chopify render events and normalize into trusted_internal EventEnvelopes."""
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
                source="marketing.chopify",
                taint_level="trusted_internal",
                timestamp=item["timestamp"],
                payload=item.get("payload", {}),
            )
            for item in data.get("items", [])
        ]
        next_cursor = data.get("next_cursor") if "next_cursor" in data else data.get("cursor")
        return envelopes, next_cursor

    def fetch_metrics(self) -> Dict[str, Any]:
        """Fetch summary metrics from Chopify via GET /api/v1/analytics/summary."""
        response = self._http_client.get(
            f"{self.base_url}/api/v1/analytics/summary",
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object from /api/v1/analytics/summary")
        return data
