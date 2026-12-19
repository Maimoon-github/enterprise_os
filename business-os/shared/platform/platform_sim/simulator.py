"""Phase 1 Shopify-parity Business Platform webhook & order state simulator."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Sequence
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
import time
from typing import Any
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Query
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from integrations.schemas.business_platform import (
    CanonicalPlatformEvent,
    Customer,
    CustomerORM,
    FinancialStatus,
    Fulfillment,
    FulfillmentDeliveryStatus,
    FulfillmentORM,
    FulfillmentStatus,
    Order,
    OrderLineItem,
    OrderLineItemORM,
    OrderORM,
    PlatformBase,
    Product,
    ProductORM,
    RefundRequest,
    RefundRequestORM,
    RefundStatus,
    compute_refund_approval_hash,
    utc_now,
)
from integrations.schemas.shopify_normalizer import (
    W3C_TRACEPARENT_RE,
    sign_shopify_payload,
    verify_shopify_hmac,
)
from platform_sim.db import (
    SimulatorBase,
    WebhookDeliveryORM,
    WebhookTargetORM,
    build_engine,
)
from platform_sim.fixtures import SCENARIO_BUILDERS, SeedScenario, get_scenario
from platform_sim.security import (
    SSRFBlockedError,
    parse_allowed_hosts,
    validate_webhook_target_url,
)

_RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
_SETTLED_REFUND_STATUSES = frozenset(
    {RefundStatus.APPROVED, RefundStatus.PROCESSED, RefundStatus.REFUNDED}
)
_ZERO_SPAN = "0" * 16
_ZERO_TRACE = "0" * 32


# ---------------------------------------------------------------------------
# Shopify Wire-Parity Signing, Trace Context & Header Helpers
# ---------------------------------------------------------------------------


def serialize_event_body(event: CanonicalPlatformEvent) -> bytes:
    """Serialize event payload deterministically as compact sorted UTF-8 JSON bytes."""
    data = event.model_dump(mode="json")
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def deterministic_webhook_id(idempotency_key: str) -> str:
    """Derive a reproducible UUID-shaped X-Shopify-Webhook-Id from an idempotency key."""
    h = hashlib.sha256(f"shopify-webhook:{idempotency_key}".encode("utf-8")).hexdigest()
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def derive_child_traceparent(parent_traceparent: str, idempotency_key: str) -> str:
    """Derive a child W3C traceparent preserving trace_id and flags with a distinct span_id."""
    cleaned = parent_traceparent.strip()
    match = W3C_TRACEPARENT_RE.fullmatch(cleaned)
    if not match:
        raise ValueError(f"Invalid parent traceparent: {parent_traceparent!r}")
    trace_id, parent_span_id = match.group(1), match.group(2)
    if trace_id == _ZERO_TRACE or parent_span_id == _ZERO_SPAN:
        raise ValueError("Parent traceparent trace_id and span_id must be non-zero")
    flags = cleaned.rsplit("-", 1)[-1]
    child_span_id = hashlib.sha256(
        f"child-span:{cleaned}:{idempotency_key}".encode("utf-8")
    ).hexdigest()[:16]
    if child_span_id == _ZERO_SPAN or child_span_id == parent_span_id:
        child_span_id = hashlib.sha256(
            f"child-span:alt:{cleaned}:{idempotency_key}".encode("utf-8")
        ).hexdigest()[:16]
    if child_span_id == _ZERO_SPAN or child_span_id == parent_span_id:
        toggled = int(parent_span_id, 16) ^ 1
        child_span_id = f"{toggled or 1:016x}"
    return f"00-{trace_id}-{child_span_id}-{flags}"


def build_shopify_headers(
    event: CanonicalPlatformEvent,
    raw_body: bytes,
    secret: str,
    *,
    traceparent: str | None = None,
    tracestate: str | None = None,
) -> dict[str, str]:
    """Build exact Shopify webhook parity headers plus CoS trace/idempotency headers."""
    headers: dict[str, str] = {
        "Content-Type": "application/json",
        "X-Shopify-Topic": event.shopify_topic,
        "X-Shopify-Hmac-Sha256": sign_shopify_payload(raw_body, secret),
        "X-Shopify-Shop-Domain": event.shop_domain,
        "X-Shopify-Webhook-Id": deterministic_webhook_id(event.idempotency_key),
        "X-Shopify-API-Version": event.api_version,
        "X-Shopify-Triggered-At": event.occurred_at.isoformat(),
        "X-Event-Id": event.event_id,
        "X-Idempotency-Key": event.idempotency_key,
        "traceparent": traceparent or event.traceparent,
    }
    if tracestate:
        headers["tracestate"] = tracestate
    return headers


# ---------------------------------------------------------------------------
# Request / Response Models for Simulator API
# ---------------------------------------------------------------------------


class EmitWebhookRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event: CanonicalPlatformEvent
    target_url: str | None = Field(default=None, min_length=1)


class ReplayScenarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_url: str | None = Field(default=None, min_length=1)


class ReplayDeliveryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_url: str | None = Field(default=None, min_length=1)


class WebhookDeliveryReceipt(BaseModel):
    model_config = ConfigDict(extra="forbid")

    delivery_id: str | None = None
    event_id: str
    event_type: str
    shopify_topic: str
    webhook_id: str
    hmac_sha256: str
    traceparent: str
    target_url: str
    status_code: int
    attempt_count: int = 1
    delivery_status: str = "delivered"
    error_code: str | None = None
    error_detail: str | None = None


class ScenarioReplayResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: str
    shop_domain: str
    events_emitted: int
    deliveries: list[WebhookDeliveryReceipt]


class ProductPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sku: str | None = Field(default=None, min_length=1, max_length=100)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    price: Decimal | None = Field(default=None, ge=Decimal("0.00"))
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    inventory_quantity: int | None = Field(default=None, ge=0)
    active: bool | None = None


class CustomerPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str | None = Field(default=None, min_length=3, max_length=255)
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    tags: list[str] | None = None
    sms_opt_in: bool | None = None
    timezone: str | None = Field(default=None, max_length=64)
    hipaa_covered: bool | None = None


class OrderPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    financial_status: FinancialStatus | None = None
    fulfillment_status: FulfillmentStatus | None = None
    notes: str | None = None
    extra_metadata: dict[str, Any] | None = None


class RefundPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: RefundStatus | None = None
    reason: str | None = Field(default=None, min_length=1, max_length=500)
    approval_id: str | None = Field(default=None, max_length=128)
    approved_args_hash: str | None = Field(default=None, max_length=64)


class WebhookTargetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str | None = Field(default=None, min_length=1, max_length=64)
    url: str = Field(..., min_length=1, max_length=500)
    topics: list[str] = Field(default_factory=list)
    active: bool = True


class WebhookTargetResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    id: str
    url: str
    topics: list[str]
    active: bool
    created_at: AwareDatetime


class WebhookDeliveryRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    id: str
    scenario_name: str | None
    event_id: str
    event_type: str
    shopify_topic: str
    webhook_id: str
    idempotency_key: str
    traceparent: str
    target_url: str
    request_headers: dict[str, str]
    payload_json: str
    status_code: int | None
    attempt_count: int
    delivery_status: str
    error_code: str | None
    error_detail: str | None
    created_at: AwareDatetime


# ---------------------------------------------------------------------------
# Persistence & Schema Conversion Helpers
# ---------------------------------------------------------------------------


def _ensure_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _orm_product_to_schema(row: ProductORM) -> Product:
    return Product(
        id=row.id,
        sku=row.sku,
        title=row.title,
        description=row.description,
        price=row.price,
        currency=row.currency,
        inventory_quantity=row.inventory_quantity,
        active=row.active,
        created_at=_ensure_utc(row.created_at),
    )


def _orm_customer_to_schema(row: CustomerORM) -> Customer:
    return Customer(
        id=row.id,
        email=row.email,
        full_name=row.full_name,
        phone=row.phone,
        tags=list(row.tags),
        sms_opt_in=row.sms_opt_in,
        timezone=row.timezone,
        hipaa_covered=row.hipaa_covered,
        created_at=_ensure_utc(row.created_at),
    )


def _orm_order_to_schema(row: OrderORM) -> Order:
    return Order(
        id=row.id,
        order_number=row.order_number,
        customer_id=row.customer_id,
        financial_status=FinancialStatus(row.financial_status),
        fulfillment_status=FulfillmentStatus(row.fulfillment_status),
        currency=row.currency,
        subtotal_price=row.subtotal_price,
        tax_amount=row.tax_amount,
        shipping_amount=row.shipping_amount,
        discount_amount=row.discount_amount,
        total_price=row.total_price,
        line_items=[OrderLineItem.model_validate(li) for li in row.line_items],
        notes=row.notes,
        extra_metadata=dict(row.extra_metadata),
        created_at=_ensure_utc(row.created_at),
    )


def _orm_fulfillment_to_schema(row: FulfillmentORM) -> Fulfillment:
    return Fulfillment(
        id=row.id,
        order_id=row.order_id,
        status=FulfillmentDeliveryStatus(row.status),
        tracking_company=row.tracking_company,
        tracking_number=row.tracking_number,
        tracking_url=row.tracking_url,
        location_id=row.location_id,
        fulfilled_at=_ensure_utc(row.fulfilled_at),
    )


def _orm_refund_to_schema(row: RefundRequestORM) -> RefundRequest:
    return RefundRequest(
        id=row.id,
        order_id=row.order_id,
        amount=row.amount,
        currency=row.currency,
        reason=row.reason,
        status=RefundStatus(row.status),
        requested_at=_ensure_utc(row.requested_at),
        idempotency_key=row.idempotency_key,
        approval_id=row.approval_id,
        approved_args_hash=row.approved_args_hash,
    )


def _orm_target_to_schema(row: WebhookTargetORM) -> WebhookTargetResponse:
    return WebhookTargetResponse(
        id=row.id,
        url=row.url,
        topics=list(row.topics),
        active=row.active,
        created_at=_ensure_utc(row.created_at),
    )


def _orm_delivery_to_schema(row: WebhookDeliveryORM) -> WebhookDeliveryRecord:
    return WebhookDeliveryRecord(
        id=row.id,
        scenario_name=row.scenario_name,
        event_id=row.event_id,
        event_type=row.event_type,
        shopify_topic=row.shopify_topic,
        webhook_id=row.webhook_id,
        idempotency_key=row.idempotency_key,
        traceparent=row.traceparent,
        target_url=row.target_url,
        request_headers=dict(row.request_headers),
        payload_json=row.payload_json,
        status_code=row.status_code,
        attempt_count=row.attempt_count,
        delivery_status=row.delivery_status,
        error_code=row.error_code,
        error_detail=row.error_detail,
        created_at=_ensure_utc(row.created_at),
    )


def _persist_scenario(session: Session, scenario: SeedScenario) -> None:
    """Idempotently upsert all canonical entities for a seed scenario."""
    for prod in scenario.products:
        session.merge(
            ProductORM(
                id=prod.id,
                sku=prod.sku,
                title=prod.title,
                description=prod.description,
                price=prod.price,
                currency=prod.currency,
                inventory_quantity=prod.inventory_quantity,
                active=prod.active,
                created_at=prod.created_at,
            )
        )
    if scenario.customer is not None:
        cust = scenario.customer
        session.merge(
            CustomerORM(
                id=cust.id,
                email=cust.email,
                full_name=cust.full_name,
                phone=cust.phone,
                tags=list(cust.tags),
                sms_opt_in=cust.sms_opt_in,
                timezone=cust.timezone,
                hipaa_covered=cust.hipaa_covered,
                created_at=cust.created_at,
            )
        )
    if scenario.order is not None:
        order = scenario.order
        session.merge(
            OrderORM(
                id=order.id,
                order_number=order.order_number,
                customer_id=order.customer_id,
                financial_status=order.financial_status.value,
                fulfillment_status=order.fulfillment_status.value,
                currency=order.currency,
                subtotal_price=order.subtotal_price,
                tax_amount=order.tax_amount,
                shipping_amount=order.shipping_amount,
                discount_amount=order.discount_amount,
                total_price=order.total_price,
                notes=order.notes,
                extra_metadata=dict(order.extra_metadata),
                created_at=order.created_at,
            )
        )
        for li in order.line_items:
            session.merge(
                OrderLineItemORM(
                    id=li.id,
                    order_id=li.order_id,
                    product_id=li.product_id,
                    sku=li.sku,
                    title=li.title,
                    quantity=li.quantity,
                    unit_price=li.unit_price,
                )
            )
    if scenario.fulfillment is not None:
        ful = scenario.fulfillment
        session.merge(
            FulfillmentORM(
                id=ful.id,
                order_id=ful.order_id,
                status=ful.status.value,
                tracking_company=ful.tracking_company,
                tracking_number=ful.tracking_number,
                tracking_url=ful.tracking_url,
                location_id=ful.location_id,
                fulfilled_at=ful.fulfilled_at,
            )
        )
    if scenario.refund_request is not None:
        ref = scenario.refund_request
        session.merge(
            RefundRequestORM(
                id=ref.id,
                order_id=ref.order_id,
                amount=ref.amount,
                currency=ref.currency,
                reason=ref.reason,
                status=ref.status.value,
                requested_at=ref.requested_at,
                idempotency_key=ref.idempotency_key,
                approval_id=ref.approval_id,
                approved_args_hash=ref.approved_args_hash,
            )
        )
    session.commit()


def _assert_refund_t3_approval(
    *,
    order_id: str,
    amount: Decimal,
    currency: str,
    reason: str,
    status: RefundStatus,
    approval_id: str | None,
    approved_args_hash: str | None,
) -> None:
    if status not in _SETTLED_REFUND_STATUSES:
        return
    expected_hash = compute_refund_approval_hash(order_id, amount, currency, reason)
    if not approval_id or not approval_id.strip() or approved_args_hash != expected_hash:
        raise HTTPException(
            status_code=403,
            detail="HITL T3 approval_id and matching approved_args_hash are required to settle a refund",
        )


def _sync_order_refund_status(session: Session, order_row: OrderORM) -> None:
    settled_values = {s.value for s in _SETTLED_REFUND_STATUSES}
    settled_rows = session.scalars(
        select(RefundRequestORM).where(
            RefundRequestORM.order_id == order_row.id,
            RefundRequestORM.status.in_(settled_values),
        )
    ).all()
    settled_sum = sum((row.amount for row in settled_rows), Decimal("0.00"))
    if settled_sum <= Decimal("0.00"):
        return
    if settled_sum >= order_row.total_price:
        order_row.financial_status = FinancialStatus.REFUNDED.value
    else:
        order_row.financial_status = FinancialStatus.PARTIALLY_REFUNDED.value


def _parse_retry_delay(headers: httpx.Headers, attempt: int, remaining_s: float) -> float:
    retry_after = headers.get("retry-after")
    delay: float | None = None
    if retry_after is not None:
        try:
            parsed = float(retry_after.strip())
            if parsed >= 0:
                delay = parsed
        except ValueError:
            delay = None
    if delay is None:
        delay = min(4.0, 0.5 * (2 ** (attempt - 1)))
    if remaining_s <= 0:
        return 0.0
    return min(delay, remaining_s)


# ---------------------------------------------------------------------------
# FastAPI Application Factory
# ---------------------------------------------------------------------------


def create_app(
    database_url: str | None = None,
    webhook_secret: str | None = None,
    shop_domain: str | None = None,
    default_target_url: str | None = None,
    allowed_webhook_hosts: Sequence[str] | str | None = None,
    allow_private_webhook_targets: bool | None = None,
    http_client: httpx.AsyncClient | None = None,
    sleeper: Callable[[float], Awaitable[Any]] | None = None,
    max_delivery_attempts: int = 3,
    task_deadline_s: float = 25.0,
) -> FastAPI:
    db_url = database_url or os.getenv("DATABASE_URL", "sqlite:///:memory:")
    raw_secret = webhook_secret if webhook_secret is not None else os.getenv("SHOPIFY_WEBHOOK_SECRET", "")
    secret = raw_secret.strip()
    if not secret:
        raise RuntimeError("SHOPIFY_WEBHOOK_SECRET must be set")

    domain = shop_domain or os.getenv("SHOPIFY_SHOP_DOMAIN", "demo-brand.myshopify.com")
    fallback_target = default_target_url or os.getenv("PLATFORM_WEBHOOK_TARGET_URL")

    if allowed_webhook_hosts is None:
        allowed_hosts = parse_allowed_hosts(os.getenv("PLATFORM_ALLOWED_WEBHOOK_HOSTS"))
    elif isinstance(allowed_webhook_hosts, str):
        allowed_hosts = parse_allowed_hosts(allowed_webhook_hosts)
    else:
        allowed_hosts = parse_allowed_hosts(",".join(allowed_webhook_hosts))

    if allow_private_webhook_targets is None:
        raw_private = os.getenv("PLATFORM_ALLOW_PRIVATE_WEBHOOK_TARGETS", "").strip().lower()
        allow_private = raw_private in {"true", "1", "yes"}
    else:
        allow_private = bool(allow_private_webhook_targets)

    sleep_fn: Callable[[float], Awaitable[Any]] = sleeper or asyncio.sleep
    attempts_limit = max(1, int(max_delivery_attempts))
    deadline_s = max(0.0, float(task_deadline_s))

    engine = build_engine(db_url)
    PlatformBase.metadata.create_all(engine)
    SimulatorBase.metadata.create_all(engine)

    @asynccontextmanager
    async def lifespan(fastapi_app: FastAPI):
        if http_client is not None:
            fastapi_app.state.http_client = http_client
            yield
            return
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(connect=2.0, read=5.0, write=5.0, pool=2.0),
            follow_redirects=False,
        ) as owned_client:
            fastapi_app.state.http_client = owned_client
            yield
        fastapi_app.state.http_client = None

    app = FastAPI(title="Business OS Platform Simulator", version="0.2.0", lifespan=lifespan)
    app.state.engine = engine
    app.state.webhook_secret = secret
    app.state.shop_domain = domain
    app.state.allowed_webhook_hosts = allowed_hosts
    app.state.allow_private_webhook_targets = allow_private
    app.state.http_client = http_client

    def _validate_target(target_url: str) -> str:
        try:
            return validate_webhook_target_url(
                target_url,
                allowed_hosts=allowed_hosts,
                allow_private=allow_private,
                resolve_dns=(http_client is None),
            )
        except SSRFBlockedError as exc:
            raise HTTPException(
                status_code=422,
                detail={"error": str(exc), "code": exc.code},
            ) from exc

    def _record_delivery(
        *,
        delivery_id: str,
        scenario_name: str | None,
        event_id: str,
        event_type: str,
        shopify_topic: str,
        webhook_id: str,
        idempotency_key: str,
        traceparent: str,
        target_url: str,
        request_headers: dict[str, str],
        payload_json: str,
        status_code: int | None,
        attempt_count: int,
        delivery_status: str,
        error_code: str | None,
        error_detail: str | None,
    ) -> None:
        with Session(engine) as session:
            session.add(
                WebhookDeliveryORM(
                    id=delivery_id,
                    scenario_name=scenario_name,
                    event_id=event_id,
                    event_type=event_type,
                    shopify_topic=shopify_topic,
                    webhook_id=webhook_id,
                    idempotency_key=idempotency_key,
                    traceparent=traceparent,
                    target_url=target_url,
                    request_headers=dict(request_headers),
                    payload_json=payload_json,
                    status_code=status_code,
                    attempt_count=attempt_count,
                    delivery_status=delivery_status,
                    error_code=error_code,
                    error_detail=error_detail[:500] if error_detail else None,
                    created_at=utc_now(),
                )
            )
            session.commit()

    async def _dispatch_signed_payload(
        *,
        event_id: str,
        event_type: str,
        shopify_topic: str,
        idempotency_key: str,
        traceparent: str,
        raw_body: bytes,
        headers: dict[str, str],
        target_url: str,
        scenario_name: str | None = None,
    ) -> WebhookDeliveryReceipt:
        validated_url = _validate_target(target_url)
        delivery_id = f"dlv_{uuid4().hex[:24]}"
        payload_json = raw_body.decode("utf-8")
        webhook_id = headers["X-Shopify-Webhook-Id"]
        hmac_sig = headers["X-Shopify-Hmac-Sha256"]

        ephemeral_client: httpx.AsyncClient | None = None
        client = app.state.http_client
        if client is None:
            ephemeral_client = httpx.AsyncClient(
                timeout=httpx.Timeout(connect=2.0, read=5.0, write=5.0, pool=2.0),
                follow_redirects=False,
            )
            client = ephemeral_client

        start_ts = time.monotonic()
        last_status_code: int = 502
        last_error_code = "max_retries_exhausted"
        last_error_detail: str | None = None
        attempt_used = 0

        try:
            for attempt in range(1, attempts_limit + 1):
                attempt_used = attempt
                try:
                    resp = await client.post(
                        validated_url,
                        content=raw_body,
                        headers=headers,
                        follow_redirects=False,
                    )
                except httpx.TimeoutException as exc:
                    last_status_code = 504
                    last_error_code = "downstream_timeout"
                    last_error_detail = str(exc) or "Outbound webhook request timed out"
                    remaining = deadline_s - (time.monotonic() - start_ts)
                    if attempt < attempts_limit and remaining > 0:
                        delay = min(min(4.0, 0.5 * (2 ** (attempt - 1))), remaining)
                        if delay > 0:
                            await sleep_fn(delay)
                        if time.monotonic() - start_ts < deadline_s:
                            continue
                    break
                except httpx.TransportError as exc:
                    last_status_code = 502
                    last_error_code = "downstream_transport_error"
                    last_error_detail = str(exc) or "Outbound webhook transport error"
                    remaining = deadline_s - (time.monotonic() - start_ts)
                    if attempt < attempts_limit and remaining > 0:
                        delay = min(min(4.0, 0.5 * (2 ** (attempt - 1))), remaining)
                        if delay > 0:
                            await sleep_fn(delay)
                        if time.monotonic() - start_ts < deadline_s:
                            continue
                    break

                if 300 <= resp.status_code < 400:
                    _record_delivery(
                        delivery_id=delivery_id,
                        scenario_name=scenario_name,
                        event_id=event_id,
                        event_type=event_type,
                        shopify_topic=shopify_topic,
                        webhook_id=webhook_id,
                        idempotency_key=idempotency_key,
                        traceparent=traceparent,
                        target_url=validated_url,
                        request_headers=headers,
                        payload_json=payload_json,
                        status_code=resp.status_code,
                        attempt_count=attempt,
                        delivery_status="blocked",
                        error_code="redirect_blocked",
                        error_detail=f"Blocked {resp.status_code} redirect response",
                    )
                    raise HTTPException(status_code=422, detail="Outbound webhook redirect blocked")

                if 200 <= resp.status_code < 300:
                    _record_delivery(
                        delivery_id=delivery_id,
                        scenario_name=scenario_name,
                        event_id=event_id,
                        event_type=event_type,
                        shopify_topic=shopify_topic,
                        webhook_id=webhook_id,
                        idempotency_key=idempotency_key,
                        traceparent=traceparent,
                        target_url=validated_url,
                        request_headers=headers,
                        payload_json=payload_json,
                        status_code=resp.status_code,
                        attempt_count=attempt,
                        delivery_status="delivered",
                        error_code=None,
                        error_detail=None,
                    )
                    return WebhookDeliveryReceipt(
                        delivery_id=delivery_id,
                        event_id=event_id,
                        event_type=event_type,
                        shopify_topic=shopify_topic,
                        webhook_id=webhook_id,
                        hmac_sha256=hmac_sig,
                        traceparent=traceparent,
                        target_url=validated_url,
                        status_code=resp.status_code,
                        attempt_count=attempt,
                        delivery_status="delivered",
                    )

                last_status_code = resp.status_code
                should_retry_hdr = resp.headers.get("x-should-retry", "").strip().lower()
                is_retryable = resp.status_code in _RETRYABLE_STATUS_CODES and should_retry_hdr != "false"
                last_error_code = (
                    "max_retries_exhausted"
                    if resp.status_code in _RETRYABLE_STATUS_CODES
                    else "downstream_http_error"
                )
                last_error_detail = f"HTTP {resp.status_code}"

                remaining = deadline_s - (time.monotonic() - start_ts)
                if is_retryable and attempt < attempts_limit and remaining > 0:
                    delay = _parse_retry_delay(resp.headers, attempt, remaining)
                    if delay > 0:
                        await sleep_fn(delay)
                    if time.monotonic() - start_ts < deadline_s:
                        continue
                break

            _record_delivery(
                delivery_id=delivery_id,
                scenario_name=scenario_name,
                event_id=event_id,
                event_type=event_type,
                shopify_topic=shopify_topic,
                webhook_id=webhook_id,
                idempotency_key=idempotency_key,
                traceparent=traceparent,
                target_url=validated_url,
                request_headers=headers,
                payload_json=payload_json,
                status_code=last_status_code,
                attempt_count=max(1, attempt_used),
                delivery_status="failed",
                error_code=last_error_code,
                error_detail=last_error_detail,
            )
            return WebhookDeliveryReceipt(
                delivery_id=delivery_id,
                event_id=event_id,
                event_type=event_type,
                shopify_topic=shopify_topic,
                webhook_id=webhook_id,
                hmac_sha256=hmac_sig,
                traceparent=traceparent,
                target_url=validated_url,
                status_code=last_status_code,
                attempt_count=max(1, attempt_used),
                delivery_status="failed",
                error_code=last_error_code,
                error_detail=last_error_detail,
            )
        finally:
            if ephemeral_client is not None:
                await ephemeral_client.aclose()

    async def _post_event(
        event: CanonicalPlatformEvent,
        target_url: str,
        *,
        scenario_name: str | None = None,
    ) -> WebhookDeliveryReceipt:
        raw_body = serialize_event_body(event)
        child_traceparent = derive_child_traceparent(event.traceparent, event.idempotency_key)
        headers = build_shopify_headers(event, raw_body, secret, traceparent=child_traceparent)
        return await _dispatch_signed_payload(
            event_id=event.event_id,
            event_type=event.event_type.value,
            shopify_topic=event.shopify_topic,
            idempotency_key=event.idempotency_key,
            traceparent=headers["traceparent"],
            raw_body=raw_body,
            headers=headers,
            target_url=target_url,
            scenario_name=scenario_name,
        )

    def _resolve_targets_for_event(
        explicit_target: str | None,
        event: CanonicalPlatformEvent,
    ) -> list[str]:
        if explicit_target:
            return [explicit_target]
        with Session(engine) as session:
            active_rows = session.scalars(
                select(WebhookTargetORM)
                .where(WebhookTargetORM.active.is_(True))
                .order_by(WebhookTargetORM.created_at.asc(), WebhookTargetORM.id.asc())
            ).all()
        matched = [
            row.url
            for row in active_rows
            if not row.topics
            or event.shopify_topic in row.topics
            or event.event_type.value in row.topics
        ]
        if matched:
            return matched
        if fallback_target:
            return [fallback_target]
        return []

    # -----------------------------------------------------------------------
    # Health & Readiness
    # -----------------------------------------------------------------------

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": "platform-simulator",
            "shop_domain": domain,
        }

    @app.get("/ready")
    def ready() -> dict[str, str]:
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return {"status": "ready", "database": "ok"}
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail={"status": "not_ready", "error": "database_unavailable"},
            ) from exc

    # -----------------------------------------------------------------------
    # Products
    # -----------------------------------------------------------------------

    @app.post("/products", response_model=Product, status_code=201)
    def upsert_product(product: Product) -> Product:
        with Session(engine) as session:
            session.merge(
                ProductORM(
                    id=product.id,
                    sku=product.sku,
                    title=product.title,
                    description=product.description,
                    price=product.price,
                    currency=product.currency,
                    inventory_quantity=product.inventory_quantity,
                    active=product.active,
                    created_at=product.created_at,
                )
            )
            session.commit()
        return product

    @app.get("/products", response_model=list[Product])
    def list_products(
        sku: str | None = None,
        active_only: bool = False,
        limit: int = Query(default=100, ge=1, le=500),
    ) -> list[Product]:
        with Session(engine) as session:
            stmt = select(ProductORM)
            if sku is not None:
                stmt = stmt.where(ProductORM.sku == sku)
            if active_only:
                stmt = stmt.where(ProductORM.active.is_(True))
            stmt = stmt.order_by(ProductORM.created_at.asc(), ProductORM.id.asc()).limit(limit)
            rows = session.scalars(stmt).all()
            return [_orm_product_to_schema(row) for row in rows]

    @app.get("/products/{product_id}", response_model=Product)
    def get_product(product_id: str) -> Product:
        with Session(engine) as session:
            row = session.get(ProductORM, product_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Product not found")
            return _orm_product_to_schema(row)

    @app.patch("/products/{product_id}", response_model=Product)
    def patch_product(product_id: str, patch: ProductPatch) -> Product:
        with Session(engine) as session:
            row = session.get(ProductORM, product_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Product not found")
            updates = patch.model_dump(exclude_unset=True)
            candidate = _orm_product_to_schema(row).model_copy(update=updates)
            validated = Product.model_validate(candidate.model_dump())
            row.sku = validated.sku
            row.title = validated.title
            row.description = validated.description
            row.price = validated.price
            row.currency = validated.currency
            row.inventory_quantity = validated.inventory_quantity
            row.active = validated.active
            session.commit()
            session.refresh(row)
            return _orm_product_to_schema(row)

    # -----------------------------------------------------------------------
    # Customers
    # -----------------------------------------------------------------------

    @app.post("/customers", response_model=Customer, status_code=201)
    def upsert_customer(customer: Customer) -> Customer:
        with Session(engine) as session:
            session.merge(
                CustomerORM(
                    id=customer.id,
                    email=customer.email,
                    full_name=customer.full_name,
                    phone=customer.phone,
                    tags=list(customer.tags),
                    sms_opt_in=customer.sms_opt_in,
                    timezone=customer.timezone,
                    hipaa_covered=customer.hipaa_covered,
                    created_at=customer.created_at,
                )
            )
            session.commit()
        return customer

    @app.get("/customers", response_model=list[Customer])
    def list_customers(
        email: str | None = None,
        tag: str | None = None,
        sms_opt_in: bool | None = None,
        limit: int = Query(default=100, ge=1, le=500),
    ) -> list[Customer]:
        with Session(engine) as session:
            stmt = select(CustomerORM)
            if email is not None:
                stmt = stmt.where(CustomerORM.email == email)
            if sms_opt_in is not None:
                stmt = stmt.where(CustomerORM.sms_opt_in.is_(sms_opt_in))
            stmt = stmt.order_by(CustomerORM.created_at.asc(), CustomerORM.id.asc())
            rows = session.scalars(stmt).all()
            if tag is not None:
                rows = [row for row in rows if tag in (row.tags or [])]
            return [_orm_customer_to_schema(row) for row in rows[:limit]]

    @app.get("/customers/{customer_id}", response_model=Customer)
    def get_customer(customer_id: str) -> Customer:
        with Session(engine) as session:
            row = session.get(CustomerORM, customer_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Customer not found")
            return _orm_customer_to_schema(row)

    @app.patch("/customers/{customer_id}", response_model=Customer)
    def patch_customer(customer_id: str, patch: CustomerPatch) -> Customer:
        with Session(engine) as session:
            row = session.get(CustomerORM, customer_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Customer not found")
            updates = patch.model_dump(exclude_unset=True)
            candidate = _orm_customer_to_schema(row).model_copy(update=updates)
            validated = Customer.model_validate(candidate.model_dump())
            row.email = validated.email
            row.full_name = validated.full_name
            row.phone = validated.phone
            row.tags = list(validated.tags)
            row.sms_opt_in = validated.sms_opt_in
            row.timezone = validated.timezone
            row.hipaa_covered = validated.hipaa_covered
            session.commit()
            session.refresh(row)
            return _orm_customer_to_schema(row)

    # -----------------------------------------------------------------------
    # Orders
    # -----------------------------------------------------------------------

    @app.post("/orders", response_model=Order, status_code=201)
    def upsert_order(order: Order) -> Order:
        with Session(engine) as session:
            if session.get(CustomerORM, order.customer_id) is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"Referenced customer_id not found: {order.customer_id}",
                )
            for li in order.line_items:
                if session.get(ProductORM, li.product_id) is None:
                    raise HTTPException(
                        status_code=422,
                        detail=f"Referenced product_id not found: {li.product_id}",
                    )
            session.merge(
                OrderORM(
                    id=order.id,
                    order_number=order.order_number,
                    customer_id=order.customer_id,
                    financial_status=order.financial_status.value,
                    fulfillment_status=order.fulfillment_status.value,
                    currency=order.currency,
                    subtotal_price=order.subtotal_price,
                    tax_amount=order.tax_amount,
                    shipping_amount=order.shipping_amount,
                    discount_amount=order.discount_amount,
                    total_price=order.total_price,
                    notes=order.notes,
                    extra_metadata=dict(order.extra_metadata),
                    created_at=order.created_at,
                )
            )
            for li in order.line_items:
                session.merge(
                    OrderLineItemORM(
                        id=li.id,
                        order_id=li.order_id,
                        product_id=li.product_id,
                        sku=li.sku,
                        title=li.title,
                        quantity=li.quantity,
                        unit_price=li.unit_price,
                    )
                )
            session.commit()
        return order

    @app.get("/orders", response_model=list[Order])
    def list_orders(
        customer_id: str | None = None,
        order_number: str | None = None,
        financial_status: FinancialStatus | None = None,
        fulfillment_status: FulfillmentStatus | None = None,
        limit: int = Query(default=100, ge=1, le=500),
    ) -> list[Order]:
        with Session(engine) as session:
            stmt = select(OrderORM)
            if customer_id is not None:
                stmt = stmt.where(OrderORM.customer_id == customer_id)
            if order_number is not None:
                stmt = stmt.where(OrderORM.order_number == order_number)
            if financial_status is not None:
                stmt = stmt.where(OrderORM.financial_status == financial_status.value)
            if fulfillment_status is not None:
                stmt = stmt.where(OrderORM.fulfillment_status == fulfillment_status.value)
            stmt = stmt.order_by(OrderORM.created_at.asc(), OrderORM.id.asc()).limit(limit)
            rows = session.scalars(stmt).all()
            return [_orm_order_to_schema(row) for row in rows]

    @app.get("/orders/{order_id}", response_model=Order)
    def get_order(order_id: str) -> Order:
        with Session(engine) as session:
            row = session.get(OrderORM, order_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Order not found")
            return _orm_order_to_schema(row)

    @app.patch("/orders/{order_id}", response_model=Order)
    def patch_order(order_id: str, patch: OrderPatch) -> Order:
        with Session(engine) as session:
            row = session.get(OrderORM, order_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Order not found")
            updates = patch.model_dump(exclude_unset=True)
            if "financial_status" in updates and updates["financial_status"] is not None:
                row.financial_status = updates["financial_status"].value
            if "fulfillment_status" in updates and updates["fulfillment_status"] is not None:
                row.fulfillment_status = updates["fulfillment_status"].value
            if "notes" in updates:
                row.notes = updates["notes"]
            if "extra_metadata" in updates and updates["extra_metadata"] is not None:
                row.extra_metadata = dict(updates["extra_metadata"])
            session.commit()
            session.refresh(row)
            return _orm_order_to_schema(row)

    # -----------------------------------------------------------------------
    # Fulfillments
    # -----------------------------------------------------------------------

    @app.post("/fulfillments", response_model=Fulfillment, status_code=201)
    def upsert_fulfillment(fulfillment: Fulfillment) -> Fulfillment:
        with Session(engine) as session:
            order_row = session.get(OrderORM, fulfillment.order_id)
            if order_row is None:
                raise HTTPException(status_code=404, detail="Order not found")
            session.merge(
                FulfillmentORM(
                    id=fulfillment.id,
                    order_id=fulfillment.order_id,
                    status=fulfillment.status.value,
                    tracking_company=fulfillment.tracking_company,
                    tracking_number=fulfillment.tracking_number,
                    tracking_url=fulfillment.tracking_url,
                    location_id=fulfillment.location_id,
                    fulfilled_at=fulfillment.fulfilled_at,
                )
            )
            if fulfillment.status == FulfillmentDeliveryStatus.SUCCESS:
                order_row.fulfillment_status = FulfillmentStatus.FULFILLED.value
            session.commit()
        return fulfillment

    @app.get("/fulfillments/{fulfillment_id}", response_model=Fulfillment)
    def get_fulfillment(fulfillment_id: str) -> Fulfillment:
        with Session(engine) as session:
            row = session.get(FulfillmentORM, fulfillment_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Fulfillment not found")
            return _orm_fulfillment_to_schema(row)

    @app.get("/orders/{order_id}/fulfillments", response_model=list[Fulfillment])
    def list_order_fulfillments(order_id: str) -> list[Fulfillment]:
        with Session(engine) as session:
            if session.get(OrderORM, order_id) is None:
                raise HTTPException(status_code=404, detail="Order not found")
            rows = session.scalars(
                select(FulfillmentORM)
                .where(FulfillmentORM.order_id == order_id)
                .order_by(FulfillmentORM.fulfilled_at.asc(), FulfillmentORM.id.asc())
            ).all()
            return [_orm_fulfillment_to_schema(row) for row in rows]

    # -----------------------------------------------------------------------
    # Refunds (with Idempotency, Cumulative Cap & HITL T3 Guard)
    # -----------------------------------------------------------------------

    @app.post("/refunds", response_model=RefundRequest, status_code=201)
    def upsert_refund(refund: RefundRequest) -> RefundRequest:
        with Session(engine) as session:
            order_row = session.get(OrderORM, refund.order_id)
            if order_row is None:
                raise HTTPException(status_code=404, detail="Order not found")

            if refund.idempotency_key:
                existing_by_key = session.scalar(
                    select(RefundRequestORM).where(
                        RefundRequestORM.idempotency_key == refund.idempotency_key
                    )
                )
                if existing_by_key is not None:
                    same_args = (
                        existing_by_key.order_id == refund.order_id
                        and existing_by_key.amount == refund.amount
                        and existing_by_key.currency == refund.currency
                        and existing_by_key.reason == refund.reason
                    )
                    if not same_args:
                        raise HTTPException(
                            status_code=409,
                            detail="Idempotency key conflict with different refund arguments",
                        )
                    return _orm_refund_to_schema(existing_by_key)

            if refund.currency != order_row.currency:
                raise HTTPException(
                    status_code=422,
                    detail=f"Refund currency {refund.currency} does not match order currency {order_row.currency}",
                )

            existing_refunds = session.scalars(
                select(RefundRequestORM).where(
                    RefundRequestORM.order_id == refund.order_id,
                    RefundRequestORM.id != refund.id,
                    RefundRequestORM.status != RefundStatus.REJECTED.value,
                )
            ).all()
            cumulative = sum((r.amount for r in existing_refunds), Decimal("0.00"))
            if refund.status != RefundStatus.REJECTED and cumulative + refund.amount > order_row.total_price:
                raise HTTPException(
                    status_code=422,
                    detail="Cumulative non-rejected refunds exceed order total_price",
                )

            _assert_refund_t3_approval(
                order_id=refund.order_id,
                amount=refund.amount,
                currency=refund.currency,
                reason=refund.reason,
                status=refund.status,
                approval_id=refund.approval_id,
                approved_args_hash=refund.approved_args_hash,
            )

            session.merge(
                RefundRequestORM(
                    id=refund.id,
                    order_id=refund.order_id,
                    amount=refund.amount,
                    currency=refund.currency,
                    reason=refund.reason,
                    status=refund.status.value,
                    requested_at=refund.requested_at,
                    idempotency_key=refund.idempotency_key,
                    approval_id=refund.approval_id,
                    approved_args_hash=refund.approved_args_hash,
                )
            )
            session.flush()
            _sync_order_refund_status(session, order_row)
            session.commit()
        return refund

    @app.get("/refunds/{refund_id}", response_model=RefundRequest)
    def get_refund(refund_id: str) -> RefundRequest:
        with Session(engine) as session:
            row = session.get(RefundRequestORM, refund_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Refund not found")
            return _orm_refund_to_schema(row)

    @app.get("/orders/{order_id}/refunds", response_model=list[RefundRequest])
    def list_order_refunds(order_id: str) -> list[RefundRequest]:
        with Session(engine) as session:
            if session.get(OrderORM, order_id) is None:
                raise HTTPException(status_code=404, detail="Order not found")
            rows = session.scalars(
                select(RefundRequestORM)
                .where(RefundRequestORM.order_id == order_id)
                .order_by(RefundRequestORM.requested_at.asc(), RefundRequestORM.id.asc())
            ).all()
            return [_orm_refund_to_schema(row) for row in rows]

    @app.patch("/refunds/{refund_id}", response_model=RefundRequest)
    def patch_refund(refund_id: str, patch: RefundPatch) -> RefundRequest:
        with Session(engine) as session:
            row = session.get(RefundRequestORM, refund_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Refund not found")
            order_row = session.get(OrderORM, row.order_id)
            if order_row is None:
                raise HTTPException(status_code=404, detail="Order not found")

            updates = patch.model_dump(exclude_unset=True)
            new_status = updates.get("status") or RefundStatus(row.status)
            new_reason = updates.get("reason") if "reason" in updates and updates["reason"] is not None else row.reason
            new_approval_id = updates.get("approval_id", row.approval_id)
            new_hash = updates.get("approved_args_hash", row.approved_args_hash)

            if new_status != RefundStatus.REJECTED:
                existing_refunds = session.scalars(
                    select(RefundRequestORM).where(
                        RefundRequestORM.order_id == row.order_id,
                        RefundRequestORM.id != row.id,
                        RefundRequestORM.status != RefundStatus.REJECTED.value,
                    )
                ).all()
                cumulative = sum((r.amount for r in existing_refunds), Decimal("0.00"))
                if cumulative + row.amount > order_row.total_price:
                    raise HTTPException(
                        status_code=422,
                        detail="Cumulative non-rejected refunds exceed order total_price",
                    )

            _assert_refund_t3_approval(
                order_id=row.order_id,
                amount=row.amount,
                currency=row.currency,
                reason=new_reason,
                status=new_status,
                approval_id=new_approval_id,
                approved_args_hash=new_hash,
            )

            row.status = new_status.value
            row.reason = new_reason
            row.approval_id = new_approval_id
            row.approved_args_hash = new_hash
            session.flush()
            _sync_order_refund_status(session, order_row)
            session.commit()
            session.refresh(row)
            return _orm_refund_to_schema(row)

    # -----------------------------------------------------------------------
    # Webhook Targets
    # -----------------------------------------------------------------------

    @app.post("/webhooks/targets", response_model=WebhookTargetResponse, status_code=201)
    def register_webhook_target(req: WebhookTargetCreate) -> WebhookTargetResponse:
        validated_url = _validate_target(req.url)
        target_id = req.id or f"tgt_{uuid4().hex[:20]}"
        with Session(engine) as session:
            row = WebhookTargetORM(
                id=target_id,
                url=validated_url,
                topics=list(req.topics),
                active=req.active,
                created_at=utc_now(),
            )
            merged = session.merge(row)
            session.commit()
            session.refresh(merged)
            return _orm_target_to_schema(merged)

    @app.get("/webhooks/targets", response_model=list[WebhookTargetResponse])
    def list_webhook_targets() -> list[WebhookTargetResponse]:
        with Session(engine) as session:
            rows = session.scalars(
                select(WebhookTargetORM).order_by(
                    WebhookTargetORM.created_at.asc(), WebhookTargetORM.id.asc()
                )
            ).all()
            return [_orm_target_to_schema(row) for row in rows]

    @app.delete("/webhooks/targets/{target_id}")
    def delete_webhook_target(target_id: str) -> dict[str, Any]:
        with Session(engine) as session:
            row = session.get(WebhookTargetORM, target_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Webhook target not found")
            session.delete(row)
            session.commit()
            return {"deleted": True, "id": target_id}

    # -----------------------------------------------------------------------
    # Scenarios & Webhook Emission / Delivery Logs
    # -----------------------------------------------------------------------

    @app.get("/scenarios")
    def list_scenarios() -> dict[str, list[dict[str, Any]]]:
        items = []
        for name in sorted(SCENARIO_BUILDERS):
            sc = get_scenario(name, shop_domain=domain)
            items.append(
                {
                    "name": sc.name,
                    "description": sc.description,
                    "events": [e.event_type.value for e in sc.events],
                }
            )
        return {"scenarios": items}

    @app.post("/webhooks/emit", response_model=WebhookDeliveryReceipt)
    async def emit_webhook(req: EmitWebhookRequest) -> WebhookDeliveryReceipt:
        targets = _resolve_targets_for_event(req.target_url, req.event)
        if not targets:
            raise HTTPException(status_code=400, detail="target_url is required")
        return await _post_event(req.event, targets[0])

    async def _run_scenario_impl(
        scenario_name: str,
        req: ReplayScenarioRequest | None = None,
    ) -> ScenarioReplayResponse:
        try:
            scenario = get_scenario(scenario_name, shop_domain=domain)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        explicit_target = req.target_url if req else None
        per_event_targets: list[tuple[CanonicalPlatformEvent, list[str]]] = []
        for event in scenario.events:
            targets = _resolve_targets_for_event(explicit_target, event)
            if not targets:
                raise HTTPException(status_code=400, detail="target_url is required")
            per_event_targets.append((event, targets))

        with Session(engine) as session:
            _persist_scenario(session, scenario)

        deliveries: list[WebhookDeliveryReceipt] = []
        for event, targets in per_event_targets:
            for target in targets:
                receipt = await _post_event(event, target, scenario_name=scenario.name)
                deliveries.append(receipt)

        return ScenarioReplayResponse(
            scenario=scenario.name,
            shop_domain=domain,
            events_emitted=len(deliveries),
            deliveries=deliveries,
        )

    @app.post("/scenarios/{scenario_name}/run", response_model=ScenarioReplayResponse)
    async def run_scenario(
        scenario_name: str,
        req: ReplayScenarioRequest | None = None,
    ) -> ScenarioReplayResponse:
        return await _run_scenario_impl(scenario_name, req)

    @app.post("/scenarios/{scenario_name}/replay", response_model=ScenarioReplayResponse)
    async def replay_scenario(
        scenario_name: str,
        req: ReplayScenarioRequest | None = None,
    ) -> ScenarioReplayResponse:
        return await _run_scenario_impl(scenario_name, req)

    @app.get("/deliveries", response_model=list[WebhookDeliveryRecord])
    def list_deliveries(
        scenario_name: str | None = None,
        event_type: str | None = None,
        delivery_status: str | None = None,
        limit: int = Query(default=100, ge=1, le=500),
    ) -> list[WebhookDeliveryRecord]:
        with Session(engine) as session:
            stmt = select(WebhookDeliveryORM)
            if scenario_name is not None:
                stmt = stmt.where(WebhookDeliveryORM.scenario_name == scenario_name)
            if event_type is not None:
                stmt = stmt.where(WebhookDeliveryORM.event_type == event_type)
            if delivery_status is not None:
                stmt = stmt.where(WebhookDeliveryORM.delivery_status == delivery_status)
            stmt = stmt.order_by(
                WebhookDeliveryORM.created_at.desc(), WebhookDeliveryORM.id.desc()
            ).limit(limit)
            rows = session.scalars(stmt).all()
            return [_orm_delivery_to_schema(row) for row in rows]

    @app.get("/deliveries/{delivery_id}", response_model=WebhookDeliveryRecord)
    def get_delivery(delivery_id: str) -> WebhookDeliveryRecord:
        with Session(engine) as session:
            row = session.get(WebhookDeliveryORM, delivery_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Delivery not found")
            return _orm_delivery_to_schema(row)

    @app.post("/deliveries/{delivery_id}/replay", response_model=WebhookDeliveryReceipt)
    async def replay_delivery(
        delivery_id: str,
        req: ReplayDeliveryRequest | None = None,
    ) -> WebhookDeliveryReceipt:
        with Session(engine) as session:
            row = session.get(WebhookDeliveryORM, delivery_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Delivery not found")
            stored_record = _orm_delivery_to_schema(row)

        event = CanonicalPlatformEvent.model_validate_json(stored_record.payload_json)
        raw_body = stored_record.payload_json.encode("utf-8")
        headers = dict(stored_record.request_headers)
        headers["Content-Type"] = "application/json"
        headers["X-Shopify-Topic"] = stored_record.shopify_topic
        headers["X-Shopify-Hmac-Sha256"] = sign_shopify_payload(raw_body, secret)
        headers["X-Shopify-Shop-Domain"] = event.shop_domain
        headers["X-Shopify-Webhook-Id"] = stored_record.webhook_id
        headers["X-Shopify-API-Version"] = event.api_version
        headers["X-Shopify-Triggered-At"] = event.occurred_at.isoformat()
        headers["X-Event-Id"] = stored_record.event_id
        headers["X-Idempotency-Key"] = stored_record.idempotency_key
        headers["traceparent"] = stored_record.traceparent

        target_url = (req.target_url if req else None) or stored_record.target_url
        return await _dispatch_signed_payload(
            event_id=stored_record.event_id,
            event_type=stored_record.event_type,
            shopify_topic=stored_record.shopify_topic,
            idempotency_key=stored_record.idempotency_key,
            traceparent=stored_record.traceparent,
            raw_body=raw_body,
            headers=headers,
            target_url=target_url,
            scenario_name=stored_record.scenario_name,
        )

    return app


__all__ = [
    "CustomerPatch",
    "EmitWebhookRequest",
    "OrderPatch",
    "ProductPatch",
    "RefundPatch",
    "ReplayDeliveryRequest",
    "ReplayScenarioRequest",
    "ScenarioReplayResponse",
    "WebhookDeliveryReceipt",
    "WebhookDeliveryRecord",
    "WebhookTargetCreate",
    "WebhookTargetResponse",
    "build_shopify_headers",
    "create_app",
    "derive_child_traceparent",
    "deterministic_webhook_id",
    "serialize_event_body",
    "sign_shopify_payload",
    "verify_shopify_hmac",
]
