from __future__ import annotations

import ast
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
from pathlib import Path
import sys

from fastapi.testclient import TestClient

_COS_DIR = Path(__file__).resolve().parents[1]
_BUSINESS_OS_DIR = _COS_DIR.parent
_SHARED_DIR = _BUSINESS_OS_DIR / "shared"
for _p in (str(_COS_DIR), str(_SHARED_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app import create_app
from integrations.base import generate_traceparent, validate_traceparent
from integrations.security.risk_gate import evaluate_action
from router import ChiefOfStaffOrchestrator


def _sign_body(secret: str, body: bytes) -> str:
    return base64.b64encode(
        hmac.new(secret.encode("utf-8"), body, hashlib.sha256).digest()
    ).decode("utf-8")


def _post_signed_webhook(
    client: TestClient,
    secret: str,
    event_type: str,
    payload: dict,
    *,
    traceparent: str,
    idempotency_key: str,
):
    body_obj = {
        "event_type": event_type,
        "payload": payload,
        "traceparent": traceparent,
        "idempotency_key": idempotency_key,
    }
    raw = json.dumps(body_obj).encode("utf-8")
    return client.post(
        "/webhooks/platform",
        content=raw,
        headers={
            "Content-Type": "application/json",
            "X-Shopify-Hmac-Sha256": _sign_body(secret, raw),
            "traceparent": traceparent,
            "X-Idempotency-Key": idempotency_key,
        },
    )


def test_phase6_e2e_event_replay_and_trace_continuity():
    """Replay HMAC-signed webhooks and verify single W3C trace_id, HITL gates, and daily brief."""
    secret = "whsec_phase6_replay"
    orch = ChiefOfStaffOrchestrator()
    app = create_app(orchestrator=orch, webhook_secret=secret)
    client = TestClient(app)

    tp = generate_traceparent()
    validate_traceparent(tp)
    expected_trace_id = tp.split("-")[1]

    # Reject invalid HMAC before replaying valid events
    bad_raw = json.dumps({"event_type": "order.paid", "payload": {}}).encode("utf-8")
    bad_resp = client.post(
        "/webhooks/platform",
        content=bad_raw,
        headers={"Content-Type": "application/json", "X-Shopify-Hmac-Sha256": "bad"},
    )
    assert bad_resp.status_code == 401

    # 1) order.created -> T1 auto-allowed
    r_created = _post_signed_webhook(
        client,
        secret,
        "order.created",
        {"order_id": "ORD-6001", "total_cents": 4200},
        traceparent=tp,
        idempotency_key="p6-order-created-1",
    )
    assert r_created.status_code == 200
    created_data = r_created.json()
    assert created_data["status"] == "routed"
    assert created_data["risk_tier"] == "T1"
    assert created_data["decision"] == "allowed"

    # 2) order.paid -> T1 auto-allowed
    r_paid = _post_signed_webhook(
        client,
        secret,
        "order.paid",
        {"order_id": "ORD-6001", "total_cents": 4200},
        traceparent=tp,
        idempotency_key="p6-order-paid-1",
    )
    assert r_paid.status_code == 200
    paid_data = r_paid.json()
    assert paid_data["status"] == "routed"
    assert paid_data["risk_tier"] == "T1"
    assert paid_data["decision"] == "allowed"
    assert orch.workflows[paid_data["workflow_id"]].status == "completed"

    # 3) order.fulfilled -> T2 paused (2 HITL approvals)
    r_fulfilled = _post_signed_webhook(
        client,
        secret,
        "order.fulfilled",
        {"order_id": "ORD-6001"},
        traceparent=tp,
        idempotency_key="p6-order-fulfilled-1",
    )
    assert r_fulfilled.status_code == 200
    fulfilled_data = r_fulfilled.json()
    assert fulfilled_data["status"] == "requires_approval"
    assert fulfilled_data["risk_tier"] == "T2"
    assert len(fulfilled_data["approval_ids"]) == 2
    assert orch.workflows[fulfilled_data["workflow_id"]].status == "paused"

    # 4) refund.requested -> T3 paused + open loop, then default-deny on expiry
    r_refund = _post_signed_webhook(
        client,
        secret,
        "refund.requested",
        {"order_id": "ORD-6001", "amount_cents": 1200},
        traceparent=tp,
        idempotency_key="p6-refund-req-1",
    )
    assert r_refund.status_code == 200
    refund_data = r_refund.json()
    assert refund_data["status"] == "requires_approval"
    assert refund_data["risk_tier"] == "T3"
    assert orch.workflows[refund_data["workflow_id"]].status == "paused"
    assert orch.open_loops[refund_data["open_loop_id"]].status == "paused"

    # Expiry triggers default-deny (HTTP 409)
    expired_now = (datetime.now(timezone.utc) + timedelta(minutes=20)).isoformat()
    r_expired = client.post(
        f"/api/v1/approvals/{refund_data['approval_id']}/approve",
        json={"decided_by": "operator:dashboard", "now": expired_now},
    )
    assert r_expired.status_code == 409
    assert r_expired.json()["status"] == "denied"
    assert r_expired.json()["decided_by"] == "system:expiry"
    assert orch.workflows[refund_data["workflow_id"]].status == "denied"
    assert orch.open_loops[refund_data["open_loop_id"]].status == "expired"

    # 5) research.compete.signal_detected: significance=3 ignored, significance=4 routed
    r_sig3 = _post_signed_webhook(
        client,
        secret,
        "research.compete.signal_detected",
        {"significance": 3, "competitor": "RivalCo"},
        traceparent=tp,
        idempotency_key="p6-compete-sig3",
    )
    assert r_sig3.status_code == 200
    assert r_sig3.json()["status"] == "ignored_low_significance"

    r_sig4 = _post_signed_webhook(
        client,
        secret,
        "research.compete.signal_detected",
        {"significance": 4, "competitor": "RivalCo"},
        traceparent=tp,
        idempotency_key="p6-compete-sig4",
    )
    assert r_sig4.status_code == 200
    sig4_data = r_sig4.json()
    assert sig4_data["status"] == "routed"
    assert sig4_data["agent"] == "research"

    # Continuous W3C trace_id across all responses and audit_log entries
    for resp_data in (
        created_data,
        paid_data,
        fulfilled_data,
        refund_data,
        r_sig3.json(),
        sig4_data,
    ):
        assert resp_data["traceparent"].split("-")[1] == expected_trace_id

    assert len(orch.audit_log) >= 7
    for entry in orch.audit_log:
        assert entry["traceparent"].split("-")[1] == expected_trace_id

    # Direct evaluate_action verification across T1, T2, T3, T4
    t1_gate = evaluate_action(
        "journal.propose",
        idempotency_key="p6-gate-t1",
        traceparent=tp,
    )
    assert t1_gate.allowed is True
    assert t1_gate.tier == "T1"
    assert t1_gate.status == "allowed"

    t2_gate = evaluate_action("postiz.draft")
    assert t2_gate.allowed is False
    assert t2_gate.tier == "T2"
    assert t2_gate.status == "requires_approval"

    t3_expired_gate = evaluate_action("shopify.refund", approval_expired=True)
    assert t3_expired_gate.allowed is False
    assert t3_expired_gate.tier == "T3"
    assert t3_expired_gate.status == "denied"

    for t4_action in ("disbursements.issue", "periods.close", "postiz.delete_post"):
        t4_gate = evaluate_action(t4_action)
        assert t4_gate.allowed is False
        assert t4_gate.tier == "T4"
        assert t4_gate.status == "denied"

    # Daily brief accurate rollup counts
    brief_resp = client.get("/api/v1/briefs/daily")
    assert brief_resp.status_code == 200
    brief = brief_resp.json()
    assert brief["workflows"]["total"] == 5
    assert brief["workflows"]["completed"] == 3  # order.created, order.paid, compete sig4
    assert brief["workflows"]["paused"] == 1     # order.fulfilled
    assert brief["workflows"]["denied"] == 1     # refund.requested (expired)
    assert brief["approvals"]["total"] == 3      # 2 from order.fulfilled + 1 from refund
    assert brief["approvals"]["pending"] == 2
    assert brief["approvals"]["denied"] == 1
    assert brief["approvals"]["expired"] == 1
    assert brief["open_loops"]["total"] == 1
    assert brief["open_loops"]["expired"] == 1


def test_zero_horizontal_spoke_edges_via_ast():
    """Verify no adapter imports another adapter and isolated spokes never cross-reference."""
    adapters_dir = _SHARED_DIR / "integrations" / "adapters"
    adapter_files = sorted(
        p for p in adapters_dir.glob("*.py") if p.name != "__init__.py"
    )
    assert len(adapter_files) >= 10
    adapter_stems = {p.stem for p in adapter_files}

    for adapter_file in adapter_files:
        source = adapter_file.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(adapter_file))

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "adapters" not in alias.name, (
                        f"Cross-adapter import in {adapter_file.name}: {alias.name}"
                    )
                    assert alias.name.split(".")[0] not in adapter_stems, (
                        f"Sibling adapter import in {adapter_file.name}: {alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert "adapters" not in mod, (
                    f"Cross-adapter import-from in {adapter_file.name}: {mod}"
                )
                assert mod.split(".")[0] not in adapter_stems, (
                    f"Sibling adapter import-from in {adapter_file.name}: {mod}"
                )

    chopify_src = (adapters_dir / "marketing_chopify.py").read_text(encoding="utf-8").lower()
    assert "postiz" not in chopify_src

    compete_src = (adapters_dir / "research_compete.py").read_text(encoding="utf-8").lower()
    assert "gptr" not in compete_src
    assert "gpt_researcher" not in compete_src


def test_dashboard_proxy_isolation_and_whitelist():
    """Verify dashboard BFF proxy talks only to COS_API_URL / chief-of-staff with strict whitelist."""
    route_path = _BUSINESS_OS_DIR / "dashboard" / "app" / "api" / "cos" / "[...path]" / "route.ts"
    assert route_path.is_file()
    content = route_path.read_text(encoding="utf-8")

    assert "COS_API_URL" in content
    assert "http://chief-of-staff:8000" in content
    assert "403" in content
    for prefix in (
        "health",
        "api/v1/workflows",
        "api/v1/approvals",
        "api/v1/briefs/daily",
    ):
        assert prefix in content

    forbidden_hosts_and_ports = (
        "shared-postgres",
        "shared-qdrant",
        "shared-redis",
        "15432",
        "16333",
        "16379",
    )
    for forbidden in forbidden_hosts_and_ports:
        assert forbidden not in content, f"Forbidden host/port found in route.ts: {forbidden}"
