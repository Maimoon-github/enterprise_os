# Chief-of-Staff & Sales Agent Master R&D Review

**Target System:** Sales Agent (`business-os/agents/sales`)  
**Underlying Repository:** `AgentSDR` (`Kandid-ai/AgentSDR`, v0.3.1, MIT License)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Certified & Grounded on Code Evidence  
**Artifact Directory:** [`cos-sales-review/`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review)

---

## Executive Summary & Feasibility Verdict

We have executed all 7 phases of the Sales R&D Execution Prompt (including 3 Phase 6 adversarial refutation tests) directly against the checked-out `AgentSDR` codebase. Every finding is anchored to verified source files and line numbers.

### Primary Takeaways:
1. **Production-Grade Multi-Channel SDR & Multi-Tenant Core (`EXISTS`):** `AgentSDR` is an MIT-licensed Next.js 16 + Drizzle ORM + PostgreSQL 16+ platform (**96** tables in `db/schema.sql`, **249** API route handlers, **922** automated unit tests across 102 test files, active PostgreSQL 16/17/18 CI). It enforces fail-closed `AsyncLocalStorage` multi-tenancy (`src/lib/tenancy/scope.ts#L39-L62`, CI-audited via `bun run db:check`), AES-256-GCM integration credential encryption (`src/lib/platform/credentials.ts#L84-L98`), and unified `people.id` tracking across Email, LinkedIn, WhatsApp, and AI Voice Calling.
2. **Strict Human-Send-Only CRM Invariant vs. Autonomous Campaigns (`EXISTS`):** CRM AI workers (`src/lib/crm/worker.ts#L72-L83, L154`) execute only `classification`, `initial_draft`, and `due_followup_draft` — *"It never performs message sends."* Sending a CRM reply requires human approval (`POST /api/crm/drafts/[id]/send`) with same-origin CSRF and `Idempotency-Key` (`src/lib/crm/http.ts#L67-L122`). By contrast, outbound sequences and AI WhatsApp calling campaigns (`src/lib/calls/aiCampaigns/engine.ts`) execute autonomously once launched.
3. **Severely Narrow Machine API & Dark Monitoring/Reporting (`PARTIAL` / `ABSENT`):** Only **3** of 249 routes are machine-accessible via `Bearer asdr_...` API keys (`GET /api/v1/campaigns`, `POST /api/v1/campaigns/:id/leads`, `POST /api/v1/campaigns/:id/leads/stop` — `src/lib/publicApi/http.ts#L14-L29`). MCP server (`0` hits), outbound webhooks (`0` hits), Redis (`0` runtime hits), `/api/health` (`0` files), and machine-accessible Analytics/CRM/Events routes are all `ABSENT`.
4. **Domain Capability Reconciliation (`PARTIAL`):** Multi-channel **Follow-ups** (`EXISTS`) are best-in-class, but **SMS is `ABSENT`** (`0` runtime hits; WhatsApp only), **CRM replies wait for human approval**, and **Cal.com booking exists only for AI WhatsApp calling campaigns** (`src/lib/calls/aiCampaigns/booking.ts#L4-L19`), whereas CRM text drafting explicitly cannot see calendars (`src/lib/prompts/crm.ts#L22`).
5. **Integration Posture Recommendation:** We recommend **Posture B: Contract-First Additive Extension**. CoS can connect immediately with zero repo changes for email-campaign enrollment/stop (`MOD-01`), followed by minimal, low-blast-radius additive `/api/v1/*` read/event/health routes and scoped API keys (`MOD-02`–`MOD-04`) that reuse `AgentSDR`'s existing `AsyncLocalStorage`-scoped query layer.

---

## 5×5 Integration Readiness Matrix

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **Public REST API** (`/api/v1/*`, `withApiKey`) | **1 – Partial**<br>Non-interactive `Bearer asdr_...` auth; only 3 email-campaign routes; unscoped keys (`keys.ts#L72-L91`). | **1 – Partial**<br>Enroll & stop email leads only; no status polling for CRM jobs, drafts, or replies. | **2 – Ready**<br>Idempotent lead import (`skippedDuplicate`) and sequence stop (`alreadyEnded`). | **0 – Absent**<br>No `/api/v1/events`, change-feed, or `/api/health` (`0` hits). | **0 – Absent**<br>No `/api/v1/analytics` or `/api/v1/crm/overview`. |
| **Internal Session REST API** (`/api/*`, 246 routes) | **1 – Partial**<br>Full domain coverage, locked to browser cookies + same-origin CSRF (`crm/http.ts#L67-L93`). | **1 – Partial**<br>Rich CRM/Tables/Calling actions exist but are session-only. | **1 – Partial**<br>`Idempotency-Key` + `revision` on draft sends (`drafts/[id]/send/route.ts#L20-L36`), session-only. | **1 – Partial**<br>Session-only overviews & legacy prospecting SSE; no `crm_events` API. | **1 – Partial**<br>Multi-channel `/api/analytics/[view]` (`route.ts#L12-L38`), session-only. |
| **MCP Server / Agent Tools** | **0 – Absent**<br>No MCP server (`0` hits). | **0 – Absent**<br>No MCP tools (`0` hits). | **0 – Absent**<br>No MCP orchestration (`0` hits). | **0 – Absent**<br>No MCP subscriptions (`0` hits). | **0 – Absent**<br>No MCP reporting (`0` hits). |
| **Webhooks / Events** (Inbound & Outbound) | **0 – Absent**<br>Inbound provider webhooks only. | **0 – Absent**<br>No webhook task delegation. | **1 – Partial**<br>Inbound Gmail/Unipile/Cal.com webhooks drive internal state; no outbound push. | **0 – Absent**<br>Zero outbound webhooks (`0` hits) and zero Redis publishing (`0` runtime hits). | **0 – Absent**<br>`crm_events` audit ledger (`events.ts#L31-L61`) is DB-internal only. |
| **Protocol Adapters & Sidecars** | **1 – Partial**<br>`CALL_WORKER_SECRET`, `CRON_SECRET`, `OUTREACH_TICK_SECRET` are operational triggers only. | **1 – Partial**<br>`call-worker` proves HTTP lease/claim/result delegation for stations. | **1 – Partial**<br>Clean provider adapters; single-instance outreach scheduler lacks distributed lock. | **1 – Partial**<br>Langfuse LLM tracing + station state reports; no unified CoS health adapter. | **0 – Absent**<br>No external reporting adapter. |

---

## Key Registers & Findings

### Top Verified Gaps (`FACT`)
- **`GAP-01` (Narrow `/api/v1/*` Surface):** Only 3 email-campaign routes use `withApiKey` (`src/app/api/v1/*`); LinkedIn, WhatsApp, AI Calling, Leads, Tables, and CRM lack machine APIs.
- **`GAP-02` (Zero Machine Monitoring & Reporting):** `GET /api/analytics/[view]` (`route.ts#L30`) and `/api/crm/overview` require session cookies; `crm_events` has `0` API routes; `/api/health`, outbound webhooks, and Redis are absent.
- **`GAP-03` (Unscoped Org-Wide API Keys & Missing Machine Actor):** `api_keys` (`src/lib/publicApi/keys.ts#L72-L91`) has no permission scopes; `CrmEventActor` (`src/lib/crm/events.ts#L5-L10`) lacks `chief_of_staff`/`api_key`.
- **`GAP-04` (No MCP Server or Own OpenAPI Spec):** `0` hits for MCP (`modelcontextprotocol|McpServer|/api/mcp`) and `0` own OpenAPI/Swagger specs.
- **`GAP-05` (Same-Origin CSRF Lock on CRM Mutations):** `assertSameOriginMutation()` (`src/lib/crm/http.ts#L67-L93`) rejects server-to-server HTTP callers with `403 INVALID_ORIGIN`.
- **`GAP-06` (SMS Absent & Calendar Booking Limited to AI Calling):** Zero runtime SMS providers; CRM text drafting cannot inspect calendars (`src/lib/prompts/crm.ts#L22`).

### Top Risks & Mitigations
- **`RSK-01` (Critical — Outbound Spam, CAN-SPAM/GDPR/CASL & LinkedIn/WhatsApp ToS Bans):** Enforce all CoS outreach strictly through `AgentSDR`'s `channelRules` hard limits (`src/lib/channels/rules.ts`) and DNC/suppression checks (`src/lib/crm/send.ts#L19-L21`).
- **`RSK-02` (High — Indirect Prompt Injection via Untrusted Prospect Replies):** Preserve human-send-only CRM drafts (`src/lib/crm/worker.ts#L154`); add `<untrusted_prospect_message>` delimiter spotlighting and URL allowlisting in `src/lib/prompts/crm.ts`.
- **`RSK-03` (High — HITL T2/T3 Approval Bypass):** Enforce risk tiers: T0/T1 auto (analytics, stop sequence, pause), T2 human-approved (CRM reply drafts in `/crm/actions`), T3 executive approval (AI voice calling launch, sending-rule changes); withhold `crm:drafts:send` from CoS keys by default.
- **`RSK-04` (Medium — Unauthenticated Gmail Pub/Sub Webhook DoS):** Add Google Pub/Sub OIDC JWT / secret verification to `src/app/api/outreach/webhooks/gmail-watch/route.ts#L8-L37`.
- **`RSK-05` (High — Single-Instance Outreach Scheduler Double-Send):** Pin `AgentSDR` to `replicas: 1` in `docker-compose.yml` until PostgreSQL advisory locks are added to `src/lib/outreach/internalScheduler.ts#L3-L7`.

---

## Prioritized Engineering Roadmap

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Zero-Touch Adapter & Security Pinning (Weeks 1-2)"]
        P1_1["Pin AgentSDR to replicas: 1 (RSK-05)"]
        P1_2["Provision Org API Key (asdr_...)"]
        P1_3["Build External Python/MCP Sales Adapter (MOD-01)"]
    end

    subgraph Phase2["Phase 2: Scoped Keys, Health & CEO Brief Reporting (Weeks 3-4)"]
        P2_1["Add api_keys.scopes & chief_of_staff Actor (MOD-03)"]
        P2_2["Add /api/health & /api/v1/analytics + crm/overview (MOD-02)"]
        P2_3["Wire Daily Sales Funnel ETL to CEO Brief & Qdrant"]
    end

    subgraph Phase3["Phase 3: Event Pull-to-Redis & Webhook Hardening (Weeks 5-6)"]
        P3_1["Expose Cursor-Paginated GET /api/v1/events (MOD-04)"]
        P3_2["Add Pub/Sub OIDC JWT Check on gmail-watch (RSK-04)"]
        P3_3["Bridge crm_events to shared/events Redis Bus"]
    end

    subgraph Phase4["Phase 4: Multi-Channel Delegation & Knowledge Sync (Weeks 7-8)"]
        P4_1["Add Scoped /api/v1/crm/knowledge & DNC Routes (MOD-05)"]
        P4_2["Add Scoped LinkedIn/WhatsApp Enrollment & Pause"]
        P4_3["Add Prompt Spotlighting & Optional Calendar/SMS (MOD-06)"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

1. **Phase 1: Zero-Touch Adapter & Security Pinning (Weeks 1–2)**
   - **Goal:** Establish immediate email-campaign delegation with zero repo modifications.
   - **Steps:** Pin `AgentSDR` to `replicas: 1` (`RSK-05`); issue an org API key (`asdr_...`); build `shared/integrations/sales_adapter/` (`MOD-01`) exposing MCP tools over `GET /api/v1/campaigns`, `POST /leads`, and `POST /leads/stop`.
   - **Verification:** Adapter integration tests verify idempotent lead import and sequence stop.
2. **Phase 2: Scoped Keys, Health & CEO Brief Reporting (Weeks 3–4)**
   - **Goal:** Unlock least-privilege CoS Reporting and liveness monitoring.
   - **Steps:** Add `api_keys.scopes` + `chief_of_staff` actor (`MOD-03`); add `/api/health` and `withApiKey` read-only routes for `/api/v1/analytics/[view]`, `/api/v1/crm/overview`, and `/api/v1/crm/actions` (`MOD-02`).
   - **Verification:** `bun run test` (922+ tests), `bun run db:check`, and scope-rejection tests pass.
3. **Phase 3: Event Pull-to-Redis & Webhook Hardening (Weeks 5–6)**
   - **Goal:** Unlock asynchronous CoS Monitoring and close the Gmail Pub/Sub DoS vector.
   - **Steps:** Add cursor-paginated `GET /api/v1/events` over `crm_events` and Google Pub/Sub OIDC JWT verification in `gmail-watch/route.ts` (`MOD-04`); bridge polled events into `shared/events` Redis.
   - **Verification:** Cross-org isolation test proves org B cannot read org A's events; forged `gmail-watch` POST returns `401`.
4. **Phase 4: Multi-Channel Delegation, Knowledge Sync & Hardening (Weeks 7–8)**
   - **Goal:** Complete multi-channel Sales orchestration and Shared Intelligence sync.
   - **Steps:** Add scoped `/api/v1/crm/knowledge`, DNC, and LinkedIn/WhatsApp campaign enrollment/pause routes (`MOD-05`), plus `<untrusted_prospect_message>` spotlighting (`MOD-06`).
   - **Verification:** Full PostgreSQL 16/17/18 CI matrix + `gitleaks` + `bun run db:check`.

---

## Deliverables & Certified Artifacts

All detailed technical deliverables are compiled and verified outside the repository in `MD Docs/agents/sales/cos-sales-review/`:

| Artifact File | Contents & Verification Highlights |
|---|---|
| [`review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/review-report.md) | **Master R&D Report** containing executive summary, 7-element mapping, inspection synthesis, 5×5 matrix, registers, roadmap, and `OPEN` decisions. |
| [`source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/source-comprehension.md) | Normative extraction of 7 elements, explicit 4-capability Sales decomposition (`Agents info.md` vs `AgentSDR`), glossary, and 5 `OPEN` items. |
| [`sales-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/sales-architecture-mapping.md) | 7-row architecture mapping table (`EXISTS` / `PARTIAL` / `ABSENT`) with code citations, negative searches, and element-by-element narratives. |
| [`project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/project-inspection.md) | Bottom-up `FACT` harvest: topology (Drizzle, 96 tables, no Redis), 249-route inventory, auth/tenancy matrix, AI internals, 69 UI pages, CI, and negative search audit. |
| [`integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/integration-assessment.md) | Complete 5×5 readiness matrix across all 5 CoS capability lenses, per-lens deep dives, and Top-5 feasibility drivers. |
| [`gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/gap-risk-dependency-analysis.md) | Verified Gap (`GAP-01..07`), Risk (`RSK-01..07`), and Dependency (8 rows) registers, plus 6 ranked modification points (`Integration-Only` vs `Additive` vs `Invasive`). |
| [`worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/worklog.md) | Engineering worklog documenting ReAct Cycles 0–5, 3 Phase 6 adversarial refutations, 10-claim `FACT` spot-check, evidence ledger, and acceptance checklist. |
