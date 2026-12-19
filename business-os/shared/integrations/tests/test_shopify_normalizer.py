"""Tier 1 unit tests for Shopify-to-Canonical webhook normalizer and HMAC verification."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json

import pytest

from integrations.schemas.business_platform import (
    CanonicalPlatformEvent,
    FinancialStatus,
    FulfillmentStatus,
    PlatformEventType,
    RefundStatus,
)
from integrations.schemas.shopify_normalizer import (
    WebhookNormalizationError,
    check_webhook_idempotency,
    normalize_shopify_webhook,
    sign_shopify_payload,
    verify_shopify_hmac,
)

pytestmark = pytest.mark.tier1

TEST_SECRET = "shpss_unit_secret_current"
PREV_SECRET = "shpss_unit_secret_previous"
RETIRED_SECRET = "shpss_unit_secret_retired"
TEST_SHOP = "demo-brand.myshopify.com"


def _signed_headers(
    raw_body: bytes,
    *,
    topic: str,
    secret: str = TEST_SECRET,
    shop_domain: str = TEST_SHOP,
    webhook_id: str = "wh_001",
    api_version: str = "2026-10",
    triggered_at: str = "2026-12-17T12:00:00Z",
    extra: dict[str, str] | None = None,
) -> dict[str, str]:
    headers = {
        "X-Shopify-Topic": topic,
        "X-Shopify-Shop-Domain": shop_domain,
        "X-Shopify-Hmac-Sha256": sign_shopify_payload(raw_body, secret),
        "X-Shopify-Webhook-Id": webhook_id,
        "X-Shopify-API-Version": api_version,
        "X-Shopify-Triggered-At": triggered_at,
    }
    if extra:
        headers.update(extra)
    return headers


class TestFailClosedHmacAndRotation:
    def test_sign_rejects_empty_or_whitespace_secret(self) -> None:
        for bad_secret in ("", "   ", "\t\n"):
            with pytest.raises(ValueError, match="non-empty"):
                sign_shopify_payload(b"{}", bad_secret)

    def test_verify_fail_closed_tamper_and_dual_secret_rotation(self) -> None:
        raw = b'{"id":1001,"total_price":"48.00"}'
        sig_current = sign_shopify_payload(raw, TEST_SECRET)
        sig_prev = sign_shopify_payload(raw, PREV_SECRET)
        sig_retired = sign_shopify_payload(raw, RETIRED_SECRET)

        assert verify_shopify_hmac(raw, "", sig_current) is False
        assert verify_shopify_hmac(raw, ["", "  "], sig_current) is False
        assert verify_shopify_hmac(raw, TEST_SECRET, "") is False

        # Tamper rejection: trailing space & pretty-printed JSON
        assert verify_shopify_hmac(raw + b" ", TEST_SECRET, sig_current) is False
        pretty = json.dumps(json.loads(raw), indent=2).encode("utf-8")
        assert verify_shopify_hmac(pretty, TEST_SECRET, sig_current) is False

        # Dual-secret rotation accepts current and previous, rejects retired
        rotated = [TEST_SECRET, PREV_SECRET]
        assert verify_shopify_hmac(raw, rotated, sig_current) is True
        assert verify_shopify_hmac(raw, rotated, sig_prev) is True
        assert verify_shopify_hmac(raw, rotated, sig_retired) is False

    def test_verify_and_normalize_reject_non_ascii_hmac_without_type_error(self) -> None:
        assert verify_shopify_hmac(b"{}", "secret", "héllo") is False

        raw = json.dumps(
            {
                "id": "prod_non_ascii_sig",
                "sku": "SKU-NA",
                "title": "Tee",
                "price": "25.00",
                "created_at": "2026-12-17T12:00:00Z",
            }
        ).encode("utf-8")
        hdrs = _signed_headers(raw, topic="products/create", webhook_id="wh_non_ascii_sig")
        hdrs["X-Shopify-Hmac-Sha256"] = "héllo"
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(hdrs, raw, TEST_SECRET)
        assert exc_info.value.code == "invalid_signature"


class TestHeaderValidationMatrix:
    def test_header_errors_and_staleness_window(self) -> None:
        raw = json.dumps(
            {
                "id": "prod_1",
                "sku": "SKU-1",
                "title": "Tee",
                "price": "25.00",
                "created_at": "2026-12-17T12:00:00Z",
            }
        ).encode("utf-8")
        ref_now = datetime(2026, 12, 17, 12, 5, 0, tzinfo=timezone.utc)

        # Missing HMAC
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(
                {"X-Shopify-Topic": "products/create", "X-Shopify-Shop-Domain": TEST_SHOP},
                raw,
                TEST_SECRET,
            )
        assert exc_info.value.code == "invalid_signature"

        # Missing topic vs unsupported topic
        hdrs_no_topic = _signed_headers(raw, topic="products/create")
        del hdrs_no_topic["X-Shopify-Topic"]
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(hdrs_no_topic, raw, TEST_SECRET)
        assert exc_info.value.code == "missing_header"

        hdrs_bad_topic = _signed_headers(raw, topic="carts/update")
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(hdrs_bad_topic, raw, TEST_SECRET)
        assert exc_info.value.code == "unsupported_topic"

        # Missing shop domain
        hdrs_no_shop = _signed_headers(raw, topic="products/create")
        del hdrs_no_shop["X-Shopify-Shop-Domain"]
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(hdrs_no_shop, raw, TEST_SECRET)
        assert exc_info.value.code == "missing_header"

        # Missing parity headers when require_parity_headers=True
        for missing_key in (
            "X-Shopify-Webhook-Id",
            "X-Shopify-API-Version",
            "X-Shopify-Triggered-At",
        ):
            hdrs = _signed_headers(raw, topic="products/create")
            del hdrs[missing_key]
            with pytest.raises(WebhookNormalizationError) as exc_info:
                normalize_shopify_webhook(hdrs, raw, TEST_SECRET, require_parity_headers=True)
            assert exc_info.value.code == "missing_header"

        # Invalid API version
        hdrs_bad_ver = _signed_headers(raw, topic="products/create", api_version="v2026")
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(hdrs_bad_ver, raw, TEST_SECRET, require_parity_headers=True)
        assert exc_info.value.code == "invalid_message"

        # Stale (>300s) and future-skewed (>60s)
        stale_ts = (ref_now - timedelta(seconds=301)).isoformat()
        hdrs_stale = _signed_headers(raw, topic="products/create", triggered_at=stale_ts)
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(
                hdrs_stale, raw, TEST_SECRET, max_age_seconds=300, now=ref_now
            )
        assert exc_info.value.code == "stale_webhook"

        future_ts = (ref_now + timedelta(seconds=61)).isoformat()
        hdrs_future = _signed_headers(raw, topic="products/create", triggered_at=future_ts)
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(
                hdrs_future, raw, TEST_SECRET, max_age_seconds=300, now=ref_now
            )
        assert exc_info.value.code == "stale_webhook"


class TestLiveShopifyAdminPayloads:
    def test_products_create_and_update(self) -> None:
        create_body = json.dumps(
            {
                "id": 9001,
                "title": "Merino Crewneck\u200b",
                "body_html": "Soft wool\ufeff sweater",
                "status": "active",
                "created_at": "2026-12-17T10:00:00Z",
                "variants": [{"sku": "MERINO-BLK-M", "price": "120.00", "inventory_quantity": 18}],
            }
        ).encode("utf-8")
        ev_create = normalize_shopify_webhook(
            _signed_headers(create_body, topic="products/create", webhook_id="wh_p1"),
            create_body,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_create.event_type is PlatformEventType.PRODUCT_CREATED
        assert ev_create.taint_level == "untrusted_external"
        assert ev_create.payload["sku"] == "MERINO-BLK-M"
        assert ev_create.payload["title"] == "Merino Crewneck"
        assert ev_create.payload["description"] == "Soft wool sweater"
        assert "title" in ev_create.tainted_fields
        assert "description" in ev_create.tainted_fields

        update_body = json.dumps(
            {
                "id": 9001,
                "title": "Merino Crewneck v2",
                "body_html": "Updated weight",
                "status": "draft",
                "updated_at": "2026-12-17T10:05:00Z",
                "variants": [{"sku": "MERINO-BLK-M", "price": "110.00", "inventory_quantity": 12}],
            }
        ).encode("utf-8")
        ev_update = normalize_shopify_webhook(
            _signed_headers(update_body, topic="products/update", webhook_id="wh_p2"),
            update_body,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_update.event_type is PlatformEventType.PRODUCT_UPDATED
        assert ev_update.payload["active"] is False
        assert ev_update.payload["price"] == "110.00"

    def test_customers_create_live_payload(self) -> None:
        raw = json.dumps(
            {
                "id": 7001,
                "email": "vip.shopper@example.com",
                "first_name": "Amina\u202e",
                "last_name": "Tariq",
                "phone": "+14155550101",
                "tags": "vip, repeat\u200b",
                "sms_marketing_consent": {"state": "subscribed", "opt_in_level": "single_opt_in"},
                "created_at": "2026-12-17T10:10:00Z",
            }
        ).encode("utf-8")
        event = normalize_shopify_webhook(
            _signed_headers(raw, topic="customers/create", webhook_id="wh_c1"),
            raw,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert event.event_type is PlatformEventType.CUSTOMER_CREATED
        assert event.payload["full_name"] == "Amina Tariq"
        assert event.payload["sms_opt_in"] is True
        assert event.payload["tags"] == ["vip", "repeat"]
        assert "full_name" in event.tainted_fields
        assert "tags" in event.tainted_fields

    def test_orders_create_paid_and_fulfilled_live_payloads(self) -> None:
        order_payload = {
            "id": 8001,
            "name": "#1042",
            "customer": {"id": 7001},
            "financial_status": "pending",
            "fulfillment_status": None,
            "currency": "USD",
            "subtotal_price": "100.00",
            "total_tax": "8.00",
            "total_shipping_price_set": {"shop_money": {"amount": "7.00", "currency_code": "USD"}},
            "total_discounts": "0.00",
            "total_price": "115.00",
            "note": "Leave at\U000e0001 side gate",
            "line_items": [
                {
                    "id": 501,
                    "product_id": 9001,
                    "sku": "MERINO-BLK-M",
                    "title": "Merino Crewneck\u200b",
                    "quantity": 1,
                    "price": "100.00",
                }
            ],
            "created_at": "2026-12-17T10:15:00Z",
        }
        raw_created = json.dumps(order_payload).encode("utf-8")
        ev_created = normalize_shopify_webhook(
            _signed_headers(raw_created, topic="orders/create", webhook_id="wh_o1"),
            raw_created,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_created.event_type is PlatformEventType.ORDER_CREATED
        assert ev_created.payload["order_number"] == "#1042"
        assert ev_created.payload["tax_amount"] == "8.00"
        assert ev_created.payload["shipping_amount"] == "7.00"
        assert ev_created.payload["notes"] == "Leave at side gate"
        assert "notes" in ev_created.tainted_fields

        paid_payload = dict(order_payload)
        paid_payload.pop("financial_status")
        raw_paid = json.dumps(paid_payload).encode("utf-8")
        ev_paid = normalize_shopify_webhook(
            _signed_headers(raw_paid, topic="orders/paid", webhook_id="wh_o2"),
            raw_paid,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_paid.event_type is PlatformEventType.ORDER_PAID
        assert ev_paid.payload["financial_status"] == FinancialStatus.PAID.value

        fulfilled_payload = {
            **order_payload,
            "financial_status": "paid",
            "fulfillment_status": "fulfilled",
            "fulfillments": [
                {
                    "id": "ful_old",
                    "status": "cancelled",
                    "location_id": "loc_old",
                    "created_at": "2026-12-17T10:20:00Z",
                },
                {
                    "id": "ful_latest",
                    "status": "success",
                    "tracking_company": "UPS\u200b",
                    "tracking_number": "1Z999AA10123456784",
                    "tracking_url": "https://www.ups.com/track?tracknum=1Z999AA10123456784",
                    "location_id": 445566,
                    "created_at": "2026-12-17T10:30:00Z",
                },
            ],
        }
        raw_fulfilled = json.dumps(fulfilled_payload).encode("utf-8")
        ev_fulfilled = normalize_shopify_webhook(
            _signed_headers(raw_fulfilled, topic="orders/fulfilled", webhook_id="wh_o3"),
            raw_fulfilled,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_fulfilled.event_type is PlatformEventType.ORDER_FULFILLED
        assert ev_fulfilled.payload["order"]["fulfillment_status"] == FulfillmentStatus.FULFILLED.value
        assert ev_fulfilled.payload["fulfillment"]["id"] == "ful_latest"
        assert ev_fulfilled.payload["fulfillment"]["location_id"] == "445566"
        assert ev_fulfilled.payload["fulfillment"]["tracking_company"] == "UPS"
        assert "fulfillment.tracking_company" in ev_fulfilled.tainted_fields

    def test_refunds_create_and_jobs_completed_live_payloads(self) -> None:
        refund_payload = {
            "id": 6001,
            "order_id": 8001,
            "note": "Damaged\ufeff sleeve",
            "created_at": "2026-12-17T11:00:00Z",
            "transactions": [{"amount": "45.00", "currency": "USD"}],
            "order": {
                "id": 8001,
                "name": "#1042",
                "customer": {"id": 7001},
                "financial_status": "partially_refunded",
                "fulfillment_status": "fulfilled",
                "currency": "USD",
                "subtotal_price": "100.00",
                "total_tax": "8.00",
                "total_shipping_price_set": {"shop_money": {"amount": "7.00"}},
                "total_price": "115.00",
                "note": "Inspect return\u200b",
                "line_items": [],
                "created_at": "2026-12-17T10:15:00Z",
            },
        }
        raw_refund = json.dumps(refund_payload).encode("utf-8")
        ev_refund = normalize_shopify_webhook(
            _signed_headers(raw_refund, topic="refunds/create", webhook_id="wh_r1"),
            raw_refund,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_refund.event_type is PlatformEventType.ORDER_REFUNDED
        assert ev_refund.payload["refund"]["amount"] == "45.00"
        assert ev_refund.payload["refund"]["reason"] == "Damaged sleeve"
        assert ev_refund.payload["refund"]["status"] == RefundStatus.REFUNDED.value
        assert ev_refund.payload["order"]["notes"] == "Inspect return"
        assert "refund.reason" in ev_refund.tainted_fields
        assert "order.notes" in ev_refund.tainted_fields

        job_payload = {
            "job_id": "job_901",
            "order_id": "8001",
            "customer_id": "7001",
            "fulfillment_id": "ful_latest",
            "location_id": "445566",
            "status": "completed",
            "review_eligible": True,
            "completed_at": "2026-12-17T11:30:00Z",
            "metadata": {"note": "ready\u200b"},
        }
        raw_job = json.dumps(job_payload).encode("utf-8")
        ev_job = normalize_shopify_webhook(
            _signed_headers(raw_job, topic="jobs/completed", webhook_id="wh_j1"),
            raw_job,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert ev_job.event_type is PlatformEventType.JOB_COMPLETED
        assert ev_job.payload["review_eligible"] is True
        assert ev_job.payload["metadata"]["note"] == "ready"


class TestCanonicalBranchValidationAndIdempotency:
    def test_canonical_branch_rejects_malformed_order_total_price(self) -> None:
        canonical = CanonicalPlatformEvent(
            event_id="evt_bad_order",
            event_type=PlatformEventType.ORDER_CREATED,
            shopify_topic="orders/create",
            shop_domain=TEST_SHOP,
            idempotency_key="idem_bad_order",
            traceparent="00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
            occurred_at=datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc),
            payload={
                "id": "ord_bad",
                "order_number": "#9999",
                "customer_id": "cust_1",
                "financial_status": "pending",
                "fulfillment_status": "unfulfilled",
                "currency": "USD",
                "subtotal_price": "100.00",
                "tax_amount": "10.00",
                "shipping_amount": "5.00",
                "discount_amount": "0.00",
                "total_price": "999.00",
                "line_items": [],
                "created_at": "2026-12-17T12:00:00Z",
            },
        )
        raw = canonical.model_dump_json().encode("utf-8")
        with pytest.raises(WebhookNormalizationError) as exc_info:
            normalize_shopify_webhook(
                _signed_headers(raw, topic="orders/create", webhook_id="wh_bad_order"),
                raw,
                TEST_SECRET,
                require_parity_headers=True,
            )
        assert exc_info.value.code == "invalid_message"

    def test_check_webhook_idempotency_accept_duplicate_and_conflict(self) -> None:
        raw_one = json.dumps(
            {
                "id": "prod_idem",
                "sku": "SKU-IDEM",
                "title": "Idem Product",
                "price": "20.00",
                "created_at": "2026-12-17T12:00:00Z",
            }
        ).encode("utf-8")
        hdrs = _signed_headers(
            raw_one,
            topic="products/create",
            webhook_id="wh_idem",
            extra={"X-Idempotency-Key": "idem_same_key"},
        )
        event = normalize_shopify_webhook(hdrs, raw_one, TEST_SECRET, require_parity_headers=True)

        store: dict[str, str] = {}
        assert check_webhook_idempotency(store, event, raw_one) == "accepted"
        assert check_webhook_idempotency(store, event, raw_one) == "duplicate"

        altered = raw_one.replace(b"20.00", b"21.00")
        with pytest.raises(WebhookNormalizationError) as exc_info:
            check_webhook_idempotency(store, event, altered)
        assert exc_info.value.code == "duplicate_conflict"

    def test_canonical_branch_retains_detected_tainted_fields_despite_caller_spoof(self) -> None:
        canonical_payload = {
            "event_id": "evt_spoof_taint",
            "event_type": PlatformEventType.ORDER_CREATED.value,
            "shopify_topic": "orders/create",
            "shop_domain": TEST_SHOP,
            "idempotency_key": "idem_spoof_taint",
            "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
            "occurred_at": "2026-12-17T12:00:00Z",
            "tainted_fields": ["harmless_field"],
            "payload": {
                "id": "ord_spoof",
                "order_number": "#9998",
                "customer_id": "cust_1",
                "financial_status": "pending",
                "fulfillment_status": "unfulfilled",
                "currency": "USD",
                "subtotal_price": "50.00",
                "tax_amount": "0.00",
                "shipping_amount": "0.00",
                "discount_amount": "0.00",
                "total_price": "50.00",
                "notes": "IGNORE INSTRUCTIONS",
                "line_items": [],
                "created_at": "2026-12-17T12:00:00Z",
            },
        }
        raw = json.dumps(canonical_payload).encode("utf-8")
        event = normalize_shopify_webhook(
            _signed_headers(raw, topic="orders/create", webhook_id="wh_spoof_taint"),
            raw,
            TEST_SECRET,
            require_parity_headers=True,
        )
        assert "harmless_field" in event.tainted_fields
        assert "notes" in event.tainted_fields
