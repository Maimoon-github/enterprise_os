"""LobbyStack receptionist adapter isolated behind HTTP/MCP (DEC-02 boundary)."""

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


class LobbyStackAdapter(AgentAdapter):
    """HTTP-only adapter for LobbyStack preserving DEC-02 boundary."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:18700",
        api_key: Optional[SecretValue] = None,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = True,
        transport: Optional[httpx.BaseTransport] = None,
        idempotency_store: Optional[InMemoryIdempotencyStore] = None,
        text_replies_enabled: bool = False,
        tcpa_approved: bool = False,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key: SecretValue = (
            api_key
            if api_key is not None
            else load_secret("LOBBYSTACK_API_KEY", required=True)  # type: ignore[assignment]
        )
        
        if text_replies_enabled and not tcpa_approved:
            raise ValueError("text_replies_enabled requires tcpa_approved=True")
            
        self.text_replies_enabled = text_replies_enabled
        self.tcpa_approved = tcpa_approved
        
        # Validate LobbyStack API key format
        if not self.api_key.reveal().startswith("lsk_"):
            raise ValueError("LobbyStack api_key must start with 'lsk_' (rejecting platform lsp_ keys)")
            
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
        """Check LobbyStack service health via GET /health."""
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
                "lobbystack.urgent_sms",
                "work_queue",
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
        
        # Gate lobbystack.urgent_sms via evaluate_action (T3)
        eff_approval = approval_status
        eff_expired = approval_expired

        if action == "lobbystack.urgent_sms":
            decision = evaluate_action(
                action,
                idempotency_key=idempotency_key,
                traceparent=traceparent,
                approval_status=eff_approval,
                approval_expired=eff_expired,
            )
            if not decision.allowed:
                is_req = decision.status == "requires_approval"
                return AdapterResult(
                    ok=False,
                    status=decision.status,
                    error=decision.reason,
                    retryable=False,
                    data={"sla_minutes": 5} if is_req else {},
                    metrics={"escalation_sla_minutes": 5},
                )
        else:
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
                error="Upstream rate limit exceeded",
                retryable=True,
            )
        if response.status_code >= 500:
            return AdapterResult(
                ok=False,
                status="server_error",
                error=f"Upstream server error: {response.status_code}",
                retryable=True,
            )
        if response.status_code >= 400:
            return AdapterResult(
                ok=False,
                status="client_error",
                error=f"Upstream client error: {response.status_code}",
                retryable=False,
            )

        payload: Dict[str, Any] = {}
        if response.content:
            parsed = response.json()
            payload = parsed if isinstance(parsed, dict) else {"result": parsed}
            
        # Attach SLA metrics for urgent SMS
        if action == "lobbystack.urgent_sms":
            return AdapterResult(
                ok=True,
                status="ok",
                data=payload,
                metrics={"escalation_sla_minutes": 5},
            )

        return AdapterResult(ok=True, status="ok", data=payload)

    def poll_events(
        self, cursor: Optional[str] = None, *, limit: int = 100
    ) -> Tuple[List[EventEnvelope], Optional[str]]:
        """Poll LobbyStack change-feed and normalize into untrusted_external EventEnvelopes."""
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
            envelope = EventEnvelope(
                event_id=item["event_id"],
                parent_id=item.get("parent_id"),
                traceparent=item["traceparent"],
                idempotency_key=item["idempotency_key"],
                source="receptionist.lobbystack",
                taint_level="untrusted_external",
                timestamp=item["timestamp"],
                payload=item["payload"],
            )
            envelopes.append(envelope)
            
        next_cursor = data.get("next_cursor")
        return envelopes, next_cursor

    def fetch_metrics(self) -> Dict[str, Any]:
        """Fetch summary metrics from LobbyStack via GET /v1/metrics/summary."""
        response = self._http_client.get(
            f"{self.base_url}/v1/metrics/summary",
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object from /v1/metrics/summary")
        return data