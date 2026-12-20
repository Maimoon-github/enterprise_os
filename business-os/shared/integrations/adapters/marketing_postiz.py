"""Postiz marketing adapter isolated behind HTTP/MCP (AGPL-3.0 boundary)."""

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


class PostizAdapter(AgentAdapter):
    """HTTP-only adapter for Postiz preserving AGPL-3.0 process isolation."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:18400",
        api_key: Optional[SecretValue] = None,
        disable_ssrf_protection: bool = False,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = True,
        transport: Optional[httpx.BaseTransport] = None,
        idempotency_store: Optional[InMemoryIdempotencyStore] = None,
    ) -> None:
        env_disable_ssrf = os.environ.get("DISABLE_SSRF_PROTECTION", "").strip().lower()
        if disable_ssrf_protection or env_disable_ssrf in {"1", "true", "yes"}:
            raise ValueError("DISABLE_SSRF_PROTECTION must be false for PostizAdapter")
        self.disable_ssrf_protection: bool = False

        self.base_url = base_url.rstrip("/")
        self.api_key: SecretValue = (
            api_key
            if api_key is not None
            else load_secret("POSTIZ_API_KEY", required=True)  # type: ignore[assignment]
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
        """Check Postiz service health via GET /health."""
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
        """Declare supported T0/T2/T3 capabilities and withheld T4 actions."""
        return AdapterCapabilities(
            supported_actions=[
                "postiz.draft",
                "postiz.schedule",
                "analytics/summary",
                "healthchecks",
            ],
            withheld_actions=[
                "postiz.delete_post",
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
        """Enforce T2 draft/T4 block, idempotency, and dispatch via POST /public/v1/posts."""
        payload_params = dict(params)
        eff_approval = (
            approval_status
            if approval_status is not None
            else payload_params.get("approval_status")
        )
        eff_expired = approval_expired or bool(payload_params.get("approval_expired", False))

        if action == "postiz.draft" and payload_params.get("type") == "now":
            if eff_expired:
                return AdapterResult(
                    ok=False,
                    status="denied",
                    error="Approval has expired (default-deny)",
                    retryable=False,
                )
            if eff_approval != "approved":
                return AdapterResult(
                    ok=False,
                    status="requires_approval",
                    error="type='now' requires explicit HITL approval",
                    retryable=False,
                )
            return AdapterResult(
                ok=False,
                status="denied",
                error="postiz.draft enforces type='draft'; use postiz.schedule for immediate publish",
                retryable=False,
            )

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

        if action == "postiz.draft":
            payload_params["type"] = "draft"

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
                f"{self.base_url}/public/v1/posts",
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
        """Poll Postiz posts via GET /public/v1/posts (CoS polling preferred over webhooks)."""
        query_params: Dict[str, Any] = {"limit": limit}
        if cursor is not None:
            query_params["cursor"] = cursor

        response = self._http_client.get(
            f"{self.base_url}/public/v1/posts",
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
                source="marketing.postiz",
                taint_level="trusted_internal",
                timestamp=item["timestamp"],
                payload=item.get("payload", {}),
            )
            for item in data.get("items", [])
        ]
        next_cursor = data.get("next_cursor") if "next_cursor" in data else data.get("cursor")
        return envelopes, next_cursor

    def fetch_metrics(self) -> Dict[str, Any]:
        """Fetch C4 analytics summary from Postiz via GET /public/v1/analytics/summary."""
        response = self._http_client.get(
            f"{self.base_url}/public/v1/analytics/summary",
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object from /public/v1/analytics/summary")
        return data
