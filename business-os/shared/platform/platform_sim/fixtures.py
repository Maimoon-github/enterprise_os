"""Deterministic seed scenarios for the Phase 1 Shopify-parity Business Platform simulator."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from integrations.schemas.business_platform import (
    CANONICAL_TO_SHOPIFY_TOPIC,
    CanonicalPlatformEvent,
    Customer,
    Fulfillment,
    Order,
    OrderLineItem,
    PlatformEventType,
    Product,
    RefundRequest,
    FinancialStatus,
    FulfillmentStatus,
    FulfillmentDeliveryStatus,
    RefundStatus,
)

BASE_TIME = datetime(2026, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


@dataclass(frozen=True)
class SeedScenario:
    name: str
    description: str
    products: tuple[Product, ...]
    customer: Customer | None
    order: Order | None
    fulfillment: Fulfillment | None
    refund_request: RefundRequest | None
    events: tuple[CanonicalPlatformEvent, ...]


def _deterministic_traceparent(scenario_name: str, seq: int) -> str:
    trace_id = hashlib.sha256(f"business-os:trace:{scenario_name}".encode("utf-8")).hexdigest()[:32]
    span_id = hashlib.sha256(f"business-os:span:{scenario_name}:{seq}".encode("utf-8")).hexdigest()[:16]
    return f"00-{trace_id}-{span_id}-01"


def _make_event(
    *,
    scenario_name: str,
    seq: int,
    event_type: PlatformEventType,
    shop_domain: str,
    occurred_at: datetime,
    payload: dict[str, Any],
) -> CanonicalPlatformEvent:
    canonical_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(
        f"{scenario_name}:{seq}:{event_type.value}:{canonical_json}".encode("utf-8")
    ).hexdigest()
    return CanonicalPlatformEvent(
        event_id=f"evt_{digest[:24]}",
        event_type=event_type,
        shopify_topic=CANONICAL_TO_SHOPIFY_TOPIC[event_type],
        shop_domain=shop_domain,
        idempotency_key=f"idem_{scenario_name}_{seq:02d}_{digest[:16]}",
        traceparent=_deterministic_traceparent(scenario_name, seq),
        occurred_at=occurred_at,
        payload=payload,
    )


def build_happy_order_to_review(shop_domain: str = "demo-brand.myshopify.com") -> SeedScenario:
    scenario = "happy_order_to_review"
    product = Product(
        id="prod_happy_001",
        sku="BOS-TEE-BLK-L",
        title="Brand Signature Heavyweight Tee",
        description="100% organic cotton crewneck tee.",
        price=Decimal("48.00"),
        currency="USD",
        inventory_quantity=120,
        active=True,
        created_at=BASE_TIME,
    )
    customer = Customer(
        id="cust_happy_001",
        email="sara.malik@example.com",
        full_name="Sara Malik",
        phone="+15550101001",
        sms_opt_in=True,
        timezone="America/New_York",
        tags=["repeat", "newsletter"],
        created_at=BASE_TIME,
    )
    line_item = OrderLineItem(
        id="li_happy_001",
        order_id="ord_happy_001",
        product_id=product.id,
        sku=product.sku,
        title=product.title,
        quantity=2,
        unit_price=product.price,
    )
    order_created = Order(
        id="ord_happy_001",
        order_number="#1001",
        customer_id=customer.id,
        financial_status=FinancialStatus.PENDING,
        fulfillment_status=FulfillmentStatus.UNFULFILLED,
        currency="USD",
        subtotal_price=Decimal("96.00"),
        tax_amount=Decimal("7.68"),
        shipping_amount=Decimal("6.00"),
        total_price=Decimal("109.68"),
        line_items=[line_item],
        notes="Leave package at front porch.",
        extra_metadata={"scenario": scenario},
        created_at=BASE_TIME + timedelta(minutes=1),
    )
    order_paid = order_created.model_copy(update={"financial_status": FinancialStatus.PAID})
    order_fulfilled = order_paid.model_copy(update={"fulfillment_status": FulfillmentStatus.FULFILLED})
    fulfillment = Fulfillment(
        id="ful_happy_001",
        order_id=order_created.id,
        status=FulfillmentDeliveryStatus.SUCCESS,
        tracking_company="UPS",
        tracking_number="1Z999AA10123456784",
        tracking_url="https://www.ups.com/track?tracknum=1Z999AA10123456784",
        location_id="loc_main_001",
        fulfilled_at=BASE_TIME + timedelta(minutes=15),
    )
    job_payload = {
        "job_id": "job_happy_001",
        "order_id": order_created.id,
        "customer_id": customer.id,
        "fulfillment_id": fulfillment.id,
        "status": "completed",
        "review_eligible": True,
        "location_id": "loc_main_001"
    }
    events = (
        _make_event(
            scenario_name=scenario,
            seq=1,
            event_type=PlatformEventType.CUSTOMER_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME,
            payload=customer.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=2,
            event_type=PlatformEventType.ORDER_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=1),
            payload=order_created.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=3,
            event_type=PlatformEventType.ORDER_PAID,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=2),
            payload=order_paid.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=4,
            event_type=PlatformEventType.ORDER_FULFILLED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=15),
            payload={
                "order": order_fulfilled.model_dump(mode="json"),
                "fulfillment": fulfillment.model_dump(mode="json"),
            },
        ),
        _make_event(
            scenario_name=scenario,
            seq=5,
            event_type=PlatformEventType.JOB_COMPLETED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=30),
            payload=job_payload,
        ),
    )
    return SeedScenario(
        name=scenario,
        description="End-to-end order lifecycle from customer creation through fulfillment and review eligibility.",
        products=(product,),
        customer=customer,
        order=order_fulfilled,
        fulfillment=fulfillment,
        refund_request=None,
        events=events,
    )


def build_refund_escalation(shop_domain: str = "demo-brand.myshopify.com") -> SeedScenario:
    scenario = "refund_escalation"
    product = Product(
        id="prod_refund_001",
        sku="BOS-JACKET-NVY-M",
        title="Weatherproof Commuter Jacket",
        description="Seam-sealed shell jacket.",
        price=Decimal("185.00"),
        currency="USD",
        inventory_quantity=40,
        active=True,
        created_at=BASE_TIME,
    )
    customer = Customer(
        id="cust_refund_001",
        email="omar.farooq@example.com",
        full_name="Omar Farooq",
        phone="+15550102002",
        tags=["first_time"],
        created_at=BASE_TIME,
    )
    line_item = OrderLineItem(
        id="li_refund_001",
        order_id="ord_refund_001",
        product_id=product.id,
        sku=product.sku,
        title=product.title,
        quantity=1,
        unit_price=product.price,
    )
    order_created = Order(
        id="ord_refund_001",
        order_number="#1002",
        customer_id=customer.id,
        financial_status=FinancialStatus.PENDING,
        fulfillment_status=FulfillmentStatus.UNFULFILLED,
        currency="USD",
        subtotal_price=Decimal("185.00"),
        tax_amount=Decimal("14.80"),
        shipping_amount=Decimal("0.00"),
        total_price=Decimal("199.80"),
        line_items=[line_item],
        notes="Express shipping requested.",
        extra_metadata={"scenario": scenario},
        created_at=BASE_TIME + timedelta(minutes=1),
    )
    order_paid = order_created.model_copy(update={"financial_status": FinancialStatus.PAID})
    order_refunded = order_paid.model_copy(update={"financial_status": FinancialStatus.PAID})
    refund = RefundRequest(
        id="ref_escal_001",
        order_id=order_created.id,
        amount=Decimal("199.80"),
        currency="USD",
        reason="Zipper defect reported on arrival; customer requesting full refund.",
        status=RefundStatus.PENDING_APPROVAL,
        requested_at=BASE_TIME + timedelta(minutes=20),
        idempotency_key="idem_refund_escal_001",
    )
    events = (
        _make_event(
            scenario_name=scenario,
            seq=1,
            event_type=PlatformEventType.CUSTOMER_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME,
            payload=customer.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=2,
            event_type=PlatformEventType.ORDER_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=1),
            payload=order_created.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=3,
            event_type=PlatformEventType.ORDER_PAID,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=2),
            payload=order_paid.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=4,
            event_type=PlatformEventType.ORDER_REFUNDED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=20),
            payload={
                "order": order_refunded.model_dump(mode="json"),
                "refund": refund.model_dump(mode="json"),
            },
        ),
    )
    return SeedScenario(
        name=scenario,
        description="Paid order followed by defective-item refund escalation requiring HITL T3 review.",
        products=(product,),
        customer=customer,
        order=order_refunded,
        fulfillment=None,
        refund_request=refund,
        events=events,
    )


def build_vip_lead_inquiry(shop_domain: str = "demo-brand.myshopify.com") -> SeedScenario:
    scenario = "vip_lead_inquiry"
    product = Product(
        id="prod_vip_001",
        sku="BOS-CORP-BUNDLE-50",
        title="Executive Branded Gift Bundle (50-Pack)",
        description="Custom embroidered corporate gifting kit.",
        price=Decimal("2400.00"),
        currency="USD",
        inventory_quantity=10,
        active=True,
        created_at=BASE_TIME,
    )
    customer = Customer(
        id="cust_vip_001",
        email="nadia.rehman@acmecorp.example.com",
        full_name="Nadia Rehman",
        phone="+15550103003",
        tags=["vip", "b2b", "high_value"],
        created_at=BASE_TIME,
    )
    line_item = OrderLineItem(
        id="li_vip_001",
        order_id="ord_vip_001",
        product_id=product.id,
        sku=product.sku,
        title=product.title,
        quantity=2,
        unit_price=product.price,
    )
    order_created = Order(
        id="ord_vip_001",
        order_number="#1003",
        customer_id=customer.id,
        financial_status=FinancialStatus.PENDING,
        fulfillment_status=FulfillmentStatus.UNFULFILLED,
        currency="USD",
        subtotal_price=Decimal("4800.00"),
        tax_amount=Decimal("0.00"),
        shipping_amount=Decimal("0.00"),
        total_price=Decimal("4800.00"),
        line_items=[line_item],
        notes="VIP corporate gifting inquiry; requesting net-30 invoice and logo proof.",
        extra_metadata={"scenario": scenario, "priority": "vip", "lead_source": "web_inquiry"},
        created_at=BASE_TIME + timedelta(minutes=3),
    )
    events = (
        _make_event(
            scenario_name=scenario,
            seq=1,
            event_type=PlatformEventType.CUSTOMER_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME,
            payload=customer.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=2,
            event_type=PlatformEventType.ORDER_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=3),
            payload=order_created.model_dump(mode="json"),
        ),
    )
    return SeedScenario(
        name=scenario,
        description="High-value B2B VIP lead registration and draft/pending corporate bundle order.",
        products=(product,),
        customer=customer,
        order=order_created,
        fulfillment=None,
        refund_request=None,
        events=events,
    )


def build_product_catalog_launch(shop_domain: str = "demo-brand.myshopify.com") -> SeedScenario:
    scenario = "product_catalog_launch"
    product_created = Product(
        id="prod_launch_001",
        sku="BOS-HOODIE-OLV-M",
        title="Olive Heavyweight Fleece Hoodie",
        description="420gsm organic brushed cotton fleece hoodie.",
        price=Decimal("118.00"),
        currency="USD",
        inventory_quantity=75,
        active=True,
        created_at=BASE_TIME,
    )
    product_updated = product_created.model_copy(
        update={
            "inventory_quantity": 100,
            "description": "420gsm organic brushed cotton fleece hoodie (launch restock).",
        }
    )
    events = (
        _make_event(
            scenario_name=scenario,
            seq=1,
            event_type=PlatformEventType.PRODUCT_CREATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME,
            payload=product_created.model_dump(mode="json"),
        ),
        _make_event(
            scenario_name=scenario,
            seq=2,
            event_type=PlatformEventType.PRODUCT_UPDATED,
            shop_domain=shop_domain,
            occurred_at=BASE_TIME + timedelta(minutes=5),
            payload=product_updated.model_dump(mode="json"),
        ),
    )
    return SeedScenario(
        name=scenario,
        description="New product launch followed by catalog inventory/description update.",
        products=(product_updated,),
        customer=None,
        order=None,
        fulfillment=None,
        refund_request=None,
        events=events,
    )


SCENARIO_BUILDERS = {
    "happy_order_to_review": build_happy_order_to_review,
    "product_catalog_launch": build_product_catalog_launch,
    "refund_escalation": build_refund_escalation,
    "vip_lead_inquiry": build_vip_lead_inquiry,
}


def get_scenario(name: str, shop_domain: str = "demo-brand.myshopify.com") -> SeedScenario:
    if name not in SCENARIO_BUILDERS:
        raise KeyError(f"Unknown scenario: {name}")
    return SCENARIO_BUILDERS[name](shop_domain=shop_domain)


__all__ = [
    "BASE_TIME",
    "SCENARIO_BUILDERS",
    "SeedScenario",
    "build_happy_order_to_review",
    "build_product_catalog_launch",
    "build_refund_escalation",
    "build_vip_lead_inquiry",
    "get_scenario",
]
