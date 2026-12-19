"""Phase 1 integration & parity tests for the Business Platform simulator."""

from __future__ import annotations

import base64
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import hmac
import re
from typing import Any

import httpx
import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from integrations.schemas.business_platform import (
    CANONICAL_TO_SHOPIFY_TOPIC,
    Customer,
    FinancialStatus,
    Fulfillment,
    FulfillmentStatus,
    Order,
    OrderLineItem,
    PlatformEventType,
    Product,
    RefundRequest,
    RefundStatus,
    compute_refund_approval_hash,
)
from integrations.schemas.shopify_normalizer import normalize_shopify_webhook
from platform_sim.fixtures import get_scenario
from platform_sim.simulator import (
    create_app,
    sign_shopify_payload,
    verify_shopify_hmac,
)

W3C_TRACEPARENT_RE = re.compile(r"^00-[0-9a-f]{32}-[0-9a-f]{16}-01$")
TEST_SECRET = "shpss_test_secret_phase1"
TEST_DOMAIN = "demo-brand.myshopify.com"


def _make_mock_receiver(secret: str) -> tuple[FastAPI, list[dict[str, Any]]]:
    received: list[dict[str, Any]] = []
    receiver = FastAPI()

    @receiver.post("/webhooks/platform")
    async def ingest(request: Request) -> dict[str, Any]:
        raw_body = await request.body()
        sig = request.headers.get("x-shopify-hmac-sha256", "")
        valid = verify_shopify_hmac(raw_body, secret, sig)
        received.append(
            {
                "headers": dict(request.headers),
                "raw_body": raw_body,
                "json": await request.json(),
                "hmac_valid": valid,
            }
        )
        return {"accepted": valid}

    return receiver, received


@pytest.mark.tier1
class TestShopifyHmacParity:
    def test_known_vector_and_tamper_rejection(self) -> None:
        raw = b'{"event_type":"order.created","total":"109.68"}'
        expected = base64.b64encode(
            hmac.new(TEST_SECRET.encode("utf-8"), raw, hashlib.sha256).digest()
        ).decode("ascii")

        sig = sign_shopify_payload(raw, TEST_SECRET)
        assert sig == expected
        assert verify_shopify_hmac(raw, TEST_SECRET, sig) is True
        assert verify_shopify_hmac(raw + b" ", TEST_SECRET, sig) is False
        assert verify_shopify_hmac(raw, "wrong-secret", sig) is False
        assert verify_shopify_hmac(raw, TEST_SECRET, "") is False


@pytest.mark.tier2
class TestCrudPersistence:
    def test_health_and_entity_crud_roundtrip(self) -> None:
        app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
            allowed_webhook_hosts=["mock-receiver.local"],
        )
        client = TestClient(app)

        health = client.get("/health")
        assert health.status_code == 200
        assert health.json() == {
            "status": "ok",
            "service": "platform-simulator",
            "shop_domain": TEST_DOMAIN,
        }

        scenario = get_scenario("happy_order_to_review", shop_domain=TEST_DOMAIN)
        prod = scenario.products[0]
        cust = scenario.customer
        order = scenario.order
        assert scenario.fulfillment is not None

        assert client.post("/products", json=prod.model_dump(mode="json")).status_code == 201
        assert client.get(f"/products/{prod.id}").json()["sku"] == prod.sku
        assert client.get("/products/missing").status_code == 404

        assert client.post("/customers", json=cust.model_dump(mode="json")).status_code == 201
        assert client.get(f"/customers/{cust.id}").json()["email"] == cust.email

        assert client.post("/orders", json=order.model_dump(mode="json")).status_code == 201
        got_order = client.get(f"/orders/{order.id}").json()
        assert got_order["order_number"] == order.order_number
        assert len(got_order["line_items"]) == 1

        assert (
            client.post("/fulfillments", json=scenario.fulfillment.model_dump(mode="json")).status_code
            == 201
        )

        refund_sc = get_scenario("refund_escalation", shop_domain=TEST_DOMAIN)
        assert refund_sc.refund_request is not None
        assert client.post("/products", json=refund_sc.products[0].model_dump(mode="json")).status_code == 201
        assert client.post("/customers", json=refund_sc.customer.model_dump(mode="json")).status_code == 201
        assert client.post("/orders", json=refund_sc.order.model_dump(mode="json")).status_code == 201
        assert (
            client.post("/refunds", json=refund_sc.refund_request.model_dump(mode="json")).status_code
            == 201
        )


@pytest.mark.tier2
class TestScenarioReplayAndWebhookParity:
    @pytest.mark.parametrize(
        ("scenario_name", "expected_events"),
        [
            (
                "happy_order_to_review",
                [
                    PlatformEventType.CUSTOMER_CREATED,
                    PlatformEventType.ORDER_CREATED,
                    PlatformEventType.ORDER_PAID,
                    PlatformEventType.ORDER_FULFILLED,
                    PlatformEventType.JOB_COMPLETED,
                ],
            ),
            (
                "product_catalog_launch",
                [
                    PlatformEventType.PRODUCT_CREATED,
                    PlatformEventType.PRODUCT_UPDATED,
                ],
            ),
            (
                "refund_escalation",
                [
                    PlatformEventType.CUSTOMER_CREATED,
                    PlatformEventType.ORDER_CREATED,
                    PlatformEventType.ORDER_PAID,
                    PlatformEventType.ORDER_REFUNDED,
                ],
            ),
            (
                "vip_lead_inquiry",
                [
                    PlatformEventType.CUSTOMER_CREATED,
                    PlatformEventType.ORDER_CREATED,
                ],
            ),
        ],
    )
    def test_scenario_replay_emits_reproducible_signed_shopify_webhooks(
        self,
        scenario_name: str,
        expected_events: list[PlatformEventType],
    ) -> None:
        receiver_app, received = _make_mock_receiver(TEST_SECRET)
        transport = httpx.ASGITransport(app=receiver_app)
        async_client = httpx.AsyncClient(transport=transport)

        sim_app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
            allowed_webhook_hosts=["mock-receiver.local"],
            http_client=async_client,
        )
        client = TestClient(sim_app)

        target_url = "http://mock-receiver.local/webhooks/platform"
        resp1 = client.post(f"/scenarios/{scenario_name}/replay", json={"target_url": target_url})
        assert resp1.status_code == 200
        body1 = resp1.json()
        assert body1["scenario"] == scenario_name
        assert body1["events_emitted"] == len(expected_events)
        assert len(received) == len(expected_events)

        for idx, (delivery, event_type) in enumerate(zip(received, expected_events, strict=True)):
            hdrs = delivery["headers"]
            assert delivery["hmac_valid"] is True
            assert hdrs["x-shopify-topic"] == CANONICAL_TO_SHOPIFY_TOPIC[event_type]
            assert hdrs["x-shopify-shop-domain"] == TEST_DOMAIN
            assert hdrs["x-shopify-webhook-id"]
            assert hdrs["x-shopify-hmac-sha256"]
            assert hdrs["x-event-id"] == delivery["json"]["event_id"]
            assert hdrs["x-idempotency-key"] == delivery["json"]["idempotency_key"]
            assert W3C_TRACEPARENT_RE.match(hdrs["traceparent"])
            assert delivery["json"]["event_type"] == event_type.value
            assert body1["deliveries"][idx]["status_code"] == 200

        # Replay a second time to verify idempotent persistence + byte-identical webhook IDs/HMACs
        first_run_signatures = [
            (d["webhook_id"], d["hmac_sha256"], d["traceparent"]) for d in body1["deliveries"]
        ]
        resp2 = client.post(f"/scenarios/{scenario_name}/replay", json={"target_url": target_url})
        assert resp2.status_code == 200
        second_run_signatures = [
            (d["webhook_id"], d["hmac_sha256"], d["traceparent"]) for d in resp2.json()["deliveries"]
        ]
        assert second_run_signatures == first_run_signatures

    def test_list_scenarios_emit_single_webhook_and_unknown_scenario_404(self) -> None:
        receiver_app, received = _make_mock_receiver(TEST_SECRET)
        async_client = httpx.AsyncClient(transport=httpx.ASGITransport(app=receiver_app))
        sim_app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
            allowed_webhook_hosts=["mock-receiver.local"],
            http_client=async_client,
        )
        client = TestClient(sim_app)

        listed = client.get("/scenarios")
        assert listed.status_code == 200
        names = [item["name"] for item in listed.json()["scenarios"]]
        assert names == ["happy_order_to_review", "product_catalog_launch", "refund_escalation", "vip_lead_inquiry"]

        assert (
            client.post(
                "/scenarios/does_not_exist/replay",
                json={"target_url": "http://mock-receiver.local/webhooks/platform"},
            ).status_code
            == 404
        )

        event = get_scenario("vip_lead_inquiry", shop_domain=TEST_DOMAIN).events[0]
        emit_resp = client.post(
            "/webhooks/emit",
            json={
                "event": event.model_dump(mode="json"),
                "target_url": "http://mock-receiver.local/webhooks/platform",
            },
        )
        assert emit_resp.status_code == 200
        assert len(received) == 1
        assert received[0]["hmac_valid"] is True
        assert received[0]["headers"]["x-shopify-topic"] == "customers/create"


@pytest.mark.tier2
class TestPhase1SecurityEndpointsAndLifecycle:
    def test_create_app_fails_closed_when_webhook_secret_unset_or_blank(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("SHOPIFY_WEBHOOK_SECRET", raising=False)
        with pytest.raises(RuntimeError, match="SHOPIFY_WEBHOOK_SECRET"):
            create_app(database_url="sqlite:///:memory:")

        monkeypatch.setenv("SHOPIFY_WEBHOOK_SECRET", "   ")
        with pytest.raises(RuntimeError, match="SHOPIFY_WEBHOOK_SECRET"):
            create_app(database_url="sqlite:///:memory:")

        with pytest.raises(RuntimeError, match="SHOPIFY_WEBHOOK_SECRET"):
            create_app(database_url="sqlite:///:memory:", webhook_secret="  ")

    def test_health_ready_filters_patch_and_404_across_all_resources(self) -> None:
        app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
            allowed_webhook_hosts=["mock-receiver.local"],
        )
        client = TestClient(app)
        now = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)

        assert client.get("/health").json() == {
            "status": "ok",
            "service": "platform-simulator",
            "shop_domain": TEST_DOMAIN,
        }
        ready = client.get("/ready")
        assert ready.status_code == 200
        assert ready.json() == {"status": "ready", "database": "ok"}

        # Products: POST, GET list/filters, PATCH, 404
        p1 = Product(
            id="p_act",
            sku="SKU-ACT-1",
            title="Active Tee",
            price=Decimal("30.00"),
            active=True,
            created_at=now,
        )
        p2 = Product(
            id="p_inact",
            sku="SKU-INACT-2",
            title="Archived Tee",
            price=Decimal("20.00"),
            active=False,
            created_at=now,
        )
        assert client.post("/products", json=p1.model_dump(mode="json")).status_code == 201
        assert client.post("/products", json=p2.model_dump(mode="json")).status_code == 201
        assert [x["id"] for x in client.get("/products", params={"sku": "SKU-ACT-1"}).json()] == ["p_act"]
        assert [x["id"] for x in client.get("/products", params={"active_only": True}).json()] == ["p_act"]

        patched_prod = client.patch("/products/p_act", json={"price": "35.00", "inventory_quantity": 42})
        assert patched_prod.status_code == 200
        assert patched_prod.json()["price"] == "35.00"
        assert patched_prod.json()["inventory_quantity"] == 42
        assert client.patch("/products/missing", json={"title": "X"}).status_code == 404

        # Customers: POST, GET filters (email, tag, sms_opt_in), PATCH, 404, round-trip fields
        c1 = Customer(
            id="c_vip",
            email="vip.sms@example.com",
            full_name="Hina Raza",
            phone="+14155550111",
            tags=["vip", "launch"],
            sms_opt_in=True,
            timezone="America/Chicago",
            created_at=now,
        )
        c2 = Customer(
            id="c_std",
            email="std@example.com",
            full_name="Bilal Khan",
            tags=["standard"],
            sms_opt_in=False,
            timezone="UTC",
            created_at=now,
        )
        assert client.post("/customers", json=c1.model_dump(mode="json")).status_code == 201
        assert client.post("/customers", json=c2.model_dump(mode="json")).status_code == 201
        assert [x["id"] for x in client.get("/customers", params={"email": "vip.sms@example.com"}).json()] == ["c_vip"]
        assert [x["id"] for x in client.get("/customers", params={"tag": "vip"}).json()] == ["c_vip"]
        assert [x["id"] for x in client.get("/customers", params={"sms_opt_in": True}).json()] == ["c_vip"]

        patched_cust = client.patch("/customers/c_vip", json={"timezone": "America/New_York"})
        assert patched_cust.status_code == 200
        assert patched_cust.json()["sms_opt_in"] is True
        assert patched_cust.json()["timezone"] == "America/New_York"
        assert client.get("/customers/missing").status_code == 404
        assert client.patch("/customers/missing", json={"full_name": "Nope"}).status_code == 404

        # Orders: FK 422, filters, discount_amount round-trip, PATCH, 404
        bad_cust_order = Order(
            id="o_bad_cust",
            order_number="#8001",
            customer_id="missing_cust",
            subtotal_price=Decimal("30.00"),
            total_price=Decimal("30.00"),
            created_at=now,
        )
        assert client.post("/orders", json=bad_cust_order.model_dump(mode="json")).status_code == 422

        bad_prod_order = Order(
            id="o_bad_prod",
            order_number="#8002",
            customer_id="c_vip",
            subtotal_price=Decimal("30.00"),
            total_price=Decimal("30.00"),
            line_items=[
                OrderLineItem(
                    id="li_bad",
                    order_id="o_bad_prod",
                    product_id="missing_prod",
                    sku="MISSING",
                    title="Missing",
                    quantity=1,
                    unit_price=Decimal("30.00"),
                )
            ],
            created_at=now,
        )
        assert client.post("/orders", json=bad_prod_order.model_dump(mode="json")).status_code == 422

        good_order = Order(
            id="o_good",
            order_number="#8100",
            customer_id="c_vip",
            financial_status=FinancialStatus.PAID,
            fulfillment_status=FulfillmentStatus.UNFULFILLED,
            currency="USD",
            subtotal_price=Decimal("100.00"),
            tax_amount=Decimal("8.00"),
            shipping_amount=Decimal("5.00"),
            discount_amount=Decimal("13.00"),
            total_price=Decimal("100.00"),
            line_items=[
                OrderLineItem(
                    id="li_good",
                    order_id="o_good",
                    product_id="p_act",
                    sku="SKU-ACT-1",
                    title="Active Tee",
                    quantity=2,
                    unit_price=Decimal("50.00"),
                )
            ],
            created_at=now,
        )
        assert client.post("/orders", json=good_order.model_dump(mode="json")).status_code == 201
        filtered_orders = client.get(
            "/orders",
            params={
                "customer_id": "c_vip",
                "order_number": "#8100",
                "financial_status": "paid",
                "fulfillment_status": "unfulfilled",
            },
        ).json()
        assert len(filtered_orders) == 1
        assert filtered_orders[0]["discount_amount"] == "13.00"
        assert client.get("/orders/missing").status_code == 404
        assert client.patch("/orders/missing", json={"notes": "x"}).status_code == 404
        assert client.patch("/orders/o_good", json={"notes": "Updated note"}).json()["notes"] == "Updated note"

        # Fulfillments: atomic fulfillment status, tracking_url/location_id round-trip, 404
        ful = Fulfillment(
            id="f_good",
            order_id="o_good",
            status="success",
            tracking_company="UPS",
            tracking_number="1Z999",
            tracking_url="https://www.ups.com/track?tracknum=1Z999",
            location_id="loc_west_01",
            fulfilled_at=now,
        )
        assert client.post("/fulfillments", json=ful.model_dump(mode="json")).status_code == 201
        got_ful = client.get("/fulfillments/f_good").json()
        assert got_ful["tracking_url"] == "https://www.ups.com/track?tracknum=1Z999"
        assert got_ful["location_id"] == "loc_west_01"
        assert len(client.get("/orders/o_good/fulfillments").json()) == 1
        assert client.get("/orders/o_good").json()["fulfillment_status"] == FulfillmentStatus.FULFILLED.value
        assert client.get("/fulfillments/missing").status_code == 404
        assert client.get("/orders/missing/fulfillments").status_code == 404

        # Refunds: currency mismatch 422, idempotency dedup & 409 conflict, HITL T3 403 -> partial -> full
        bad_currency_ref = RefundRequest(
            id="r_eur",
            order_id="o_good",
            amount=Decimal("20.00"),
            currency="EUR",
            reason="Wrong currency",
            requested_at=now,
        )
        assert client.post("/refunds", json=bad_currency_ref.model_dump(mode="json")).status_code == 422

        # Direct settled creation without T3 approval -> 403
        unapproved_settled = RefundRequest(
            id="r_unauth",
            order_id="o_good",
            amount=Decimal("20.00"),
            currency="USD",
            reason="No approval",
            status=RefundStatus.APPROVED,
            requested_at=now,
        )
        assert client.post("/refunds", json=unapproved_settled.model_dump(mode="json")).status_code == 403

        # Valid requested refund with idempotency_key
        ref1 = RefundRequest(
            id="r_part1",
            order_id="o_good",
            amount=Decimal("40.00"),
            currency="USD",
            reason="Partial damage",
            status=RefundStatus.REQUESTED,
            idempotency_key="idem_ref_part1",
            requested_at=now,
        )
        r1_resp = client.post("/refunds", json=ref1.model_dump(mode="json"))
        assert r1_resp.status_code == 201
        assert r1_resp.json()["idempotency_key"] == "idem_ref_part1"

        # Identical idempotency key returns existing record
        r1_dedup = client.post("/refunds", json=ref1.model_dump(mode="json"))
        assert r1_dedup.status_code == 201
        assert r1_dedup.json()["id"] == "r_part1"

        # Conflicting args with same idempotency key -> 409
        r1_conflict = ref1.model_copy(update={"id": "r_part1_other", "amount": Decimal("41.00")})
        assert client.post("/refunds", json=r1_conflict.model_dump(mode="json")).status_code == 409

        # PATCH to approved/processed/refunded without approval_id/hash -> 403
        for settled_status in ("approved", "processed", "refunded"):
            assert client.patch("/refunds/r_part1", json={"status": settled_status}).status_code == 403
        assert (
            client.patch(
                "/refunds/r_part1",
                json={
                    "status": "approved",
                    "approval_id": "apr_001",
                    "approved_args_hash": "0" * 64,
                },
            ).status_code
            == 403
        )

        # Valid T3 approval -> Order.financial_status becomes partially_refunded
        hash1 = compute_refund_approval_hash("o_good", Decimal("40.00"), "USD", "Partial damage")
        ok_patch = client.patch(
            "/refunds/r_part1",
            json={
                "status": "refunded",
                "approval_id": "apr_001",
                "approved_args_hash": hash1,
            },
        )
        assert ok_patch.status_code == 200
        assert client.get("/orders/o_good").json()["financial_status"] == FinancialStatus.PARTIALLY_REFUNDED.value

        # Cumulative over-refund -> 422
        over_ref = RefundRequest(
            id="r_over",
            order_id="o_good",
            amount=Decimal("60.01"),
            currency="USD",
            reason="Too much",
            requested_at=now,
        )
        assert client.post("/refunds", json=over_ref.model_dump(mode="json")).status_code == 422

        # Second approved refund brings cumulative to 100.00 -> Order.financial_status becomes refunded
        hash2 = compute_refund_approval_hash("o_good", Decimal("60.00"), "USD", "Remaining refund")
        ref2 = RefundRequest(
            id="r_part2",
            order_id="o_good",
            amount=Decimal("60.00"),
            currency="USD",
            reason="Remaining refund",
            status=RefundStatus.PROCESSED,
            approval_id="apr_002",
            approved_args_hash=hash2,
            requested_at=now,
        )
        assert client.post("/refunds", json=ref2.model_dump(mode="json")).status_code == 201
        assert client.get("/orders/o_good").json()["financial_status"] == FinancialStatus.REFUNDED.value
        assert client.get("/refunds/r_part1").status_code == 200
        assert len(client.get("/orders/o_good/refunds").json()) == 2
        assert client.get("/refunds/missing").status_code == 404
        assert client.patch("/refunds/missing", json={"reason": "x"}).status_code == 404
        assert client.get("/orders/missing/refunds").status_code == 404

    def test_targets_run_deliveries_replay_and_normalizer_roundtrip(self) -> None:
        receiver_app, received = _make_mock_receiver(TEST_SECRET)
        async_client = httpx.AsyncClient(transport=httpx.ASGITransport(app=receiver_app))
        sim_app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
            allowed_webhook_hosts=["mock-receiver.local"],
            http_client=async_client,
        )
        client = TestClient(sim_app)

        # Register, list, and delete webhook targets
        target_url = "http://mock-receiver.local/webhooks/platform"
        t_resp = client.post(
            "/webhooks/targets",
            json={"id": "tgt_01", "url": target_url, "topics": ["orders/create", "products/create"], "active": True},
        )
        assert t_resp.status_code == 201
        assert [t["id"] for t in client.get("/webhooks/targets").json()] == ["tgt_01"]

        # Run all 4 scenarios via /run and verify simulator -> normalize_shopify_webhook parity
        all_scenarios = [
            "happy_order_to_review",
            "product_catalog_launch",
            "refund_escalation",
            "vip_lead_inquiry",
        ]
        for sc_name in all_scenarios:
            received.clear()
            sc_obj = get_scenario(sc_name, shop_domain=TEST_DOMAIN)
            run_resp = client.post(f"/scenarios/{sc_name}/run", json={"target_url": target_url})
            assert run_resp.status_code == 200
            run_body = run_resp.json()
            assert run_body["events_emitted"] == len(sc_obj.events)
            assert len(received) == len(sc_obj.events)

            for raw_delivery, src_event in zip(received, sc_obj.events, strict=True):
                hdrs = raw_delivery["headers"]
                assert hdrs["x-shopify-api-version"] == src_event.api_version
                assert hdrs["x-shopify-triggered-at"]

                normalized = normalize_shopify_webhook(
                    hdrs,
                    raw_delivery["raw_body"],
                    TEST_SECRET,
                    require_parity_headers=True,
                )
                assert normalized.event_id == src_event.event_id
                assert normalized.event_type is src_event.event_type

                src_parts = src_event.traceparent.split("-")
                hdr_parts = hdrs["traceparent"].split("-")
                assert hdr_parts[1] == src_parts[1]
                assert hdr_parts[2] != src_parts[2]
                assert normalized.traceparent == src_event.traceparent

        # Delivery logs listing, detail, and replay
        deliveries = client.get("/deliveries", params={"scenario_name": "product_catalog_launch"}).json()
        assert len(deliveries) == 2
        dlv_id = deliveries[0]["id"]
        got_dlv = client.get(f"/deliveries/{dlv_id}")
        assert got_dlv.status_code == 200
        assert got_dlv.json()["delivery_status"] == "delivered"

        received.clear()
        replayed = client.post(f"/deliveries/{dlv_id}/replay")
        assert replayed.status_code == 200
        assert replayed.json()["webhook_id"] == deliveries[0]["webhook_id"]
        assert len(received) == 1
        assert received[0]["hmac_valid"] is True

        assert client.get("/deliveries/missing").status_code == 404
        assert client.delete("/webhooks/targets/tgt_01").json() == {"deleted": True, "id": "tgt_01"}
        assert client.delete("/webhooks/targets/tgt_01").status_code == 404

    def test_patch_refund_rejects_rejected_to_approved_over_refund_and_ready_sanitizes_db_error(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from sqlalchemy.engine import Engine

        app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
        )
        client = TestClient(app)
        now = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)

        cust = Customer(
            id="c_ref_patch",
            email="patch@example.com",
            full_name="Patch User",
            created_at=now,
        )
        assert client.post("/customers", json=cust.model_dump(mode="json")).status_code == 201

        order = Order(
            id="o_ref_patch",
            order_number="#9100",
            customer_id="c_ref_patch",
            financial_status=FinancialStatus.PAID,
            fulfillment_status=FulfillmentStatus.UNFULFILLED,
            currency="USD",
            subtotal_price=Decimal("100.00"),
            tax_amount=Decimal("0.00"),
            shipping_amount=Decimal("0.00"),
            discount_amount=Decimal("0.00"),
            total_price=Decimal("100.00"),
            line_items=[],
            created_at=now,
        )
        assert client.post("/orders", json=order.model_dump(mode="json")).status_code == 201

        approved_hash = compute_refund_approval_hash("o_ref_patch", Decimal("100.00"), "USD", "Full refund")
        ref_full = RefundRequest(
            id="r_full_approved",
            order_id="o_ref_patch",
            amount=Decimal("100.00"),
            currency="USD",
            reason="Full refund",
            status=RefundStatus.APPROVED,
            approval_id="apr_full",
            approved_args_hash=approved_hash,
            requested_at=now,
        )
        assert client.post("/refunds", json=ref_full.model_dump(mode="json")).status_code == 201

        ref_rejected = RefundRequest(
            id="r_rejected_50",
            order_id="o_ref_patch",
            amount=Decimal("50.00"),
            currency="USD",
            reason="Extra refund",
            status=RefundStatus.REJECTED,
            requested_at=now,
        )
        assert client.post("/refunds", json=ref_rejected.model_dump(mode="json")).status_code == 201

        reapprove_hash = compute_refund_approval_hash("o_ref_patch", Decimal("50.00"), "USD", "Extra refund")
        patch_resp = client.patch(
            "/refunds/r_rejected_50",
            json={
                "status": "approved",
                "approval_id": "apr_reapprove",
                "approved_args_hash": reapprove_hash,
            },
        )
        assert patch_resp.status_code == 422

        def _failing_connect(self: Engine) -> Any:
            raise RuntimeError("secret-db-password-leak-in-dsn")

        monkeypatch.setattr(Engine, "connect", _failing_connect)
        ready_resp = client.get("/ready")
        assert ready_resp.status_code == 503
        assert ready_resp.json() == {"detail": {"status": "not_ready", "error": "database_unavailable"}}
        assert "secret-db-password-leak-in-dsn" not in ready_resp.text
