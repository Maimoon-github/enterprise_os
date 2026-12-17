# Master R&D Report — Receptionist Agent (`business-os/agents/receptionist`) System Review & Chief-of-Staff Integration Readiness

**Target Agent:** Receptionist Agent (`business-os/agents/receptionist`)  
**Underlying Repository:** `lobbystack` (`lobbystack/lobbystack` — MIT License)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Architectural Baseline:** Local-First Federated Multi-Agent Business OS (`Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`)  
**Status:** Certified & Grounded on Verified Source Code (`FACT`)

---

## Executive Summary

We have completed an end-to-end architectural and source-code R&D review of **`lobbystack`** (`business-os/agents/receptionist/lobbystack`) across all seven phases of the R&D Execution Prompt, strictly excluding deployment-only documentation (`docs/deployment/`) and performing zero modifications to the target repository. Every claim is backed by verified code citations (`FACT`), negative search proofs (`ABSENT`), or explicitly isolated architectural decisions (`ASSUMPTION` / `OPEN`).

### Key Conclusions

1. **Production-Grade, MIT-Licensed Receptionist Foundation (`EXISTS`):** `lobbystack` is a deeply engineered TypeScript 6.x / Node 26 monorepo backed by **111 PostgreSQL tables** (`packages/db/src/schema/index.ts`), **213 hand-authored SQL migrations**, **761 automated test files**, forced PostgreSQL Row-Level Security across **7 segregated DB roles** (`packages/db/src/client.ts#L14-L21`), and a **5-queue BullMQ + transactional outbox** engine (`packages/db/src/outbox.ts`). Its permissive **MIT License** (`LICENSE#L1-L21`) imposes zero copyleft barriers on Business OS integration or white-labeling.
2. **Contract-First REST v1 + Streamable HTTP MCP Server Ready on Day 1 (`READY` / `EXTENSIBLE`):** LobbyStack already ships **92 v1 REST operations** with dynamic OpenAPI 3.1 generation (`/api/v1/openapi.json`, `packages/shared/src/publicApi/operations.ts#L161-L297`) alongside an official **Streamable HTTP MCP server** at `/api/mcp` (`apps/admin/app/api/mcp/route.ts`) exposing **18 business tools** (`tools.ts`) and **42 partner tools** (`partner-tools.ts`). Remarkably, REST and MCP share the exact same **24-hour transactional `idempotency_keys` table and canonical JSON SHA-256 hash** (`packages/domain/src/server/publicApi/idempotency.ts#L42-L92`, `apps/admin/src/lib/mcp/server.ts#L140-L150`), preventing duplicate bookings across transport retries.
3. **Hidden KPI & Unit-Economics Reporting Surface Discovered (`EXTENSIBLE`):** Beyond `/api/v1/calls` (which exposes outcomes, AI summaries, and ordered transcripts), `GET /api/internal/finance/export` (`apps/admin/app/api/internal/finance/export/route.ts#L60-L95`, gated by `FINANCE_EXPORT_ENABLED=true` and `FINANCE_EXPORT_TOKEN` under the read-only `lobbystack_finance_export` DB role) provides microsecond-cursor-paginated daily call/booking aggregates (`metrics`) and per-call OpenAI/carrier USD cost records (`usage`) ideal for the CoS daily CEO brief and weekly scorecard.
4. **Three Concrete Integration Seams Require CoS Mediation or Minimal Additive PRs (`PARTIAL` / `FACT`):**
   - **Docker Compose Webhook SSRF Block (`GAP-02`):** `webhookNetwork.ts#L16-L62` rejects `http://` outside `NODE_ENV=development` and blocks all private RFC1918/Docker IPs (`BlockedAddressError`), preventing container-to-container webhook delivery to `http://chief-of-staff:8000` without an explicit `WEBHOOK_ALLOWED_INTERNAL_ORIGINS` allowlist (`MP-02`) or HTTPS ingress/polling.
   - **One-Way Open-Loop Follow-Ups (`GAP-01`, `GAP-03`):** CoS can receive `message.taken` webhooks and query `GET /api/v1/messages?status=open`, but `/api/v1/messages` rejects writes (`405 method_not_allowed`, `apps/admin/app/api/v1/messages/route.ts#L7-L13`) and inbound customer SMS emits no webhook (`docs/specs/ai-sms-replies.md#L91`).
   - **Zero Native CRM or Qdrant Sync (`GAP-07`):** Per `lobbystack/README.md#L64` (verified by `0` runtime grep hits), LobbyStack does not sync to external CRMs or Qdrant; CoS is the exact architectural layer responsible for routing `call.completed` / `message.taken` summaries into `AgentSDR` and `PostgreSQL + Qdrant`.
5. **Recommended Posture — Posture B (`Contract-First Additive Extension`):** Connect CoS immediately in Phase 1 with **zero repository edits** using a service-owner `lsk_` API key + `FINANCE_EXPORT_TOKEN`, followed by three small, non-invasive additive extensions (`MP-02` internal webhook allowlist, `MP-03` `PATCH /api/v1/messages/{id}` loop closure, `MP-06` `sms.received` webhook).

---

## 1. Architectural Baseline & 7-Element Mapping

| # | Fixed Architecture Element | LobbyStack Realization | Status | Primary Code Anchors (`FACT`) |
|---|---|---|---|---|
| 1 | **Chief of Staff (CoS) Agent** | External Python/LangGraph consumer (`chief-of-staff/`). Zero CoS code in-repo; rich REST/MCP/Webhook/Export receptacles. | **`ABSENT`** *(in-repo)* | `business-os/agents/receptionist/README.md#L4-L5`; `0` grep hits for `chief-of-staff` / `langgraph` / `a2a`. |
| 2 | **Independent Specialized Agents** | Autonomous AI receptionist monorepo + multi-agent workspace engine (`agents` table; shared AI SDK `ToolLoopAgent` across `voice`, `web_voice`, `web_chat`, `instagram`, gated `sms`). | **`EXISTS`** | `packages/agent-core/src/agent.ts#L20-L48`; `capabilities.ts#L171-L299`; `tools.ts#L177-L250`; `docs/adr/0012-agents-share-a-workspace.md`. |
| 3 | **Internal Orchestrators** | `apps/worker` running GPT-Live sideband WebSocket `LiveCallController` (Redis `live-attach` lock, 1-min orphan recovery, 31-min drain) + PostgreSQL `outbox_messages` → 5 BullMQ queues. | **`EXISTS`** | `apps/worker/src/{index,liveCalls,outboxDispatcher,scheduler}.ts`; `packages/db/src/outbox.ts#L27-L137`; `packages/contracts/src/index.ts#L219-L315`. |
| 4 | **Individual UI per Agent** | `apps/admin` Next.js 16.4 (`shadcn/ui`, `en`/`fr`/`es`/`sr-Latn`) operator dashboard, onboarding, partner console, `/embed/[key]` widget, & WebRTC test-call orb. | **`EXISTS`** | `apps/admin/app/(dashboard)/*`; `app/(partner)/*`; `packages/embed/`; `packages/web-voice/`. |
| 5 | **Integration Layer** (APIs, MCP, webhooks, adapters) | 92 v1 REST routes (`/api/v1/openapi.json`), `/api/mcp` (`18` + `42` tools), signed Standard Webhooks (`6` events), `@lobbystack/cli`, Zapier, & `/api/internal/finance/export`. Missing message-done write, internal Docker webhook allowlist, & host `lsp_` MCP support. | **`PARTIAL`** *(High maturity)* | `packages/shared/src/publicApi/{constants,operations,schemas}.ts`; `apps/admin/src/lib/public-api/http.ts`; `apps/admin/src/lib/mcp/*`; `packages/domain/src/server/publicApi/*`. |
| 6 | **Shared Intelligence** (PostgreSQL + Qdrant RAG) | Local authoritative SQL facts (ADR 0005) + PostgreSQL `pgvector` (`vector(1536)` with fingerprint) compiled into call-start `business_context_snapshots` (ADR 0004). No external Qdrant client. | **`PARTIAL`** *(Local RAG `EXISTS`; Qdrant `ABSENT`)* | `packages/db/src/schema/index.ts#L32-L43`; `docs/knowledge/architecture.md`; `0` grep hits for `qdrant`. |
| 7 | **Controlled Data Access** (scopes, authn/authz, consent, tenancy) | Forced PostgreSQL RLS across 111 tables & 7 DB roles, Better Auth + capabilities, peppered `lsk_`/`lsp_` keys & OAuth `lsa_` grants (`25` scopes), 24h idempotency, OTP/scrypt PIN caller checks, & TCPA SMS gates. | **`EXISTS`** | `packages/db/src/client.ts#L14-L21,#L91-L153`; `packages/db/src/rls/context.ts`; `packages/domain/src/server/publicApi/{apiKeys,idempotency,operations}.ts`. |

### Domain Capability Reconciliation (`Agents info.md#L61-L73`)
- **Answers every call (`EXISTS`):** Answered 24/7 by OpenAI `gpt-live-1` over Twilio/Telnyx SIP & browser WebRTC, personalized via call-start snapshots, 15 caller languages, prioritized channel rules, and optional `staff-first` ringing.
- **Books appointments (`EXISTS`):** Live availability & booking/rescheduling/cancellation across Google Calendar, Cal.com, and Calendly, with caller-consented SMS confirmations and 24h reminders.
- **Routes urgent calls (`EXISTS`):** Live `SIP REFER` transfers (`transfer_mode: on_urgent | always | on_request | during_business_hours`) with `70s` fallback to urgency-tagged `takeMessage`, operator email/SMS alerts, and `message.taken` webhook.
- **Logs every call to CRM (`PARTIAL`):** Persists transcripts, dispositions, stereo WAV recordings, contacts, and AI summaries locally and emits signed `call.completed` webhooks, leaving CRM synchronization (`AgentSDR` / Shared Intelligence) cleanly to CoS.

---

## 2. Technical Inspection: Runtime Topology, Interfaces & Boundaries

### 2.1 Runtime Topology
LobbyStack deploys as three containers (`migrator`, `admin`, `worker`) backed by PostgreSQL 16 (`pgvector`), Redis 7.4, and local/S3 storage (`docs/platform.md#L3-L34`). OpenAI hosts realtime voice audio directly (`ADR 0008`): carriers deliver SIP to OpenAI (`sip:<project>@sip.api.openai.com;transport=tls`), OpenAI posts `live.transport.incoming` to `apps/admin` (`/api/webhooks/openai/live`), `apps/admin` reserves voice allowance + loads the projected `BusinessContextSnapshot` + accepts the session, and `apps/worker` attaches via `/internal/live/attach` (`INTERNAL_SERVICE_TOKEN`) to hold the sideband WebSocket and execute `ToolLoopAgent` delegations.

### 2.2 Verified Interface Inventory

| Surface | Endpoint / Entrypoint | Auth Guard & Scopes | Key Capabilities & Constraints (`FACT`) | Source File Citation |
|---|---|---|---|---|
| **Public REST API v1** | `/api/v1/*` + `/api/v1/openapi.json` (92 operations) | `Bearer lsk_...` or `Bearer lsp_...` (+ `LobbyStack-Business`); 25 `ApiKeyScope`s | Cursor pagination (`25` default, `100` max); `120 req/min` Redis rate limit; 24h transactional `Idempotency-Key`; read-only `/messages` & `/agents`. | `packages/shared/src/publicApi/operations.ts#L161-L297`; `apps/admin/src/lib/public-api/http.ts#L154-L276` |
| **MCP Server** | `GET/POST/DELETE /api/mcp` (`io.github.lobbystack/lobbystack`) | `Bearer lsk_...`, OAuth `lsa_...`, or Partner `lsp_...` (**refuses host `PLATFORM_API_KEYS`**) | Streamable HTTP; 18 business tools + 42 partner tools; shares transactional `idempotency_keys` & rate limits with `/api/v1`. | `apps/admin/app/api/mcp/route.ts#L1-L11`; `apps/admin/src/lib/mcp/{handler,server,tools,partner-tools}.ts` |
| **Outbound Webhooks** | Configured via `/api/v1/webhooks*` or dashboard | Signed `whsec_` Standard Webhooks (`v1,<base64 HMAC-SHA256>`) | 6 events (`call.completed`, `appointment.booked/rescheduled/cancelled`, `message.taken`, `contact.created`); 9 retries (~23h); SSRF guard blocks HTTP (prod) & private IPs. | `packages/domain/src/server/publicApi/{webhooks,webhookTransport,webhookNetwork}.ts` |
| **Internal Finance & KPI Export** | `GET /api/internal/finance/export` | `FINANCE_EXPORT_ENABLED=true` + `Bearer <FINANCE_EXPORT_TOKEN>` | Read-only `lobbystack_finance_export` role; microsecond-cursor export of `metrics`, `usage` (`costUsd`), `businesses`, `service-periods`, `transactions`. | `apps/admin/app/api/internal/finance/export/route.ts#L11-L95` |
| **Operator HTTP & SSE** | `/api/*`, `GET /api/realtime` | Better Auth session cookie (`operatorRoute`) | Browser-only surfaces: 13-event SSE stream, `/api/analytics`, `/api/calls/active`, `/api/calls/[id]/recording`, `complete_follow_up`, manual SMS reply & `human_handoff`. | `apps/admin/app/api/{realtime,analytics,messages}/route.ts`; `apps/admin/app/api/calls/[callId]/route.ts` |
| **Inbound Provider Webhooks** | `/api/webhooks/{openai/live,twilio/*,telnyx/*,calcom/*,calendly/*,instagram,polar,stripe}` | Provider HMAC / Ed25519 signatures | SIP call ingress, TwiML/TeXML disaster failover, 6-step `staff-first` ringing, inbound SMS/TCPA compliance, calendar & billing sync. | `apps/admin/app/api/webhooks/openai/live/route.ts#L24-L112`; `packages/providers/src/{twilio,telnyx}/webhookSecurity.ts` |
| **CLI & Zapier** | `packages/cli` (`lobbystack`), `integrations/zapier` | `Bearer lsk_` / `lsp_` over `/api/v1` | 24 CLI command groups + declarative `lobbystack onboard <manifest>` + Zapier triggers/searches/actions. | `packages/cli/src/commands.ts#L189-L374`; `integrations/zapier/index.js#L13-L39` |

### 2.3 Authn/Authz, Tenancy & Licensing Boundaries
- **Forced RLS & 7 Least-Privilege Roles:** Every query executes inside `withBusinessTransaction` (`packages/db/src/client.ts#L91-L130`), binding transaction-local `app.user_id`, `app.business_id`, `app.actor_type`, and `app.platform_key_id` (`packages/db/src/rls/context.ts#L14-L16`). CI enforces forced RLS across all 111 tables (`VERIFY_RLS_BEHAVIOR=true pnpm db:verify-rls`, `.github/workflows/ci.yml#L89,#L124`).
- **Two-Tier `key_owner_inactive` Nuance (Verified in Phase 6 Refutation 1):** `app.resolve_api_key` (`0066_public_api.sql#L119-L133`) validates only `revoked_at IS NULL AND business.status = 'active'`, so standard CoS reads/bookings survive operator role changes; however, user-acting admin endpoints (`resolveActingUserId` in `packages/domain/src/server/publicApi/operations.ts#L252-L287`: number claims, checkouts, invites, contact PIN writes) check the creator's `business_admin` membership and fail `403 key_owner_inactive` if demoted.
- **MIT License:** `LICENSE#L1-L21` grants unrestricted commercial use, modification, and private distribution.

### 2.4 Internal Orchestrators & Workflows
- **Voice Latency & Safety Invariants:** `ToolLoopAgent` caps execution at 4 steps (`stepCountIs(4)`, `packages/agent-core/src/agent.ts#L38`), bypasses redundant LLM re-phrasing via `directToolAnswer` (`directAnswer.ts`), intercepts DTMF keypad PINs inside `LiveCallController` without exposing digits to `gpt-live-1` or transcripts, and recovers orphaned live sessions every 60 seconds (`live.recoverOrphans`).
- **Outbox & 5-Queue Isolation:** PostgreSQL `outbox_messages` (`OUTBOX_MAX_ATTEMPTS = 10`) dispatches into `critical`, `default`, `bulk` (concurrency 2 for heavy Firecrawl/OCR jobs), `maintenance`, and `webhooks` (isolating 10s external HTTP timeouts from live booking latencies).

---

## 3. Integration Readiness Assessment (Matrix)

| Integration Channel \ CoS Capability Lens | Command (Issue & Authorize) | Delegation (Hand Off & Track) | Orchestration (Multi-Step & Idempotent) | Monitoring (Events & Health) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **v1 Public REST API** (`/api/v1/*`, OpenAPI 3.1) | **3 – Extensible**<br>92 operations, 25 scopes, `lsk_`/`lsp_` keys; missing message-done & non-default agent writes (`operations.ts#L161-L297`). | **2 – Ready**<br>Async `202` + status polling/cancel on crawls, uploads, claims, checkouts; `/messages` is read-only (`v1/messages/route.ts#L7-L13`). | **3 – Extensible**<br>24h transactional `Idempotency-Key` (`idempotency.ts#L70-L92`), `409`/`422` guards, `120 req/min` rate headers. | **2 – Ready**<br>Cursor feeds + `/api/health/{live,ready}` & worker `/health/{live,ready}` (`docs/platform.md#L26-L29`). | **2 – Ready**<br>Call outcomes, AI summaries, ordered transcripts (`GET /v1/calls/{id}`), billing; no v1 WAV URL or bucketed analytics. |
| **MCP Server** (`/api/mcp`, Streamable HTTP) | **2 – Ready**<br>18 business + 42 partner tools (`lsk_`, `lsa_`, partner `lsp_`); refuses host `PLATFORM_API_KEYS` (`mcp/handler.ts#L180-L184`). | **2 – Ready**<br>Direct tool delegation for bookings, availability, contacts, hours, FAQs (`mcp/tools.ts#L159-L417`). | **3 – Extensible**<br>Shares transactional `idempotency_keys` & canonical body hash with REST (`mcp/server.ts#L140-L150`); `actor: "mcp"` audit trail. | **1 – Partial**<br>Stateless tool reads only; no MCP streaming resource subscriptions (`mcp/route.ts#L6-L11`). | **2 – Ready**<br>`list_calls` & `get_call` return daily call summaries & transcripts for CEO briefs (`mcp/tools.ts#L202-L230`). |
| **Webhooks & Realtime Streams** (`whsec_`, `/api/realtime`) | **0 – Absent**<br>Outbound emitters only; inbound webhooks restricted to signed carriers/providers. | **1 – Partial**<br>Pushes upward escalations (`message.taken`, `call.completed`), no downward webhook intake. | **2 – Ready**<br>Transactional outbox + `webhooks` queue + 9 retries (~23h); SSRF guard blocks private Docker IPs (`webhookNetwork.ts#L16-L62`). | **2 – Ready**<br>6 signed domain events; `/api/realtime` SSE (13 events) is cookie-only & inbound SMS has no webhook. | **1 – Partial**<br>Full v1 resource snapshot per event; historical aggregates require REST or finance export. |
| **CLI, Zapier & Export Adapters** (`cli`, `zapier`, `finance/export`) | **2 – Ready**<br>24 CLI groups + `lobbystack onboard` YAML manifest engine (`cli/src/commands.ts#L189-L374`). | **2 – Ready**<br>Built-in `--wait` polling helpers (`cli/src/waits.ts`) & Zapier actions (`zapier/index.js`). | **2 – Ready**<br>Idempotent declarative workspace bootstrapping (`packages/shared/src/businessSetup.ts`). | **1 – Partial**<br>Point-in-time CLI status checks only. | **3 – Extensible**<br>`GET /api/internal/finance/export` (`FINANCE_EXPORT_TOKEN`) streams daily `metrics` & per-call `usage` (`costUsd`). |
| **Voice, Telephony & Widget Runtime** (`gpt-live-1`, SIP/WebRTC) | **1 – Partial**<br>Inbound-only voice/chat runtime (`0` outbound dialer endpoints); behavior steered via rules/snapshots. | **2 – Ready**<br>Sideband `ToolLoopAgent` delegation, `SIP REFER` human transfer, & `inbox_items` capture. | **2 – Ready**<br>30s Redis attach lock, 1-min `live.recoverOrphans`, 31-min graceful deploy drain (`liveCalls.ts`). | **2 – Ready**<br>`live.*` structured logs, Redis voice presence, W3C `traceparent` OTLP spans. | **2 – Ready**<br>Turn transcripts, stereo WAV archival (`call.saveRecording`), AI summaries, unit-economics rows. |

---

## 4. Gap, Risk, and Dependency Registers

### 4.1 Verified Gap Register
- **`GAP-01` (Read-Only `/api/v1/messages` & No Machine Loop Closure / SMS Reply — `FACT`):** `apps/admin/app/api/v1/messages/route.ts#L7-L13` allows `GET` only (`405` on mutations); marking follow-ups `done` (`PATCH /api/calls/[callId]`) and sending SMS/chat replies (`POST /api/messages`) require browser-session cookies.
- **`GAP-02` (Webhook SSRF Guard Blocks Private Docker Compose CoS URLs — `FACT`):** `packages/domain/src/server/publicApi/webhookNetwork.ts#L16-L62` blocks `http://` in production and blocks all RFC1918/private DNS answers (`BlockedAddressError`).
- **`GAP-03` (Missing Inbound SMS Webhook & Cookie-Locked `/api/realtime` SSE — `FACT`):** `webhookEventTypes` (`constants.ts#L127-L135`) omits inbound customer SMS (`docs/specs/ai-sms-replies.md#L91`), and `/api/realtime` requires `operatorRoute` cookies.
- **`GAP-04` (Host `PLATFORM_API_KEYS` Refused on `/api/mcp` — `FACT`):** `apps/admin/src/lib/mcp/handler.ts#L180-L184` rejects host `lsp_` keys (`partnerId === undefined`) with `403`.
- **`GAP-05` (Multi-Agent v1 Write Gap & Partial MCP Tool Coverage — `FACT`):** `/api/v1/agents` is read-only (`operations.ts#L169-L170`); `/receptionist` and `/rules` mutate only the default agent, and `/api/mcp` omits `/rules` and `/receptionist` tools.
- **`GAP-06` (Operator-Cookie Lock-In on Bucketed Analytics, Active Calls & Recording WAV URLs — `FACT`):** `/api/analytics`, `/api/calls/active`, and `/api/calls/[callId]/recording` lack `/api/v1` counterparts.
- **`GAP-07` (No Native CRM Sync, Qdrant Client, or Shared Redis Event Bus — `FACT`):** Confirmed by `lobbystack/README.md#L64` and `0` runtime grep hits for `qdrant`, `hubspot`, `salesforce`, `pipedrive`, `shopify`, `agentsdr`.
- **`GAP-08` (Inbound-Only Voice Runtime — `FACT`):** Zero API/MCP endpoints exist to initiate proactive outbound AI phone calls.

### 4.2 Risk Register & Mitigations
- **`RSK-01` (Voice/Telephony & Crawled Web Indirect Prompt Injection — High):** Spotlighting & taint-tagging all `transcript[]`, `summary`, and `messages` payloads inside `chief-of-staff/` so caller speech never drives unvalidated T2+ sibling-agent mutations; preserve `stepCountIs(4)` and `topicRule` (`instructions.ts#L82-L127`).
- **`RSK-02` (Call Recording PII & OpenAI 30-Day Irrevocable `store: true` Retention — High):** Disclose OpenAI's 30-day session retention (`docs/voice/runtime.md#L264-L273`) or enable OpenAI ZDR (`OPEN-04`); redact PII before indexing summaries into shared `Qdrant`.
- **`RSK-03` (Caller ID / SMS Spoofing on Appointment Changes — High):** Enforce `verification_mode: "otp_required"` or scrypt `"passcode_required"` (`PATCH /api/v1/receptionist`); keep SMS sender IDs untrusted for appointment changes (`docs/specs/ai-sms-replies.md#L99`).
- **`RSK-04` (Urgent Call HITL Escalation Black Hole on `70s` SIP REFER Timeout — High):** CoS monitors `message.taken` (`urgency`) + 2-min poll fallback and enforces a 5-minute T3 human escalation SLA.
- **`RSK-05` (TCPA / A2P 10DLC SMS Compliance Violations — High):** Keep `businesses.text_replies_enabled = false` until A2P registration is live; never synthesize `sms_consent: true` without auditable customer opt-in.
- **`RSK-06` (`120 req/min` Shared Rate Limit & Fail-Closed `503` on Redis Blip — Medium):** Raise `PUBLIC_API_RATE_LIMIT_PER_MINUTE=600` in internal Docker Compose and add token-bucket + `Retry-After` backoff in the CoS adapter.
- **`RSK-07` (`403 key_owner_inactive` on Admin Endpoints When Creator Role Changes — Medium):** Issue CoS `lsk_` keys under a dedicated `service-cos@<brand>` `business_owner` account (or Partner `lsp_` key).
- **`RSK-08` (Bundled Worker OTLP Outbound HTTP Span Blindness — Low):** Mark `@opentelemetry/*` external in `apps/worker/tsup.config.ts` (`docs/telemetry/architecture.md#L61`).

### 4.3 Runtime Dependency Analysis
LobbyStack depends on **PostgreSQL 16 + `pgvector`**, **Redis 7.4 + BullMQ** (keyspace isolated via `REDIS_PREFIX`), **OpenAI (`gpt-live-1` SIP/WebRTC + Chat/Embeddings)**, **Twilio / Telnyx**, **Google Calendar / Cal.com / Calendly**, **Local/S3 Object Storage**, and **SMTP / Firecrawl** (Polar & Stripe Connect are bypassed in self-hosted `unlimited` mode, `docs/architecture/partners.md#L213`). CoS connects externally over HTTP without sharing LobbyStack's transactional PostgreSQL tables.

---

## 5. Ranked Modification Points (Minimal-Touch Principle)

```text
[Integration-Only: Zero Repo Edits] ────────► [Contract-First Additive (~150-250 LoC)] ────────► [Invasive: Rejected]
 MP-01: Python CoS Adapter (v1/MCP/Export)     MP-02: WEBHOOK_ALLOWED_INTERNAL_ORIGINS            (No edits to RLS,
                                               MP-03: PATCH /api/v1/messages/{id} + MCP tool       LiveCallController,
                                               MP-04: MCP_ALLOW_HOST_PLATFORM_KEYS                 or pgvector snapshots)
                                               MP-05: GET /api/v1/analytics & recording URL
                                               MP-06: Outbound `sms.received` webhook event
```

| Rank | Site / File Path | Change Summary | CoS Lens | Type |
|---|---|---|---|---|
| **1 (`MP-01`)** | `business-os/shared/integrations/lobbystack/` (external) | Python CoS adapter over `/api/v1`, `/api/mcp`, `/api/internal/finance/export`, & Standard Webhooks (`lsk_` + `FINANCE_EXPORT_TOKEN`, idempotency, rate-limit backoff, taint tagging, Qdrant/AgentSDR sync). | Command, Delegation, Orchestration, Reporting | **`Integration-Only`** |
| **2 (`MP-02`)** | `packages/domain/src/server/publicApi/webhookNetwork.ts#L16-L62` | Add `WEBHOOK_ALLOWED_INTERNAL_ORIGINS` allowlist so signed Standard Webhooks can push to `http://chief-of-staff:8000` inside Docker Compose without disabling public SSRF protection. | Monitoring, Delegation | **`Additive`** |
| **3 (`MP-03`)** | `packages/shared/src/publicApi/*`, `packages/domain/src/server/publicApi/operations.ts`, `apps/admin/app/api/v1/messages/[message_id]/route.ts`, `apps/admin/src/lib/mcp/tools.ts` | Add `messages:write` scope, `PATCH /api/v1/messages/{message_id}` (calling `completeVoiceFollowUpTasks`), and MCP `resolve_message` tool for bidirectional open-loop closure. | Command, Delegation, Orchestration | **`Additive`** |
| **4 (`MP-04`)** | `apps/admin/src/lib/mcp/{handler,server}.ts` | Optional `MCP_ALLOW_HOST_PLATFORM_KEYS=true` flag allowing host `lsp_` keys to invoke per-business MCP tools with `business_id` (if multi-workspace MCP is desired without a Partner record). | Command | **`Additive`** |
| **5 (`MP-05`)** | `packages/shared/src/publicApi/operations.ts`, `apps/admin/app/api/v1/{analytics,calls/[call_id]/recording}/route.ts` | Expose read-only `GET /api/v1/analytics` (`getAnalytics`) and `GET /api/v1/calls/{call_id}/recording` (`callRecordingObject`). | Reporting | **`Additive`** |
| **6 (`MP-06`)** | `packages/shared/src/publicApi/constants.ts`, `packages/domain/src/server/sms.ts` | Add `"sms.received"` to `webhookEventTypes` inside `receiveInboundSms`. | Monitoring | **`Additive`** |

---

## 6. Actionable Integration Roadmap & Risk Burn-Down

```mermaid
flowchart TD
    subgraph P1["Phase 1: Zero-Touch CoS Adapter & CEO Brief Ingestion (Weeks 1-2)"]
        P1A["Provision service-cos Owner Account & Scoped lsk_ Key"]
        P1B["Enable FINANCE_EXPORT_ENABLED & PUBLIC_API_RATE_LIMIT_PER_MINUTE=600"]
        P1C["Connect CoS MCP (/api/mcp) + REST (/api/v1) + Daily Metrics ETL"]
    end

    subgraph P2["Phase 2: Docker Webhook Push & Cross-Agent CRM Sync (Weeks 3-4)"]
        P2A["Land MP-02: WEBHOOK_ALLOWED_INTERNAL_ORIGINS in webhookNetwork.ts"]
        P2B["Subscribe CoS to 6 Signed Standard Webhooks (whsec_)"]
        P2C["Route Taint-Spotlighted Call Summaries to AgentSDR & Qdrant"]
    end

    subgraph P3["Phase 3: Bidirectional Open-Loop Closure & SMS Events (Weeks 5-6)"]
        P3A["Land MP-03: PATCH /api/v1/messages/{id} & MCP resolve_message"]
        P3B["Land MP-06: sms.received Outbound Webhook Event"]
        P3C["Enforce 5-Min T3 HITL Escalation SLA on Urgent Calls"]
    end

    subgraph P4["Phase 4: Multi-Workspace Parity & Full Observability (Weeks 7-8)"]
        P4A["Land MP-04/MP-05: v1 Analytics, Recording URLs & Optional Host MCP"]
        P4B["Fix Worker OTLP Provider Spans & Certify Full Stack"]
    end

    P1 --> P2 --> P3 --> P4
```

### Sequenced Execution Phases
1. **Phase 1 — Zero-Touch CoS Connectivity & CEO Brief Ingestion (`MP-01`, Weeks 1–2):**
   - *Steps:* Deploy `lobbystack` in Docker Compose with `FINANCE_EXPORT_ENABLED=true`, `FINANCE_EXPORT_TOKEN`, and `PUBLIC_API_RATE_LIMIT_PER_MINUTE=600`; create `service-cos@<brand>` (`business_owner`) and issue a scoped `lsk_` key; connect CoS Python adapter to `/api/mcp` (bookings, availability, calls, contacts, knowledge) and `/api/internal/finance/export?resource=metrics|usage` for the daily CEO morning brief.
   - *Risks Retired:* `RSK-06` (rate-limit tuning + token bucket), `RSK-07` (service-owner key isolation).
   - *Verification:* `GET /api/v1/me` returns 200; MCP `tools/list` returns 18 tools; `GET /api/internal/finance/export?resource=metrics` matches seeded call counts.
2. **Phase 2 — Internal Docker Webhook Delivery & CRM / Shared-Intelligence Sync (`MP-02`, Weeks 3–4):**
   - *Steps:* Land `MP-02` (`WEBHOOK_ALLOWED_INTERNAL_ORIGINS=http://chief-of-staff:8000` in `webhookNetwork.ts`); register CoS webhook endpoint via `POST /api/v1/webhooks` for all 6 events; build CoS event processor with taint spotlighting that pushes `call.completed` summaries + contacts to `AgentSDR` and redacted summaries to `PostgreSQL + Qdrant`, and publishes Business OS events to `shared/events/` Redis.
   - *Risks Retired:* `RSK-01` (prompt-injection taint isolation on transcripts/summaries), `RSK-02` (PII redaction before Qdrant indexing), `RSK-03` (configure `otp_required` / `passcode_required` via `PATCH /api/v1/receptionist`).
   - *Verification:* `pnpm replacement:webhooks` + unit test proving `http://chief-of-staff:8000` succeeds while unallowlisted `http://169.254.169.254` and `http://127.0.0.1` remain blocked.
3. **Phase 3 — Bidirectional Open-Loop Closure & Urgent HITL Escalation (`MP-03`, `MP-06`, Weeks 5–6):**
   - *Steps:* Land `MP-03` (`PATCH /api/v1/messages/{message_id}` + MCP `resolve_message` calling `completeVoiceFollowUpTasks`) and `MP-06` (`sms.received` webhook); implement 5-minute CoS T3 HITL escalation ladder for urgent `message.taken` / failed-transfer callbacks.
   - *Risks Retired:* `RSK-04` (urgent/emergency call black-hole prevention), `RSK-05` (strict TCPA consent & manual/human-approved SMS posture).
   - *Verification:* `pnpm typecheck`, `pnpm test`, `pnpm test:reliability`, and OpenAPI contract test (`contract.test.ts`).
4. **Phase 4 — Reporting Parity & Multi-Workspace Polish (`MP-04`, `MP-05`, Weeks 7–8):**
   - *Steps:* Land `MP-05` (`GET /api/v1/analytics`, `GET /api/v1/calls/{call_id}/recording`), optional `MP-04` (`MCP_ALLOW_HOST_PLATFORM_KEYS`), and externalize `@opentelemetry/*` in `apps/worker/tsup.config.ts`.
   - *Risks Retired:* `RSK-08` (worker provider OTLP trace visibility).
   - *Verification:* Full CI pipeline (`pnpm db:verify-rls`, `pnpm telemetry:coverage`, `pnpm e2e:local`).

---

## 7. Ambiguities & Open Decisions for Architecture Owners (`OPEN`)

1. **`OPEN-01` (Single-Workspace vs. Multi-Workspace CoS Credential Model):** Confirm whether Business OS runs one `Business` workspace (use one `lsk_` key across REST + MCP) or multiple brand workspaces (choose between a Partner record + partner `lsp_` key today vs. landing `MP-04` for host `PLATFORM_API_KEYS` on `/api/mcp`).
2. **`OPEN-02` (Internal Docker Webhook Allowlist vs. Split-Horizon TLS):** Approve `MP-02` (`WEBHOOK_ALLOWED_INTERNAL_ORIGINS=http://chief-of-staff:8000`) for zero-tunnel Docker Compose webhook push, or mandate internal Caddy TLS + split DNS.
3. **`OPEN-03` (Canonical CRM System of Record):** Confirm whether CoS should write post-call leads, summaries, and next steps primarily to `AgentSDR` (`agents/sales/`), `shared/knowledge/` (`PostgreSQL + Qdrant`), or both.
4. **`OPEN-04` (OpenAI 30-Day `store: true` Audio Retention vs. Zero Data Retention):** Decide whether OpenAI's mandatory 30-day session recording retention (`packages/agent-core/src/live/session.ts#L37,#L49`) is acceptable under brand privacy policy, or if ZDR (`store: false`, forfeiting WAV replay while keeping transcripts) must be configurable.
5. **`OPEN-05` (Outbound SMS Authority):** Confirm whether outbound customer texting stays human-only / delegated to `AgentSDR` & `ChatterMate`, or whether CoS should eventually receive an outbound SMS send scope once A2P 10DLC registration is active.
