# Engineering Worklog: Chief-of-Staff & Sales Agent (`AgentSDR`) R&D Execution

**Target Repository:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os/agents/sales/AgentSDR`  
**Output Directory:** `/home/maimoon_amin/Antigravity code/enterprise_os/MD Docs/agents/sales/`  
**Execution Mode:** Read-Only ReAct Inspection & Adversarial Self-Correction

---

## 1. ReAct Execution Cycles

### Cycle 0: Gate 0 — Environment & Inputs Verification
- **Thought:** Verify baseline specifications (`master-deliverable-spec.md`, `Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`), reference tone/depth (`finance` deliverables), pre-generated `File Tree - sales.md`, and `AgentSDR` checkout state without modifying `business-os/`.
- **Action:** Read all 6 baseline/reference files; listed `MD Docs/agents/sales/`, `business-os/agents/sales/`, `AgentSDR/` root, `docs/`, and ran `git status --short` + `git log -n 3`.
- **Observation:** `File Tree - sales.md` (129,328 bytes) exists. `AgentSDR` (`v0.3.1`, MIT) is a Next.js 16 + React 19 + Bun + **Drizzle ORM** + Better Auth + PostgreSQL application (`docs/prisma-history/` is archived). It also includes `services/call-worker/` and `extensions/whatsapp-recorder/`. `business-os/` is clean.
- **Refinement:** Corrected initial assumption about Prisma — `AgentSDR` uses Drizzle ORM (`drizzle.config.ts`, `db/schema.sql`), not Prisma. Drafted and saved `cos-sales-rnd-execution-prompt.md` grounded on pre-survey facts before writing review deliverables.

### Cycle 1: Phase 1 — Source Comprehension & Capability Decomposition
- **Thought:** Extract the 7 fixed architectural elements verbatim from `Recommended architecture.md` and reconcile the 4 Sales Agent capabilities from `Agents info.md#L31-L42` against `AgentSDR`'s actual feature set.
- **Action:** Cross-referenced `Agents info.md`, `Recommended architecture.md`, `business-os/agents/sales/README.md`, `AgentSDR/README.md`, `docs/architecture.md`, `docs/api.mdx`, `src/lib/prompts/crm.ts`, and `src/lib/calls/aiCampaigns/booking.ts`.
- **Observation:** `AgentSDR` excels at **Follows up** (`EXISTS`) across 5 sequence engines, is `PARTIAL` on **Replies instantly** (human-send-only CRM drafts; no SMS), **Qualifies the lead** (AI classification + custom instructions, no built-in BANT schema), and **Books the call** (Cal.com webhook exists *only* for AI WhatsApp calling; CRM text drafting explicitly cannot see calendars).
- **Refinement:** Logged 5 unresolved architectural decisions (`OPEN-01..OPEN-05`) in `source-comprehension.md`.

### Cycle 2: Phase 2 — Architecture Counterpart Mapping
- **Thought:** Map all 7 fixed elements to concrete `AgentSDR` code anchors and prove every `ABSENT` verdict with negative searches.
- **Action:** Verified `src/instrumentation.ts`, `src/proxy.ts`, `src/lib/auth/*`, `src/lib/tenancy/*`, `src/lib/publicApi/*`, `src/lib/crm/*`, `src/lib/calls/*`, and ran negative greps for CoS, MCP, SMS, Qdrant/pgvector, Redis, OpenAPI, and outbound webhooks.
- **Observation:** Elements 2, 3, 4 are `EXISTS`; Elements 5, 6, 7 are `PARTIAL`; Element 1 (CoS) is `ABSENT` (`0` hits).
- **Refinement:** Documented full mapping table and element-by-element narratives in `sales-architecture-mapping.md`.

### Cycle 3: Phase 3 — Bottom-Up Repository & Documentation Inspection
- **Thought:** Inspect the full HTTP surface, auth/tenancy gates, internal orchestrators, AI prompt templates, sending guardrails, UI pages, and CI pipeline.
- **Action:** Enumerated all `src/app/api/**/route.ts` (249 routes), `src/app/**/page.tsx` (69 pages), `*.test.ts` (102 files, 922 tests), `db/schema.sql` (96 `CREATE TABLE` statements), and read `src/proxy.ts`, `src/instrumentation.ts`, `src/lib/auth/{context,permissions}.ts`, `src/lib/tenancy/{scope,registry}.ts`, `src/lib/publicApi/{http,keys}.ts`, `src/lib/crm/{worker,http,events,send,knowledge,knowledge-service}.ts`, `src/lib/crm/ai/{classify,draft}.ts`, `src/lib/prompts/crm.ts`, `src/lib/calls/aiCampaigns/{engine,booking}.ts`, `src/lib/outreach/internalScheduler.ts`, `src/lib/channels/rules.ts`, `src/lib/platform/credentials.ts`, `src/app/api/outreach/webhooks/gmail-watch/route.ts`, `src/app/api/analytics/[view]/route.ts`, and `.github/workflows/ci.yml`.
- **Observation:** Discovered three high-signal facts: (1) `docs/architecture.md#L171` says 84 tables while `db/schema.sql` has 96 tables; (2) `POST /api/outreach/webhooks/gmail-watch` has no Pub/Sub JWT/secret verification; (3) `assertSameOriginMutation()` in `src/lib/crm/http.ts` blocks non-browser callers on CRM mutations.
- **Refinement:** Compiled `project-inspection.md` citing >35 distinct real file paths + complete Negative Search Audit table.

### Cycle 4: Phase 4 — Integration-Layer 5-Lens Matrix Evaluation
- **Thought:** Score all 5 integration channels against all 5 CoS lenses (`0–3`) strictly from verified code.
- **Action:** Evaluated `Public REST API (/api/v1/*)`, `Internal Session REST API (/api/*)`, `MCP Server`, `Webhooks / Events`, and `Protocol Adapters & Sidecars` across Command, Delegation, Orchestration, Monitoring, and Reporting.
- **Observation:** Only 1 cell reaches `2 – Ready` (Public API × Orchestration, due to idempotent lead import and sequence stop). Monitoring and Reporting score `0 – Absent` on Public API, MCP, and Webhooks.
- **Refinement:** Produced `integration-assessment.md` with full `5×5` matrix, per-lens deep dives, and Top-5 feasibility drivers.

### Cycle 5: Phase 5 — Gap, Risk, Dependency & Modification Registers
- **Thought:** Synthesize verified gaps, sales-specific risks (ToS bans, CAN-SPAM/GDPR, prompt injection, HITL T2/T3, single-instance scheduler, tenancy), runtime dependencies, and minimal-touch modification points.
- **Action:** Built `GAP-01..GAP-07`, `RSK-01..RSK-07`, 8-row dependency map (including target Redis and PostgreSQL+Qdrant), and 6 ranked modification points (`MOD-01..MOD-06`) separating Integration-Only, Additive, and Invasive work.
- **Refinement:** Saved `gap-risk-dependency-analysis.md` recommending Option B (Contract-First Additive Extension).

---

## 2. Phase 6: Self-Correction Pass & Adversarial Refutation Tests

### Adversarial Refutation 1: Hidden Machine-Auth, MCP, tRPC, or GraphQL Routes
- **Hypothesis to Refute:** *"Perhaps `AgentSDR` exposes undocumented machine-authenticated endpoints, an MCP server, or tRPC/GraphQL routes outside `/api/v1/*` that CoS could use immediately."*
- **Inspection Run:**
  - `grep -rnE "withApiKey|authorizeWorker|authorizeRecorder|CRON_SECRET|OUTREACH_TICK_SECRET" src/app/api`
  - `grep -rnE -i "modelcontextprotocol|mcp-server|McpServer|/api/mcp|trpc|graphql|apollo-server" src/ services/ package.json`
- **Concrete Result:** `withApiKey` appears in **exactly 3** route files (`v1/campaigns`, `v1/campaigns/[id]/leads`, `v1/campaigns/[id]/leads/stop`). `authorizeWorker` appears in 12 `/api/call-worker/*` routes; `OUTREACH_TICK_SECRET` in 3 `/api/outreach/{tick,build-queue,mailboxes/watch}` routes. MCP, tRPC, and GraphQL each returned **0 hits**.
- **Conclusion:** **Hypothesis refuted.** No hidden CoS-usable API surface exists beyond the 3 `/api/v1/*` email-campaign routes.

### Adversarial Refutation 2: Autonomous CRM Sending vs. Human-Send-Only Boundary
- **Hypothesis to Refute:** *"Does `AgentSDR` actually allow autonomous AI reply sending in the CRM, contradicting the README's 'Nothing sends on its own' claim?"*
- **Inspection Run:** Read `src/lib/crm/worker.ts#L72-L83, L154`, `src/instrumentation.ts#L46-L52`, `src/lib/prompts/crm.ts#L14`, and `src/lib/calls/aiCampaigns/engine.ts#L87-L120`.
- **Concrete Result:** **Partially nuanced (important refinement!).** In the **CRM reply workflow**, `crm/worker.ts` strictly registers only 3 job kinds (`classification`, `initial_draft`, `due_followup_draft`) and explicitly *"never performs message sends"* (`#L154`); sending requires human invocation of `POST /api/crm/drafts/[id]/send` with same-origin CSRF + `Idempotency-Key`. **However**, once an operator launches an **AI Voice Calling campaign** (`callCampaigns.runBy = 'ai'`), `src/lib/calls/aiCampaigns/engine.ts` *does* autonomously place WhatsApp voice calls and queue Cal.com booking-link WhatsApp messages (`queueStationMessage`), and Email/LinkedIn/WhatsApp outbound campaign schedulers send scheduled sequence steps autonomously.
- **Conclusion:** **Refined claim.** CRM *replies* are strictly human-send-only (T2), whereas *outbound campaigns & AI voice calling* execute autonomously once launched (requiring T3 approval at campaign launch).

### Adversarial Refutation 3: Hidden Outbound Event Feed, SSE Stream, or Health Check
- **Hypothesis to Refute:** *"Does `AgentSDR` expose `crm_events`, a change-feed, SSE streams, or a `/api/health` endpoint that CoS could poll for Monitoring?"*
- **Inspection Run:**
  - `grep -rnE "crmEvents|crm_events" src/app/api` → **0 hits**
  - `grep -rnE "text/event-stream" src/app/api` → **1 file** (`src/app/api/campaigns/[id]/stream/route.ts#L86, L152`, legacy prospecting stream, session-gated)
  - `find src/app/api -iname "*health*" -o -iname "*status*" -o -iname "*ready*"` → **0 files**
- **Concrete Result:** Zero machine-accessible event feeds, zero outbound webhooks, and zero health/readiness endpoints exist.
- **Conclusion:** **Hypothesis refuted.** Monitoring via Public API is confirmed `0 – Absent`, validating `MOD-02` (`/api/health`) and `MOD-04` (`GET /api/v1/events`).

### Spot-Check of 10 Verified `FACT` Claims
| # | Claim | Verified File Path & Line / Proof | Status |
|---|---|---|---|
| 1 | Package is `agentsdr@0.3.1`, MIT license, Next.js 16.2.9, Drizzle 0.45.2, Better Auth 1.7.7 | `package.json#L2-L6, L77, L82, L89` | Verified |
| 2 | `db/schema.sql` defines 96 tables (vs. 84 stated in `docs/architecture.md#L171`) | `grep -cE "^CREATE TABLE " db/schema.sql` → `96` | Verified |
| 3 | Total Next.js API route handlers = 249 | `find src/app/api -name "route.ts" \| wc -l` → `249` | Verified |
| 4 | Public API `/api/v1/*` uses `withApiKey` with SHA-256 hashed org-scoped keys, no scopes | `src/lib/publicApi/http.ts#L14-L29`, `src/lib/publicApi/keys.ts#L72-L91` | Verified |
| 5 | CRM mutations enforce same-origin CSRF (`403 INVALID_ORIGIN`) and `Idempotency-Key` | `src/lib/crm/http.ts#L67-L122`, `src/app/api/crm/drafts/[id]/send/route.ts#L13, L32` | Verified |
| 6 | CRM worker has no sending job kind (only `classification`, `initial_draft`, `due_followup_draft`) | `src/lib/crm/worker.ts#L72-L83, L154` | Verified |
| 7 | CRM draft prompt explicitly states *"You cannot see anyone's calendar"* | `src/lib/prompts/crm.ts#L22` | Verified |
| 8 | Cal.com webhook verifies `x-cal-signature-256` and matches AI calling contacts only | `src/lib/calls/aiCampaigns/booking.ts#L50-L60, L89` | Verified |
| 9 | Gmail Pub/Sub webhook has no cryptographic JWT/secret check | `src/app/api/outreach/webhooks/gmail-watch/route.ts#L8-L37` | Verified |
| 10 | Outreach internal scheduler has no distributed lock (single-instance only) | `src/lib/outreach/internalScheduler.ts#L3-L7` | Verified |

---

## 3. Evidence Ledger Summary

- **`FACT` claims:** 48+ verified code/CLI observations across >35 distinct repository files and 10 negative grep audits.
- **`ASSUMPTION` claims:** 2 explicit assumptions:
  1. `ASSUMPTION-01`: `business-os` deploys one `AgentSDR` organization per brand (or maps CoS tenant IDs 1:1 to `AgentSDR` `organizations.id`). *Validation condition:* Confirm tenant-to-brand mapping in `business-os` deployment config.
  2. `ASSUMPTION-02`: `services/call-worker` + `extensions/whatsapp-recorder` are optional unless WhatsApp AI voice calling is activated for a brand. *Validation condition:* Confirm whether the target brand requires AI WhatsApp calling in Phase 1.
- **`OPEN` items:** 5 unresolved architectural decisions (`OPEN-01` through `OPEN-05` in `source-comprehension.md#4`).

---

## 4. Acceptance Criteria Compliance Checklist

- [x] **A1 — Sources reviewed & mapped:** All 7 fixed architecture elements extracted with verbatim quotes + explicit 4-capability Sales decomposition + 5 `OPEN` items (`source-comprehension.md`, `sales-architecture-mapping.md`).
- [x] **A2 — Inspection cited:** >35 distinct real file paths with line numbers/symbols cited in `project-inspection.md`; all `ABSENT` claims backed by exact negative search patterns, directories, and hit counts.
- [x] **A3 — Integration layer assessed:** Complete `5×5` readiness matrix with ratings, justifications, and code/negative-search citations (`integration-assessment.md`).
- [x] **A4 — Registers complete:** 7 gaps (`GAP-01..GAP-07`), 7 risks (`RSK-01..RSK-07`), 8 dependencies, and 6 ranked modification points separating Integration-Only vs Additive vs Invasive (`gap-risk-dependency-analysis.md`).
- [x] **A5 — Sales-safety verified:** Human-send-only CRM boundary, `Idempotency-Key` + `assertSameOriginMutation`, DNC/suppression, channel rules, prompt-injection posture, and Cal.com vs calendar visibility verified in code.
- [x] **A6 — Methodology followed:** ReAct Cycles 0–5, 3 Phase 6 adversarial refutation tests, and 10-claim FACT spot-check logged above.
- [x] **A7 — Scope fence & read-only holds:** Zero files modified/created inside `business-os/`; no business-platform analysis.
