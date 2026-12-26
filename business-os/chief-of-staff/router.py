from __future__ import annotations

from datetime import datetime, timedelta, timezone
from threading import RLock
from typing import Any, Dict, List, Literal, Optional
import uuid

from pydantic import BaseModel, Field

from integrations.base import generate_traceparent, validate_traceparent
from integrations.security.risk_gate import evaluate_action


def _utcnow(now: Optional[datetime] = None) -> datetime:
    """Return a timezone-aware UTC datetime."""
    if now is None:
        return datetime.now(timezone.utc)
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone.utc)
    return now.astimezone(timezone.utc)


class WorkflowRecord(BaseModel):
    """Tracks a Chief of Staff workflow run triggered by an event or command."""

    id: str
    event_type: str
    status: Literal["active", "paused", "completed", "rejected", "denied", "failed"]
    traceparent: str
    idempotency_key: Optional[str] = None
    steps: List[Dict[str, Any]] = Field(default_factory=list)
    approval_ids: List[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    sla_expires_at: Optional[datetime] = None


class ApprovalRecord(BaseModel):
    """Represents a human-in-the-loop (HITL) approval gate with SLA expiry."""

    id: str
    event_type: str
    agent: str
    action: str
    status: Literal["pending", "approved", "rejected", "denied"]
    risk_tier: Literal["T1", "T2", "T3"]
    sla_minutes: int
    created_at: datetime
    expires_at: datetime
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None
    workflow_id: Optional[str] = None
    traceparent: str
    payload: Dict[str, Any] = Field(default_factory=dict)


class OpenLoopRecord(BaseModel):
    """Tracks an unresolved operational loop requiring follow-up or HITL closure."""

    id: str
    event_type: str
    action: str
    status: Literal["paused", "closed", "expired"]
    approval_id: Optional[str] = None
    created_at: datetime
    expires_at: datetime
    traceparent: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChiefOfStaffOrchestrator:
    """Thread-safe in-memory orchestrator for Chief of Staff routing and HITL gates."""

    def __init__(self, finance_adapter: Any | None = None) -> None:
        self.workflows: Dict[str, WorkflowRecord] = {}
        self.approvals: Dict[str, ApprovalRecord] = {}
        self.open_loops: Dict[str, OpenLoopRecord] = {}
        self.audit_log: List[Dict[str, Any]] = []
        self._idempotency_seen: Dict[str, str] = {}
        self._lock = RLock()
        self.finance_adapter = finance_adapter

    def _append_audit(self, entry: Dict[str, Any]) -> None:
        immutable = dict(entry)
        immutable.setdefault("audit_id", str(uuid.uuid4()))
        immutable.setdefault("timestamp", _utcnow().isoformat())
        self.audit_log.append(immutable)

    def _resolve_traceparent(self, traceparent: Optional[str]) -> str:
        if traceparent is None:
            return generate_traceparent()
        return validate_traceparent(traceparent)

    def route_event(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        traceparent: str | None = None,
        idempotency_key: str,
    ) -> dict[str, Any]:
        """Route an incoming event according to the Chief of Staff routing table."""
        if not idempotency_key or not idempotency_key.strip():
            raise ValueError("idempotency_key must be non-empty")

        with self._lock:
            if idempotency_key in self._idempotency_seen:
                existing_tp = self._idempotency_seen[idempotency_key]
                self._append_audit(
                    {
                        "event_type": event_type,
                        "idempotency_key": idempotency_key,
                        "traceparent": existing_tp,
                        "decision": "deduplicated",
                    }
                )
                return {
                    "status": "deduplicated",
                    "idempotency_key": idempotency_key,
                    "traceparent": existing_tp,
                }

            resolved_tp = self._resolve_traceparent(traceparent)
            self._idempotency_seen[idempotency_key] = resolved_tp
            now = _utcnow()

            if event_type in ("order.created", "order.paid"):
                return self._route_order_finance(
                    event_type, payload, resolved_tp, idempotency_key, now
                )

            if event_type == "order.fulfilled":
                return self._route_order_fulfilled(
                    payload, resolved_tp, idempotency_key, now
                )

            if event_type == "refund.requested":
                return self._route_refund_requested(
                    payload, resolved_tp, idempotency_key, now
                )

            if event_type == "research.compete.signal_detected":
                return self._route_research_signal(
                    payload, resolved_tp, idempotency_key, now
                )

            self._append_audit(
                {
                    "event_type": event_type,
                    "idempotency_key": idempotency_key,
                    "traceparent": resolved_tp,
                    "decision": "unrouted",
                }
            )
            return {
                "status": "unrouted",
                "event_type": event_type,
                "traceparent": resolved_tp,
            }

    def _route_order_finance(
        self,
        event_type: str,
        payload: dict[str, Any],
        traceparent: str,
        idempotency_key: str,
        now: datetime,
    ) -> dict[str, Any]:
        gate = evaluate_action(
            "journal.propose",
            idempotency_key=idempotency_key,
            traceparent=traceparent,
        )
        workflow_id = str(uuid.uuid4())
        
        # If we have a finance adapter and the gate allows it, execute the journal proposal
        adapter_result = None
        if gate.allowed and self.finance_adapter is not None:
            adapter_result = self.finance_adapter.execute_command(
                action="journal.propose",
                params=payload,
                idempotency_key=idempotency_key,
                traceparent=traceparent,
            )
            
            # Update workflow status based on adapter result
            if adapter_result.ok:
                workflow_status = "completed"
            else:
                workflow_status = "failed"
        else:
            workflow_status = "completed" if gate.allowed else "paused"

        workflow = WorkflowRecord(
            id=workflow_id,
            event_type=event_type,
            status=workflow_status,
            traceparent=traceparent,
            idempotency_key=idempotency_key,
            steps=[
                {
                    "agent": "finance",
                    "action": "journal.propose",
                    "risk_tier": gate.tier,
                    "status": gate.status,
                    "order_id": payload.get("order_id"),
                }
            ],
            created_at=now,
            updated_at=now,
        )
        self.workflows[workflow_id] = workflow
        
        # Build audit log entry
        audit_entry = {
            "event_type": event_type,
            "idempotency_key": idempotency_key,
            "traceparent": traceparent,
            "workflow_id": workflow_id,
            "agent": "finance",
            "action": "journal.propose",
            "risk_tier": gate.tier,
            "decision": gate.status,
        }
        
        # Add adapter result to audit log if available
        if adapter_result is not None:
            adapter_result_payload = {
                "ok": adapter_result.ok,
                "status": adapter_result.status,
                "error": adapter_result.error,
                "retryable": adapter_result.retryable,
            }
            audit_entry["adapter_result"] = adapter_result_payload
            
        self._append_audit(audit_entry)
        
        result = {
            "status": "routed",
            "decision": gate.status,
            "agent": "finance",
            "action": "journal.propose",
            "risk_tier": gate.tier,
            "workflow_id": workflow_id,
            "traceparent": traceparent,
        }
        
        # Add adapter result to the response if available
        if adapter_result is not None:
            result["adapter_result"] = adapter_result_payload
            
        return result

    def _route_order_fulfilled(
        self,
        payload: dict[str, Any],
        traceparent: str,
        idempotency_key: str,
        now: datetime,
    ) -> dict[str, Any]:
        sla_minutes = 60
        expires_at = now + timedelta(minutes=sla_minutes)
        workflow_id = str(uuid.uuid4())

        specs = [
            ("marketing", "postiz.draft"),
            ("reputation", "opengmb.draft_4_5"),
        ]
        approval_ids: List[str] = []
        steps: List[Dict[str, Any]] = []

        for agent, action in specs:
            gate = evaluate_action(action)
            approval_id = str(uuid.uuid4())
            approval = ApprovalRecord(
                id=approval_id,
                event_type="order.fulfilled",
                agent=agent,
                action=action,
                status="pending",
                risk_tier="T2",
                sla_minutes=gate.sla_minutes or sla_minutes,
                created_at=now,
                expires_at=expires_at,
                workflow_id=workflow_id,
                traceparent=traceparent,
                payload=dict(payload),
            )
            self.approvals[approval_id] = approval
            approval_ids.append(approval_id)
            steps.append(
                {
                    "agent": agent,
                    "action": action,
                    "risk_tier": "T2",
                    "status": "requires_approval",
                    "approval_id": approval_id,
                }
            )

        workflow = WorkflowRecord(
            id=workflow_id,
            event_type="order.fulfilled",
            status="paused",
            traceparent=traceparent,
            idempotency_key=idempotency_key,
            steps=steps,
            approval_ids=approval_ids,
            created_at=now,
            updated_at=now,
            sla_expires_at=expires_at,
        )
        self.workflows[workflow_id] = workflow

        self._append_audit(
            {
                "event_type": "order.fulfilled",
                "idempotency_key": idempotency_key,
                "traceparent": traceparent,
                "workflow_id": workflow_id,
                "approval_ids": approval_ids,
                "risk_tier": "T2",
                "decision": "requires_approval",
            }
        )
        return {
            "status": "requires_approval",
            "risk_tier": "T2",
            "workflow_id": workflow_id,
            "approval_ids": approval_ids,
            "traceparent": traceparent,
        }

    def _route_refund_requested(
        self,
        payload: dict[str, Any],
        traceparent: str,
        idempotency_key: str,
        now: datetime,
    ) -> dict[str, Any]:
        return self._create_paused_approval_unlocked(
            event_type="refund.requested",
            agent="commerce",
            action="shopify.refund",
            risk_tier="T3",
            sla_minutes=15,
            payload=payload,
            traceparent=traceparent,
            idempotency_key=idempotency_key,
            now=now,
            create_open_loop=True,
        )

    def _route_research_signal(
        self,
        payload: dict[str, Any],
        traceparent: str,
        idempotency_key: str,
        now: datetime,
    ) -> dict[str, Any]:
        significance = payload.get("significance", 0)
        if significance < 4:
            self._append_audit(
                {
                    "event_type": "research.compete.signal_detected",
                    "idempotency_key": idempotency_key,
                    "traceparent": traceparent,
                    "significance": significance,
                    "decision": "ignored_low_significance",
                }
            )
            return {
                "status": "ignored_low_significance",
                "significance": significance,
                "traceparent": traceparent,
            }

        workflow_id = str(uuid.uuid4())
        workflow = WorkflowRecord(
            id=workflow_id,
            event_type="research.compete.signal_detected",
            status="completed",
            traceparent=traceparent,
            idempotency_key=idempotency_key,
            steps=[
                {
                    "agent": "research",
                    "action": "research.enrich",
                    "risk_tier": "T1",
                    "status": "routed",
                    "significance": significance,
                }
            ],
            created_at=now,
            updated_at=now,
        )
        self.workflows[workflow_id] = workflow
        self._append_audit(
            {
                "event_type": "research.compete.signal_detected",
                "idempotency_key": idempotency_key,
                "traceparent": traceparent,
                "workflow_id": workflow_id,
                "agent": "research",
                "significance": significance,
                "decision": "routed",
            }
        )
        return {
            "status": "routed",
            "agent": "research",
            "action": "research.enrich",
            "workflow_id": workflow_id,
            "significance": significance,
            "traceparent": traceparent,
        }

    def create_approval_request(
        self,
        *,
        event_type: str,
        agent: str,
        action: str,
        risk_tier: Literal["T2", "T3"],
        sla_minutes: int,
        payload: dict[str, Any],
        traceparent: str | None = None,
        idempotency_key: str,
        create_open_loop: bool = False,
    ) -> dict[str, Any]:
        """Create a paused HITL approval request (used by reverse MCP endpoints)."""
        if not idempotency_key or not idempotency_key.strip():
            raise ValueError("idempotency_key must be non-empty")

        with self._lock:
            if idempotency_key in self._idempotency_seen:
                existing_tp = self._idempotency_seen[idempotency_key]
                self._append_audit(
                    {
                        "event_type": event_type,
                        "action": action,
                        "idempotency_key": idempotency_key,
                        "traceparent": existing_tp,
                        "decision": "deduplicated",
                    }
                )
                return {
                    "status": "deduplicated",
                    "idempotency_key": idempotency_key,
                    "traceparent": existing_tp,
                }

            resolved_tp = self._resolve_traceparent(traceparent)
            self._idempotency_seen[idempotency_key] = resolved_tp
            return self._create_paused_approval_unlocked(
                event_type=event_type,
                agent=agent,
                action=action,
                risk_tier=risk_tier,
                sla_minutes=sla_minutes,
                payload=payload,
                traceparent=resolved_tp,
                idempotency_key=idempotency_key,
                now=_utcnow(),
                create_open_loop=create_open_loop,
            )

    def _create_paused_approval_unlocked(
        self,
        *,
        event_type: str,
        agent: str,
        action: str,
        risk_tier: Literal["T2", "T3"],
        sla_minutes: int,
        payload: dict[str, Any],
        traceparent: str,
        idempotency_key: str,
        now: datetime,
        create_open_loop: bool,
    ) -> dict[str, Any]:
        gate = evaluate_action(action)
        effective_sla = gate.sla_minutes or sla_minutes
        expires_at = now + timedelta(minutes=effective_sla)
        workflow_id = str(uuid.uuid4())
        approval_id = str(uuid.uuid4())

        approval = ApprovalRecord(
            id=approval_id,
            event_type=event_type,
            agent=agent,
            action=action,
            status="pending",
            risk_tier=risk_tier,
            sla_minutes=effective_sla,
            created_at=now,
            expires_at=expires_at,
            workflow_id=workflow_id,
            traceparent=traceparent,
            payload=dict(payload),
        )
        self.approvals[approval_id] = approval

        workflow = WorkflowRecord(
            id=workflow_id,
            event_type=event_type,
            status="paused",
            traceparent=traceparent,
            idempotency_key=idempotency_key,
            steps=[
                {
                    "agent": agent,
                    "action": action,
                    "risk_tier": risk_tier,
                    "status": "requires_approval",
                    "approval_id": approval_id,
                }
            ],
            approval_ids=[approval_id],
            created_at=now,
            updated_at=now,
            sla_expires_at=expires_at,
        )
        self.workflows[workflow_id] = workflow

        open_loop_id: Optional[str] = None
        if create_open_loop:
            open_loop_id = str(uuid.uuid4())
            self.open_loops[open_loop_id] = OpenLoopRecord(
                id=open_loop_id,
                event_type=event_type,
                action=action,
                status="paused",
                approval_id=approval_id,
                created_at=now,
                expires_at=expires_at,
                traceparent=traceparent,
                metadata=dict(payload),
            )

        self._append_audit(
            {
                "event_type": event_type,
                "idempotency_key": idempotency_key,
                "traceparent": traceparent,
                "workflow_id": workflow_id,
                "approval_id": approval_id,
                "open_loop_id": open_loop_id,
                "agent": agent,
                "action": action,
                "risk_tier": risk_tier,
                "decision": "requires_approval",
            }
        )

        result: Dict[str, Any] = {
            "status": "requires_approval",
            "risk_tier": risk_tier,
            "approval_id": approval_id,
            "workflow_id": workflow_id,
            "traceparent": traceparent,
        }
        if open_loop_id is not None:
            result["open_loop_id"] = open_loop_id
        return result

    def _update_linked_records_on_decision(
        self,
        approval: ApprovalRecord,
        now: datetime,
    ) -> None:
        if approval.workflow_id and approval.workflow_id in self.workflows:
            workflow = self.workflows[approval.workflow_id]
            workflow.updated_at = now
            if approval.status == "approved":
                linked = [
                    self.approvals[aid]
                    for aid in workflow.approval_ids
                    if aid in self.approvals
                ]
                if all(item.status == "approved" for item in linked):
                    workflow.status = "active"
            elif approval.status == "rejected":
                workflow.status = "rejected"
            elif approval.status == "denied":
                workflow.status = "denied"

        for loop in self.open_loops.values():
            if loop.approval_id == approval.id:
                loop.status = "expired" if approval.status == "denied" else "closed"

    def decide_approval(
        self,
        approval_id: str,
        decision: Literal["approve", "reject"],
        *,
        decided_by: str,
        now: datetime | None = None,
    ) -> ApprovalRecord:
        """Apply a human decision or enforce default-deny expiry on an approval."""
        current_time = _utcnow(now)
        with self._lock:
            if approval_id not in self.approvals:
                raise KeyError(f"Approval {approval_id} not found")

            approval = self.approvals[approval_id]
            if approval.status != "pending":
                raise ValueError(
                    f"Approval {approval_id} already decided with status '{approval.status}'"
                )

            if current_time >= approval.expires_at:
                approval.status = "denied"
                approval.decided_by = "system:expiry"
                approval.decided_at = current_time
                self._update_linked_records_on_decision(approval, current_time)
                self._append_audit(
                    {
                        "event_type": "approval.expired",
                        "approval_id": approval_id,
                        "workflow_id": approval.workflow_id,
                        "traceparent": approval.traceparent,
                        "decided_by": "system:expiry",
                        "decision": "denied",
                    }
                )
                return approval

            approval.status = "approved" if decision == "approve" else "rejected"
            approval.decided_by = decided_by
            approval.decided_at = current_time
            self._update_linked_records_on_decision(approval, current_time)
            self._append_audit(
                {
                    "event_type": f"approval.{approval.status}",
                    "approval_id": approval_id,
                    "workflow_id": approval.workflow_id,
                    "traceparent": approval.traceparent,
                    "decided_by": decided_by,
                    "decision": approval.status,
                }
            )
            return approval

    def expire_due_approvals(self, now: datetime | None = None) -> list[str]:
        """Sweep pending approvals past expires_at and mark them denied."""
        current_time = _utcnow(now)
        expired_ids: List[str] = []
        with self._lock:
            for approval_id, approval in self.approvals.items():
                if approval.status == "pending" and current_time >= approval.expires_at:
                    approval.status = "denied"
                    approval.decided_by = "system:expiry"
                    approval.decided_at = current_time
                    self._update_linked_records_on_decision(approval, current_time)
                    self._append_audit(
                        {
                            "event_type": "approval.expired",
                            "approval_id": approval_id,
                            "workflow_id": approval.workflow_id,
                            "traceparent": approval.traceparent,
                            "decided_by": "system:expiry",
                            "decision": "denied",
                        }
                    )
                    expired_ids.append(approval_id)
        return expired_ids

    def build_daily_brief(self, now: datetime | None = None) -> dict[str, Any]:
        """Build an operational rollup brief across workflows, approvals, and open loops."""
        current_time = _utcnow(now)
        with self._lock:
            workflows = list(self.workflows.values())
            approvals = list(self.approvals.values())
            open_loops = list(self.open_loops.values())

            workflow_counts = {
                "total": len(workflows),
                "active": sum(1 for w in workflows if w.status == "active"),
                "paused": sum(1 for w in workflows if w.status == "paused"),
                "completed": sum(1 for w in workflows if w.status == "completed"),
                "rejected": sum(1 for w in workflows if w.status == "rejected"),
                "denied": sum(1 for w in workflows if w.status == "denied"),
                "failed": sum(1 for w in workflows if w.status == "failed"),
            }
            approval_counts = {
                "total": len(approvals),
                "pending": sum(1 for a in approvals if a.status == "pending"),
                "approved": sum(1 for a in approvals if a.status == "approved"),
                "rejected": sum(1 for a in approvals if a.status == "rejected"),
                "denied": sum(1 for a in approvals if a.status == "denied"),
                "expired": sum(
                    1
                    for a in approvals
                    if a.status == "denied" and a.decided_by == "system:expiry"
                ),
            }
            open_loop_counts = {
                "total": len(open_loops),
                "paused": sum(1 for o in open_loops if o.status == "paused"),
                "closed": sum(1 for o in open_loops if o.status == "closed"),
                "expired": sum(1 for o in open_loops if o.status == "expired"),
            }

            return {
                "generated_at": current_time.isoformat(),
                "workflows": workflow_counts,
                "approvals": approval_counts,
                "open_loops": open_loop_counts,
                "recent_audit_entries": list(self.audit_log[-20:]),
                "cash_summary": {
                    "status": "placeholder",
                    "currency": "USD",
                    "note": "Pending live OpenBooks telemetry",
                },
            }
