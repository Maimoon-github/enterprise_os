"""Unit tests for Phase 1 canonical Business Platform schemas and SQLAlchemy tables."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from integrations.schemas.business_platform import (
    CANONICAL_TO_SHOPIFY_TOPIC,
    SHOPIFY_TO_CANONICAL_TOPIC,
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
    PlatformEventType,
    Product,
    ProductORM,
    RefundRequest,
    RefundRequestORM,
)


class TestPydanticDomainModels:
    def test_all_six_models_and_event_validate(self) -> None:
        now = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
        product = Product(
            id="prod_001",
            sku="BRAND-TEE-M",
            title="Signature Cotton Tee",
            price=Decimal("45.00"),
            currency="USD",
            inventory_quantity=100,
            created_at=now,
        )
        customer = Customer(
            id="cust_001",
            email="buyer@example.com",
            full_name="Aisha Khan",
            phone="+15551234567",
            tags=["repeat"],
            created_at=now,
        )
        line_item = OrderLineItem(
            id="li_001",
            order_id="ord_001",
            product_id=product.id,
            sku=product.sku,
            title=product.title,
            quantity=2,
            unit_price=product.price,
        )
        order = Order(
            id="ord_001",
            order_number="#1001",
            customer_id=customer.id,
            financial_status="paid",
            fulfillment_status="unfulfilled",
            currency="USD",
            subtotal_price=Decimal("90.00"),
            tax_amount=Decimal("7.20"),
            shipping_amount=Decimal("5.00"),
            total_price=Decimal("102.20"),
            line_items=[line_item],
            created_at=now,
        )
        fulfillment = Fulfillment(
            id="ful_001",
            order_id=order.id,
            status="success",
            tracking_company="UPS",
            tracking_number="1Z999AA10123456784",
            fulfilled_at=now,
        )
        refund = RefundRequest(
            id="ref_001",
            order_id=order.id,
            amount=Decimal("45.00"),
            currency="USD",
            reason="Wrong size",
            requested_at=now,
        )
        event = CanonicalPlatformEvent(
            event_id="evt_001",
            event_type=PlatformEventType.ORDER_CREATED,
            shopify_topic="orders/create",
            shop_domain="demo-brand.myshopify.com",
            idempotency_key="idem_ord_001",
            traceparent="00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
            occurred_at=now,
            payload=order.model_dump(mode="json"),
        )
        assert event.event_type is PlatformEventType.ORDER_CREATED
        assert fulfillment.order_id == order.id
        assert refund.amount == Decimal("45.00")

    def test_validation_rejects_bad_money_currency_extra_and_naive_dt(self) -> None:
        with pytest.raises(ValidationError):
            Product(id="p1", sku="S1", title="Bad", price=Decimal("-1.00"))
        with pytest.raises(ValidationError):
            Product(id="p1", sku="S1", title="Bad", price=Decimal("10.00"), currency="usd")
        with pytest.raises(ValidationError):
            Customer(id="c1", email="not-an-email", full_name="No At")
        with pytest.raises(ValidationError):
            OrderLineItem(
                id="li1", order_id="o1", product_id="p1", sku="S1", title="T", quantity=0, unit_price=Decimal("5.00")
            )
        with pytest.raises(ValidationError):
            RefundRequest(id="r1", order_id="o1", amount=Decimal("0.00"), reason="Zero")
        with pytest.raises(ValidationError):
            Product(
                id="p1",
                sku="S1",
                title="Naive",
                price=Decimal("5.00"),
                created_at=datetime(2026, 12, 17, 12, 0),  # naive datetime rejected
            )
        with pytest.raises(ValidationError):
            Product(id="p1", sku="S1", title="Extra", price=Decimal("5.00"), unexpected="nope")  # type: ignore[call-arg]

    def test_json_schema_export_for_all_models(self) -> None:
        for model_cls in (Product, Customer, OrderLineItem, Order, Fulfillment, RefundRequest, CanonicalPlatformEvent):
            schema = model_cls.model_json_schema()
            assert schema["type"] == "object"
            assert schema.get("additionalProperties") is False
            assert "properties" in schema


class TestEventCatalogAndTopicParity:
    def test_bidirectional_shopify_topic_mapping(self) -> None:
        expected = {
            PlatformEventType.ORDER_CREATED: "orders/create",
            PlatformEventType.ORDER_PAID: "orders/paid",
            PlatformEventType.ORDER_FULFILLED: "orders/fulfilled",
            PlatformEventType.ORDER_REFUNDED: "refunds/create",
            PlatformEventType.CUSTOMER_CREATED: "customers/create",
            PlatformEventType.JOB_COMPLETED: "jobs/completed",
        }
        assert CANONICAL_TO_SHOPIFY_TOPIC == expected
        assert len(SHOPIFY_TO_CANONICAL_TOPIC) == len(expected)
        for canonical, shopify_topic in expected.items():
            assert SHOPIFY_TO_CANONICAL_TOPIC[shopify_topic] is canonical


class TestSQLAlchemyTables:
    def test_sqlite_ddl_and_round_trip_all_six_tables(self) -> None:
        engine = create_engine("sqlite:///:memory:")
        PlatformBase.metadata.create_all(engine)

        table_names = set(inspect(engine).get_table_names())
        assert table_names == {
            "products",
            "customers",
            "orders",
            "order_line_items",
            "fulfillments",
            "refund_requests",
        }

        now = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
        with Session(engine) as session:
            session.add(
                ProductORM(
                    id="prod_001",
                    sku="SKU-001",
                    title="Leather Wallet",
                    price=Decimal("75.00"),
                    currency="USD",
                    inventory_quantity=25,
                    created_at=now,
                )
            )
            session.add(
                CustomerORM(
                    id="cust_001",
                    email="vip@example.com",
                    full_name="Bilal Ahmed",
                    tags=["vip"],
                    created_at=now,
                )
            )
            session.add(
                OrderORM(
                    id="ord_001",
                    order_number="#2001",
                    customer_id="cust_001",
                    financial_status="paid",
                    fulfillment_status="fulfilled",
                    currency="USD",
                    subtotal_price=Decimal("150.00"),
                    tax_amount=Decimal("12.00"),
                    shipping_amount=Decimal("0.00"),
                    total_price=Decimal("162.00"),
                    extra_metadata={"channel": "web"},
                    created_at=now,
                )
            )
            session.add(
                OrderLineItemORM(
                    id="li_001",
                    order_id="ord_001",
                    product_id="prod_001",
                    sku="SKU-001",
                    title="Leather Wallet",
                    quantity=2,
                    unit_price=Decimal("75.00"),
                )
            )
            session.add(
                FulfillmentORM(
                    id="ful_001",
                    order_id="ord_001",
                    status="success",
                    tracking_company="FedEx",
                    tracking_number="771234567890",
                    fulfilled_at=now,
                )
            )
            session.add(
                RefundRequestORM(
                    id="ref_001",
                    order_id="ord_001",
                    amount=Decimal("75.00"),
                    currency="USD",
                    reason="Damaged packaging",
                    status="requested",
                    requested_at=now,
                )
            )
            session.commit()

            loaded_order = session.get(OrderORM, "ord_001")
            assert loaded_order is not None
            assert loaded_order.total_price == Decimal("162.00")
            assert loaded_order.extra_metadata == {"channel": "web"}
            assert len(loaded_order.line_items) == 1
            assert len(loaded_order.fulfillments) == 1
            assert len(loaded_order.refund_requests) == 1
            assert loaded_order.customer.tags == ["vip"]
            pydantic_order = Order.model_validate(
                {
                    "id": loaded_order.id,
                    "order_number": loaded_order.order_number,
                    "customer_id": loaded_order.customer_id,
                    "financial_status": loaded_order.financial_status,
                    "fulfillment_status": loaded_order.fulfillment_status,
                    "currency": loaded_order.currency,
                    "subtotal_price": loaded_order.subtotal_price,
                    "tax_amount": loaded_order.tax_amount,
                    "shipping_amount": loaded_order.shipping_amount,
                    "total_price": loaded_order.total_price,
                    "line_items": loaded_order.line_items,
                    "notes": loaded_order.notes,
                    "extra_metadata": loaded_order.extra_metadata,
                    "created_at": loaded_order.created_at.replace(tzinfo=timezone.utc),
                }
            )
            assert pydantic_order.id == "ord_001"
            assert len(pydantic_order.line_items) == 1
