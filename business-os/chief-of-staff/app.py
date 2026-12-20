from __future__ import annotations

import base64
from datetime import datetime
import hashlib
import hmac
import json
import os
from typing import Any, Optional
import uuid

from fastapi import Body, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from reverse_mcp import router as reverse_mcp_router
from router import ChiefOfStaffOrchestrator


class WorkflowRequest(BaseModel):
    event_type: str
    payload: dict[str, Any] = Field(default_factory=dict)
    traceparent: Optional[str] = None
    idempotency_key: Optional[str] = None


class ApprovalDecisionRequest(BaseModel):
    decided_by: str = "operator:cos"
    now: Optional[str] = None


def _verify_shopify_hmac(secret: str, body: bytes, signature: Optional[str]) -> bool:
    if not signature:
        return False
    expected = base64.b64encode(
        hmac.new(secret.encode("utf-8"), body, hashlib.sha256).digest()
    ).decode("utf-8")
    return hmac.compare_digest(signature, expected)


def _parse_optional_now(now_raw: Optional[str]) -> Optional[datetime]:
    if not now_raw:
        return None
    return datetime.fromisoformat(now_raw.replace("Z", "+00:00"))


def create_app(
    orchestrator: ChiefOfStaffOrchestrator | None = None,
    webhook_secret: str | None = None,
) -> FastAPI:
    """Create and configure the Chief of Staff FastAPI application."""
    app = FastAPI(title="Chief of Staff Orchestrator")

    if orchestrator is None:
        orchestrator = ChiefOfStaffOrchestrator()
    app.state.orchestrator = orchestrator

    effective_secret = (
        os.environ.get("SHOPIFY_WEBHOOK_SECRET")
        if webhook_secret is None
        else webhook_secret
    )

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": "chief-of-staff"}

    @app.post("/webhooks/platform")
    async def handle_webhook(
        request: Request,
        x_shopify_hmac_sha256: Optional[str] = Header(default=None),
        x_shopify_topic: Optional[str] = Header(default=None),
        x_idempotency_key: Optional[str] = Header(default=None),
        traceparent: Optional[str] = Header(default=None),
    ):
        body = await request.body()
        if effective_secret:
            if not _verify_shopify_hmac(effective_secret, body, x_shopify_hmac_sha256):
                raise HTTPException(status_code=401, detail="Invalid or missing HMAC signature")

        try:
            data = json.loads(body.decode("utf-8"))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON payload: {exc}") from exc

        event_type = data.get("event_type") or x_shopify_topic
        if not event_type:
            raise HTTPException(status_code=400, detail="Missing event_type")

        event_payload = data.get("payload") if isinstance(data.get("payload"), dict) else data
        idem_key = (
            x_idempotency_key
            or data.get("idempotency_key")
            or hashlib.sha256(body).hexdigest()
        )
        tp = traceparent or data.get("traceparent")

        try:
            return orchestrator.route_event(
                event_type=event_type,
                payload=event_payload,
                traceparent=tp,
                idempotency_key=idem_key,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/v1/workflows")
    async def get_workflows():
        return [w.model_dump(mode="json") for w in orchestrator.workflows.values()]

    @app.post("/api/v1/workflows")
    async def create_workflow(body: WorkflowRequest):
        idem_key = body.idempotency_key or str(uuid.uuid4())
        try:
            return orchestrator.route_event(
                event_type=body.event_type,
                payload=body.payload,
                traceparent=body.traceparent,
                idempotency_key=idem_key,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/v1/approvals")
    async def get_approvals():
        return [a.model_dump(mode="json") for a in orchestrator.approvals.values()]

    def _decide(approval_id: str, decision: str, body: Optional[ApprovalDecisionRequest]):
        dec_body = body or ApprovalDecisionRequest()
        try:
            parsed_now = _parse_optional_now(dec_body.now)
            approval = orchestrator.decide_approval(
                approval_id=approval_id,
                decision=decision,  # type: ignore[arg-type]
                decided_by=dec_body.decided_by,
                now=parsed_now,
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Approval {approval_id} not found") from exc
        except ValueError as exc:
            detail = str(exc)
            status_code = 409 if "already decided" in detail else 400
            raise HTTPException(status_code=status_code, detail=detail) from exc

        payload = approval.model_dump(mode="json")
        if approval.status == "denied":
            return JSONResponse(status_code=409, content=payload)
        return payload

    @app.post("/api/v1/approvals/{approval_id}/approve")
    async def approve_approval(
        approval_id: str,
        body: Optional[ApprovalDecisionRequest] = Body(default=None),
    ):
        return _decide(approval_id, "approve", body)

    @app.post("/api/v1/approvals/{approval_id}/reject")
    async def reject_approval(
        approval_id: str,
        body: Optional[ApprovalDecisionRequest] = Body(default=None),
    ):
        return _decide(approval_id, "reject", body)

    @app.get("/api/v1/briefs/daily")
    async def get_daily_brief():
        return orchestrator.build_daily_brief()

    app.include_router(reverse_mcp_router)
    return app
