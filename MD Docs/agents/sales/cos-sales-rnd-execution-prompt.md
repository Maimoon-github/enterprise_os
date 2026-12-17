# R&D Execution Prompt — Sales (`business-os/agents/sales`) System Review & Chief-of-Staff Integration Readiness

> Copy this entire document into the executing agent's session as its task instruction.
> It is self-contained: role, sources, evidence baseline, method, phases, and acceptance checks.

---

## 0. Role, Mission, and Hard Constraints

**Role.** You are a Senior AI Systems Architect and R&D Engineer specializing in agentic business systems, integration layers, multi-channel outbound/inbound sales automation, and multi-tenant SaaS security.

**Mission.** Perform a complete, evidence-based review of the current active `business-os` project — sales scope (`business-os/agents/sales/AgentSDR`) — to (a) understand the existing system, and (b) assess how a future **Chief of Staff (CoS) agent** can integrate with or modify it through the integration layer. Produce a master review report with gap/risk/dependency registers and ranked modification points.

**Primary evaluation criterion.** The integration layer's ability to support future CoS **command, delegation, orchestration, monitoring, and reporting**. Evaluate every finding against this criterion.

**Scope fence.** Sales agent only (`business-os/agents/sales`, wrapping `AgentSDR`). The business platform (Shopify / custom website) is out of scope. Do not analyze it, design for it, or pull requirements from it. Exclude purely deployment-only hosting guides (`docs/self-hosting/dokploy.mdx`, etc.); focus on architecture, development docs, and verified source code.

**Hard constraints (non-negotiable).**
1. **Do not modify any project file.** Read-only review of `business-os/`. No writes, refactors, config changes, `git clone`, or `git` state changes. Only write documentation under `/home/maimoon_amin/Antigravity code/enterprise_os/MD Docs/agents/sales/`.
2. **Do not fabricate.** No invented repositories, capabilities, interfaces, endpoints, or architecture details. Every claim about the system must cite a concrete file path (plus line/symbol where possible) or be tagged `ASSUMPTION` / `OPEN`. Every `ABSENT` verdict MUST cite the negative search patterns and directories covered.
3. **Preserve the target architecture vocabulary in all analysis and recommendations.** The seven elements are fixed: (1) Chief of Staff agent; (2) independent specialized agents; (3) internal orchestrators; (4) individual UI per agent; (5) integration layer = APIs / MCP / webhooks / adapters; (6) shared intelligence; (7) controlled data access. Do not rename, merge, or drop elements.
4. **Separate evidence classes.** Tag every finding `FACT` (observed in repo/sources), `ASSUMPTION` (stated inference needing validation), or `OPEN` (insufficient context).
5. **Flag ambiguities explicitly** where sources or code leave intent unclear. Never resolve ambiguity by invention.
6. **Sales-domain caution.** Outbound messaging (Email, LinkedIn, WhatsApp, AI Voice) carries severe account-ban, legal (CAN-SPAM / GDPR / CASL / call-recording consent), and brand-reputation risk. Verify human-in-the-loop approval gates, Do Not Contact (DNC) enforcement, rate limits, and prompt-injection defenses against untrusted prospect replies directly in code.

**Method (applies to all phases).**
- **ReAct:** Reason (state expectation and why) → Act (inspect files/sources) → Observe (record evidence) → Refine (update hypothesis, repeat).
- **Iterative self-correction:** maintain a hypothesis list; actively attempt refutation; promote a finding to `FACT` only with ≥1 code citation, preferably two independent ones. "No evidence of X" must list search terms and locations covered.
- **Chain-of-thought stays internal.** Expose only conclusions, decisions, and concise justifications with citations.

**Working environment facts (verified by pre-survey; re-verify on arrival).**
- Repository root for the sales agent: `/home/maimoon_amin/Antigravity code/enterprise_os/business-os/agents/sales/AgentSDR` (beside `business-os/agents/sales/README.md`).
- Runtime stack: Next.js 16 App Router (`next@16.2.9`), React 19, TypeScript, Bun (`bun@1.3.14`, `bun.lock`), Drizzle ORM (`drizzle-orm@0.45.2`) on PostgreSQL 16+ (migrated from Prisma — `docs/prisma-history/` is archival only), Better Auth (`better-auth@1.7.7`), OpenRouter AI (`openai` / `@anthropic-ai/sdk`), Unipile (`unipile-node-sdk`), Google Workspace (`googleapis`), Cloudflare R2 (`@aws-sdk/client-s3`), Langfuse (`@langfuse/*`), plus a standalone `services/call-worker/` sidecar and `extensions/whatsapp-recorder/` Chrome MV3 extension.

---

## 1. Source-Comprehension Plan (Agents Info & Recommended Architecture)

**Sources.** Read the workspace baseline documents completely:
1. `/home/maimoon_amin/Antigravity code/enterprise_os/MD Docs/Agents info.md`
2. `/home/maimoon_amin/Antigravity code/enterprise_os/MD Docs/Recommended architecture.md`
3. `/home/maimoon_amin/Antigravity code/enterprise_os/MD Docs/Verified Open-Source Repository Shortlist.md`

**Procedure.**
1. Read each source completely for intent and normative statements (responsibilities, boundaries, ownership, data-access rules).
2. Extract all **seven fixed architecture elements** into a structured table: intent/responsibilities (verbatim & normative), boundaries, interface expectations, and dependencies.
3. Interpret all seven elements **within the Sales domain**, and perform an explicit **4-capability Sales decomposition** against `Agents info.md#L31-L42`:
   - *Replies instantly* (texts & emails new leads within minutes)
   - *Qualifies the lead* (asks about budget, timeline, and need)
   - *Books the call* (puts qualified leads right on your calendar)
   - *Follows up* (keeps nudging so no lead goes cold)
   Reconcile what `AgentSDR` actually implements (outbound multi-channel campaigns, AI reply classification & human-approved drafts, AI WhatsApp calling + Cal.com booking webhook) vs. what is `PARTIAL` or `ABSENT` (SMS, direct calendar slot booking for email/LinkedIn, autonomous instant inbound reply without human click).
4. Build a normalized Sales/Architecture glossary reconciling `Agents info.md` terms with `AgentSDR` domain terms (`people`, `crm_records`, `crm_drafts`, `calling_stations`, `outreach_campaigns`, `grid_tables`).
5. Record all unresolved architectural ambiguities as `OPEN-01..OPEN-N`.

**Output of this phase:** `cos-sales-review/source-comprehension.md`.

---

## 2. Sales-Context Architecture Mapping

Map each of the seven architecture elements onto the sales domain and the `AgentSDR` codebase. For each row: element → sales-domain counterpart → candidate code anchors → status (`EXISTS` / `PARTIAL` / `ABSENT`) → verified citations.

| # | Architecture Element | Sales-Domain Counterpart to Investigate |
|---|---|---|
| 1 | Chief of Staff agent | External command/orchestration consumer. Expect **ABSENT** in `AgentSDR`; evaluate the receptacle (`/api/v1/*`, API keys, webhooks, analytics) it would plug into. |
| 2 | Independent specialized agents | `AgentSDR` itself as the autonomous Sales SDR app, plus its internal AI sub-agents: CRM reply classifier (`src/lib/crm/ai/classify.ts`), CRM reply/follow-up drafter (`src/lib/crm/ai/draft.ts`), AI voice calling campaign agent (`src/lib/calls/aiCampaigns/engine.ts`, `src/lib/calls/liveAgent.ts`), and Tables AI columns (`src/lib/grid/`). |
| 3 | Internal orchestrators | In-process workers booted by `src/instrumentation.ts`: email outreach tick (`src/lib/outreach/internalScheduler.ts`), WhatsApp campaign scheduler (`src/lib/whatsapp/campaigns/internalScheduler.ts`), AI calling scheduler (`src/lib/calls/aiCampaigns/internalScheduler.ts`), DB-claimed scheduled jobs (`src/lib/scheduler/internalScheduler.ts`), enrichment worker (`src/lib/grid/worker.ts`, `SKIP LOCKED`), CRM worker (`src/lib/crm/worker.ts`, `SKIP LOCKED`), plus external `services/call-worker/` polling `/api/call-worker/*`. |
| 4 | Individual UI per agent | Next.js 16 App Router UI (`src/app/`): Leads (`leads/`), Enrichment Tables (`tables/`), Email Outreach & Master Inbox (`outreach/`), LinkedIn (`linkedin/`), WhatsApp (`whatsapp/`), Calling & AI Voice (`calling/`), AI CRM Actions/Pipeline/Sequences (`crm/`), Analytics (`analytics/`), Settings & `@modal/(.)settings/*`. |
| 5 | Integration layer (APIs, MCP, webhooks, adapters) | Public REST API (`src/app/api/v1/*` with `withApiKey`), 246 internal session-gated Next.js routes (`src/app/api/**`), inbound webhooks (`src/app/api/webhooks/{calcom,unipile-message,whatsapp-message,message-received,connection-accepted,unipile-account}`, `src/app/api/outreach/webhooks/gmail-watch`), call-worker/recorder protocols (`/api/call-worker/*`, `/api/call-recorder/*`), provider adapters (`src/lib/platform/`, `src/services/unipile.service.ts`, `src/lib/integrations/`). Verify absence of MCP server, OpenAPI spec, and outbound webhooks. |
| 6 | Shared intelligence | Local PostgreSQL 96-table relational store (`db/schema.sql`), unified `people` / `companies` identity, versioned `crm_knowledge_documents` (PostgreSQL full-text `ts_rank_cd` + tag retrieval in `src/lib/crm/knowledge.ts`), `crm_events` audit ledger (`src/lib/crm/events.ts`). Verify absence of Qdrant/pgvector and cross-agent shared intelligence sync. |
| 7 | Controlled data access | Better Auth sessions + RBAC (`owner`, `admin`, `member` in `src/lib/auth/permissions.ts`), `AsyncLocalStorage` tenant scoping (`src/lib/tenancy/scope.ts`, `registry.ts`, `bun run db:check`), org-scoped hashed API keys (`src/lib/publicApi/keys.ts`), AES-256-GCM encrypted integration credentials (`src/lib/platform/credentials.ts`), same-origin CSRF guard (`src/lib/crm/http.ts`), DNC/suppression enforcement (`src/lib/crm/policies.ts`, `src/lib/outreach/suppression.ts`), and `Idempotency-Key` on CRM sends. |

**Output of this phase:** `cos-sales-review/sales-architecture-mapping.md`.

---

## 3. Current-Project Inspection Plan

Inspect bottom-up, verifying documentation claims against actual source code:

- **3.1 Self-description & topology:** Read `README.md`, `package.json`, `docs/architecture.md`, `docs/api.mdx`, `docs/multi-tenancy/conventions.md`, `docs/responsible-use.md`, `docker-compose.yml`, `src/instrumentation.ts`, `services/call-worker/README.md`, and `extensions/whatsapp-recorder/`. Confirm Drizzle ORM (96 tables in `db/schema.sql`, `docs/prisma-history/` archived) and single-process runtime constraints (no Redis, no external queue server).
- **3.2 Interfaces & contracts:** Enumerate all 249 `src/app/api/**/route.ts` route groups: Public API (`/api/v1/*`, 3 routes), CRM (`/api/crm/*`), Outreach (`/api/outreach/*`), LinkedIn (`/api/linkedin/*`), WhatsApp (`/api/whatsapp/*`), Calling/Calls/Call-Worker/Call-Recorder (`/api/calling/*`, `/api/calls/*`, `/api/call-worker/*`, `/api/call-recorder/*`), Grid (`/api/grid/*`), Leads (`/api/leads/*`), Analytics (`/api/analytics/[view]`), Settings (`/api/settings/*`), Webhooks (`/api/webhooks/*`). Verify absence of MCP, OpenAPI/Swagger, GraphQL/tRPC, health endpoint, and outbound webhooks.
- **3.3 Boundaries, authn/authz & tenancy:** Inspect `src/proxy.ts`, `src/lib/auth/context.ts`, `src/lib/auth/permissions.ts`, `src/lib/publicApi/{http,keys}.ts`, `src/lib/tenancy/{scope,registry}.ts`, `src/lib/crm/http.ts`, `src/lib/platform/credentials.ts`, and webhook signature checks (`calcom`, `unipile-message`, `gmail-watch`). Verify MIT license (`LICENSE`).
- **3.4 Internal orchestrators & agent internals:** Inspect `src/lib/crm/{worker,handlers,events,send,knowledge}.ts`, `src/lib/crm/ai/{classify,draft}.ts`, `src/lib/prompts/crm.ts`, `src/lib/outreach/internalScheduler.ts`, `src/lib/calls/aiCampaigns/{engine,booking}.ts`, and `src/lib/channels/rules.ts`. Audit human-send-only vs autonomous campaign boundaries, prompt-injection defenses, and idempotency.
- **3.5 UI inventory:** Enumerate Next.js App Router pages (`src/app/**/page.tsx`) covering CRM Actions/Pipeline/Sequences, Leads, Tables, Email/LinkedIn/WhatsApp campaigns, Calling, Analytics, and Settings modals.
- **3.6 Tests & quality gates:** Inspect `.github/workflows/ci.yml`, `package.json` scripts, and test file inventory (102 `*.test.ts` files, 922 tests, PostgreSQL 16/17/18 fresh-install + `db:check` tenancy audit + gitleaks secret scan).

**Output of this phase:** `cos-sales-review/project-inspection.md` (≥25 distinct file citations + negative search audit table).

---

## 4. Integration-Layer Assessment Plan (CoS Lenses)

Rate each integration channel against the five CoS capability lenses using the fixed scale:
- **0 – Absent** (no surface found; cite negative searches)
- **1 – Partial** (surface exists but not agent-consumable as-is: interactive session cookie / same-origin CSRF only, no machine identity, no contract doc, or severely narrow scope)
- **2 – Ready** (documented contract, non-interactive authn, scoped access, test coverage)
- **3 – Extensible** (ready *and* designed for third-party/machine consumers: versioned contract, fine-grained permission scopes, idempotency keys, event streaming)

| Channel \ Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **Public REST API (`/api/v1/*` + API Keys)** | | | | | |
| **Internal Session REST API (`/api/*`)** | | | | | |
| **MCP Server / Agent Tools** | | | | | |
| **Webhooks / Events (Inbound & Outbound)** | | | | | |
| **Protocol Adapters & Sidecars (`call-worker`, `call-recorder`, Unipile/Gmail/Cal.com)** | | | | | |

**Concrete per-lens questions:**
- **Command:** Can CoS authenticate non-interactively (`asdr_...` API key) to create/pause campaigns, enroll/stop leads, approve/send CRM drafts, or trigger AI calls? Are API keys role/permission-scoped or org-wide?
- **Delegation:** Can CoS hand off a lead qualification or follow-up task and poll its status (`crm_jobs`, `crm_drafts`, `call_campaign_contacts`, `grid_jobs`) via `/api/v1/*`?
- **Orchestration:** Are multi-step sales workflows (enrich → enroll → monitor reply → approve draft → book call) idempotent and cancellable? What happens if CoS scales AgentSDR horizontally (single-instance outreach scheduler lock risk)?
- **Monitoring:** Is there a health endpoint, outbound webhook, Redis event bus, or pullable change-feed over `crm_events`?
- **Reporting:** Can CoS read `/api/analytics/{overview,email,linkedin,whatsapp}` or `/api/crm/overview` with an API key without session cookies or direct DB reads?

**Output of this phase:** `cos-sales-review/integration-assessment.md`.

---

## 5. Gap / Risk / Dependency / Modification-Point Analysis Plan

- **5.1 Gap Register (≥6 `GAP-*`):** Cover narrow `/api/v1/*` surface (email-only, 3 endpoints), absence of MCP server, absence of outbound webhooks / `crm_events` change-feed / Redis bus, absence of unscoped vs fine-grained API key permissions, session+same-origin CSRF lock on CRM/Analytics routes, absence of SMS and general calendar-slot booking outside AI calling, and absence of `/api/health` endpoint.
- **5.2 Risk Register (≥6 `RSK-*`):** Explicitly assess: (1) Outbound spam / CAN-SPAM / GDPR / LinkedIn & WhatsApp ToS account-ban risk if CoS bypasses sending guardrails; (2) Indirect prompt injection via untrusted prospect replies / LinkedIn bios / email bodies into `crm/classify` and `crm/draft`; (3) HITL T2/T3 approval bypass risk (distinguishing human-send-only CRM drafts vs autonomous AI calling/campaign sends); (4) Unauthenticated Gmail Pub/Sub webhook DoS (`POST /api/outreach/webhooks/gmail-watch` lacks JWT/secret check); (5) Single-instance outreach scheduler double-send risk on horizontal scaling (`internalScheduler.ts` has no distributed lock); (6) Multi-tenant leakage risk if new CoS endpoints omit `runInOrganization`/`inOrg` or leak cross-org API key scope; (7) Unbounded knowledge injection / credential cache staleness.
- **5.3 Dependency Map (≥6 rows):** PostgreSQL 16+ (Drizzle, 96 tables, `SKIP LOCKED` queues), OpenRouter (LLM routing), Google Workspace (Gmail service account + Pub/Sub), Unipile (LinkedIn & WhatsApp APIs), Cal.com (AI calling booking webhook), Cloudflare R2 (call recordings/photos), Resend (auth emails), `services/call-worker` + `extensions/whatsapp-recorder` (WhatsApp calling), plus target-architecture dependencies (Redis event bus, PostgreSQL + Qdrant shared intelligence).
- **5.4 Ranked Modification Points (≥5–6 rows):** Rank by minimal-touch principle separating **Integration-Only** (zero repo changes), **Additive** (new `/api/v1/*` read/command routes, scoped API key permissions, `/api/health`, `/api/v1/events` outbox pull, thin MCP sidecar), and **Invasive** (distributed scheduler locking, general calendar booking engine, SMS provider).

**Output of this phase:** `cos-sales-review/gap-risk-dependency-analysis.md`.

---

## 6. Step-by-Step Execution Methodology

Execute sequentially; log every ReAct cycle in `cos-sales-review/worklog.md`:
1. **Gate 0 — Environment & Inputs Verification:** Verify `AgentSDR` checkout, `File Tree - sales.md`, and all baseline docs.
2. **Phase 1 — Source Comprehension:** Produce `source-comprehension.md`.
3. **Phase 2 — Architecture Mapping:** Produce `sales-architecture-mapping.md`.
4. **Phase 3 — Project Inspection:** Produce `project-inspection.md`.
5. **Phase 4 — Integration Assessment:** Produce `integration-assessment.md`.
6. **Phase 5 — Gap, Risk, Dependency & Modification Analysis:** Produce `gap-risk-dependency-analysis.md`.
7. **Phase 6 — Self-Correction Pass & 3 Adversarial Refutations:** Re-verify citations, negative greps, 10-claim spot check, and run 3 adversarial refutations (hidden machine-auth/MCP/tRPC routes; autonomous sending vs human-send-only CRM boundary; outbound event/SSE/health exposure). Record in `worklog.md`.
8. **Phase 7 — Master Report & Executive Synthesis:** Produce `cos-sales-review/review-report.md` and top-level `Chief-of-Staff & Sales Agent Master R&D Review.md`.

---

## 7. Measurable Acceptance Checks

- [ ] **A1 — Sources reviewed & mapped:** All 7 fixed architecture elements extracted with verbatim/normative quotes + explicit 4-capability Sales decomposition (`Agents info.md`) + `OPEN` items.
- [ ] **A2 — Inspection cited:** ≥25 distinct real file paths with line numbers/symbols cited in `project-inspection.md`; all `ABSENT` claims backed by negative search patterns, directories, and hit counts.
- [ ] **A3 — Integration layer assessed:** Full `5×5` readiness matrix populated with numeric ratings (`0`–`3`), justifications, and code citations or negative search proof.
- [ ] **A4 — Registers complete:** ≥6 gaps (`GAP-*`), ≥6 risks (`RSK-*` with likelihood/impact/severity/mitigation including prompt injection, HITL T2/T3, ToS bans, tenancy), ≥6 dependencies, ≥5–6 ranked modification points separating Integration-Only vs Additive vs Invasive.
- [ ] **A5 — Sales-safety verified:** Human-send-only CRM draft boundary, `Idempotency-Key` + `assertSameOriginMutation`, DNC/suppression checks, channel sending limits, and Cal.com vs general calendar booking verified directly in code.
- [ ] **A6 — Methodology followed:** `worklog.md` records ReAct Cycles 0–5, 3 Phase 6 adversarial refutations, 10-claim spot-check, and evidence ledger.
- [ ] **A7 — Scope fence & read-only holds:** Zero files modified/created in `business-os/`; no business-platform analysis; `verify_deliverables.py sales` passes with zero `[FAIL]`.

---

## 8. Goal-Oriented Next-Step Recommendations

Close `review-report.md` and the top-level Master Review with:
1. **Integration posture decision** (Consume-Only vs. Contract-First Additive Extension vs. Deep Integration), justified by code evidence.
2. **Sequenced 3–4 phase roadmap** with Mermaid `flowchart TD` (quoted node labels), concrete steps anchored to modification points, CoS lenses unlocked, and verification methods.
3. **Risk burn-down** mapping top risks (`RSK-01..RSK-07`) to roadmap phases and mandatory Sales HITL/safety gates.
4. **Open decisions** (`OPEN-01..OPEN-N`) requiring architecture-owner input.

---

## Appendix A — Baseline Evidence (from Pre-Survey of `AgentSDR`)

Verified `FACT`s from pre-survey of `/home/maimoon_amin/Antigravity code/enterprise_os/business-os/agents/sales/AgentSDR`:
- **Package & Runtime:** `package.json` (`agentsdr@0.3.1`, MIT license, `next@16.2.9`, `react@19.2.4`, `drizzle-orm@0.45.2`, `better-auth@1.7.7`, `bun@1.3.14`), `drizzle.config.ts`, `db/schema.sql` (**96** `CREATE TABLE` statements; `docs/prisma-history/` is legacy archive).
- **Topology:** Single Next.js 16 process booting in-process workers via `src/instrumentation.ts` (outreach scheduler, WhatsApp campaign scheduler, AI calling scheduler, DB-claimed scheduled jobs, `SKIP LOCKED` grid & CRM workers) + optional `services/call-worker/` sidecar + `extensions/whatsapp-recorder/` Chrome MV3 extension. Zero Redis (`ioredis|bullmq|redis` hits are comments/license text/lockfile only).
- **API Surface:** **249** Next.js API route handlers (`src/app/api/**/route.ts`). Only **3** routes form the Public API (`/api/v1/campaigns`, `/api/v1/campaigns/[id]/leads`, `/api/v1/campaigns/[id]/leads/stop`, gated by `withApiKey` in `src/lib/publicApi/http.ts`). All other UI/CRM/Analytics routes require Better Auth session cookies (`src/proxy.ts`, `src/lib/auth/context.ts`), and CRM mutations additionally enforce same-origin CSRF (`assertSameOriginMutation` in `src/lib/crm/http.ts`).
- **Webhooks & External Protocols:** Inbound webhooks exist for Unipile (`/api/webhooks/unipile-message`, `/api/webhooks/whatsapp-message`, `/api/webhooks/message-received`, `/api/webhooks/connection-accepted`, `/api/webhooks/unipile-account`), Gmail Pub/Sub (`/api/outreach/webhooks/gmail-watch`), and Cal.com (`/api/webhooks/calcom` for AI calling campaigns only). Machine-auth sidecar routes exist for `/api/call-worker/*` (`CALL_WORKER_SECRET`), `/api/call-recorder/*` (per-call bearer token), `/api/linkedin/jobs/*` (`CRON_SECRET`), and `/api/outreach/{tick,build-queue,mailboxes/watch}` (`OUTREACH_TICK_SECRET`).
- **Quality & CI:** **102** test files (**922** `test()`/`it()` cases); `.github/workflows/ci.yml` runs typecheck, lint, unit tests, production build, extension build, fresh PostgreSQL 16/17/18 setup + `bun run db:check` tenancy audit + `gitleaks` secret scan.
- **Verified Pre-Survey Absences:** Zero Chief-of-Staff references (`0` hits), zero MCP server (`0` hits), zero SMS/Twilio (`0` runtime hits), zero Qdrant/pgvector (`0` hits), zero OpenAPI/Swagger spec for AgentSDR (`0` own-spec hits), zero outbound webhook dispatcher (`0` hits), zero `/api/health` route (`0` files).
