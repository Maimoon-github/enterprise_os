"""Canonical Phase 1 Business Platform schemas (Pydantic v2 + SQLAlchemy 2.0) and Event Catalog."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
from typing import Any

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import JSON, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# ---------------------------------------------------------------------------
# Canonical Event Catalog & Shopify Topic Parity Map
# ---------------------------------------------------------------------------


class PlatformEventType(StrEnum):
    """Canonical Business Platform event catalog."""

    ORDER_CREATED = "order.created"
    ORDER_PAID = "order.paid"
    ORDER_FULFILLED = "order.fulfilled"
    ORDER_REFUNDED = "order.refunded"
    CUSTOMER_CREATED = "customer.created"
    JOB_COMPLETED = "job.completed"


CANONICAL_TO_SHOPIFY_TOPIC: dict[PlatformEventType, str] = {
    PlatformEventType.ORDER_CREATED: "orders/create",
    PlatformEventType.ORDER_PAID: "orders/paid",
    PlatformEventType.ORDER_FULFILLED: "orders/fulfilled",
    PlatformEventType.ORDER_REFUNDED: "refunds/create",
    PlatformEventType.CUSTOMER_CREATED: "customers/create",
    PlatformEventType.JOB_COMPLETED: "jobs/completed",
}

SHOPIFY_TO_CANONICAL_TOPIC: dict[str, PlatformEventType] = {
    topic: event_type for event_type, topic in CANONICAL_TO_SHOPIFY_TOPIC.items()
}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _validate_currency(value: str) -> str:
    if len(value) != 3 or not value.isalpha() or value != value.upper():
        raise ValueError("currency must be a 3-letter uppercase ISO-4217 code (e.g. USD)")
    return value


# ---------------------------------------------------------------------------
# Pydantic v2 Canonical Domain Models
# ---------------------------------------------------------------------------


class CanonicalModel(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)


class Product(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    sku: str = Field(..., min_length=1, max_length=100)
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    price: Decimal = Field(..., ge=Decimal("0.00"))
    currency: str = Field(default="USD")
    inventory_quantity: int = Field(default=0, ge=0)
    active: bool = True
    created_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("currency")
    @classmethod
    def check_currency(cls, v: str) -> str:
        return _validate_currency(v)


class Customer(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    email: str = Field(..., min_length=3, max_length=255)
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    tags: list[str] = Field(default_factory=list)
    created_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("email must be a valid email address")
        return v


class OrderLineItem(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_id: str = Field(..., min_length=1, max_length=64)
    product_id: str = Field(..., min_length=1, max_length=64)
    sku: str = Field(..., min_length=1, max_length=100)
    title: str = Field(..., min_length=1, max_length=255)
    quantity: int = Field(..., ge=1)
    unit_price: Decimal = Field(..., ge=Decimal("0.00"))


class Order(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_number: str = Field(..., min_length=1, max_length=64)
    customer_id: str = Field(..., min_length=1, max_length=64)
    financial_status: str = Field(default="pending", max_length=40)
    fulfillment_status: str = Field(default="unfulfilled", max_length=40)
    currency: str = Field(default="USD")
    subtotal_price: Decimal = Field(..., ge=Decimal("0.00"))
    tax_amount: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    shipping_amount: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    total_price: Decimal = Field(..., ge=Decimal("0.00"))
    line_items: list[OrderLineItem] = Field(default_factory=list)
    notes: str | None = None
    extra_metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("currency")
    @classmethod
    def check_currency(cls, v: str) -> str:
        return _validate_currency(v)


class Fulfillment(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_id: str = Field(..., min_length=1, max_length=64)
    status: str = Field(default="success", max_length=40)
    tracking_company: str | None = Field(default=None, max_length=100)
    tracking_number: str | None = Field(default=None, max_length=120)
    fulfilled_at: AwareDatetime = Field(default_factory=utc_now)


class RefundRequest(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_id: str = Field(..., min_length=1, max_length=64)
    amount: Decimal = Field(..., gt=Decimal("0.00"))
    currency: str = Field(default="USD")
    reason: str = Field(..., min_length=1, max_length=500)
    status: str = Field(default="requested", max_length=40)
    requested_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("currency")
    @classmethod
    def check_currency(cls, v: str) -> str:
        return _validate_currency(v)


class CanonicalPlatformEvent(CanonicalModel):
    event_id: str = Field(..., min_length=1, max_length=128)
    event_type: PlatformEventType
    shopify_topic: str = Field(..., min_length=1, max_length=64)
    shop_domain: str = Field(..., min_length=1, max_length=255)
    idempotency_key: str = Field(..., min_length=1, max_length=128)
    traceparent: str = Field(..., min_length=1, max_length=128)
    occurred_at: AwareDatetime = Field(default_factory=utc_now)
    payload: dict[str, Any]


# ---------------------------------------------------------------------------
# SQLAlchemy 2.0 Portable ORM Tables (SQLite + PostgreSQL 16)
# ---------------------------------------------------------------------------


class PlatformBase(DeclarativeBase):
    """Declarative base for canonical Business Platform relational tables."""


class ProductORM(PlatformBase):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    sku: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    inventory_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active: Mapped[bool] = mapped_column(nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class CustomerORM(PlatformBase):
    __tablename__ = "customers"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    orders: Mapped[list[OrderORM]] = relationship(back_populates="customer")


class OrderORM(PlatformBase):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_number: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), nullable=False, index=True)
    financial_status: Mapped[str] = mapped_column(String(40), nullable=False, default="pending")
    fulfillment_status: Mapped[str] = mapped_column(String(40), nullable=False, default="unfulfilled")
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    subtotal_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    shipping_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    extra_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    customer: Mapped[CustomerORM] = relationship(back_populates="orders")
    line_items: Mapped[list[OrderLineItemORM]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
    fulfillments: Mapped[list[FulfillmentORM]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
    refund_requests: Mapped[list[RefundRequestORM]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )


class OrderLineItemORM(PlatformBase):
    __tablename__ = "order_line_items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    sku: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    order: Mapped[OrderORM] = relationship(back_populates="line_items")


class FulfillmentORM(PlatformBase):
    __tablename__ = "fulfillments"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="success")
    tracking_company: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tracking_number: Mapped[str | None] = mapped_column(String(120), nullable=True)
    fulfilled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    order: Mapped[OrderORM] = relationship(back_populates="fulfillments")


class RefundRequestORM(PlatformBase):
    __tablename__ = "refund_requests"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="requested")
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    order: Mapped[OrderORM] = relationship(back_populates="refund_requests")


__all__ = [
    "CANONICAL_TO_SHOPIFY_TOPIC",
    "SHOPIFY_TO_CANONICAL_TOPIC",
    "CanonicalPlatformEvent",
    "Customer",
    "CustomerORM",
    "Fulfillment",
    "FulfillmentORM",
    "Order",
    "OrderLineItem",
    "OrderLineItemORM",
    "OrderORM",
    "PlatformBase",
    "PlatformEventType",
    "Product",
    "ProductORM",
    "RefundRequest",
    "RefundRequestORM",
]
