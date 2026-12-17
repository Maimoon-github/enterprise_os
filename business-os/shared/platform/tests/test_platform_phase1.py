"""Phase 1 integration & parity tests for the Business Platform simulator."""

from __future__ import annotations

import base64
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
    PlatformEventType,
)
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


class TestCrudPersistence:
    def test_health_and_entity_crud_roundtrip(self) -> None:
        app = create_app(
            database_url="sqlite:///:memory:",
            webhook_secret=TEST_SECRET,
            shop_domain=TEST_DOMAIN,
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
            http_client=async_client,
        )
        client = TestClient(sim_app)

        listed = client.get("/scenarios")
        assert listed.status_code == 200
        names = [item["name"] for item in listed.json()["scenarios"]]
        assert names == ["happy_order_to_review", "refund_escalation", "vip_lead_inquiry"]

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
