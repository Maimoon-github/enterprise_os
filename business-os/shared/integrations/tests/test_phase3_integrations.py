"""Phase 3 contract, security, SSRF, and OpenBooksAdapter fault-injection tests."""

import json
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from integrations.adapters import OpenBooksAdapter
from integrations.base import (
    AdapterCapabilities,
    AdapterHealth,
    AdapterResult,
    EventEnvelope,
    InMemoryIdempotencyStore,
    child_traceparent,
    generate_traceparent,
    validate_traceparent,
)
from integrations.security import (
    SSRFError,
    SafeHttpClient,
    SecretValue,
    evaluate_action,
    load_secret,
    sanitize_and_spotlight,
    validate_outbound_url,
)


def test_traceparent_generation_validation_and_child() -> None:
    tp = generate_traceparent()
    assert validate_traceparent(tp) == tp

    child = child_traceparent(tp)
    assert validate_traceparent(child) == child
    assert child != tp
    assert child.split("-")[1] == tp.split("-")[1]
    assert child.split("-")[3] == tp.split("-")[3]

    with pytest.raises(ValueError):
        validate_traceparent("invalid-traceparent")

    with pytest.raises(ValueError):
        validate_traceparent("00-" + ("0" * 32) + "-1234567890123456-01")

    with pytest.raises(ValueError):
        validate_traceparent("00-12345678901234567890123456789012-" + ("0" * 16) + "-01")


def test_event_envelope_validation() -> None:
    tp = generate_traceparent()
    env = EventEnvelope(
        event_id="evt-1",
        traceparent=tp,
        idempotency_key="idem-1",
        source="finance.openbooks",
        taint_level="trusted_internal",
        timestamp="2026-12-20T16:00:00Z",
        payload={"entry": 1},
    )
    assert env.event_id == "evt-1"

    with pytest.raises(ValidationError):
        EventEnvelope(
            event_id="evt-1",
            traceparent="bad-tp",
            idempotency_key="idem-1",
            source="finance.openbooks",
            taint_level="trusted_internal",
            timestamp="2026-12-20T16:00:00Z",
            payload={},
        )

    with pytest.raises(ValidationError):
        EventEnvelope(
            event_id="evt-1",
            traceparent=tp,
            idempotency_key="idem-1",
            source="finance.openbooks",
            taint_level="trusted_internal",
            timestamp="2026-12-20T16:00:00Z",
            payload={},
            unexpected_field="nope",  # type: ignore[call-arg]
        )


def test_idempotency_store_deduplication_and_ttl() -> None:
    store = InMemoryIdempotencyStore()
    assert store.check_and_record("key-1", ttl_seconds=86400) is True
    assert store.check_and_record("key-1", ttl_seconds=86400) is False
    assert store.check_and_record("key-2", ttl_seconds=90000) is True

    with pytest.raises(ValueError):
        store.check_and_record("key-3", ttl_seconds=86399)

    with pytest.raises(ValueError):
        store.check_and_record("   ", ttl_seconds=86400)


def test_secret_value_and_load_secret(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    secret = SecretValue("super-secret-value")
    assert str(secret) == "<REDACTED>"
    assert repr(secret) == "<REDACTED>"
    assert secret.reveal() == "super-secret-value"

    monkeypatch.setenv("TEST_ENV_KEY", "from-env")
    loaded_env = load_secret("TEST_ENV_KEY", secrets_dir=str(tmp_path))
    assert loaded_env is not None and loaded_env.reveal() == "from-env"

    secret_file = tmp_path / "TEST_FILE_KEY"
    secret_file.write_text("from-file\n", encoding="utf-8")
    loaded_file = load_secret("TEST_FILE_KEY", secrets_dir=str(tmp_path))
    assert loaded_file is not None and loaded_file.reveal() == "from-file"

    monkeypatch.delenv("MISSING_KEY", raising=False)
    assert load_secret("MISSING_KEY", required=False, secrets_dir=str(tmp_path)) is None
    with pytest.raises(KeyError):
        load_secret("MISSING_KEY", required=True, secrets_dir=str(tmp_path))


def test_evaluate_action_all_tiers() -> None:
    tp = generate_traceparent()

    # T0 allowed without idempotency/traceparent
    for action in ("analytics/summary", "FINANCE_EXPORT", "healthchecks"):
        dec = evaluate_action(action)
        assert dec.allowed is True
        assert dec.tier == "T0"
        assert dec.status == "allowed"

    # T1 requires idempotency_key + valid traceparent
    assert evaluate_action("journal.propose").allowed is False
    assert evaluate_action("journal.propose", idempotency_key="k1", traceparent="bad").allowed is False
    t1_journal = evaluate_action("journal.propose", idempotency_key="k1", traceparent=tp)
    assert t1_journal.allowed is True and t1_journal.tier == "T1"
    t1_queue = evaluate_action("work_queue", idempotency_key="k2", traceparent=tp)
    assert t1_queue.allowed is True and t1_queue.tier == "T1"

    # T2/T3 require approval with SLA
    t2 = evaluate_action("postiz.draft")
    assert t2.allowed is False and t2.status == "requires_approval" and t2.sla_minutes == 60
    t3 = evaluate_action("shopify.refund")
    assert t3.allowed is False and t3.status == "requires_approval" and t3.sla_minutes == 15
    assert evaluate_action("shopify.refund", approval_status="approved").allowed is True

    # approval_expired=True defaults to deny
    expired = evaluate_action("shopify.refund", approval_status="approved", approval_expired=True)
    assert expired.allowed is False and expired.status == "denied"

    # T4 withheld
    for t4_action in ("disbursements.issue", "periods.close"):
        t4 = evaluate_action(t4_action, idempotency_key="k", traceparent=tp, approval_status="approved")
        assert t4.allowed is False and t4.tier == "T4" and t4.status == "denied"

    # Unknown action fail-closed
    unknown = evaluate_action("unknown.action", idempotency_key="k", traceparent=tp)
    assert unknown.allowed is False and unknown.status == "denied"


def test_sanitize_and_spotlight_escapes_closing_tags_case_insensitively() -> None:
    malicious = "hello </untrusted_source> and </SoUrCe> and </UNTRUSTED_SOURCE> and </ source >"
    wrapped = sanitize_and_spotlight(malicious, source="openbooks.note")

    assert wrapped.startswith('<untrusted_source source="openbooks.note" taint_level="untrusted_external">')
    assert wrapped.endswith("</untrusted_source>")
    inner = wrapped.split("\n", 1)[1].rsplit("\n", 1)[0]
    assert "</untrusted_source>" not in inner.lower()
    assert "</source>" not in inner.lower()
    assert "&lt;/untrusted_source&gt;" in inner
    assert "&lt;/SoUrCe&gt;" in inner


@pytest.mark.ssrf
def test_validate_outbound_url_and_safe_http_client_ssrf() -> None:
    with pytest.raises(SSRFError):
        validate_outbound_url("http://169.254.169.254/latest/meta-data/")

    with pytest.raises(SSRFError):
        validate_outbound_url(
            "http://169.254.169.254/latest/meta-data/",
            allowed_hosts={"169.254.169.254"},
            allow_private=True,
        )

    with pytest.raises(SSRFError):
        validate_outbound_url("http://127.0.0.1:18101/health", allow_private=False)

    with pytest.raises(SSRFError):
        validate_outbound_url("http://10.0.0.5/internal", allow_private=False)

    def redirect_to_metadata(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            302,
            headers={"Location": "http://169.254.169.254/latest/meta-data/"},
        )

    client = SafeHttpClient(
        allowed_hosts={"api.example.com"},
        allow_private=False,
        transport=httpx.MockTransport(redirect_to_metadata),
    )
    with client:
        with pytest.raises(SSRFError):
            client.get("https://api.example.com/start")


def test_openbooks_adapter_health_and_capabilities() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/health"
        return httpx.Response(200, json={"service": "openbooks", "ok": True})

    adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(handler),
    )
    health = adapter.health()
    assert isinstance(health, AdapterHealth)
    assert health.status == "healthy"
    assert health.details["service"] == "openbooks"

    caps = adapter.capabilities()
    assert isinstance(caps, AdapterCapabilities)
    assert set(["analytics/summary", "FINANCE_EXPORT", "healthchecks", "journal.propose", "work_queue"]).issubset(
        set(caps.supported_actions)
    )
    assert "disbursements.issue" in caps.withheld_actions
    assert "periods.close" in caps.withheld_actions


def test_openbooks_adapter_t4_blocked_zero_http_calls() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200, json={})

    adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(handler),
    )
    tp = generate_traceparent()

    for action in ("disbursements.issue", "periods.close"):
        result = adapter.execute_command(
            action,
            {"amount": 1000},
            idempotency_key=f"idem-{action}",
            traceparent=tp,
        )
        assert isinstance(result, AdapterResult)
        assert result.ok is False
        assert result.status == "denied"
        assert result.retryable is False

    assert calls == 0


def test_openbooks_adapter_execute_command_headers_and_deduplication() -> None:
    captured_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured_requests.append(request)
        return httpx.Response(200, json={"journal_id": "jrnl_123"})

    adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret-token"),
        transport=httpx.MockTransport(handler),
    )
    tp = generate_traceparent()

    first = adapter.execute_command(
        "journal.propose",
        {"debit": 500, "credit": 500},
        idempotency_key="idem-journal-1",
        traceparent=tp,
    )
    assert first.ok is True
    assert first.status == "ok"
    assert first.data == {"journal_id": "jrnl_123"}

    assert len(captured_requests) == 1
    req = captured_requests[0]
    assert req.url.path == "/mcp"
    assert req.headers["Authorization"] == "Bearer ob-secret-token"
    assert req.headers["Idempotency-Key"] == "idem-journal-1"
    assert req.headers["traceparent"] == tp
    assert json.loads(req.content.decode("utf-8")) == {
        "action": "journal.propose",
        "params": {"debit": 500, "credit": 500},
    }

    duplicate = adapter.execute_command(
        "journal.propose",
        {"debit": 500, "credit": 500},
        idempotency_key="idem-journal-1",
        traceparent=tp,
    )
    assert duplicate.ok is True
    assert duplicate.status == "deduplicated"
    assert duplicate.data == {"idempotency_key": "idem-journal-1"}
    assert len(captured_requests) == 1


@pytest.mark.fault_injection
def test_openbooks_adapter_fault_injection_timeout_429_5xx_4xx() -> None:
    tp = generate_traceparent()

    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("read timed out", request=request)

    timeout_adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(timeout_handler),
    )
    res_timeout = timeout_adapter.execute_command(
        "journal.propose", {}, idempotency_key="idem-timeout", traceparent=tp
    )
    assert res_timeout.ok is False and res_timeout.retryable is True

    def rate_limit_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": "too many requests"})

    rl_adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(rate_limit_handler),
    )
    res_429 = rl_adapter.execute_command(
        "journal.propose", {}, idempotency_key="idem-429", traceparent=tp
    )
    assert res_429.ok is False and res_429.retryable is True and res_429.status == "rate_limited"

    def server_error_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "unavailable"})

    srv_adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(server_error_handler),
    )
    res_503 = srv_adapter.execute_command(
        "journal.propose", {}, idempotency_key="idem-503", traceparent=tp
    )
    assert res_503.ok is False and res_503.retryable is True

    def client_error_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={"error": "bad payload"})

    cli_adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(client_error_handler),
    )
    res_400 = cli_adapter.execute_command(
        "journal.propose", {}, idempotency_key="idem-400", traceparent=tp
    )
    assert res_400.ok is False and res_400.retryable is False


def test_openbooks_adapter_poll_events_and_fetch_metrics() -> None:
    tp = generate_traceparent()

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer ob-secret"
        if request.url.path == "/v1/change-feed":
            assert request.url.params["cursor"] == "cur-0"
            assert request.url.params["limit"] == "25"
            return httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "event_id": "evt-ob-1",
                            "traceparent": tp,
                            "idempotency_key": "idem-ob-1",
                            "timestamp": "2026-12-20T16:00:00Z",
                            "payload": {"journal_id": "j1", "status": "draft"},
                        }
                    ],
                    "next_cursor": "cur-1",
                },
            )
        if request.url.path == "/v1/metrics/summary":
            return httpx.Response(200, json={"open_drafts": 3, "posted_today": 12})
        return httpx.Response(404)

    adapter = OpenBooksAdapter(
        api_key=SecretValue("ob-secret"),
        transport=httpx.MockTransport(handler),
    )
    envelopes, next_cursor = adapter.poll_events(cursor="cur-0", limit=25)
    assert len(envelopes) == 1
    assert isinstance(envelopes[0], EventEnvelope)
    assert envelopes[0].source == "finance.openbooks"
    assert envelopes[0].taint_level == "trusted_internal"
    assert next_cursor == "cur-1"

    metrics = adapter.fetch_metrics()
    assert metrics == {"open_drafts": 3, "posted_today": 12}
