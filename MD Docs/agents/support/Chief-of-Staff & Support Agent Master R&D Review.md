# Chief-of-Staff & Support Agent Master R&D Review

**Target System:** Support Agent (`business-os/agents/support`)  
**Underlying Repository:** `chattermate.chat` (Open-Source Omnichannel AI Support Platform, Apache-2.0 Open-Core)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Certified & Grounded on Code + External Docs Evidence  
**Artifact Directory:** [`cos-support-review/`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review)

---

## Executive Summary & Feasibility Verdict

We executed all phases of the Support Agent R&D review directly against `business-os/agents/support/chattermate.chat`, supplemented by external documentation verification (`docs.chattermate.chat`, `chattermate-cli`/`chattermate-mcp`) and three Phase 6 adversarial refutation tests.

### Primary Takeaways:
1. **Production-Grade Omnichannel & RAG Core (`EXISTS`):** `chattermate.chat` (FastAPI + Agno 1.7.6 + Vue 3 + PostgreSQL 16 `pgvector` + Redis 7, backed by **310 backend pytest files**, **212 frontend unit tests**, and **71 Playwright E2E specs**) natively covers FAQs (`knowledge/optimized_pgvector.py`, `agents/faq_generator.py`), all 3 required channels (**website chat, email, Instagram DMs**) plus 6 more, local **Ollama** (`core/model_catalog.py#L227-L237`), and staged L1/L2/L3 AI ticketing (`workers/ticket_investigator.py#L262-L324`).
2. **Refunds & Rescheduling Require CoS MCP Mediation (`PARTIAL`):** `ShopifyTools` (`tools/shopify_toolkit.py`) is strictly read-only (products & order status only; `0` refund/rescheduling methods). However, ChatterMate's built-in **MCP Client** (`tools/mcp_manager.py#L132-L150`) lets CoS expose a **HITL-gated Commerce & Calendar MCP Server** (coordinating Shopify, OpenBooks, and LobbyStack/Inbox) with **zero** changes to ChatterMate's agent loop.
3. **OSS Machine Auth Is Enterprise-Gated (`ABSENT` in OSS):** Personal Access Tokens (`cmat_...`) used by external `chattermate-cli`/`chattermate-mcp` resolve to `None` in OSS (`core/auth.py#L36-L60`), and Widget App API keys (`api/token.py#L104-L120`) only mint visitor tokens.
4. **Outbound Ticket/Escalation Webhooks Do Not Exist in OSS (`ABSENT`):** Adversarial refutation disproved `README.md#L342` (*"Outbound ticket webhooks"*): `api/ticket_webhooks.py#L82-L141` is 100% inbound alert intake, and `services/handover_payload.py#L26-L33` emits no structured escalation summary to CoS.
5. **Recommended Posture:** **Posture B — Contract-First Additive Extension**. Connect on Day 1 with zero repo modifications (service-user JWT + CoS-hosted MCP Server + REST analytics ETL), then land 4 small additive extensions (OSS machine token, outbound escalation/ticket events, `OUTBOUND_ALLOWED_HOSTS` SSRF allowlist, and optional `Idempotency-Key` middleware).

---

## 5×5 Integration Readiness Matrix

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **REST / HTTP API** (`backend/app/api/*`) | **1 – Partial**<br>Full CRUD & L2 proposal approval (`api/tickets.py`), but OSS lacks `cmat_` PATs (`core/auth.py#L36-L60`). | **2 – Ready**<br>Create tickets, trigger AI investigations, ingest knowledge & poll RCA (`api/tickets.py#L530-L622`). | **1 – Partial**<br>No `Idempotency-Key` middleware (`0` hits); no native refund/reschedule endpoints. | **1 – Partial**<br>`GET /health` + REST polling; no change-feed or push subscription. | **2 – Ready**<br>Time-windowed `/analytics/*` (performance, CSAT, sentiment), `/tickets/stats`, DB audit logs. |
| **MCP Server / Agent Tools** (`tools/mcp_manager.py`, ext. `chattermate-mcp`) | **1 – Partial**<br>No in-repo MCP Server (`0` hits); ext. `chattermate-mcp` needs Enterprise PAT. | **2 – Ready**<br>Built-in **MCP Client** invokes CoS-hosted MCP tools over HTTP/SSE mid-chat. | **2 – Ready**<br>15s live connect budget (`mcp_manager.py#L57`), per-connector guidance, graceful isolation. | **1 – Partial**<br>Records `failed_tools` per run; no external health push. | **0 – Absent**<br>No in-repo MCP reporting server (`0` hits). |
| **Webhooks / Events** (`api/webhooks/*`, `api/ticket_webhooks.py`) | **0 – Absent**<br>No inbound command webhook. | **2 – Ready**<br>Inbound alert webhook with secret auth & 0.95 cosine dedup (`api/ticket_webhooks.py`). | **1 – Partial**<br>Inbound channel retry dedup (`is_duplicate_message`); zero outbound webhooks. | **0 – Absent**<br>Zero outbound handover/ticket webhooks (`0` hits; refutes `README.md#L342`). | **0 – Absent**<br>No event-export webhooks (`0` hits). |
| **Socket.IO & Omnichannel Adapters** (`core/socketio.py`, `channels/*`) | **1 – Partial**<br>`/agent` namespace uses dashboard cookies/JWT. | **2 – Ready**<br>9 production channel adapters + HubSpot/Pipedrive CRM sync. | **1 – Partial**<br>Redis `AsyncRedisManager` uses internal Socket.IO wire format. | **2 – Ready**<br>Live `ticket_update` frames via Redis pub/sub (`services/ticket_events.py`). | **1 – Partial**<br>Delivery & `needs-reconnect` flags require REST polling. |
| **CLI & Widget Apps / Token SDK** (`api/widget_apps.py`, `api/token.py`) | **1 – Partial**<br>Widget API keys strictly scoped to `/api/v1/token`. | **1 – Partial**<br>Injects up to 4 KB `custom_data` into visitor conversation JWTs. | **1 – Partial**<br>Redis JTI revocation; visitor identity only. | **0 – Absent**<br>No telemetry on token endpoints. | **0 – Absent**<br>No audit reporting on token endpoints. |

---

## Key Registers & Findings

### Top Verified Gaps (`FACT`)
- **`GAP-01` (OSS Machine Auth):** `cmat_` PATs resolve to `None` in OSS (`backend/app/core/auth.py#L36-L60`), forcing 30-min human JWT refresh loops.
- **`GAP-02` (No In-Repo MCP Server):** `FastMCP|mcp\.server` → `0` hits; repo ships only an **MCP Client** (`tools/mcp_manager.py`).
- **`GAP-03` (No Outbound Escalation/Ticket Webhooks):** `0` hits in `services/`, `workers/`, `models/`; `handover_payload.py#L26-L33` pushes no structured summary to CoS.
- **`GAP-04` (No Native Refund/Rescheduling):** `tools/shopify_toolkit.py` is read-only (`0` refund/reschedule methods).
- **`GAP-05` (No REST `Idempotency-Key`):** `0` hits across `backend/app/`; retried ticket/comment writes risk duplicates.
- **`GAP-06` (`pgvector` vs. `Qdrant`):** `0` hits for `qdrant`; RAG is local `pgvector` (`knowledge/optimized_pgvector.py`).

### Top Risks & Mitigations
- **`RSK-01` (Indirect Prompt Injection & PII/Refund Exfiltration — Critical):** Preserve code-owned `agents/guardrail_policy.py` + `tools/shopify_order_access.py`; enforce capability attenuation so Support AI can only invoke *proposal-creating* CoS MCP tools.
- **`RSK-02` (Autonomous Refunds Without HITL T2/T3 — High):** Enforce mandatory executive HITL T2/T3 approval inside the CoS Refund MCP Server before calling Shopify/OpenBooks; keep billing tickets at L2 autonomy (`workers/ticket_investigator.py#L267-L268`).
- **`RSK-03` (SSRF Under Default `OUTBOUND_URL_POLICY="any"` — High):** Enforce Docker bridge isolation + additive `OUTBOUND_ALLOWED_HOSTS` allowlist (`ollama:11434`, `cos-mcp:8080`) on top of `public_only`; keep `MCP_STDIO_ENABLED=false`.
- **`RSK-04` (Unscoped SQL Connector / Multi-Tenant ACL Leakage — High):** Require `row_scope` on all customer tables (`README.md#L247-L251`), bind read-only SQL views, and audit `DBConnectorAuditLog`.

---

## Prioritized Engineering Roadmap

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Zero-Mod Connectivity & CoS MCP Server (Weeks 1-2)"]
        P1_1["Provision ChiefOfStaff RBAC Role"]
        P1_2["Deploy HITL-Gated CoS Commerce & Calendar MCP Server"]
        P1_3["Attach MCP Server via POST /api/v1/mcp-tools"]
    end

    subgraph Phase2["Phase 2: Reporting ETL & Qdrant Sync (Weeks 3-4)"]
        P2_1["Daily CoS ETL: /analytics/* & /tickets/stats"]
        P2_2["Qdrant Policy Delta Sync -> /api/v1/knowledge"]
        P2_3["Proactive Alert Tickets via /tickets/webhooks/alerts"]
    end

    subgraph Phase3["Phase 3: Additive In-Repo Extensions (Weeks 5-6)"]
        P3_1["OSS Machine API-Key Resolver (core/auth.py)"]
        P3_2["Outbound Escalation Summary & Ticket Events"]
        P3_3["Hybrid SSRF Allowlist & Idempotency Middleware"]
    end

    Phase1 --> Phase2 --> Phase3
```

1. **Phase 1: Zero-Mod Connectivity & CoS MCP Server (Weeks 1–2)**
   - **Goal:** Enable all 4 Support capabilities immediately without modifying `chattermate.chat`.
   - **Steps:** Create `ChiefOfStaff` RBAC role; deploy CoS MCP Server (HITL T2/T3 `propose_refund` + `request_reschedule`) and attach via `POST /api/v1/mcp-tools`; configure local Ollama (`OPENAI_COMPATIBLE`) on an isolated Docker bridge.
   - **Verification:** `e2e/specs/mcp/connectors.spec.ts` + contract tests proving refunds pause at HITL approval.
2. **Phase 2: Reporting ETL & Qdrant Knowledge Sync (Weeks 3–4)**
   - **Goal:** Feed daily support KPIs to the CEO brief and synchronize canonical brand policies from `Qdrant`.
   - **Steps:** Daily CoS ETL over `GET /api/v1/analytics/*` and `/tickets/stats`; push `Qdrant` policy deltas to `POST /api/v1/knowledge`; route proactive order exceptions to `POST /api/v1/tickets/webhooks/alerts/{org_id}/{secret}`.
   - **Verification:** Analytics parity check + `e2e/specs/knowledge/knowledge-answer.spec.ts`.
3. **Phase 3: Additive In-Repo Extensions (Weeks 5–6)**
   - **Goal:** Eliminate JWT churn, push real-time escalation summaries to CoS, and harden local-first SSRF.
   - **Steps:** Add OSS scoped machine API keys (`core/auth.py`), HMAC-signed outbound escalation/ticket webhook & Redis Stream publisher (`services/cos_events.py`), `OUTBOUND_ALLOWED_HOSTS` allowlist (`core/outbound_policy.py`), and optional `Idempotency-Key` middleware.
   - **Verification:** `pytest tests/ --cov=app --cov-fail-under=65` + SSRF & escalation push tests.

---

## Deliverables & Certified Artifacts

All technical deliverables are saved under `MD Docs/agents/support/cos-support-review/`:

| Artifact File | Contents & Verification Highlights |
|---|---|
| [`review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/review-report.md) | **Master R&D Report** containing executive summary, 7-element mapping, `5×5` matrix, registers, roadmap, and `OPEN` decisions. |
| [`source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/source-comprehension.md) | 7-element normative baseline, explicit 4-capability Support decomposition (native vs CoS/Shopify/Finance), glossary, and 4 `OPEN` items. |
| [`support-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/support-architecture-mapping.md) | 7-row codebase mapping table with verified citations, negative greps, and element-by-element narratives. |
| [`project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/project-inspection.md) | Deep code inspection (>30 distinct file paths + external `docs.chattermate.chat` citations), interface inventory, security controls, and negative search audit. |
| [`integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/integration-assessment.md) | Complete `5×5` CoS readiness matrix, per-lens deep evaluation, and top-5 feasibility findings. |
| [`gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/gap-risk-dependency-analysis.md) | 7 verified gaps, 7 risks (incl. prompt-injection lethal trifecta, HITL T2/T3 refunds, SSRF, SQL ACL), 7 dependencies, 6 ranked modification points, and Option A vs B. |
| [`worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/worklog.md) | ReAct cycles 0–5 (incl. web search), 3 Phase 6 adversarial refutations, 10-claim spot-check, evidence ledger, and acceptance checklist. |
