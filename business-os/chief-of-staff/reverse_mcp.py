from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from router import ChiefOfStaffOrchestrator


class ProposeRefundRequest(BaseModel):
    order_id: str
    amount_cents: int
    reason: str
    traceparent: Optional[str] = None
    idempotency_key: str


class RequestRescheduleRequest(BaseModel):
    booking_id: str
    new_time_iso: str
    reason: str
    traceparent: Optional[str] = None
    idempotency_key: str


router = APIRouter(prefix="/mcp/commerce", tags=["cos-commerce-mcp"])


@router.post("/propose-refund")
async def propose_refund(body: ProposeRefundRequest, request: Request):
    """Create a T3 HITL approval for a Shopify refund via Support MCP."""
    orchestrator: ChiefOfStaffOrchestrator = request.app.state.orchestrator
    try:
        result = orchestrator.create_approval_request(
            event_type="refund.requested",
            agent="support",
            action="shopify.refund",
            risk_tier="T3",
            sla_minutes=15,
            payload={
                "order_id": body.order_id,
                "amount_cents": body.amount_cents,
                "reason": body.reason,
            },
            traceparent=body.traceparent,
            idempotency_key=body.idempotency_key,
            create_open_loop=True,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if result.get("status") == "deduplicated":
        return result

    return {
        "approval_id": result["approval_id"],
        "status": "requires_approval",
        "risk_tier": "T3",
        "traceparent": result["traceparent"],
    }


@router.post("/request-reschedule")
async def request_reschedule(body: RequestRescheduleRequest, request: Request):
    """Create a T2 HITL approval for a customer booking reschedule."""
    orchestrator: ChiefOfStaffOrchestrator = request.app.state.orchestrator
    try:
        result = orchestrator.create_approval_request(
            event_type="booking.reschedule_requested",
            agent="support",
            action="opengmb.triage_1_3",
            risk_tier="T2",
            sla_minutes=60,
            payload={
                "booking_id": body.booking_id,
                "new_time_iso": body.new_time_iso,
                "reason": body.reason,
            },
            traceparent=body.traceparent,
            idempotency_key=body.idempotency_key,
            create_open_loop=False,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if result.get("status") == "deduplicated":
        return result

    return {
        "approval_id": result["approval_id"],
        "status": "requires_approval",
        "risk_tier": "T2",
        "traceparent": result["traceparent"],
    }
