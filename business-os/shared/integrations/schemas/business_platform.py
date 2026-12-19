"""Canonical Phase 1 Business Platform schemas (Pydantic v2 + SQLAlchemy 2.0) and Event Catalog."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from enum import StrEnum
import hashlib
import ipaddress
import json
import re
import socket
from typing import Any, Literal
from urllib.parse import urlparse

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import JSON, DateTime, ForeignKey, Integer, MetaData, Numeric, String, Text
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# ---------------------------------------------------------------------------
# Canonical Event Catalog & Shopify Topic Parity Map
# ---------------------------------------------------------------------------


class PlatformEventType(StrEnum):
    """Canonical Business Platform event catalog."""

    PRODUCT_CREATED = "product.created"
    PRODUCT_UPDATED = "product.updated"
    ORDER_CREATED = "order.created"
    ORDER_PAID = "order.paid"
    ORDER_FULFILLED = "order.fulfilled"
    ORDER_REFUNDED = "order.refunded"
    CUSTOMER_CREATED = "customer.created"
    JOB_COMPLETED = "job.completed"


CANONICAL_TO_SHOPIFY_TOPIC: dict[PlatformEventType, str] = {
    PlatformEventType.PRODUCT_CREATED: "products/create",
    PlatformEventType.PRODUCT_UPDATED: "products/update",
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


# Strict state enums for Layer 5 canonical models
class FinancialStatus(StrEnum):
    """Order financial status enum."""
    PENDING = "pending"
    AUTHORIZED = "authorized"
    PAID = "paid"
    PARTIALLY_REFUNDED = "partially_refunded"
    REFUNDED = "refunded"
    VOIDED = "voided"


class FulfillmentStatus(StrEnum):
    """Fulfillment status enum."""
    UNFULFILLED = "unfulfilled"
    PARTIAL = "partial"
    FULFILLED = "fulfilled"
    RESTOCKED = "restocked"


class FulfillmentDeliveryStatus(StrEnum):
    """Fulfillment delivery status enum."""
    PENDING = "pending"
    OPEN = "open"
    SUCCESS = "success"
    CANCELLED = "cancelled"
    ERROR = "error"
    FAILURE = "failure"


class RefundStatus(StrEnum):
    """Refund request status enum."""
    REQUESTED = "requested"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    PROCESSED = "processed"
    REFUNDED = "refunded"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _validate_currency(value: str) -> str:
    if len(value) != 3 or not value.isalpha() or value != value.upper():
        raise ValueError("currency must be a 3-letter uppercase ISO-4217 code (e.g. USD)")
    return value


def _validate_finite_decimal(value: Decimal) -> Decimal:
    if not value.is_finite():
        raise ValueError("monetary amount must be a finite Decimal")
    return value


CURRENCY_MINOR_EXPONENTS: dict[str, int] = {
    "JPY": 0,
    "KRW": 0,
    "KWD": 3,
    "BHD": 3,
    "OMR": 3,
}


def decimal_to_minor_units(amount: Decimal, currency: str = "USD") -> int:
    """Convert a finite Decimal monetary amount into integer ISO-4217 minor units."""
    code = _validate_currency(currency)
    _validate_finite_decimal(amount)
    exp = CURRENCY_MINOR_EXPONENTS.get(code, 2)
    scale = Decimal(10) ** exp
    return int((amount * scale).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def minor_units_to_decimal(minor: int, currency: str = "USD") -> Decimal:
    """Convert integer ISO-4217 minor units back into a quantized Decimal amount."""
    code = _validate_currency(currency)
    exp = CURRENCY_MINOR_EXPONENTS.get(code, 2)
    scale = Decimal(10) ** exp
    quant = Decimal(1) / scale
    return (Decimal(minor) / scale).quantize(quant)


_UNTRUSTED_CONTROL_RE = re.compile(r"[\u200b-\u200d\ufeff\u202a-\u202e\U000e0000-\U000e007f]")
_E164_PHONE_RE = re.compile(r"^\+[1-9]\d{6,14}$")


def sanitize_untrusted_text(value: str) -> str:
    """Strip invisible Unicode tag-block, zero-width, BOM, and bidi override characters."""
    return _UNTRUSTED_CONTROL_RE.sub("", value)


def spotlight_untrusted_text(value: str, *, nonce: str | None = None) -> str:
    """Sanitize untrusted text, escape angle brackets, and wrap in explicit delimiters."""
    cleaned = sanitize_untrusted_text(value).replace("<", "&lt;").replace(">", "&gt;")
    if nonce is not None:
        return f"<<UNTRUSTED:{nonce}>>{cleaned}<</UNTRUSTED:{nonce}>>"
    return f"<untrusted_source>{cleaned}</untrusted_source>"


def compute_refund_approval_hash(order_id: str, amount: Decimal, currency: str, reason: str) -> str:
    """Compute deterministic SHA-256 hex digest binding HITL T3 refund approval arguments."""
    payload = {
        "amount": f"{amount:.2f}",
        "currency": currency,
        "order_id": order_id,
        "reason": reason,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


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

    @field_validator("price")
    @classmethod
    def check_price(cls, v: Decimal) -> Decimal:
        return _validate_finite_decimal(v)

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
    sms_opt_in: bool = False
    timezone: str | None = Field(default=None, max_length=64)
    hipaa_covered: bool = False
    created_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("email must be a valid email address")
        return v

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if not _E164_PHONE_RE.fullmatch(v):
            raise ValueError("phone must match E.164 format (+[1-9] followed by 6-14 digits)")
        return v


class OrderLineItem(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_id: str = Field(..., min_length=1, max_length=64)
    product_id: str = Field(..., min_length=1, max_length=64)
    sku: str = Field(..., min_length=1, max_length=100)
    title: str = Field(..., min_length=1, max_length=255)
    quantity: int = Field(..., ge=1)
    unit_price: Decimal = Field(..., ge=Decimal("0.00"))

    @field_validator("unit_price")
    @classmethod
    def check_unit_price(cls, v: Decimal) -> Decimal:
        return _validate_finite_decimal(v)


class Order(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_number: str = Field(..., min_length=1, max_length=64)
    customer_id: str = Field(..., min_length=1, max_length=64)
    financial_status: FinancialStatus = Field(default=FinancialStatus.PENDING)
    fulfillment_status: FulfillmentStatus = Field(default=FulfillmentStatus.UNFULFILLED)
    currency: str = Field(default="USD")
    subtotal_price: Decimal = Field(..., ge=Decimal("0.00"))
    tax_amount: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    shipping_amount: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    total_price: Decimal = Field(..., ge=Decimal("0.00"))
    line_items: list[OrderLineItem] = Field(default_factory=list)
    notes: str | None = None
    extra_metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("subtotal_price", "tax_amount", "shipping_amount", "discount_amount", "total_price")
    @classmethod
    def check_amounts(cls, v: Decimal) -> Decimal:
        return _validate_finite_decimal(v)

    @field_validator("currency")
    @classmethod
    def check_currency(cls, v: str) -> str:
        return _validate_currency(v)

    @model_validator(mode="after")
    def validate_order(self) -> "Order":
        # Check line_items order_id matches parent order id
        if self.line_items and not all(li.order_id == self.id for li in self.line_items):
            raise ValueError("All line_items must have order_id matching the parent order id")
        # Check total_price calculation
        expected = self.subtotal_price + self.tax_amount + self.shipping_amount - self.discount_amount
        if self.total_price != expected:
            raise ValueError(f"total_price must equal subtotal_price + tax_amount + shipping_amount - discount_amount (got {self.total_price}, expected {expected})")
        return self


_TRACKING_BLOCKED_NETS = (
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("fe80::/10"),
    ipaddress.ip_network("fd00:ec2::254/128"),
    ipaddress.ip_network("100.100.100.200/32"),
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("::/128"),
)


def _check_tracking_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> None:
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        _check_tracking_ip(ip.ipv4_mapped)
        return
    if (
        ip.is_link_local
        or ip.is_private
        or ip.is_loopback
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
        or getattr(ip, "is_site_local", False)
        or any(ip.version == net.version and ip in net for net in _TRACKING_BLOCKED_NETS)
    ):
        raise ValueError("tracking_url link-local, private, loopback, or metadata IP is forbidden")


class Fulfillment(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_id: str = Field(..., min_length=1, max_length=64)
    status: FulfillmentDeliveryStatus = Field(default=FulfillmentDeliveryStatus.SUCCESS)
    tracking_company: str | None = Field(default=None, max_length=100)
    tracking_number: str | None = Field(default=None, max_length=120)
    tracking_url: str | None = Field(default=None, max_length=500)
    location_id: str | None = Field(default=None, max_length=64)
    fulfilled_at: AwareDatetime = Field(default_factory=utc_now)

    @field_validator("tracking_url")
    @classmethod
    def check_tracking_url(cls, v: str | None) -> str | None:
        if v is None:
            return None
        stripped = v.strip()
        lowered = stripped.lower()
        if lowered.startswith(("javascript:", "data:")):
            raise ValueError("tracking_url scheme is forbidden")
        parsed = urlparse(stripped)
        if parsed.scheme.lower() not in {"http", "https"}:
            raise ValueError("tracking_url must use http:// or https://")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("tracking_url must not contain userinfo")
        host = (parsed.hostname or "").strip().lower().rstrip(".")
        if not host:
            raise ValueError("tracking_url must include a valid hostname")
        if host in {"metadata.google.internal", "metadata.goog", "169.254.169.254"} or host.endswith(".internal"):
            raise ValueError("tracking_url metadata or internal host is forbidden")
        try:
            ip = ipaddress.ip_address(host)
        except ValueError:
            ip = None
        if ip is not None:
            _check_tracking_ip(ip)
        else:
            parts = host.split(".")
            has_leading_zero_ipv4 = (
                len(parts) == 4
                and all(p.isdigit() for p in parts)
                and any(len(p) > 1 and p.startswith("0") for p in parts)
            )
            if host.isdigit() or has_leading_zero_ipv4:
                raise ValueError("tracking_url non-canonical IP host is forbidden")
            try:
                socket.inet_aton(host)
            except OSError:
                pass
            else:
                raise ValueError("tracking_url non-canonical IP host is forbidden")
        return stripped


class RefundRequest(CanonicalModel):
    id: str = Field(..., min_length=1, max_length=64)
    order_id: str = Field(..., min_length=1, max_length=64)
    amount: Decimal = Field(..., gt=Decimal("0.00"))
    currency: str = Field(default="USD")
    reason: str = Field(..., min_length=1, max_length=500)
    status: RefundStatus = Field(default=RefundStatus.REQUESTED)
    requested_at: AwareDatetime = Field(default_factory=utc_now)
    idempotency_key: str | None = Field(default=None, max_length=128)
    hitl_tier: Literal["T3"] = "T3"
    approval_required: bool = True
    default_on_expiry: Literal["deny"] = "deny"
    approval_id: str | None = Field(default=None, max_length=128)
    approved_args_hash: str | None = Field(default=None, max_length=64)

    @field_validator("amount")
    @classmethod
    def check_amount(cls, v: Decimal) -> Decimal:
        return _validate_finite_decimal(v)

    @field_validator("currency")
    @classmethod
    def check_currency(cls, v: str) -> str:
        return _validate_currency(v)


class OrderFulfilledPayload(CanonicalModel):
    order: Order
    fulfillment: Fulfillment | None = None


class OrderRefundedPayload(CanonicalModel):
    order: Order | None = None
    refund: RefundRequest


class JobCompletedPayload(CanonicalModel):
    job_id: str = Field(..., min_length=1, max_length=128)
    order_id: str | None = None
    customer_id: str | None = None
    fulfillment_id: str | None = None
    location_id: str | None = None
    status: Literal["completed", "failed", "cancelled"] = "completed"
    review_eligible: bool = False
    completed_at: AwareDatetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


_EVENT_PAYLOAD_MODELS: dict[PlatformEventType, type[CanonicalModel]] = {
    PlatformEventType.PRODUCT_CREATED: Product,
    PlatformEventType.PRODUCT_UPDATED: Product,
    PlatformEventType.CUSTOMER_CREATED: Customer,
    PlatformEventType.ORDER_CREATED: Order,
    PlatformEventType.ORDER_PAID: Order,
    PlatformEventType.ORDER_FULFILLED: OrderFulfilledPayload,
    PlatformEventType.ORDER_REFUNDED: OrderRefundedPayload,
    PlatformEventType.JOB_COMPLETED: JobCompletedPayload,
}


def validate_event_payload(event_type: PlatformEventType, payload: dict[str, Any]) -> dict[str, Any]:
    """Validate an event payload against its canonical typed schema."""
    model_cls = _EVENT_PAYLOAD_MODELS[event_type]
    validated = model_cls.model_validate(payload)
    return validated.model_dump(mode="json")


class CanonicalPlatformEvent(CanonicalModel):
    event_id: str = Field(..., min_length=1, max_length=128)
    event_type: PlatformEventType
    shopify_topic: str = Field(..., min_length=1, max_length=64)
    shop_domain: str = Field(..., min_length=1, max_length=255)
    idempotency_key: str = Field(..., min_length=1, max_length=128)
    traceparent: str = Field(..., min_length=1, max_length=128)
    schema_version: str = Field(default="1.0.0", pattern=r"^\d+\.\d+\.\d+$")
    api_version: str = Field(default="2026-10", pattern=r"^\d{4}-\d{2}$")
    occurred_at: AwareDatetime = Field(default_factory=utc_now)
    taint_level: Literal["trusted_internal", "untrusted_external"] = Field(default="untrusted_external")
    tainted_fields: list[str] = Field(default_factory=list)
    payload: dict[str, Any]

    @model_validator(mode="after")
    def validate_canonical_event(self) -> "CanonicalPlatformEvent":
        # Verify shopify_topic matches canonical mapping
        if self.event_type not in CANONICAL_TO_SHOPIFY_TOPIC:
            raise ValueError(f"Unknown event_type: {self.event_type}")
        if self.shopify_topic != CANONICAL_TO_SHOPIFY_TOPIC[self.event_type]:
            raise ValueError(f"shopify_topic must be {CANONICAL_TO_SHOPIFY_TOPIC[self.event_type]} for event_type {self.event_type}, got {self.shopify_topic}")
        # Validate W3C traceparent format: 00-{trace_id}-{span_id}-{flags}
        # trace_id and span_id must be non-zero (hex)
        match = re.fullmatch(r"00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}", self.traceparent)
        if not match:
            raise ValueError(
                f"traceparent must match W3C format 00-<32-hex>-<16-hex>-<2-hex>, got {self.traceparent}"
            )
        trace_id, span_id = match.group(1), match.group(2)
        if trace_id == "00000000000000000000000000000000" or span_id == "0000000000000000":
            raise ValueError("trace_id and span_id must be non-zero")
        if self.payload:
            detected: list[str] = []
            for key in ("notes", "reason", "full_name", "tags", "title", "description", "extra_metadata"):
                if self.payload.get(key) not in (None, "", [], {}):
                    detected.append(key)
            top_line_items = self.payload.get("line_items")
            if isinstance(top_line_items, list) and any(
                isinstance(item, dict) and item.get("title") not in (None, "")
                for item in top_line_items
            ):
                detected.append("line_items.title")
            order_obj = self.payload.get("order")
            if isinstance(order_obj, dict):
                if order_obj.get("notes") not in (None, ""):
                    detected.append("order.notes")
                if isinstance(order_obj.get("extra_metadata"), dict) and order_obj.get("extra_metadata"):
                    detected.append("order.extra_metadata")
                order_line_items = order_obj.get("line_items")
                if isinstance(order_line_items, list) and any(
                    isinstance(item, dict) and item.get("title") not in (None, "")
                    for item in order_line_items
                ):
                    detected.append("order.line_items.title")
            refund_obj = self.payload.get("refund")
            if isinstance(refund_obj, dict) and refund_obj.get("reason") not in (None, ""):
                detected.append("refund.reason")
            fulfillment_obj = self.payload.get("fulfillment")
            if isinstance(fulfillment_obj, dict):
                if fulfillment_obj.get("tracking_company") not in (None, ""):
                    detected.append("fulfillment.tracking_company")
                if fulfillment_obj.get("tracking_number") not in (None, ""):
                    detected.append("fulfillment.tracking_number")
            self.tainted_fields = list(dict.fromkeys([*self.tainted_fields, *detected]))
        return self


# ---------------------------------------------------------------------------
# SQLAlchemy 2.0 Portable ORM Tables (SQLite + PostgreSQL 16)
# ---------------------------------------------------------------------------


NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

JSONB_TYPE = JSON().with_variant(postgresql.JSONB(astext_type=Text()), "postgresql")


class PlatformBase(DeclarativeBase):
    """Declarative base for canonical Business Platform relational tables."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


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
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class CustomerORM(PlatformBase):
    __tablename__ = "customers"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    tags: Mapped[list[str]] = mapped_column(JSONB_TYPE, nullable=False, default=list)
    sms_opt_in: Mapped[bool] = mapped_column(nullable=False, default=False)
    timezone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    hipaa_covered: Mapped[bool] = mapped_column(nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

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
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    extra_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB_TYPE, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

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
    tracking_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    fulfilled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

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
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True, unique=True)
    approval_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    approved_args_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    order: Mapped[OrderORM] = relationship(back_populates="refund_requests")


__all__ = [
    "CANONICAL_TO_SHOPIFY_TOPIC",
    "CURRENCY_MINOR_EXPONENTS",
    "JSONB_TYPE",
    "NAMING_CONVENTION",
    "SHOPIFY_TO_CANONICAL_TOPIC",
    "CanonicalPlatformEvent",
    "Customer",
    "CustomerORM",
    "FinancialStatus",
    "Fulfillment",
    "FulfillmentDeliveryStatus",
    "FulfillmentORM",
    "FulfillmentStatus",
    "JobCompletedPayload",
    "Order",
    "OrderFulfilledPayload",
    "OrderLineItem",
    "OrderLineItemORM",
    "OrderORM",
    "OrderRefundedPayload",
    "PlatformBase",
    "PlatformEventType",
    "Product",
    "ProductORM",
    "RefundRequest",
    "RefundRequestORM",
    "RefundStatus",
    "compute_refund_approval_hash",
    "decimal_to_minor_units",
    "minor_units_to_decimal",
    "sanitize_untrusted_text",
    "spotlight_untrusted_text",
    "validate_event_payload",
]
