"""Shopify-to-Canonical webhook normalizer and HMAC parity helpers (Decision #2)."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
from collections.abc import Mapping, MutableMapping, Sequence
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Literal

from pydantic import ValidationError

from .business_platform import (
    CANONICAL_TO_SHOPIFY_TOPIC,
    SHOPIFY_TO_CANONICAL_TOPIC,
    CanonicalPlatformEvent,
    Customer,
    FinancialStatus,
    Fulfillment,
    FulfillmentDeliveryStatus,
    FulfillmentStatus,
    Order,
    OrderLineItem,
    PlatformEventType,
    Product,
    RefundRequest,
    RefundStatus,
    sanitize_untrusted_text,
    utc_now,
    validate_event_payload,
)

W3C_TRACEPARENT_RE = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}$")
API_VERSION_RE = re.compile(r"^\d{4}-\d{2}$")
_ZERO_TRACE = "0" * 32
_ZERO_SPAN = "0" * 16


class WebhookNormalizationError(ValueError):
    """Typed error raised when inbound Shopify/simulator webhook verification or normalization fails."""

    def __init__(self, message: str, code: str) -> None:
        super().__init__(message)
        self.code = code


def sign_shopify_payload(raw_body: bytes, secret: str) -> str:
    """Compute Shopify-compatible Base64-encoded HMAC-SHA256 webhook signature."""
    if not secret or not secret.strip():
        raise ValueError("Shopify webhook secret must be a non-empty string")
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).digest()
    return base64.b64encode(digest).decode("ascii")


def verify_shopify_hmac(raw_body: bytes, secret: str | Sequence[str], header_sig: str) -> bool:
    """Verify X-Shopify-Hmac-Sha256 header against raw request bytes across one or more secrets."""
    if not header_sig or not header_sig.isascii():
        return False
    candidates = [secret] if isinstance(secret, str) else list(secret)
    active_secrets = [s for s in candidates if isinstance(s, str) and s.strip()]
    if not active_secrets:
        return False
    matched = False
    for active in active_secrets:
        expected = sign_shopify_payload(raw_body, active)
        if hmac.compare_digest(expected, header_sig):
            matched = True
    return matched


def _sanitize_value(value: Any) -> Any:
    if isinstance(value, str):
        return sanitize_untrusted_text(value)
    if isinstance(value, list):
        return [_sanitize_value(item) for item in value]
    if isinstance(value, dict):
        return {k: _sanitize_value(v) for k, v in value.items()}
    return value


def _is_valid_traceparent(value: str | None) -> bool:
    if not value:
        return False
    match = W3C_TRACEPARENT_RE.fullmatch(value.strip())
    if not match:
        return False
    return match.group(1) != _ZERO_TRACE and match.group(2) != _ZERO_SPAN


def _deterministic_traceparent(seed: str) -> str:
    trace_id = hashlib.sha256(f"shopify:trace:{seed}".encode("utf-8")).hexdigest()[:32]
    span_id = hashlib.sha256(f"shopify:span:{seed}".encode("utf-8")).hexdigest()[:16]
    if trace_id == _ZERO_TRACE:
        trace_id = "1" * 32
    if span_id == _ZERO_SPAN:
        span_id = "1" * 16
    return f"00-{trace_id}-{span_id}-01"


def _to_decimal(value: Any, default: str = "0.00") -> Decimal:
    raw = default if value is None or value == "" else str(value)
    try:
        return Decimal(raw).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as exc:
        raise WebhookNormalizationError(f"Invalid decimal value: {value!r}", "invalid_message") from exc


def _parse_iso_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str) and value.strip():
        text = value.strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(text)
            return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
        except ValueError as exc:
            raise WebhookNormalizationError(f"Invalid ISO datetime: {value!r}", "invalid_message") from exc
    return utc_now()


def _parse_tags(raw_tags: Any) -> list[str]:
    if isinstance(raw_tags, list):
        return [str(t).strip() for t in raw_tags if str(t).strip()]
    if isinstance(raw_tags, str):
        return [t.strip() for t in raw_tags.split(",") if t.strip()]
    return []


def _extract_shipping_amount(data: dict[str, Any]) -> Decimal:
    if "shipping_amount" in data:
        return _to_decimal(data.get("shipping_amount"))
    price_set = data.get("total_shipping_price_set")
    if isinstance(price_set, dict):
        shop_money = price_set.get("shop_money")
        if isinstance(shop_money, dict) and shop_money.get("amount") is not None:
            return _to_decimal(shop_money["amount"])
    shipping_lines = data.get("shipping_lines")
    if isinstance(shipping_lines, list) and shipping_lines:
        return sum((_to_decimal(line.get("price")) for line in shipping_lines if isinstance(line, dict)), Decimal("0.00"))
    return Decimal("0.00")


def _normalize_product(data: dict[str, Any]) -> dict[str, Any]:
    variants = data.get("variants") if isinstance(data.get("variants"), list) else []
    first_variant = variants[0] if variants and isinstance(variants[0], dict) else {}
    prod_id = str(data.get("id", "")).strip()
    sku = str(data.get("sku") or first_variant.get("sku") or data.get("handle") or f"SKU-{prod_id}").strip()
    price = _to_decimal(data.get("price") if data.get("price") is not None else first_variant.get("price", "0.00"))
    inventory = data.get("inventory_quantity")
    if inventory is None:
        inventory = first_variant.get("inventory_quantity", 0)
    status = str(data.get("status", "active")).lower()
    active = data["active"] if isinstance(data.get("active"), bool) else (status == "active")
    description = data.get("description") if data.get("description") is not None else data.get("body_html")
    product = Product(
        id=prod_id,
        sku=sku,
        title=sanitize_untrusted_text(str(data.get("title", "")).strip()),
        description=sanitize_untrusted_text(str(description)) if description is not None else None,
        price=price,
        currency=str(data.get("currency") or "USD").upper(),
        inventory_quantity=max(int(inventory or 0), 0),
        active=active,
        created_at=_parse_iso_datetime(data.get("created_at")),
    )
    return product.model_dump(mode="json")


def _normalize_customer(data: dict[str, Any]) -> dict[str, Any]:
    full_name = str(data.get("full_name") or "").strip()
    if not full_name:
        first = str(data.get("first_name") or "").strip()
        last = str(data.get("last_name") or "").strip()
        full_name = f"{first} {last}".strip() or str(data.get("email") or "").split("@")[0]
    sms_consent = data.get("sms_marketing_consent")
    if isinstance(data.get("sms_opt_in"), bool):
        sms_opt_in = data["sms_opt_in"]
    elif isinstance(sms_consent, dict):
        sms_opt_in = str(sms_consent.get("state", "")).lower() == "subscribed"
    else:
        sms_opt_in = False
    customer = Customer(
        id=str(data.get("id", "")).strip(),
        email=str(data.get("email", "")).strip(),
        full_name=sanitize_untrusted_text(full_name),
        phone=data.get("phone"),
        tags=[sanitize_untrusted_text(t) for t in _parse_tags(data.get("tags"))],
        sms_opt_in=sms_opt_in,
        timezone=data.get("timezone"),
        hipaa_covered=bool(data.get("hipaa_covered", False)),
        created_at=_parse_iso_datetime(data.get("created_at")),
    )
    return customer.model_dump(mode="json")


def _normalize_order_model(
    data: dict[str, Any],
    *,
    default_financial_status: FinancialStatus | None = None,
    default_fulfillment_status: FulfillmentStatus | None = None,
) -> Order:
    order_id = str(data.get("id", "")).strip()
    order_number = str(data.get("order_number") or data.get("name") or "").strip()
    if order_number and not order_number.startswith("#") and data.get("name"):
        order_number = str(data["name"]).strip()
    elif order_number and not order_number.startswith("#"):
        order_number = f"#{order_number}"

    customer_obj = data.get("customer") if isinstance(data.get("customer"), dict) else {}
    customer_id = str(data.get("customer_id") or customer_obj.get("id") or "").strip()

    raw_fin = data.get("financial_status")
    fin_status = (
        FinancialStatus(str(raw_fin).lower())
        if raw_fin
        else (default_financial_status or FinancialStatus.PENDING)
    )
    raw_ful = data.get("fulfillment_status")
    ful_status = (
        FulfillmentStatus(str(raw_ful).lower())
        if raw_ful
        else (default_fulfillment_status or FulfillmentStatus.UNFULFILLED)
    )

    currency = str(data.get("currency") or "USD").upper()
    subtotal = _to_decimal(data.get("subtotal_price", "0.00"))
    tax = _to_decimal(data.get("tax_amount") if data.get("tax_amount") is not None else data.get("total_tax", "0.00"))
    shipping = _extract_shipping_amount(data)
    discount = _to_decimal(
        data.get("discount_amount") if data.get("discount_amount") is not None else data.get("total_discounts", "0.00")
    )
    raw_total = data.get("total_price")
    total = _to_decimal(raw_total) if raw_total is not None else (subtotal + tax + shipping - discount)

    # Shopify's subtotal_price is already post-discount in Admin webhooks when total_discounts > 0;
    # align discount_amount only when total == subtotal + tax + shipping - discount.
    if subtotal + tax + shipping - discount != total and subtotal + tax + shipping == total:
        discount = Decimal("0.00")

    items: list[OrderLineItem] = []
    for raw_item in data.get("line_items") or []:
        if not isinstance(raw_item, dict):
            continue
        item_id = str(raw_item.get("id", "")).strip()
        prod_id = str(raw_item.get("product_id") or item_id).strip()
        sku = str(raw_item.get("sku") or f"SKU-{prod_id}").strip()
        unit_price = _to_decimal(
            raw_item.get("unit_price") if raw_item.get("unit_price") is not None else raw_item.get("price", "0.00")
        )
        items.append(
            OrderLineItem(
                id=item_id,
                order_id=order_id,
                product_id=prod_id,
                sku=sku,
                title=sanitize_untrusted_text(str(raw_item.get("title", "")).strip()),
                quantity=int(raw_item.get("quantity", 1)),
                unit_price=unit_price,
            )
        )

    raw_notes = data.get("notes") if data.get("notes") is not None else data.get("note")
    return Order(
        id=order_id,
        order_number=order_number,
        customer_id=customer_id,
        financial_status=fin_status,
        fulfillment_status=ful_status,
        currency=currency,
        subtotal_price=subtotal,
        tax_amount=tax,
        shipping_amount=shipping,
        discount_amount=discount,
        total_price=total,
        line_items=items,
        notes=sanitize_untrusted_text(str(raw_notes)) if raw_notes is not None else None,
        extra_metadata=_sanitize_value(dict(data.get("extra_metadata") or {})),
        created_at=_parse_iso_datetime(data.get("created_at")),
    )


def _normalize_order_fulfilled(data: dict[str, Any]) -> dict[str, Any]:
    order = _normalize_order_model(data, default_fulfillment_status=FulfillmentStatus.FULFILLED)
    fulfillments = data.get("fulfillments") if isinstance(data.get("fulfillments"), list) else []
    latest = fulfillments[-1] if fulfillments and isinstance(fulfillments[-1], dict) else None
    result: dict[str, Any] = {"order": order.model_dump(mode="json")}
    if latest is not None:
        raw_company = latest.get("tracking_company")
        raw_number = latest.get("tracking_number")
        fulfillment = Fulfillment(
            id=str(latest.get("id", "")).strip(),
            order_id=order.id,
            status=FulfillmentDeliveryStatus(str(latest.get("status") or "success").lower()),
            tracking_company=sanitize_untrusted_text(str(raw_company)) if raw_company is not None else None,
            tracking_number=sanitize_untrusted_text(str(raw_number)) if raw_number is not None else None,
            tracking_url=latest.get("tracking_url"),
            location_id=str(latest["location_id"]) if latest.get("location_id") is not None else None,
            fulfilled_at=_parse_iso_datetime(latest.get("created_at") or latest.get("fulfilled_at")),
        )
        result["fulfillment"] = fulfillment.model_dump(mode="json")
    return result


def _normalize_refund(data: dict[str, Any]) -> dict[str, Any]:
    transactions = data.get("transactions") if isinstance(data.get("transactions"), list) else []
    first_tx = transactions[0] if transactions and isinstance(transactions[0], dict) else {}
    raw_amount = data.get("amount") if data.get("amount") is not None else first_tx.get("amount")
    raw_currency = data.get("currency") or first_tx.get("currency") or "USD"
    order_id = str(data.get("order_id") or (data.get("order") or {}).get("id") or "").strip()
    reason = sanitize_untrusted_text(str(data.get("reason") or data.get("note") or "Customer refund request").strip())
    raw_status = str(data.get("status") or "refunded").lower()
    refund = RefundRequest(
        id=str(data.get("id", "")).strip(),
        order_id=order_id,
        amount=_to_decimal(raw_amount),
        currency=str(raw_currency).upper(),
        reason=reason,
        status=RefundStatus(raw_status),
        requested_at=_parse_iso_datetime(data.get("created_at") or data.get("requested_at")),
    )
    result: dict[str, Any] = {"refund": refund.model_dump(mode="json")}
    if isinstance(data.get("order"), dict):
        order = _normalize_order_model(data["order"], default_financial_status=FinancialStatus.REFUNDED)
        result["order"] = order.model_dump(mode="json")
    return result


def _normalize_job_completed(data: dict[str, Any]) -> dict[str, Any]:
    if not data:
        raise WebhookNormalizationError("jobs/completed payload cannot be empty", "invalid_message")
    sanitized = _sanitize_value(dict(data))
    return validate_event_payload(PlatformEventType.JOB_COMPLETED, sanitized)


def normalize_shopify_webhook(
    headers: Mapping[str, str],
    raw_body: bytes,
    secret: str | Sequence[str],
    *,
    require_parity_headers: bool = False,
    max_age_seconds: int | None = None,
    future_skew_seconds: int = 60,
    now: datetime | None = None,
) -> CanonicalPlatformEvent:
    """Verify HMAC-SHA256 and normalize either simulator or live Shopify webhook bytes into CanonicalPlatformEvent."""
    hdrs = {k.lower(): v for k, v in headers.items()}

    sig = hdrs.get("x-shopify-hmac-sha256", "")
    if not verify_shopify_hmac(raw_body, secret, sig):
        raise WebhookNormalizationError("Invalid or missing X-Shopify-Hmac-Sha256 signature", "invalid_signature")

    topic = hdrs.get("x-shopify-topic", "").strip()
    if not topic:
        raise WebhookNormalizationError("Missing X-Shopify-Topic header", "missing_header")
    if topic not in SHOPIFY_TO_CANONICAL_TOPIC:
        raise WebhookNormalizationError(f"Unsupported X-Shopify-Topic: {topic!r}", "unsupported_topic")

    shop_domain = hdrs.get("x-shopify-shop-domain", "").strip()
    if not shop_domain:
        raise WebhookNormalizationError("Missing X-Shopify-Shop-Domain header", "missing_header")

    raw_api_version = hdrs.get("x-shopify-api-version", "").strip()
    if require_parity_headers and not raw_api_version:
        raise WebhookNormalizationError("Missing X-Shopify-API-Version header", "missing_header")
    api_version = raw_api_version or "2026-10"
    if not API_VERSION_RE.fullmatch(api_version):
        raise WebhookNormalizationError(f"Invalid X-Shopify-API-Version: {api_version!r}", "invalid_message")

    webhook_id = hdrs.get("x-shopify-webhook-id", "").strip()
    if require_parity_headers and not webhook_id:
        raise WebhookNormalizationError("Missing X-Shopify-Webhook-Id header", "missing_header")

    raw_triggered_at = hdrs.get("x-shopify-triggered-at", "").strip()
    if require_parity_headers and not raw_triggered_at:
        raise WebhookNormalizationError("Missing X-Shopify-Triggered-At header", "missing_header")
    if raw_triggered_at:
        triggered_at = _parse_iso_datetime(raw_triggered_at)
        if max_age_seconds is not None:
            ref_now = now if now is not None else utc_now()
            if ref_now.tzinfo is None:
                ref_now = ref_now.replace(tzinfo=timezone.utc)
            age = (ref_now - triggered_at).total_seconds()
            skew = (triggered_at - ref_now).total_seconds()
            if age > max_age_seconds or skew > future_skew_seconds:
                raise WebhookNormalizationError(
                    f"Webhook timestamp outside allowed window (age={age:.1f}s, skew={skew:.1f}s)",
                    "stale_webhook",
                )

    try:
        parsed = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WebhookNormalizationError(f"Malformed JSON webhook body: {exc}", "invalid_message") from exc

    if not isinstance(parsed, dict):
        raise WebhookNormalizationError("Webhook JSON body must be an object", "invalid_message")

    canonical_keys = {
        "event_id",
        "event_type",
        "shopify_topic",
        "shop_domain",
        "idempotency_key",
        "traceparent",
        "payload",
    }
    if canonical_keys.issubset(parsed.keys()):
        try:
            event = CanonicalPlatformEvent.model_validate(parsed)
        except ValidationError as exc:
            raise WebhookNormalizationError(f"Invalid canonical event payload: {exc}", "invalid_message") from exc
        if event.shopify_topic != topic:
            raise WebhookNormalizationError(
                f"Header X-Shopify-Topic {topic!r} does not match body shopify_topic {event.shopify_topic!r}",
                "invalid_message",
            )
        if event.shop_domain != shop_domain:
            raise WebhookNormalizationError(
                f"Header X-Shopify-Shop-Domain {shop_domain!r} does not match body shop_domain {event.shop_domain!r}",
                "invalid_message",
            )
        sanitized_payload = _sanitize_value(event.payload)
        if sanitized_payload:
            try:
                sanitized_payload = validate_event_payload(event.event_type, sanitized_payload)
            except (ValidationError, ValueError) as exc:
                raise WebhookNormalizationError(
                    f"Invalid {event.event_type.value} payload: {exc}", "invalid_message"
                ) from exc
        return CanonicalPlatformEvent(
            schema_version=event.schema_version,
            api_version=raw_api_version or event.api_version,
            event_id=event.event_id,
            event_type=event.event_type,
            shopify_topic=event.shopify_topic,
            shop_domain=event.shop_domain,
            idempotency_key=event.idempotency_key,
            traceparent=event.traceparent,
            occurred_at=event.occurred_at,
            taint_level="untrusted_external",
            tainted_fields=list(event.tainted_fields),
            payload=sanitized_payload,
        )

    event_type = SHOPIFY_TO_CANONICAL_TOPIC[topic]
    try:
        if event_type in (PlatformEventType.PRODUCT_CREATED, PlatformEventType.PRODUCT_UPDATED):
            payload = _normalize_product(parsed)
        elif event_type is PlatformEventType.CUSTOMER_CREATED:
            payload = _normalize_customer(parsed)
        elif event_type is PlatformEventType.ORDER_CREATED:
            payload = _normalize_order_model(parsed).model_dump(mode="json")
        elif event_type is PlatformEventType.ORDER_PAID:
            payload = _normalize_order_model(parsed, default_financial_status=FinancialStatus.PAID).model_dump(
                mode="json"
            )
        elif event_type is PlatformEventType.ORDER_FULFILLED:
            payload = _normalize_order_fulfilled(parsed)
        elif event_type is PlatformEventType.ORDER_REFUNDED:
            payload = _normalize_refund(parsed)
        elif event_type is PlatformEventType.JOB_COMPLETED:
            payload = _normalize_job_completed(parsed)
        else:
            raise WebhookNormalizationError(f"Unsupported event_type: {event_type}", "unsupported_topic")
    except (ValidationError, ValueError) as exc:
        if isinstance(exc, WebhookNormalizationError):
            raise
        raise WebhookNormalizationError(f"Failed to normalize {topic} payload: {exc}", "invalid_message") from exc

    body_digest = hashlib.sha256(f"{topic}:{shop_domain}:".encode("utf-8") + raw_body).hexdigest()
    idempotency_key = hdrs.get("x-idempotency-key", "").strip() or (
        f"shopify_{webhook_id}" if webhook_id else f"shopify_{body_digest[:24]}"
    )
    event_id = hdrs.get("x-event-id", "").strip() or f"evt_{hashlib.sha256(idempotency_key.encode('utf-8')).hexdigest()[:24]}"

    incoming_tp = hdrs.get("traceparent", "").strip()
    traceparent = incoming_tp if _is_valid_traceparent(incoming_tp) else _deterministic_traceparent(idempotency_key)
    occurred_at = _parse_iso_datetime(parsed.get("updated_at") or parsed.get("created_at"))

    return CanonicalPlatformEvent(
        schema_version="1.0.0",
        api_version=api_version,
        event_id=event_id,
        event_type=event_type,
        shopify_topic=CANONICAL_TO_SHOPIFY_TOPIC[event_type],
        shop_domain=shop_domain,
        idempotency_key=idempotency_key,
        traceparent=traceparent,
        occurred_at=occurred_at,
        taint_level="untrusted_external",
        payload=payload,
    )


def check_webhook_idempotency(
    store: MutableMapping[str, str],
    event: CanonicalPlatformEvent,
    raw_body: bytes,
) -> Literal["accepted", "duplicate"]:
    """Track webhook idempotency keys against raw-body SHA-256 digests and reject conflicting payloads."""
    digest = hashlib.sha256(raw_body).hexdigest()
    existing = store.get(event.idempotency_key)
    if existing is None:
        store[event.idempotency_key] = digest
        return "accepted"
    if existing != digest:
        raise WebhookNormalizationError(
            f"Idempotency key {event.idempotency_key!r} already seen with a different payload digest",
            "duplicate_conflict",
        )
    return "duplicate"


__all__ = [
    "API_VERSION_RE",
    "W3C_TRACEPARENT_RE",
    "WebhookNormalizationError",
    "check_webhook_idempotency",
    "normalize_shopify_webhook",
    "sign_shopify_payload",
    "verify_shopify_hmac",
]
