"""GptResearcher adapter isolated behind HTTP/MCP (DEC-02 boundary)."""

import math
import os
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import unquote, urlparse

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


class GptResearcherAdapter(AgentAdapter):
    """HTTP-only adapter for GptResearcher preserving DEC-02 boundary."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:18810",
        api_key: Optional[SecretValue] = None,
        allowed_hosts: Optional[Set[str]] = None,
        allow_private: bool = True,
        transport: Optional[httpx.BaseTransport] = None,
        idempotency_store: Optional[InMemoryIdempotencyStore] = None,
        ws_mcp_configs_enabled: bool = False,
        max_research_cost_usd: float = 1.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key: SecretValue = (
            api_key
            if api_key is not None
            else load_secret("GPTR_API_KEY", required=True)  # type: ignore[assignment]
        )
        
        env_ws_mcp = os.environ.get("WS_MCP_CONFIGS_ENABLED", "").strip().lower()
        if ws_mcp_configs_enabled or env_ws_mcp in {"1", "true", "yes"}:
            raise ValueError("ws_mcp_configs_enabled must be False for GptResearcherAdapter")
        
        if max_research_cost_usd <= 0:
            raise ValueError("max_research_cost_usd must be positive")
            
        self.ws_mcp_configs_enabled = False
        self.max_research_cost_usd = max_research_cost_usd
        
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
        """Check GptResearcher service health via GET /health."""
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
                "work_queue",
                "gptr.research",
                "gptr.upload",
                "analytics/summary",
                "healthchecks",
            ],
            withheld_actions=[
                "db.ddl",
            ],
            supports_polling=True,
            supports_metrics=True,
        )

    def _spotlight_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Spotlight untrusted dossier/snippet fields and tag taint_level."""
        spotlight_fields = ("snippet", "summary", "dossier", "content", "report", "text")
        for field in spotlight_fields:
            val = payload.get(field)
            if isinstance(val, str):
                payload[field] = sanitize_and_spotlight(
                    val,
                    source="research.gptr",
                    taint_level="untrusted_external",
                )

        snippets = payload.get("snippets")
        if isinstance(snippets, list):
            updated_snippets: List[Any] = []
            for item in snippets:
                if isinstance(item, str):
                    updated_snippets.append(
                        sanitize_and_spotlight(
                            item,
                            source="research.gptr",
                            taint_level="untrusted_external",
                        )
                    )
                elif isinstance(item, dict) and isinstance(item.get("text"), str):
                    item_copy = dict(item)
                    item_copy["text"] = sanitize_and_spotlight(
                        item["text"],
                        source="research.gptr",
                        taint_level="untrusted_external",
                    )
                    updated_snippets.append(item_copy)
                else:
                    updated_snippets.append(item)
            payload["snippets"] = updated_snippets

        payload["taint_level"] = "untrusted_external"
        return payload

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
        """Enforce P0 gates, risk tier, idempotency, and dispatch command."""
        for cost_key in ("estimated_cost_usd", "max_cost_usd", "cost_usd"):
            cost = params.get(cost_key)
            if cost is not None:
                try:
                    # Validate cost is a numeric type and not boolean
                    if isinstance(cost, bool):
                        return AdapterResult(
                            ok=False,
                            status="denied",
                            error="Cost must be numeric, not boolean",
                            retryable=False,
                        )
                    cost_val = float(cost)
                    if cost_val < 0 or not math.isfinite(cost_val) or cost_val > self.max_research_cost_usd:
                        return AdapterResult(
                            ok=False,
                            status="denied",
                            error="Cost must be non-negative finite number and within max_research_cost_usd cap",
                            retryable=False,
                        )
                except (TypeError, ValueError):
                    return AdapterResult(
                        ok=False,
                        status="denied",
                        error="Cost must be numeric",
                        retryable=False,
                    )

        for path_key in ("upload_path", "path", "file_path", "filename"):
            path_val = params.get(path_key)
            if isinstance(path_val, str):
                # Decode path up to 3 passes to handle double/triple encoding
                decoded_path = path_val
                for _ in range(3):
                    new_decoded = unquote(decoded_path)
                    if new_decoded == decoded_path:
                        break
                    decoded_path = new_decoded
                
                # Check for null bytes and forbidden characters
                if "\x00" in decoded_path or "\x00" in path_val:
                    return AdapterResult(
                        ok=False,
                        status="denied",
                        error="Path traversal blocked: null byte detected",
                        retryable=False,
                    )
                
                # Check for path traversal patterns
                if (
                    ".." in decoded_path or 
                    decoded_path.startswith("/") or 
                    "\\" in decoded_path or
                    "%2f" in decoded_path.lower() or
                    "%5c" in decoded_path.lower()
                ):
                    return AdapterResult(
                        ok=False,
                        status="denied",
                        error="Path traversal blocked on /upload/",
                        retryable=False,
                    )
                
                # Check for double-encoded path traversal patterns in raw value too
                if (
                    ".." in path_val or 
                    path_val.startswith("/") or 
                    path_val.startswith("\\") or
                    "%2e%2e" in path_val.lower() or
                    "%2f" in path_val.lower() or
                    "%5c" in path_val.lower()
                ):
                    return AdapterResult(
                        ok=False,
                        status="denied",
                        error="Path traversal blocked on /upload/",
                        retryable=False,
                    )

        gate_action = "work_queue" if action in {"gptr.research", "gptr.upload"} else action
        eff_approval = approval_status
        eff_expired = approval_expired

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
        endpoint = (
            "/research"
            if action == "gptr.research"
            else ("/upload" if action == "gptr.upload" else "/mcp")
        )

        try:
            response = self._http_client.post(
                f"{self.base_url}{endpoint}",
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

        payload = self._spotlight_payload(payload)
        return AdapterResult(ok=True, status="ok", data=payload)

    def poll_events(
        self, cursor: Optional[str] = None, *, limit: int = 100
    ) -> Tuple[List[EventEnvelope], Optional[str]]:
        """Poll GptResearcher change-feed and normalize into untrusted_external EventEnvelopes."""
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

        envelopes: List[EventEnvelope] = []
        for item in data.get("items", []):
            payload = self._spotlight_payload(dict(item.get("payload", {})))
            envelopes.append(
                EventEnvelope(
                    event_id=item["event_id"],
                    parent_id=item.get("parent_id"),
                    traceparent=item["traceparent"],
                    idempotency_key=item["idempotency_key"],
                    source="research.gptr",
                    taint_level="untrusted_external",
                    timestamp=item["timestamp"],
                    payload=payload,
                )
            )
        next_cursor = data.get("next_cursor") if "next_cursor" in data else data.get("cursor")
        return envelopes, next_cursor

    def fetch_metrics(self) -> Dict[str, Any]:
        """Fetch summary metrics from GptResearcher via GET /v1/metrics/summary."""
        response = self._http_client.get(
            f"{self.base_url}/v1/metrics/summary",
            headers=self._auth_headers(),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object from /v1/metrics/summary")
        return data