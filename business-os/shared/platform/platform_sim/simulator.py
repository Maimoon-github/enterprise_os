"""Phase 1 Shopify-parity Business Platform webhook & order state simulator."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from integrations.schemas.business_platform import (
    CanonicalPlatformEvent,
    Customer,
    CustomerORM,
    Fulfillment,
    FulfillmentORM,
    Order,
    OrderLineItem,
    OrderLineItemORM,
    OrderORM,
    PlatformBase,
    Product,
    ProductORM,
    RefundRequest,
    RefundRequestORM,
)
from platform_sim.fixtures import SCENARIO_BUILDERS, SeedScenario, get_scenario


# ---------------------------------------------------------------------------
# Shopify HMAC-SHA256 Signing & Header Parity Helpers
# ---------------------------------------------------------------------------


def serialize_event_body(event: CanonicalPlatformEvent) -> bytes:
    """Serialize event payload deterministically as compact sorted UTF-8 JSON bytes."""
    data = event.model_dump(mode="json")
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sign_shopify_payload(raw_body: bytes, secret: str) -> str:
    """Compute Shopify-compatible Base64-encoded HMAC-SHA256 webhook signature."""
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).digest()
    return base64.b64encode(digest).decode("ascii")


def verify_shopify_hmac(raw_body: bytes, secret: str, header_sig: str) -> bool:
    """Verify X-Shopify-Hmac-Sha256 header against raw request bytes in constant time."""
    if not header_sig:
        return False
    expected = sign_shopify_payload(raw_body, secret)
    return hmac.compare_digest(expected, header_sig)


def deterministic_webhook_id(idempotency_key: str) -> str:
    """Derive a reproducible UUID-shaped X-Shopify-Webhook-Id from an idempotency key."""
    h = hashlib.sha256(f"shopify-webhook:{idempotency_key}".encode("utf-8")).hexdigest()
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def build_shopify_headers(
    event: CanonicalPlatformEvent,
    raw_body: bytes,
    secret: str,
) -> dict[str, str]:
    """Build exact Shopify webhook parity headers plus CoS trace/idempotency headers."""
    return {
        "Content-Type": "application/json",
        "X-Shopify-Topic": event.shopify_topic,
        "X-Shopify-Hmac-Sha256": sign_shopify_payload(raw_body, secret),
        "X-Shopify-Shop-Domain": event.shop_domain,
        "X-Shopify-Webhook-Id": deterministic_webhook_id(event.idempotency_key),
        "X-Event-Id": event.event_id,
        "X-Idempotency-Key": event.idempotency_key,
        "traceparent": event.traceparent,
    }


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


class WebhookDeliveryReceipt(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str
    event_type: str
    shopify_topic: str
    webhook_id: str
    hmac_sha256: str
    traceparent: str
    target_url: str
    status_code: int


class ScenarioReplayResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: str
    shop_domain: str
    events_emitted: int
    deliveries: list[WebhookDeliveryReceipt]


# ---------------------------------------------------------------------------
# Persistence Helpers
# ---------------------------------------------------------------------------


def _build_engine(database_url: str):
    if database_url == "sqlite:///:memory:":
        return create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    if database_url.startswith("sqlite:"):
        return create_engine(database_url, connect_args={"check_same_thread": False})
    return create_engine(database_url, pool_pre_ping=True)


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
    cust = scenario.customer
    session.merge(
        CustomerORM(
            id=cust.id,
            email=cust.email,
            full_name=cust.full_name,
            phone=cust.phone,
            tags=list(cust.tags),
            created_at=cust.created_at,
        )
    )
    order = scenario.order
    session.merge(
        OrderORM(
            id=order.id,
            order_number=order.order_number,
            customer_id=order.customer_id,
            financial_status=order.financial_status,
            fulfillment_status=order.fulfillment_status,
            currency=order.currency,
            subtotal_price=order.subtotal_price,
            tax_amount=order.tax_amount,
            shipping_amount=order.shipping_amount,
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
                status=ful.status,
                tracking_company=ful.tracking_company,
                tracking_number=ful.tracking_number,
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
                status=ref.status,
                requested_at=ref.requested_at,
            )
        )
    session.commit()


def _orm_order_to_schema(orm_order: OrderORM) -> Order:
    return Order(
        id=orm_order.id,
        order_number=orm_order.order_number,
        customer_id=orm_order.customer_id,
        financial_status=orm_order.financial_status,
        fulfillment_status=orm_order.fulfillment_status,
        currency=orm_order.currency,
        subtotal_price=orm_order.subtotal_price,
        tax_amount=orm_order.tax_amount,
        shipping_amount=orm_order.shipping_amount,
        total_price=orm_order.total_price,
        line_items=[OrderLineItem.model_validate(li) for li in orm_order.line_items],
        notes=orm_order.notes,
        extra_metadata=orm_order.extra_metadata,
        created_at=(
            orm_order.created_at
            if orm_order.created_at.tzinfo is not None
            else orm_order.created_at.replace(tzinfo=__import__("datetime").timezone.utc)
        ),
    )


def _ensure_utc(dt):
    from datetime import timezone

    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# FastAPI Application Factory
# ---------------------------------------------------------------------------


def create_app(
    *,
    database_url: str | None = None,
    webhook_secret: str | None = None,
    shop_domain: str | None = None,
    default_target_url: str | None = None,
    http_client: httpx.AsyncClient | None = None,
) -> FastAPI:
    db_url = database_url or os.getenv("DATABASE_URL", "sqlite:///:memory:")
    secret = webhook_secret or os.getenv("SHOPIFY_WEBHOOK_SECRET", "dev-shopify-webhook-secret")
    domain = shop_domain or os.getenv("SHOPIFY_SHOP_DOMAIN", "demo-brand.myshopify.com")
    fallback_target = default_target_url or os.getenv("PLATFORM_WEBHOOK_TARGET_URL")

    engine = _build_engine(db_url)
    PlatformBase.metadata.create_all(engine)

    app = FastAPI(title="Business OS Platform Simulator", version="0.1.0")
    app.state.engine = engine
    app.state.webhook_secret = secret
    app.state.shop_domain = domain

    async def _post_event(event: CanonicalPlatformEvent, target_url: str) -> WebhookDeliveryReceipt:
        raw_body = serialize_event_body(event)
        headers = build_shopify_headers(event, raw_body, secret)
        if http_client is not None:
            resp = await http_client.post(target_url, content=raw_body, headers=headers)
        else:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(target_url, content=raw_body, headers=headers)
        return WebhookDeliveryReceipt(
            event_id=event.event_id,
            event_type=event.event_type.value,
            shopify_topic=headers["X-Shopify-Topic"],
            webhook_id=headers["X-Shopify-Webhook-Id"],
            hmac_sha256=headers["X-Shopify-Hmac-Sha256"],
            traceparent=headers["traceparent"],
            target_url=target_url,
            status_code=resp.status_code,
        )

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": "platform-simulator",
            "shop_domain": domain,
        }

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

    @app.get("/products/{product_id}", response_model=Product)
    def get_product(product_id: str) -> Product:
        with Session(engine) as session:
            row = session.get(ProductORM, product_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Product not found")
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
                    created_at=customer.created_at,
                )
            )
            session.commit()
        return customer

    @app.get("/customers/{customer_id}", response_model=Customer)
    def get_customer(customer_id: str) -> Customer:
        with Session(engine) as session:
            row = session.get(CustomerORM, customer_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Customer not found")
            return Customer(
                id=row.id,
                email=row.email,
                full_name=row.full_name,
                phone=row.phone,
                tags=row.tags,
                created_at=_ensure_utc(row.created_at),
            )

    @app.post("/orders", response_model=Order, status_code=201)
    def upsert_order(order: Order) -> Order:
        with Session(engine) as session:
            session.merge(
                OrderORM(
                    id=order.id,
                    order_number=order.order_number,
                    customer_id=order.customer_id,
                    financial_status=order.financial_status,
                    fulfillment_status=order.fulfillment_status,
                    currency=order.currency,
                    subtotal_price=order.subtotal_price,
                    tax_amount=order.tax_amount,
                    shipping_amount=order.shipping_amount,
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

    @app.get("/orders/{order_id}", response_model=Order)
    def get_order(order_id: str) -> Order:
        with Session(engine) as session:
            row = session.get(OrderORM, order_id)
            if row is None:
                raise HTTPException(status_code=404, detail="Order not found")
            return _orm_order_to_schema(row)

    @app.post("/fulfillments", response_model=Fulfillment, status_code=201)
    def upsert_fulfillment(fulfillment: Fulfillment) -> Fulfillment:
        with Session(engine) as session:
            session.merge(
                FulfillmentORM(
                    id=fulfillment.id,
                    order_id=fulfillment.order_id,
                    status=fulfillment.status,
                    tracking_company=fulfillment.tracking_company,
                    tracking_number=fulfillment.tracking_number,
                    fulfilled_at=fulfillment.fulfilled_at,
                )
            )
            session.commit()
        return fulfillment

    @app.post("/refunds", response_model=RefundRequest, status_code=201)
    def upsert_refund(refund: RefundRequest) -> RefundRequest:
        with Session(engine) as session:
            session.merge(
                RefundRequestORM(
                    id=refund.id,
                    order_id=refund.order_id,
                    amount=refund.amount,
                    currency=refund.currency,
                    reason=refund.reason,
                    status=refund.status,
                    requested_at=refund.requested_at,
                )
            )
            session.commit()
        return refund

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
        target = req.target_url or fallback_target
        if not target:
            raise HTTPException(status_code=400, detail="target_url is required")
        return await _post_event(req.event, target)

    @app.post("/scenarios/{scenario_name}/replay", response_model=ScenarioReplayResponse)
    async def replay_scenario(
        scenario_name: str,
        req: ReplayScenarioRequest | None = None,
    ) -> ScenarioReplayResponse:
        try:
            scenario = get_scenario(scenario_name, shop_domain=domain)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        target = (req.target_url if req else None) or fallback_target
        if not target:
            raise HTTPException(status_code=400, detail="target_url is required")

        with Session(engine) as session:
            _persist_scenario(session, scenario)

        deliveries: list[WebhookDeliveryReceipt] = []
        for event in scenario.events:
            receipt = await _post_event(event, target)
            deliveries.append(receipt)

        return ScenarioReplayResponse(
            scenario=scenario.name,
            shop_domain=domain,
            events_emitted=len(deliveries),
            deliveries=deliveries,
        )

    return app


app = create_app()

__all__ = [
    "EmitWebhookRequest",
    "ReplayScenarioRequest",
    "ScenarioReplayResponse",
    "WebhookDeliveryReceipt",
    "app",
    "build_shopify_headers",
    "create_app",
    "deterministic_webhook_id",
    "serialize_event_body",
    "sign_shopify_payload",
    "verify_shopify_hmac",
]
