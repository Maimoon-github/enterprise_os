# Master R&D Report — Sales Agent (`business-os/agents/sales`) System Review & Chief-of-Staff Integration Readiness

**Target Agent:** Sales Agent (`business-os/agents/sales`)  
**Underlying Repository:** `AgentSDR` (`Kandid-ai/AgentSDR`, v0.3.1, MIT License)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Architectural Baseline:** Local-First Federated Multi-Agent Business OS (`Recommended architecture.md`, `Agents info.md`)  
**Status:** Complete, Certified & Grounded on Verified Code Evidence

---

## Executive Summary

`AgentSDR` is a well-engineered, MIT-licensed, self-hosted AI SDR platform built on **Next.js 16 (App Router) + React 19 + Bun + Drizzle ORM + PostgreSQL 16+ + Better Auth** (with **96** database tables, **249** API route handlers, **922** automated unit tests across 102 test files, and active PostgreSQL 16/17/18 CI). It unifies a cross-channel Lead Database (`people`/`companies`), 15-provider Enrichment Tables, multi-channel outreach (Email via Google Workspace, LinkedIn & WhatsApp via Unipile, and WhatsApp AI Voice Calling via `services/call-worker` + `extensions/whatsapp-recorder`), and an AI-assisted CRM that classifies every inbound reply and drafts responses for one-click human approval.

For Chief-of-Staff (CoS) integration, **`AgentSDR` is architecturally clean to extend but too narrow to consume zero-touch today**. Its existing machine-authenticated Public API (`/api/v1/*`) covers only 3 email-campaign endpoints (`GET /campaigns`, `POST /leads`, `POST /leads/stop`), leaving Analytics, CRM queues, `crm_events`, LinkedIn/WhatsApp/AI-calling controls, and `/api/health` inaccessible to non-browser callers. We recommend **Posture B: Contract-First Additive Extension** — pairing an external CoS Python/MCP adapter (`MOD-01`) with a small set of additive `/api/v1/*` read/event/health endpoints and scoped API keys (`MOD-02`–`MOD-04`) that reuse `AgentSDR`'s existing `AsyncLocalStorage` multi-tenant query functions without touching core business logic.

### Key Conclusions
1. **Fail-Closed Multi-Tenancy & MIT License Enable Safe Additive Extensions (`EXISTS`):** Every domain module reads tenancy from `AsyncLocalStorage` (`runInOrganization` / `inOrg` in `src/lib/tenancy/scope.ts#L39-L62`), audited on every CI run via `bun run db:check` (`.github/workflows/ci.yml#L98`). Adding `withApiKey`-gated `/api/v1/*` wrappers requires zero business-logic rewrites.
2. **Strict Human-Send-Only CRM Boundary Protects Brand Reputation (`EXISTS`):** `src/lib/crm/worker.ts#L154` never sends messages; it only runs `classification`, `initial_draft`, and `due_followup_draft`. Sending a CRM reply requires human approval (`POST /api/crm/drafts/[id]/send`) with `Idempotency-Key` and optimistic `revision` locking (`src/app/api/crm/drafts/[id]/send/route.ts#L20-L36`). By contrast, outbound campaigns and AI voice calling (`src/lib/calls/aiCampaigns/engine.ts`) run autonomously once launched (requiring T3 approval at launch).
3. **Monitoring & Reporting Are Currently `0 – Absent` for Machine Callers (`FACT`):** There is no MCP server (`0` hits), no outbound webhook dispatcher (`0` hits), no Redis bus (`0` runtime hits), no `/api/health` route (`0` files), and no `/api/v1` exposure for `/api/analytics/[view]`, `/api/crm/overview`, or `crm_events`.
4. **Domain Capability Reconciliation Reveals SMS & General Calendar Gaps (`PARTIAL`):** While `AgentSDR` fully delivers multi-channel **Follow-ups** (`EXISTS`), **SMS is absent** (`0` runtime hits; WhatsApp only), **CRM reply sending is human-gated** (not auto-instant), and **Cal.com booking exists only for AI WhatsApp calling campaigns** (`src/lib/calls/aiCampaigns/booking.ts#L4-L19`), whereas CRM text drafting explicitly states *"You cannot see anyone's calendar"* (`src/lib/prompts/crm.ts#L22`).
5. **Two Operational Security/Scaling Findings Require Remediation Before Production CoS Rollout (`FACT`):** `POST /api/outreach/webhooks/gmail-watch` lacks Pub/Sub JWT/secret verification (`src/app/api/outreach/webhooks/gmail-watch/route.ts#L8-L37`), and `src/lib/outreach/internalScheduler.ts#L3-L7` has no distributed lock (must stay pinned to `replicas: 1`).

---

## 1. Architectural Baseline & 7-Element Mapping

| # | Architecture Element | Sales-Domain Counterpart (`AgentSDR`) | Status | Primary Code Citations |
|---|---|---|---|---|
| 1 | **Chief of Staff (CoS) Agent** | External consumer; zero CoS code in repo. Narrow 3-route `/api/v1/*` receptacle. | **`ABSENT`** | Negative grep `chief-of-staff\|ChiefOfStaff` → `0` hits; `src/app/api/v1/*` |
| 2 | **Independent Specialized Agents** | `AgentSDR` app + internal AI classifier, drafter, AI voice agent, Tables AI columns. | **`EXISTS`** | `package.json#L2-L6`, `src/lib/crm/ai/{classify,draft}.ts`, `src/lib/calls/aiCampaigns/engine.ts` |
| 3 | **Internal Orchestrators** | 6 in-process loops booted in `src/instrumentation.ts` + external `services/call-worker/`. | **`EXISTS`** | `src/instrumentation.ts#L9-L53`, `src/lib/crm/worker.ts`, `src/lib/outreach/internalScheduler.ts` |
| 4 | **Individual UI per Agent** | 69 Next.js App Router pages (`crm/actions`, `crm/pipeline`, `leads`, `tables`, `analytics`, `settings`). | **`EXISTS`** | `src/app/crm/actions/page.tsx`, `src/app/analytics/page.tsx`, `src/app/settings/api-keys/page.tsx` |
| 5 | **Integration Layer** | 3-route `/api/v1/*` + 7 inbound webhooks + sidecar protocols. No MCP, OpenAPI, or outbound events. | **`PARTIAL`** | `src/lib/publicApi/http.ts`, `src/app/api/webhooks/calcom/route.ts`; MCP/outbound greps → `0` hits |
| 6 | **Shared Intelligence** | Local 96-table PostgreSQL (`db/schema.sql`), `crm_knowledge_documents` (`ts_rank_cd`). No Qdrant/RAG sync. | **`PARTIAL`** | `src/lib/crm/knowledge.ts#L15-L76`, `src/lib/crm/events.ts`; vector DB grep → `0` hits |
| 7 | **Controlled Data Access** | Better Auth + RBAC + `AsyncLocalStorage` tenancy + AES-256-GCM creds + CSRF/Idempotency. Unscoped API keys. | **`PARTIAL`** | `src/lib/tenancy/scope.ts`, `src/lib/publicApi/keys.ts`, `src/lib/crm/http.ts`, `src/lib/platform/credentials.ts` |

**4-Capability Sales Reconciliation (`Agents info.md#L31-L42`):**
- *Replies instantly:* `PARTIAL` (real-time Gmail/Unipile ingest + fast AI drafting, but human-send-only CRM and no SMS).
- *Qualifies the lead:* `PARTIAL` (4-category AI classifier + custom instructions + AI voice calls, but no structured BANT schema).
- *Books the call:* `PARTIAL` (Cal.com webhook works for AI WhatsApp calling campaigns; CRM text flows have no calendar visibility).
- *Follows up:* `EXISTS` (5 multi-step sequence engines across Email, LinkedIn, WhatsApp, AI Voice, and CRM follow-ups with DNC/stop-on-reply).

---

## 2. Technical Inspection: Runtime Topology, Interfaces & Boundaries

### 2.1 Runtime Topology
- **Single-Process App (`next start` / `bun server.js`):** Serves UI, 249 API routes, and 6 in-process background loops (`src/instrumentation.ts#L9-L53`) backed solely by PostgreSQL 16+ (Drizzle ORM, **96** tables in `db/schema.sql`; zero Redis).
- **Optional Sidecar & Extension:** `services/call-worker/` + `extensions/whatsapp-recorder/` (Chrome MV3) power WhatsApp AI voice calls, incoming callbacks, remote-rep audio relay, and non-Unipile station messaging.

### 2.2 Verified Interface Inventory
| Surface | Route Count | Auth Gate | CoS Usability | Citations |
|---|---|---|---|---|
| **Public REST API (`/api/v1/*`)** | 3 | `Authorization: Bearer asdr_...` (`withApiKey`) | Email campaigns only (`GET /campaigns`, `POST /leads`, `POST /leads/stop`) | `src/lib/publicApi/http.ts#L14-L29` |
| **CRM API (`/api/crm/*`)** | 25 | Session cookie + `assertSameOriginMutation` (CSRF) | Blocked for non-browser callers (`403 INVALID_ORIGIN`) | `src/lib/crm/http.ts#L67-L122` |
| **Analytics & Settings (`/api/analytics/*`, `/api/settings/*`)** | 10 | Session cookie (`withOrgContext`) | Blocked for API-key callers | `src/app/api/analytics/[view]/route.ts#L30` |
| **Outreach / LinkedIn / WhatsApp / Calling / Grid / Leads** | 183 | Session cookie (`withOrgContext`) + cron secrets on 8 job routes | UI-only; cron routes are global operational triggers | `src/proxy.ts#L58-L62, L98-L115` |
| **Sidecar & Inbound Webhooks** | 28 | `CALL_WORKER_SECRET`, per-call bearer, Cal.com HMAC, Unipile secret, **none** on Gmail Pub/Sub | Inbound/internal only | `src/app/api/webhooks/calcom/route.ts`, `gmail-watch/route.ts` |

### 2.3 Authn/Authz, Tenancy & Licensing Boundaries
- **Auth & RBAC:** Better Auth (`owner`, `admin`, `member` in `src/lib/auth/permissions.ts#L14-L46`). API keys (`src/lib/publicApi/keys.ts#L72-L91`) are SHA-256 hashed, org-scoped, revocable, and **unscoped** (no granular permissions).
- **Tenancy:** Fail-closed `AsyncLocalStorage` (`runInOrganization` / `inOrg`), enforced across 96 tables (`src/lib/tenancy/registry.ts`) and audited in CI (`bun run db:check`).
- **Credentials & License:** AES-256-GCM per-org encryption (`INTEGRATION_CREDENTIALS_KEY`, 30s in-memory cache in `src/lib/platform/credentials.ts#L46-L98`). **MIT License** (`LICENSE`, `package.json#L6`).

### 2.4 Internal Orchestrators & Workflows
- **Durable `SKIP LOCKED` Queues:** `src/lib/crm/worker.ts` (classification/drafting, never sends) and `src/lib/grid/worker.ts` (enrichment).
- **Single-Instance Schedulers:** `src/lib/outreach/internalScheduler.ts` (no distributed lock), WhatsApp campaign scheduler, AI calling engine (`call_campaign_step_runs` unique claims), and DB-clock-slot `src/lib/scheduler/internalScheduler.ts`.

---

## 3. Integration Readiness Assessment (5×5 Matrix)

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **Public REST API** (`/api/v1/*` + API Keys) | **1 – Partial**<br>Non-interactive `Bearer asdr_...` auth; only 3 email-campaign routes; unscoped keys (`keys.ts#L72-L91`). | **1 – Partial**<br>Can enroll/stop email leads; no status polling for CRM jobs, drafts, or replies. | **2 – Ready**<br>Idempotent lead import (`skippedDuplicate`) and sequence stop (`alreadyEnded`). | **0 – Absent**<br>No `/api/v1/events`, change-feed, or `/api/health` (`0` hits). | **0 – Absent**<br>No `/api/v1/analytics` or `/api/v1/crm/overview`. |
| **Internal Session REST API** (`/api/*`, 246 routes) | **1 – Partial**<br>Full domain coverage but locked to browser cookies + same-origin CSRF (`crm/http.ts#L67-L93`). | **1 – Partial**<br>Rich CRM/Tables/Calling actions exist but are session-only. | **1 – Partial**<br>`Idempotency-Key` + `revision` on draft sends (`drafts/[id]/send/route.ts#L20-L36`), session-gated. | **1 – Partial**<br>Session-only overviews & legacy prospecting SSE; no `crm_events` API. | **1 – Partial**<br>Multi-channel `/api/analytics/[view]` exists (`route.ts#L12-L38`), session-only. |
| **MCP Server / Agent Tools** | **0 – Absent**<br>No MCP server (`0` hits). | **0 – Absent**<br>No MCP tools (`0` hits). | **0 – Absent**<br>No MCP orchestration (`0` hits). | **0 – Absent**<br>No MCP subscriptions (`0` hits). | **0 – Absent**<br>No MCP reporting (`0` hits). |
| **Webhooks / Events** (Inbound & Outbound) | **0 – Absent**<br>Inbound provider webhooks only. | **0 – Absent**<br>No webhook task delegation. | **1 – Partial**<br>Inbound Gmail/Unipile/Cal.com webhooks trigger internal state transitions; no outbound push. | **0 – Absent**<br>Zero outbound webhooks (`0` hits) and zero Redis publishing (`0` runtime hits). | **0 – Absent**<br>`crm_events` audit log (`events.ts#L31-L61`) is DB-internal only. |
| **Protocol Adapters & Sidecars** | **1 – Partial**<br>`CALL_WORKER_SECRET`, `CRON_SECRET`, `OUTREACH_TICK_SECRET` are operational triggers only. | **1 – Partial**<br>`call-worker` proves HTTP lease/claim/result delegation pattern for stations. | **1 – Partial**<br>Clean provider adapters; single-instance outreach scheduler lacks distributed lock. | **1 – Partial**<br>Langfuse LLM tracing + station state reports; no unified CoS health adapter. | **0 – Absent**<br>No external reporting adapter. |

---

## 4. Gap, Risk, and Dependency Registers

### 4.1 Verified Gap Register (`FACT`)
- **`GAP-01` (Narrow `/api/v1/*` Surface):** Only 3 email-campaign endpoints; zero machine APIs for LinkedIn, WhatsApp, AI Calling, Leads, Tables, or CRM.
- **`GAP-02` (Zero Machine Monitoring & Reporting):** Analytics, CRM overview, `crm_events`, outbound webhooks, Redis bus, and `/api/health` are absent/inaccessible to API keys.
- **`GAP-03` (Unscoped API Keys & Missing Machine Actor):** `api_keys` has no permission scopes; `CrmEventActor` has no `chief_of_staff`/`api_key` actor type.
- **`GAP-04` (No MCP Server or Own OpenAPI Spec):** `0` hits for MCP and `0` own OpenAPI/Swagger specs.
- **`GAP-05` (Same-Origin CSRF + Cookie Lock on CRM):** `assertSameOriginMutation()` rejects server-to-server HTTP clients on `/api/crm/*` mutations.
- **`GAP-06` (SMS Absent & Calendar Booking Limited to AI Calling):** No SMS provider; CRM text drafts cannot inspect calendars (`src/lib/prompts/crm.ts#L22`).
- **`GAP-07` (No Vector RAG / Shared-Intelligence Sync):** Local PostgreSQL `ts_rank_cd` only; zero Qdrant/pgvector sync.

### 4.2 Risk Register & Mitigations
- **`RSK-01` (Critical — Outbound Spam, CAN-SPAM/GDPR/CASL & LinkedIn/WhatsApp ToS Bans):** Enforce all CoS outreach strictly through `channelRules` hard bounds (`src/lib/channels/rules.ts`) and DNC/suppression lists (`src/lib/crm/send.ts#L19-L21`).
- **`RSK-02` (High — Indirect Prompt Injection via Prospect Replies):** Preserve human-send-only CRM draft boundary (`src/lib/crm/worker.ts#L154`); add `<untrusted_prospect_message>` delimiter spotlighting and URL allowlisting in `src/lib/prompts/crm.ts`.
- **`RSK-03` (High — HITL T2/T3 Approval Bypass):** Keep CRM reply sending at T2 (human click in `/crm/actions`), AI calling launch & sending-rule changes at T3 (executive approval), and withhold `crm:drafts:send` from CoS API keys by default.
- **`RSK-04` (Medium — Unauthenticated Gmail Pub/Sub Webhook DoS):** Add Google Pub/Sub OIDC JWT / secret verification in `src/app/api/outreach/webhooks/gmail-watch/route.ts`.
- **`RSK-05` (High — Single-Instance Outreach Scheduler Double-Send):** Pin `AgentSDR` `app` container to `replicas: 1` until a PostgreSQL advisory lock / DB claim slot is added to `src/lib/outreach/internalScheduler.ts`.
- **`RSK-06` (Medium — Multi-Tenant Leakage / Stale Credential Cache):** Mandate `withApiKey()` + `runInOrganization()` on all new `/api/v1/*` routes and extend `scripts/e2e/auth-policies.ts` cross-org isolation tests.
- **`RSK-07` (Medium — Unbounded Knowledge Context Cost Spike):** Sync only concise, curated sales playbooks from `shared/knowledge` into `crm_knowledge_documents` and track token spend via Langfuse.

### 4.3 Runtime Dependency Analysis
Core runtime depends on **PostgreSQL 16+** (96 tables, `SKIP LOCKED` queues), **OpenRouter** (LLMs), **Google Workspace** (Gmail + Pub/Sub), **Unipile** (LinkedIn + WhatsApp), **Cal.com** (AI calling bookings), **Cloudflare R2** (recordings), **Resend** (auth email), and optional **`services/call-worker`** + **`extensions/whatsapp-recorder`**. Target-architecture **Redis** (`shared/events`) and **PostgreSQL + Qdrant** (`shared/knowledge`) are absent in `AgentSDR` and should be bridged via an external CoS adapter rather than embedded in `AgentSDR`.

---

## 5. Ranked Modification Points (Minimal-Touch Principle)

| Rank | Modification Site | Proposed Change | CoS Lens Unlocked | Type |
|---|---|---|---|---|
| **1 (`MOD-01`)** | `business-os/shared/integrations/sales_adapter/` *(external)* | Python HTTP + MCP wrapper over `/api/v1/*`, bridging polled events to Redis and summaries to PostgreSQL + Qdrant. | Command (Email), MCP Bridge | **`Integration-Only`** |
| **2 (`MOD-02`)** | `src/app/api/health/route.ts`, `src/app/api/v1/{analytics/[view],crm/overview,crm/actions}/route.ts` | Add `/api/health` and `withApiKey` read-only wrappers reusing existing `AsyncLocalStorage`-scoped analytics/CRM query functions. | Monitoring, Reporting | **`Additive`** |
| **3 (`MOD-03`)** | `src/lib/publicApi/{schema,keys,http}.ts`, `src/lib/crm/events.ts` | Add `scopes: text[]` to `api_keys` (`requireApiKeyScope`) and `"chief_of_staff"`/`"api_key"` to `CrmEventActor`. | Governance, Audit | **`Additive`** |
| **4 (`MOD-04`)** | `src/app/api/v1/events/route.ts`, `src/app/api/outreach/webhooks/gmail-watch/route.ts` | Add cursor-paginated `GET /api/v1/events` over `crm_events` + add Pub/Sub OIDC JWT check to `gmail-watch`. | Monitoring, Security | **`Additive`** |
| **5 (`MOD-05`)** | `src/app/api/v1/crm/{knowledge,dnc}/route.ts`, `src/app/api/v1/{linkedin,whatsapp}/campaigns/*` | Add scoped endpoints for knowledge sync, DNC, and LinkedIn/WhatsApp campaign enrollment/pause (enforcing `channelRules`). | Command, Delegation, Shared Intelligence | **`Additive`** |
| **6 (`MOD-06`)** | `src/lib/outreach/internalScheduler.ts`, `src/lib/prompts/crm.ts`, `src/lib/calls/aiCampaigns/booking.ts` | Add DB advisory locks for multi-replica HA, `<untrusted_prospect_message>` spotlighting, and optional general calendar/SMS. | HA Orchestration, Security | **`Invasive`** |

---

## 6. Actionable Integration Roadmap & Risk Burn-Down

**Recommended Posture:** **Posture B — Contract-First Additive Extension.**

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Zero-Touch Adapter & Security Pinning (Weeks 1-2)"]
        P1_1["Pin AgentSDR to replicas: 1 in Compose (RSK-05)"]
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

1. **Phase 1: Zero-Touch Adapter & Security Pinning (Weeks 1–2)** — *Goal:* Immediate email-campaign delegation with zero repo changes. *Steps:* Pin `AgentSDR` to `replicas: 1` (`RSK-05`); issue an org API key (`asdr_...`); build `shared/integrations/sales_adapter/` (`MOD-01`) exposing MCP tools over `GET /api/v1/campaigns`, `POST /leads`, and `POST /leads/stop`. *Verification:* Integration tests pass idempotent lead enroll + sequence stop.
2. **Phase 2: Scoped Keys, Health & CEO Brief Reporting (Weeks 3–4)** — *Goal:* Unlock CoS Reporting & least-privilege auth. *Steps:* Land `MOD-03` (`api_keys.scopes`, `CrmEventActor`) and `MOD-02` (`/api/health`, `/api/v1/analytics/[view]`, `/api/v1/crm/overview`, `/api/v1/crm/actions`); withhold `crm:drafts:send` (`RSK-03`). *Verification:* `bun run test` (922+ tests), `bun run db:check`, and scope-enforcement unit tests pass.
3. **Phase 3: Event Pull-to-Redis & Webhook Hardening (Weeks 5–6)** — *Goal:* Unlock CoS Monitoring and close webhook DoS. *Steps:* Land `MOD-04` (`GET /api/v1/events` cursor feed + `gmail-watch` OIDC JWT verification, retiring `RSK-04`); run CoS poller publishing replies/bookings/pending-approvals to Redis. *Verification:* Cross-org isolation test proves org B cannot read org A's `crm_events`; forged `gmail-watch` returns `401`.
4. **Phase 4: Multi-Channel Delegation, Knowledge Sync & Hardening (Weeks 7–8)** — *Goal:* Full multi-channel sales orchestration + Shared Intelligence sync. *Steps:* Land `MOD-05` (curated `shared/knowledge` → `crm_knowledge_documents` sync, DNC, LinkedIn/WhatsApp campaign enrollment/pause under `channelRules` retiring `RSK-01`/`RSK-07`) and prompt spotlighting (`MOD-06`, retiring `RSK-02`). *Verification:* Full CI matrix (PostgreSQL 16/17/18 + `gitleaks` + `db:check`).

---

## 7. Ambiguities & Open Decisions for Architecture Owners (`OPEN`)

- **`OPEN-01` (HITL Reply Sending):** Should CoS remain strictly read/draft-only for CRM replies (human click in `/crm/actions`), or may CoS auto-send a T2 allowlisted subset (e.g., booking links)?
- **`OPEN-02` (SMS Channel Ownership):** Should SMS lead outreach (`Agents info.md#L36`) be routed by CoS to `LobbyStack` (Receptionist) / `ChatterMate` (Support), or added to `AgentSDR`?
- **`OPEN-03` (Calendar Booking Ownership):** Should CoS broker calendar slot booking centrally (Cal.com / Google Calendar MCP) across Sales, Inbox, and Receptionist, or extend `AgentSDR`'s AI-calling Cal.com integration to email/LinkedIn/WhatsApp text drafts?
- **`OPEN-04` (API Key Scopes):** Confirm the canonical permission-scope taxonomy for `api_keys.scopes` (`analytics:read`, `crm:read`, `events:read`, `campaigns:write`, `knowledge:write`, `dnc:write`).
- **`OPEN-05` (Shared Intelligence Sync Direction):** Confirm whether `shared/knowledge` (PostgreSQL + Qdrant) pushes curated playbooks into `AgentSDR`'s `crm_knowledge_documents` (`MOD-05`) or whether `AgentSDR` queries `shared/knowledge` live at draft time.
