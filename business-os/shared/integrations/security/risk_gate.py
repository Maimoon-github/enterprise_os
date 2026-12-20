from dataclasses import dataclass
from typing import Literal, Optional

from integrations.base import validate_traceparent

# Risk tier definition
RiskTier = Literal["T0", "T1", "T2", "T3", "T4"]


@dataclass
class GateDecision:
    """Decision from risk gate evaluation."""

    allowed: bool
    tier: RiskTier
    status: Literal["allowed", "requires_approval", "denied"]
    reason: str
    sla_minutes: Optional[int]


# Action to tier mapping matching shared/policies/hitl_risk_tiers.yaml
_ACTION_TO_TIER: dict[str, RiskTier] = {
    # T0 - Autonomous Read-Only Telemetry
    "reviews.list": "T0",
    "accounts.list": "T0",
    "analytics/*": "T0",
    "FINANCE_EXPORT": "T0",
    "healthchecks": "T0",
    # T1 - Autonomous Internal State & Drafts (requires idempotency_key & traceparent)
    "journal.propose": "T1",
    "work_queue": "T1",
    "qdrant.knowledge_upsert": "T1",
    "chopify.local_render": "T1",
    # T2 - Reversible External/Customer Drafts (approval_required, sla=60)
    "postiz.draft": "T2",
    "opengmb.draft_4_5": "T2",
    "agentsdr.crm_draft": "T2",
    "opengmb.triage_1_3": "T2",
    # T3 - Irreversible External Comms/Spend (approval_required, sla=15)
    "shopify.refund": "T3",
    "postiz.schedule": "T3",
    "inbox_zero.send": "T3",
    "agentsdr.call_launch": "T3",
    "lobbystack.urgent_sms": "T3",
    # T4 - Financial Disbursement/Period Close/Secrets/DDL (withheld_from_cos_tokens=True)
    "disbursements.issue": "T4",
    "periods.close": "T4",
    "postiz.delete_post": "T4",
    "db.ddl": "T4",
}


def _resolve_tier(action: str) -> Optional[RiskTier]:
    if action in _ACTION_TO_TIER:
        return _ACTION_TO_TIER[action]
    if action.startswith("analytics/") and len(action) > len("analytics/"):
        return "T0"
    return None


def evaluate_action(
    action: str,
    *,
    idempotency_key: Optional[str] = None,
    traceparent: Optional[str] = None,
    approval_status: Optional[str] = None,
    approval_expired: bool = False,
) -> GateDecision:
    """Evaluate if an action is allowed based on risk tiers and approval status."""
    tier = _resolve_tier(action)
    if tier is None:
        return GateDecision(
            allowed=False,
            tier="T4",
            status="denied",
            reason=f"Unknown action '{action}' (fail-closed)",
            sla_minutes=None,
        )

    if approval_expired:
        return GateDecision(
            allowed=False,
            tier=tier,
            status="denied",
            reason="Approval has expired (default-deny)",
            sla_minutes=None,
        )

    if tier == "T4":
        return GateDecision(
            allowed=False,
            tier=tier,
            status="denied",
            reason="Action withheld from CoS tokens; human-only native UI",
            sla_minutes=None,
        )

    if tier == "T1":
        if not idempotency_key or not idempotency_key.strip() or not traceparent:
            return GateDecision(
                allowed=False,
                tier=tier,
                status="denied",
                reason="T1 actions require non-empty idempotency_key and valid traceparent",
                sla_minutes=None,
            )
        try:
            validate_traceparent(traceparent)
        except ValueError as exc:
            return GateDecision(
                allowed=False,
                tier=tier,
                status="denied",
                reason=f"Invalid traceparent for T1 action: {exc}",
                sla_minutes=None,
            )

    if tier in ("T2", "T3"):
        if approval_status == "approved":
            return GateDecision(
                allowed=True,
                tier=tier,
                status="allowed",
                reason="Action approved",
                sla_minutes=None,
            )
        if approval_status in {"denied", "rejected"}:
            return GateDecision(
                allowed=False,
                tier=tier,
                status="denied",
                reason=f"Action {approval_status}",
                sla_minutes=None,
            )
        sla_minutes = 60 if tier == "T2" else 15
        return GateDecision(
            allowed=False,
            tier=tier,
            status="requires_approval",
            reason="Action requires human approval",
            sla_minutes=sla_minutes,
        )

    return GateDecision(
        allowed=True,
        tier=tier,
        status="allowed",
        reason="Action allowed",
        sla_minutes=None,
    )