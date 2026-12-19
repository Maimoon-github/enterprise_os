# Layer 5 (Business Platform — Source of Truth) Canonical Contract Specification

**Contract Version:** `1.0.0`  
**Scope:** Phase 1 — Business Platform & Shopify-Parity Simulator (`business-os/shared/integrations/schemas/` & `business-os/shared/platform/`)  
**Authoritative References:**
- `MD Docs/Recommended architecture.md` (Layer 5 Source of Truth & top-level event flow)
- `ENTERPRISE_OS_STRATEGY_AND_EXECUTION_PLAN.md` (Decision #2, Section 3.3, Section 6 Phase 1, Section 7)
- `business-os/shared/policies/STATE_AND_MEMORY_CONTRACT.md` (Single-Writer Ownership Table)
- `business-os/shared/policies/SECURITY_BOUNDARIES.md` & `hitl_risk_tiers.yaml`

---

## 1. Source of Truth Invariants (Layer 5 Boundary)

1. **Single Authoritative Writer & Layer Equivalence:** Layer 5 (`MD Docs/Recommended architecture.md` — Business Platform Source of Truth) is architecturally equivalent to Layer 1 (`ENTERPRISE_OS_STRATEGY_AND_EXECUTION_PLAN.md` — Business Platform & Shopify-Parity Simulator). The Business Platform (Shopify in production; `platform-simulator` on `127.0.0.1:18010:8010` / `cos-core` in Phases 1–5) is the sole source of truth for `products`, `customers`, `orders`, `order_line_items`, `fulfillments`, and `refund_requests`.
2. **Zero Horizontal Spoke Access:** Autonomous domain spokes (`OpenBooks`, `chattermate.chat`, `OpenGMB`, `postiz-app`, `chopify`, `AgentSDR`, `inbox-zero`, `lobbystack`, `compete`, `gpt-researcher`) NEVER mutate Layer 5 directly and NEVER communicate spoke-to-spoke.
3. **CoS-Mediated Event Flow (`Recommended architecture.md`):**
   ```
   Business Platform (Layer 5: Shopify / platform-simulator)
     --[HMAC-SHA256 Signed Webhook + W3C traceparent + Idempotency-Key]-->
       Chief of Staff Ingress (Normalizer -> CanonicalPlatformEvent v1.0.0)
         --> Finance (OpenBooks): Record paid order / refund journal proposal (T1 draft; T4 disbursement withheld)
         --> Support (chattermate.chat): Sync order & product context; escalate refund via HITL T3 CoS MCP
         --> Marketing (postiz + chopify): Trigger eligible retention campaign / product launch drafts (T2 draft-only)
         --> Reputation (OpenGMB): Request post-fulfillment review SMS/email (TCPA `sms_opt_in` + `location_id`)
         --> Sales (AgentSDR): Qualify VIP / B2B high-value customer inquiries (T2 CRM draft)
   ```
4. **State-Transition Integrity:**
   - Referential integrity enforced across `customers <- orders <- order_line_items`, `products <- order_line_items`, `orders <- fulfillments`, and `orders <- refund_requests` (SQLite `PRAGMA foreign_keys=ON` and PostgreSQL 16 native FKs).
   - `Order.total_price == Order.subtotal_price + Order.tax_amount + Order.shipping_amount - Order.discount_amount`.
   - Every `OrderLineItem.order_id == Order.id`.
   - Recording a successful `Fulfillment` (`status == "success"`) atomically advances `Order.fulfillment_status` to `"fulfilled"`.
   - Recording a `RefundRequest` enforces `refund.currency == order.currency` and `refund.amount <= order.total_price`; when `status` is `"approved"`, `"processed"`, or `"refunded"`, `Order.financial_status` advances to `"refunded"` (full) or `"partially_refunded"` (partial).
   - **Taint Propagation & HITL Tier T3 Refund Approval Binding:** Inbound external webhook events carry `taint_level: "untrusted_external"` and populated `tainted_fields` (with Unicode control/tag/bidi stripping via `sanitize_untrusted_text` and delimiter isolation via `spotlight_untrusted_text`). Refund settlement from agents is strictly **HITL Tier T3** (`hitl_tier: "T3"`, `approval_required: true`, `default_on_expiry: "deny"`, `paused_in_checkpointer: true`) and binds `approval_id` + `approved_args_hash` (`compute_refund_approval_hash(order_id, amount, currency, reason)`) + `idempotency_key` so approved arguments cannot drift before settlement.

---

## 2. Canonical Event Catalog & Bidirectional Shopify Topic Parity (`v1.0.0`)

| Canonical Event (`PlatformEventType`) | Shopify Webhook Topic (`X-Shopify-Topic`) | Primary Entity / Payload | Downstream CoS Routes |
|---|---|---|---|
| `product.created` | `products/create` | `Product` | `support`, `marketing` |
| `product.updated` | `products/update` | `Product` | `support`, `marketing` |
| `customer.created` | `customers/create` | `Customer` | `sales`, `support` |
| `order.created` | `orders/create` | `Order` | `support`, `sales`, `finance` |
| `order.paid` | `orders/paid` | `Order` | `finance`, `support` |
| `order.fulfilled` | `orders/fulfilled` | `{ order, fulfillment }` | `reputation`, `marketing`, `support` |
| `order.refunded` | `refunds/create` | `{ order, refund }` | `finance`, `support` |
| `job.completed` | `jobs/completed` | Service/order job summary | `reputation` |

*Marketing Routing Note:* `marketing` (`postiz + chopify`) receives `product.created`, `product.updated`, and `order.fulfilled` (retention/launch drafts), whereas `order.created` routes to `support`, `sales`, and `finance` (never `marketing`).

---

## 3. Wire-Parity Headers, HMAC Signing & Live-Shopify Normalizer (Decision #2)

Every webhook dispatched by `platform-simulator` emits exact Shopify wire headers plus CoS traceability headers:
- `Content-Type: application/json`
- `X-Shopify-Topic`: mapped Shopify topic from Section 2
- `X-Shopify-Hmac-Sha256`: Base64-encoded `HMAC-SHA256(secret, raw_body_bytes)` verified in constant time
- `X-Shopify-Shop-Domain`: canonical store domain (e.g. `demo-brand.myshopify.com`)
- `X-Shopify-Webhook-Id`: deterministic UUID derived from `idempotency_key` (in live Shopify, Shopify-generated UUID)
- `X-Shopify-API-Version`: Shopify API version string matching `^\d{4}-\d{2}$` (default `"2026-10"`; required when `require_parity_headers=True`)
- `X-Shopify-Triggered-At`: ISO-8601 UTC event trigger timestamp for replay/staleness verification (required when `require_parity_headers=True`; checked against `max_age_seconds` / `future_skew_seconds`)
- `X-Event-Id`: canonical `event_id` (simulator mode)
- `X-Idempotency-Key`: canonical `idempotency_key` (simulator mode)
- `traceparent`: W3C Trace Context v00 (`00-<32-hex-trace-id>-<16-hex-span-id>-<2-hex-flags>`, non-zero IDs)

### Config-Only Swap Guarantee (`shopify_normalizer.py`)
`normalize_shopify_webhook(headers, raw_body, secret)` accepts **both**:
1. Simulator-emitted `CanonicalPlatformEvent` JSON payloads, and
2. Live Shopify Admin webhook JSON payloads (which omit `X-Event-Id`, `X-Idempotency-Key`, and `traceparent`),
verifies `X-Shopify-Hmac-Sha256` first, maps `X-Shopify-Topic` strictly via `SHOPIFY_TO_CANONICAL_TOPIC`, derives deterministic `event_id` and `idempotency_key` from `X-Shopify-Webhook-Id`, mints or propagates a valid W3C `traceparent`, and outputs a validated `CanonicalPlatformEvent(schema_version="1.0.0")`.

---

## 4. Simulator API & Security Controls (`business-os/shared/platform/`)

- **Container Port & Network:** `127.0.0.1:18010:8010` on `cos-core` (`PORT_REGISTRY.md`), non-root `appuser` (`uid 10001`), PostgreSQL 16 (`psycopg[binary]`) + SQLite compatible.
- **Read/Write Source-of-Truth API:**
  - `GET /health`, `GET /ready`
  - `POST /products`, `GET /products`, `GET /products/{product_id}`, `PATCH /products/{product_id}`
  - `POST /customers`, `GET /customers`, `GET /customers/{customer_id}`, `PATCH /customers/{customer_id}`
  - `POST /orders`, `GET /orders`, `GET /orders/{order_id}`, `PATCH /orders/{order_id}`
  - `POST /fulfillments`, `GET /fulfillments/{fulfillment_id}`, `GET /orders/{order_id}/fulfillments`
  - `POST /refunds`, `GET /refunds/{refund_id}`, `GET /orders/{order_id}/refunds`, `PATCH /refunds/{refund_id}`
  - `GET /scenarios`, `POST /scenarios/{scenario_name}/run` (and `POST /scenarios/{scenario_name}/replay` alias)
  - `POST /webhooks/emit`, `POST /webhooks/targets`, `GET /webhooks/targets`, `DELETE /webhooks/targets/{target_id}`
  - `GET /deliveries`, `POST /deliveries/{delivery_id}/replay`
- **Deterministic Seed Scenarios:** `happy_order_to_review`, `refund_escalation`, `vip_lead_inquiry`, `product_catalog_launch`.
- **SSRF & Target Guardrail:** Outbound webhook targets require `http://` or `https://`, reject link-local and cloud metadata hosts (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`, `metadata.google.internal`), and enforce optional `PLATFORM_ALLOWED_WEBHOOK_HOSTS` CSV allowlist.

---

## 5. Verified Machine-Readable Artifacts in This Directory

- `layer5_handoff_contract.json` — `platform-webhook-ingress@1.0.0` (`check_handoff_contract.py`)
- `layer5_sample_envelopes.json` — sample envelope set (`lint_envelope.py`, `check_handoff_contract.py`)
- `layer5_traceparent_cases.json` — W3C traceparent multi-hop propagation (`check_traceparent.py`)
- `layer5_routing_table.json` — CoS event routing table (`check_routing_table.py`)
- `layer5_topology.json` — hub-and-spoke topology graph (`check_topology_graph.py`)
- `layer5_tools.json` — strict-mode Layer 5 tool schemas (`lint_tool_definition.py --strict`, `check_strict_compat.py --target all`, `detect_tool_overlap.py`)
  - *Recorded overlap decisions:* `platform_orders_get <> platform_orders_list` and `platform_products_get <> platform_products_list` are intentionally split (exact ID lookup vs. filtered search) with explicit `"Do not use ...; use ... instead"` cross-references to keep single-record fetches strict and search responses paginated.
