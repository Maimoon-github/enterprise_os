from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
from pathlib import Path
import sys

from fastapi.testclient import TestClient
import pytest
import httpx

_COS_DIR = Path(__file__).resolve().parents[1]
_SHARED_DIR = _COS_DIR.parent / "shared"
for _p in (str(_COS_DIR), str(_SHARED_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app import create_app
from integrations.base import generate_traceparent, validate_traceparent
from integrations.adapters.finance_openbooks import OpenBooksAdapter
from integrations.security import SecretValue
from router import ChiefOfStaffOrchestrator


def _sign_body(secret: str, body: bytes) -> str:
    return base64.b64encode(
        hmac.new(secret.encode("utf-8"), body, hashlib.sha256).digest()
    ).decode("utf-8")


def test_health_endpoint():
    app = create_app(webhook_secret="test-secret")
    client = TestClient(app)

    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "service": "chief-of-staff"}


def test_webhook_hmac_dedup_and_traceparent():
    secret = "whsec_phase4_test"
    orch = ChiefOfStaffOrchestrator()
    app = create_app(orchestrator=orch, webhook_secret=secret)
    client = TestClient(app)

    tp = generate_traceparent()
    body_obj = {
        "event_type": "order.paid",
        "payload": {"order_id": "ORD-1001", "total_cents": 4900},
        "traceparent": tp,
        "idempotency_key": "idem-webhook-1",
    }
    raw = json.dumps(body_obj).encode("utf-8")

    # Missing HMAC -> 401
    r_missing = client.post(
        "/webhooks/platform",
        content=raw,
        headers={"Content-Type": "application/json"},
    )
    assert r_missing.status_code == 401

    # Invalid HMAC -> 401
    r_bad = client.post(
        "/webhooks/platform",
        content=raw,
        headers={
            "Content-Type": "application/json",
            "X-Shopify-Hmac-Sha256": "invalid-signature",
        },
    )
    assert r_bad.status_code == 401

    # Valid HMAC -> 200
    sig = _sign_body(secret, raw)
    r_ok = client.post(
        "/webhooks/platform",
        content=raw,
        headers={
            "Content-Type": "application/json",
            "X-Shopify-Hmac-Sha256": sig,
        },
    )
    assert r_ok.status_code == 200
    data = r_ok.json()
    assert data["status"] == "routed"
    assert data["traceparent"] == tp
    assert validate_traceparent(data["traceparent"]) == tp

    # Repeated idempotency_key -> deduplicated
    r_dup = client.post(
        "/webhooks/platform",
        content=raw,
        headers={
            "Content-Type": "application/json",
            "X-Shopify-Hmac-Sha256": sig,
        },
    )
    assert r_dup.status_code == 200
    dup_data = r_dup.json()
    assert dup_data["status"] == "deduplicated"
    assert dup_data["traceparent"] == tp


def test_routing_table_rules():
    orch = ChiefOfStaffOrchestrator()

    # order.paid -> T1 auto-allowed finance journal.propose
    paid = orch.route_event(
        "order.paid",
        {"order_id": "ORD-2001"},
        idempotency_key="idem-paid-1",
    )
    assert paid["status"] == "routed"
    assert paid["decision"] == "allowed"
    assert paid["agent"] == "finance"
    assert paid["action"] == "journal.propose"
    assert paid["risk_tier"] == "T1"
    wf_paid = orch.workflows[paid["workflow_id"]]
    assert wf_paid.status == "completed"
    assert wf_paid.steps[0]["action"] == "journal.propose"

    # order.created -> T1 auto-allowed finance journal.propose
    created = orch.route_event(
        "order.created",
        {"order_id": "ORD-2002"},
        idempotency_key="idem-created-1",
    )
    assert created["status"] == "routed"
    assert created["risk_tier"] == "T1"

    # order.fulfilled -> T2 approvals for marketing + reputation
    fulfilled = orch.route_event(
        "order.fulfilled",
        {"order_id": "ORD-2001"},
        idempotency_key="idem-fulfilled-1",
    )
    assert fulfilled["status"] == "requires_approval"
    assert fulfilled["risk_tier"] == "T2"
    assert len(fulfilled["approval_ids"]) == 2
    actions = {orch.approvals[aid].action for aid in fulfilled["approval_ids"]}
    agents = {orch.approvals[aid].agent for aid in fulfilled["approval_ids"]}
    assert actions == {"postiz.draft", "opengmb.draft_4_5"}
    assert agents == {"marketing", "reputation"}

    # refund.requested -> T3 approval + open loop
    refund = orch.route_event(
        "refund.requested",
        {"order_id": "ORD-2001", "amount_cents": 1500},
        idempotency_key="idem-refund-1",
    )
    assert refund["status"] == "requires_approval"
    assert refund["risk_tier"] == "T3"
    assert orch.approvals[refund["approval_id"]].action == "shopify.refund"
    assert refund["open_loop_id"] in orch.open_loops
    assert orch.open_loops[refund["open_loop_id"]].status == "paused"

    # research.compete.signal_detected significance=3 ignored vs 4 routed
    sig3 = orch.route_event(
        "research.compete.signal_detected",
        {"significance": 3, "competitor": "Acme"},
        idempotency_key="idem-res-3",
    )
    assert sig3["status"] == "ignored_low_significance"

    sig4 = orch.route_event(
        "research.compete.signal_detected",
        {"significance": 4, "competitor": "Acme"},
        idempotency_key="idem-res-4",
    )
    assert sig4["status"] == "routed"
    assert sig4["agent"] == "research"

    # unknown event -> unrouted
    unknown = orch.route_event(
        "mystery.event",
        {},
        idempotency_key="idem-unknown-1",
    )
    assert unknown["status"] == "unrouted"
    assert len(orch.audit_log) >= 7


def test_hitl_approval_state_machine_and_http_expiry():
    orch = ChiefOfStaffOrchestrator()
    app = create_app(orchestrator=orch, webhook_secret="")
    client = TestClient(app)

    # 1) Approve T2 workflow (requires both approvals to resume)
    fulfilled = orch.route_event(
        "order.fulfilled",
        {"order_id": "ORD-3001"},
        idempotency_key="idem-hitl-1",
    )
    wf_id = fulfilled["workflow_id"]
    a1, a2 = fulfilled["approval_ids"]
    assert orch.workflows[wf_id].status == "paused"

    r_a1 = client.post(
        f"/api/v1/approvals/{a1}/approve",
        json={"decided_by": "founder@biz.local"},
    )
    assert r_a1.status_code == 200
    assert r_a1.json()["status"] == "approved"
    assert orch.workflows[wf_id].status == "paused"

    r_a2 = client.post(
        f"/api/v1/approvals/{a2}/approve",
        json={"decided_by": "founder@biz.local"},
    )
    assert r_a2.status_code == 200
    assert r_a2.json()["status"] == "approved"
    assert orch.workflows[wf_id].status == "active"

    # Already decided -> 409
    r_dup = client.post(f"/api/v1/approvals/{a2}/reject")
    assert r_dup.status_code == 409

    # 2) Reject T3 refund
    refund = orch.route_event(
        "refund.requested",
        {"order_id": "ORD-3002", "amount_cents": 2000},
        idempotency_key="idem-hitl-2",
    )
    r_rej = client.post(
        f"/api/v1/approvals/{refund['approval_id']}/reject",
        json={"decided_by": "finance@biz.local"},
    )
    assert r_rej.status_code == 200
    assert r_rej.json()["status"] == "rejected"
    assert orch.workflows[refund["workflow_id"]].status == "rejected"
    assert orch.open_loops[refund["open_loop_id"]].status == "closed"

    # 3) Expired approval defaults to denied -> HTTP 409
    refund_exp = orch.route_event(
        "refund.requested",
        {"order_id": "ORD-3003", "amount_cents": 900},
        idempotency_key="idem-hitl-3",
    )
    exp_id = refund_exp["approval_id"]
    future_now = (datetime.now(timezone.utc) + timedelta(minutes=20)).isoformat()
    r_exp = client.post(
        f"/api/v1/approvals/{exp_id}/approve",
        json={"decided_by": "founder@biz.local", "now": future_now},
    )
    assert r_exp.status_code == 409
    assert r_exp.json()["status"] == "denied"
    assert r_exp.json()["decided_by"] == "system:expiry"
    assert orch.open_loops[refund_exp["open_loop_id"]].status == "expired"

    # 4) Sweep expire_due_approvals
    fulfilled_exp = orch.route_event(
        "order.fulfilled",
        {"order_id": "ORD-3004"},
        idempotency_key="idem-hitl-4",
    )
    swept = orch.expire_due_approvals(
        now=datetime.now(timezone.utc) + timedelta(minutes=61)
    )
    assert set(fulfilled_exp["approval_ids"]).issubset(set(swept))
    for aid in fulfilled_exp["approval_ids"]:
        assert orch.approvals[aid].status == "denied"

    # Missing approval -> KeyError / 404
    with pytest.raises(KeyError):
        orch.decide_approval("missing-id", "approve", decided_by="op")
    assert client.post("/api/v1/approvals/missing-id/approve").status_code == 404


def test_reverse_mcp_commerce_endpoints():
    orch = ChiefOfStaffOrchestrator()
    app = create_app(orchestrator=orch, webhook_secret="")
    client = TestClient(app)

    tp = generate_traceparent()
    refund_resp = client.post(
        "/mcp/commerce/propose-refund",
        json={
            "order_id": "ORD-4001",
            "amount_cents": 3500,
            "reason": "Damaged item",
            "traceparent": tp,
            "idempotency_key": "mcp-refund-1",
        },
    )
    assert refund_resp.status_code == 200
    refund_data = refund_resp.json()
    assert refund_data["status"] == "requires_approval"
    assert refund_data["risk_tier"] == "T3"
    assert orch.approvals[refund_data["approval_id"]].action == "shopify.refund"
    assert orch.approvals[refund_data["approval_id"]].sla_minutes == 15

    resched_resp = client.post(
        "/mcp/commerce/request-reschedule",
        json={
            "booking_id": "BK-9001",
            "new_time_iso": "2026-12-22T15:00:00Z",
            "reason": "Customer requested afternoon slot",
            "traceparent": tp,
            "idempotency_key": "mcp-resched-1",
        },
    )
    assert resched_resp.status_code == 200
    resched_data = resched_resp.json()
    assert resched_data["status"] == "requires_approval"
    assert resched_data["risk_tier"] == "T2"
    assert orch.approvals[resched_data["approval_id"]].action == "opengmb.triage_1_3"
    assert orch.approvals[resched_data["approval_id"]].sla_minutes == 60


def test_daily_brief_and_workflow_endpoints():
    orch = ChiefOfStaffOrchestrator()
    app = create_app(orchestrator=orch, webhook_secret="")
    client = TestClient(app)

    # Create workflows via REST
    r_wf = client.post(
        "/api/v1/workflows",
        json={
            "event_type": "order.paid",
            "payload": {"order_id": "ORD-5001"},
            "idempotency_key": "rest-wf-1",
        },
    )
    assert r_wf.status_code == 200
    assert r_wf.json()["status"] == "routed"

    r_ref = client.post(
        "/api/v1/workflows",
        json={
            "event_type": "refund.requested",
            "payload": {"order_id": "ORD-5002"},
            "idempotency_key": "rest-wf-2",
        },
    )
    assert r_ref.status_code == 200
    assert r_ref.json()["status"] == "requires_approval"

    assert len(client.get("/api/v1/workflows").json()) == 2
    assert len(client.get("/api/v1/approvals").json()) == 1

    brief_resp = client.get("/api/v1/briefs/daily")
    assert brief_resp.status_code == 200
    brief = brief_resp.json()
    assert brief["workflows"]["total"] == 2
    assert brief["workflows"]["completed"] == 1
    assert brief["workflows"]["paused"] == 1
    assert brief["approvals"]["total"] == 1
    assert brief["approvals"]["pending"] == 1
    assert brief["open_loops"]["total"] == 1
    assert brief["open_loops"]["paused"] == 1
    assert len(brief["recent_audit_entries"]) == 2
    assert brief["cash_summary"]["status"] == "placeholder"


def test_agents_status_endpoint():
    app = create_app(webhook_secret="test-secret")
    client = TestClient(app)

    response = client.get("/api/v1/agents/status")
    assert response.status_code == 200
    agents = response.json()

    expected_ids = {
        "openbooks",
        "chattermate-chat",
        "opengmb",
        "chopify",
        "postiz",
        "agentsdr",
        "inbox-zero",
        "lobbystack",
        "compete",
        "gpt-researcher",
    }
    assert isinstance(agents, list)
    assert len(agents) == 10
    assert {agent["id"] for agent in agents} == expected_ids

    for agent in agents:
        assert isinstance(agent["port"], int)
        assert isinstance(agent["online"], bool)
        assert agent["start_cmd"] == f"docker compose --profile {agent['profile']} up -d"
        assert agent["ui_url"].startswith("http://127.0.0.1:")


def test_order_paid_dispatches_openbooks_adapter():
    # Capture HTTP requests made by the adapter
    captured = []
    
    def mock_handler(request):
        captured.append(request)
        return httpx.Response(200, json={"ok": True})
    
    # Create a mock OpenBooksAdapter
    adapter = OpenBooksAdapter(
        api_key=SecretValue("obk_test"),
        transport=httpx.MockTransport(mock_handler)
    )
    
    orch = ChiefOfStaffOrchestrator(finance_adapter=adapter)
    
    # Test order.paid event with finance adapter
    result = orch.route_event(
        "order.paid",
        {"order_id": "ORD-1001", "total_cents": 4900},
        idempotency_key="test-idem-1",
    )
    
    assert result["status"] == "routed"
    assert result["decision"] == "allowed"
    assert result["agent"] == "finance"
    assert result["action"] == "journal.propose"
    assert result["risk_tier"] == "T1"
    
    # Verify HTTP request was made
    assert len(captured) == 1
    assert captured[0].method == "POST"
    assert captured[0].url.path == "/mcp"
    assert json.loads(captured[0].content)["action"] == "journal.propose"
    assert captured[0].headers["idempotency-key"] == "test-idem-1"
    assert captured[0].headers["traceparent"] == result["traceparent"]
    assert captured[0].headers["authorization"] == "Bearer obk_test"
    
    # Verify adapter result is included in response
    assert "adapter_result" in result
    assert result["adapter_result"]["ok"] is True
    
    # Verify audit log entry includes adapter result
    audit_log = orch.audit_log
    assert len(audit_log) > 0
    last_entry = audit_log[-1]
    assert last_entry["agent"] == "finance"
    assert last_entry["action"] == "journal.propose"
    assert "adapter_result" in last_entry
    assert last_entry["adapter_result"]["ok"] is True
