# Engineering Worklog: Chief-of-Staff & Support Agent R&D Execution

**Target System:** Support Agent (`business-os/agents/support/chattermate.chat`)  
**Execution Standard:** ReAct Cycles (Thought → Action → Observation → Refinement) + Phase 6 Adversarial Refutation + 10-Claim Spot Check.

---

## 1. ReAct Execution Cycles

### Cycle 0: Gate 0 — Environment & Inputs Verification
- **Thought:** Verify the checked-out `chattermate.chat` repository, confirm `File Tree - support.md` exists without dumping all 2,244 lines into context, read all mandatory baseline specifications (`master-deliverable-spec.md`, `Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`, and Finance reference artifacts), and verify read-only discipline on `business-os/`.
- **Action:** Executed directory listings and `git status -sb` on `chattermate.chat`; read the 6 baseline/reference files plus `business-os/agents/support/README.md` and `chattermate.chat/{README.md,CONTRIBUTING.md,HELP_CENTER_INFRA.md,llms.txt,LICENSE,NOTICE,.gitmodules,docker-compose.yml,Dockerfile.postgres,e2e/FEATURES.md}`.
- **Observation:** Confirmed `File Tree - support.md` exists (131,491 bytes). Confirmed `chattermate.chat` is an Apache-2.0 open-core FastAPI + Vue 3 + PostgreSQL 16 (`pgvector`) + Redis 7 platform with 3 background workers (`knowledge_processor`, `ticket_investigator`, `crm_sync`), 310 backend pytest files, 212 frontend unit test files, 71 Playwright E2E specs, and 119 Alembic migrations. Confirmed `.gitmodules` declares two private proprietary submodules (`backend/app/enterprise`, `frontend/src/modules/enterprise`) absent from this OSS checkout.
- **Refinement:** Drafted and saved `cos-support-rnd-execution-prompt.md` FIRST before generating any review deliverables, grounding Appendix A on verified pre-survey paths.

### Cycle 1: Phase 1 — Source Comprehension & Capability Decomposition
- **Thought:** Extract the 7 fixed architectural elements verbatim from `Recommended architecture.md` and explicitly decompose the 4 Support Agent capabilities in `Agents info.md#L50-L57` (`Answers FAQs instantly`, `Handles simple requests: order status, refunds, rescheduling`, `Covers every channel: website chat, email, Instagram DMs`, `Escalates to you: hands off tricky cases with a full summary`).
- **Action:** Mapped each capability against actual `chattermate.chat` modules (`knowledge/`, `tools/shopify_toolkit.py`, `channels/`, `agents/transfer_agent.py`, `services/handover_payload.py`, `workers/ticket_investigator.py`).
- **Observation:** FAQs and omnichannel (all 3 required channels + 6 bonus) are **FULL (Native)**; simple requests are **PARTIAL** (read-only Shopify order status exists; refunds & rescheduling are `ABSENT`); escalations are **PARTIAL** (live human handover + ticket RCA exist, but no structured escalation summary push to CoS).
- **Refinement:** Documented `source-comprehension.md` with 4 explicit `OPEN` decisions (`OPEN-01`..`OPEN-04`) and a normalized glossary reconciling Enterprise OS vs ChatterMate terms.

### Cycle 2: Phase 2 — Architecture Counterpart Mapping
- **Thought:** Map all 7 fixed elements to concrete `chattermate.chat` code anchors and run negative searches before declaring any element `ABSENT` or `PARTIAL`.
- **Action:** Verified `backend/app/{agents,api,channels,core,crm,knowledge,models,services,tools,workers}/` and `frontend/src/views/`; executed negative greps for `chief[-_ ]of[-_ ]staff`, `FastMCP|mcp\.server`, `qdrant`, `idempotency-key`, and `refund|reschedul`.
- **Observation:** Elements 2, 3, 4 are `EXISTS`; Elements 5, 6, 7 are `PARTIAL`; Element 1 (CoS) is `ABSENT` (0 hits, matching federated design).
- **Refinement:** Produced `support-architecture-mapping.md` with verified citations and one grounded paragraph per element.

### Cycle 3: Phase 3 — Bottom-Up Repository Inspection + Mandatory Web Search
- **Thought:** Because `chattermate.chat` lacks a local `docs/` directory, combine deep source inspection of core Python modules with `search_web` queries for `docs.chattermate.chat`, `chattermate-cli`, and `chattermate-mcp`.
- **Action:**
  1. Inspected `backend/app/main.py`, `core/auth.py`, `core/security.py`, `core/outbound_policy.py`, `core/model_catalog.py`, `core/socketio.py`, `models/permission.py`, `agents/chat_agent.py`, `agents/guardrail_policy.py`, `agents/transfer_agent.py`, `tools/guardrailed_db_toolkit.py`, `tools/mcp_manager.py`, `tools/shopify_toolkit.py`, `api/tickets.py`, `api/ticket_webhooks.py`, `api/analytics.py`, `api/mcp_tool.py`, `api/widget_apps.py`, `api/token.py`, `api/chat.py`, `api/users.py`, `api/session_to_agent.py`, `api/agent_actions.py`, `api/webhooks/{meta,email}.py`, `services/ticket_events.py`, `services/handover_payload.py`, `knowledge/optimized_pgvector.py`, `workers/ticket_investigator.py`, and `.github/workflows/test.yml`.
  2. Ran `search_web` for `"docs.chattermate.chat" OR "chattermate-mcp" OR "chattermate-cli" MCP server API` and `site:docs.chattermate.chat features webhooks OR ollama OR api OR widget-apps OR mcp-server`.
- **Observation:** Discovered two crucial architectural realities: (1) `chattermate-mcp` is an external PyPI package (`pip install chattermate-cli`) that authenticates with `cmat_` PATs, which are **Enterprise-only** in `core/auth.py#L36-L60`; (2) `README.md#L342` claims "Outbound ticket webhooks" but `backend/app/api/ticket_webhooks.py` is 100% **inbound** alert intake.
- **Refinement:** Compiled `project-inspection.md` citing >30 distinct real file paths with line numbers/symbols, clearly separating `[Local Code FACT]` from `[External Web FACT]`.

### Cycle 4: Phase 4 — Integration-Layer 5-Lens Matrix Evaluation
- **Thought:** Rate all 5 channels (`REST / HTTP API`, `MCP Server / Agent Tools`, `Webhooks / Events`, `Socket.IO & Omnichannel Adapters`, `CLI & Widget Apps / Token SDK`) across all 5 CoS lenses (`Command`, `Delegation`, `Orchestration`, `Monitoring`, `Reporting`).
- **Action:** Cross-checked every cell against verified route decorators, auth dependencies, and negative search results.
- **Observation:** Strongest surfaces are REST Reporting (`2`), REST/Webhook Delegation (`2`), Socket.IO Monitoring (`2`), and **reverse-direction** MCP Client Delegation/Orchestration (`2`). Weakest surfaces are Outbound Webhooks (`0`), In-Repo MCP Server (`0`/`1`), and OSS Machine Auth (`1`).
- **Refinement:** Authored `integration-assessment.md` with the complete `5×5` matrix and top-5 CoS feasibility drivers.

### Cycle 5: Phase 5 — Gap, Risk, Dependency & Modification Registers
- **Thought:** Synthesize Phases 3–4 into actionable registers (≥6 gaps, ≥6 risks including indirect prompt injection lethal trifecta, HITL T2/T3 refunds, SSRF, and multi-tenant/SQL ACL leakage, ≥6 dependencies, and ≥6 ranked modification points).
- **Action:** Mapped every gap (`GAP-01`..`GAP-07`) and risk (`RSK-01`..`RSK-07`) directly to code citations and separated Option A (Zero-Mod) from Option B (Contract-First Additive).
- **Refinement:** Authored `gap-risk-dependency-analysis.md` recommending **Option B: Contract-First Additive Extension** starting with immediate Day-1 Option A connectivity via CoS-hosted MCP Server.

---

## 2. Phase 6: Self-Correction Pass & Adversarial Refutation Tests

### Adversarial Refutation 1: Does `chattermate.chat` Actually Ship "Outbound Ticket Webhooks" as Claimed in `README.md#L342`?
- **Hypothesis to Refute:** `README.md#L342` states `Webhooks | Nothing | Outbound ticket webhooks to drive your own automations`. Perhaps an outbound webhook dispatcher exists under `services/` or `workers/` with a different name.
- **Inspection Run:**
  - Read `backend/app/api/ticket_webhooks.py#L1-L141` in full.
  - Executed `grep -rn -iE "outbound.*webhook|webhook_deliver|post_webhook|fire_webhook|notify_webhook" backend/app/` → **0 hits**.
  - Executed broad `grep -rn -i "webhook" backend/app/services/ backend/app/workers/ backend/app/models/` → **25 hits**, all relating exclusively to inbound channel webhook URL registration/receipts (`meta_own_app.py`, `telegram_webhooks.py`, `channel_status.py`, `slack_events.py`, `channel_chat.py`, `app_first_routing.py`).
- **Conclusion:** **Claim Refuted (Doc-Code Drift Confirmed as `FACT`).** `ticket_webhooks.py` is strictly an **inbound** alert-intake endpoint (`POST /api/v1/tickets/webhooks/alerts/{org_id}/{secret}`). Zero outbound ticket webhook dispatchers exist in OSS; `GAP-03` holds.

### Adversarial Refutation 2: Can a Widget App API Key (`api/widget_apps.py`) Authenticate CoS Against Admin/Ticket/Analytics REST Endpoints in OSS?
- **Hypothesis to Refute:** Since `cmat_` PATs are Enterprise-only (`core/auth.py#L36-L60`), perhaps `WidgetApp` Bearer API keys (which *do* work in OSS, `api/widget_apps.py#L47-L48`) can authenticate against `get_current_user` or `get_unified_auth`.
- **Inspection Run:**
  - Inspected `backend/app/core/auth.py#L173-L449` (`request_token`, `get_current_user`, `get_unified_auth`).
  - Inspected `backend/app/api/token.py#L104-L120` (`validate_api_key`).
- **Observation:** `get_current_user` and `get_unified_auth` ONLY accept `cmat_` PATs (no-op in OSS), HS256 user JWTs (`_jwt_user`), or Shopify store sessions. `validate_api_key` (which checks `widget_apps`) is mounted **exclusively** inside `backend/app/api/token.py` for minting/revoking visitor conversation tokens.
- **Conclusion:** **Hypothesis Refuted (`FACT`).** OSS genuinely has no non-interactive machine principal for admin/ticket/analytics endpoints; `GAP-01` holds.

### Adversarial Refutation 3: Can `ShopifyTools` or `AgentActions` Execute Order Refunds or Rescheduling Natively?
- **Hypothesis to Refute:** `Agents info.md#L52-L53` lists *"Order status, refunds, and rescheduling"* and `e2e/FEATURES.md#L19-L26,L104` lists *"In-app actions"* and *"Shopify ... add to cart"*. Perhaps `ShopifyTools` or `agent_actions.py` already includes refund/rescheduling mutations.
- **Inspection Run:**
  - Listed all functions in `backend/app/tools/shopify_toolkit.py` (`grep -n "def " backend/app/tools/shopify_toolkit.py`): `list_products`, `get_product`, `search_products`, `search_orders`, `confirm_email`, `list_my_orders`, `get_order_status`, `recommend_products` (100% read-only; add-to-cart is a frontend storefront action).
  - Executed `grep -rn -iE "def .*refund|def .*reschedul|refundCreate|cancel_order" backend/app/tools/ backend/app/services/` → **0 hits**.
  - Inspected `backend/app/api/agent_actions.py#L64-L174` and `e2e/FEATURES.md#L19-L23`: Host actions execute JavaScript callbacks inside the visitor's browser tab (with `always_ask` visitor confirmation), not authenticated backend Shopify/OpenBooks refund transactions.
- **Conclusion:** **Hypothesis Refuted (`FACT`).** Native refunds and rescheduling are `ABSENT`; `GAP-04` holds and validates the CoS-hosted MCP Server pattern (Rank 1).

### Spot-Check of 10 Verified `FACT` Claims

| # | Claim Checked | File Path & Lines | Verification Status |
|---|---|---|---|
| 1 | OSS core is Apache-2.0; enterprise submodules declared in `.gitmodules` | `LICENSE#L1-L40`, `.gitmodules#L1-L8` | **PASS** |
| 2 | `cmat_` PAT resolution is Enterprise-only and returns `None` in OSS | `backend/app/core/auth.py#L36-L60` | **PASS** |
| 3 | `OUTBOUND_URL_POLICY` defaults to `"any"` with opt-in DNS-pinned `"public_only"` | `backend/app/core/outbound_policy.py#L20-L119` | **PASS** |
| 4 | Ticket L2 proposal approval requires distinct `approve_ticket_actions` permission | `backend/app/api/tickets.py#L93-L95,L623-L689` | **PASS** |
| 5 | L3 auto-resolve enforces non-partial run, validated hypothesis, confidence threshold, reachable customer | `backend/app/workers/ticket_investigator.py#L262-L324` | **PASS** |
| 6 | Inbound alert webhook uses per-org secret (`compare_digest`) + 0.95 cosine dedup | `backend/app/api/ticket_webhooks.py#L43,L82-L141` | **PASS** |
| 7 | `OPENAI_COMPATIBLE` provider explicitly supports Ollama / self-hosted endpoints | `backend/app/core/model_catalog.py#L227-L237` | **PASS** |
| 8 | Socket.IO uses `AsyncRedisManager` on Redis channel `'chattermate'` | `backend/app/core/socketio.py#L137-L140` | **PASS** |
| 9 | `GuardrailedDBTools` enforces `sqlglot` AST `SELECT`-only + row-level scoping | `backend/app/tools/guardrailed_db_toolkit.py#L20-L169` | **PASS** |
| 10 | CI enforces `pytest --cov-fail-under=65`, frontend unit tests, and TypeScript checks | `.github/workflows/test.yml#L15-L66` | **PASS** |

---

## 3. Evidence Ledger Summary

- **Verified `FACT`s (Local Code):** 42+ claims anchored to >30 distinct repository files with exact line numbers and symbols.
- **Verified `FACT`s (External Web):** 3 claims verified against `docs.chattermate.chat` and PyPI `chattermate-cli` (`chattermate-cli`/`chattermate-mcp` external packaging, `CHATTERMATE_API_URL` override, and PAT usage), cross-checked against local code.
- **Verified `ABSENT` Claims:** 7 negative-search audits with exact commands, scopes, and `0`-hit counts.
- **`ASSUMPTION` Items (with Validation Conditions):**
  - `ASSUMPTION-01`: CoS will run on the same local-first Docker Compose host as `chattermate.chat` and Ollama (validated when `business-os/docker-compose.yml` network topology is finalized).
  - `ASSUMPTION-02`: Refund execution requires executive HITL T2/T3 approval before settling via Shopify + OpenBooks (validated by brand risk policy).
- **`OPEN` Items:** 4 unresolved architectural decisions (`OPEN-01`..`OPEN-04` in `source-comprehension.md` and `review-report.md`).

---

## 4. Acceptance Criteria Compliance Checklist

- [x] **A1 — Sources reviewed & mapped:** All 7 fixed elements extracted verbatim; all 4 Support capabilities explicitly decomposed in `source-comprehension.md`.
- [x] **A2 — Inspection cited:** >30 distinct real file paths with line numbers/symbols + external web citations + 7 negative searches in `project-inspection.md`.
- [x] **A3 — Integration layer assessed:** Complete `5×5` readiness matrix with bold ratings + citations across all 5 CoS lenses in `integration-assessment.md`.
- [x] **A4 — Registers complete:** 7 `GAP-*`, 7 `RSK-*` (incl. indirect prompt injection lethal trifecta, HITL T2/T3 refunds, SSRF, multi-tenant SQL ACL), 7 dependencies, 6 ranked modification points in `gap-risk-dependency-analysis.md`.
- [x] **A5 — Support security verified in code:** `core/auth.py`, `core/outbound_policy.py`, `agents/guardrail_policy.py`, `tools/guardrailed_db_toolkit.py`, `tools/shopify_order_access.py`, and `workers/ticket_investigator.py` verified directly in source.
- [x] **A6 — Methodology followed:** ReAct cycles 0–5, 3 adversarial refutations, and 10-claim spot-check recorded above.
- [x] **A7 — Ambiguities flagged:** `OPEN-01`..`OPEN-04` and `ASSUMPTION-01`..`ASSUMPTION-02` explicitly documented.
- [x] **A8 — Scope fence & read-only invariant:** Zero files modified/created in `business-os/`; ready for `verify_deliverables.py support`.
