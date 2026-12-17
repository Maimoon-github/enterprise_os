# Chief-of-Staff & Receptionist Agent Master R&D Review

**Target System:** Receptionist Agent (`business-os/agents/receptionist`)  
**Underlying Repository:** `lobbystack` (`lobbystack/lobbystack` — AI Phone Receptionist, Appointments & Omnichannel Front Desk, MIT License)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Certified & Grounded on Code Evidence  
**Artifact Directory:** [`cos-receptionist-review/`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review)

---

## Executive Summary & Feasibility Verdict

We have executed all seven phases of the Receptionist R&D Execution Prompt directly against the `lobbystack` monorepo (strictly read-only, excluding deployment-only docs under `docs/deployment/`). Every claim is anchored to verified source code (`FACT`) and validated through three Phase 6 adversarial refutation tests.

### Primary Takeaways:
1. **Enterprise-Grade MIT Receptionist Engine (`EXISTS`):** `lobbystack` is a production-hardened TypeScript 6.x / Node 26 monorepo (`LICENSE#L1-L21`) with **111 Drizzle tables** (`packages/db/src/schema/index.ts`), **213 hand-authored SQL migrations**, **761 automated test files**, forced PostgreSQL Row-Level Security across **7 least-privilege DB roles** (`packages/db/src/client.ts#L14-L21`), and a **5-queue BullMQ + transactional outbox** worker (`packages/db/src/outbox.ts#L27-L137`). Live calls run on OpenAI `gpt-live-1` over Twilio/Telnyx SIP and WebRTC (`packages/agent-core/src/live/session.ts#L7-L50`), delegating business actions over a worker sideband WebSocket to a shared AI SDK `ToolLoopAgent` (`packages/agent-core/src/agent.ts#L20-L48`).
2. **Contract-First REST v1 + Streamable HTTP MCP Server (`READY` / `EXTENSIBLE`):** LobbyStack exposes **92 v1 REST operations** with OpenAPI 3.1 generation (`packages/shared/src/publicApi/operations.ts#L161-L297`) and a Streamable HTTP **MCP server** at `/api/mcp` (`apps/admin/app/api/mcp/route.ts#L1-L11`) offering **18 business tools** (`apps/admin/src/lib/mcp/tools.ts#L159-L417`) plus **42 partner tools**. Crucially, REST and MCP share the exact same **24-hour transactional `idempotency_keys` table and canonical JSON SHA-256 hash** (`packages/domain/src/server/publicApi/idempotency.ts#L42-L92`, `apps/admin/src/lib/mcp/server.ts#L140-L150`).
3. **Hidden KPI & Unit-Economics Export Surface (`EXTENSIBLE`):** `GET /api/internal/finance/export` (`apps/admin/app/api/internal/finance/export/route.ts#L60-L95`, gated by `FINANCE_EXPORT_ENABLED=true` and `FINANCE_EXPORT_TOKEN` under the read-only `lobbystack_finance_export` role) exports microsecond-cursor-paginated daily call/booking aggregates (`metrics`) and per-call OpenAI/carrier USD cost records (`usage`) directly usable by CoS for the daily CEO brief.
4. **Targeted Integration Seams (`PARTIAL`):** Outbound Standard Webhooks (`6` events) have an SSRF DNS guard (`packages/domain/src/server/publicApi/webhookNetwork.ts#L16-L62`) that blocks `http://` in production and private Docker IPs (`http://chief-of-staff:8000`); `GET /api/v1/messages` is read-only (`apps/admin/app/api/v1/messages/route.ts#L7-L13`, preventing machine closure of follow-up tasks); host `PLATFORM_API_KEYS` are blocked on `/api/mcp` (`apps/admin/src/lib/mcp/handler.ts#L180-L184`); and native CRM / Qdrant sync is `ABSENT` (`lobbystack/README.md#L64`, `0` runtime grep hits), making CoS mediation essential.
5. **Integration Posture Verdict:** Adopt **Posture B — Contract-First Additive Extension**. Connect CoS immediately with **zero repository edits** via a dedicated service-owner `lsk_` API key + `FINANCE_EXPORT_TOKEN`, followed by three small additive PRs (~150–250 LoC: `WEBHOOK_ALLOWED_INTERNAL_ORIGINS`, `PATCH /api/v1/messages/{id}` + MCP `resolve_message`, and `sms.received` webhook).

---

## 5×5 Integration Readiness Matrix

| Integration Channel \ CoS Capability Lens | Command (Issue & Authorize) | Delegation (Hand Off & Track) | Orchestration (Multi-Step & Idempotent) | Monitoring (Events & Health) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **v1 Public REST API** (`/api/v1/*`, OpenAPI 3.1) | **3 – Extensible**<br>92 operations, 25 `ApiKeyScope`s, `lsk_` & `lsp_` keys; lacks message-done & non-default agent writes (`operations.ts#L161-L297`). | **2 – Ready**<br>Async `202` + poll/cancel on crawls, uploads, number claims, checkouts; `/messages` is read-only (`v1/messages/route.ts#L7-L13`). | **3 – Extensible**<br>24h transactional `Idempotency-Key` (`idempotency.ts#L70-L92`), `409`/`422` guards, `120 req/min` rate headers. | **2 – Ready**<br>Cursor feeds + `/api/health/{live,ready}` & worker `/health/{live,ready}` probes (`docs/platform.md#L26-L29`). | **2 – Ready**<br>Call outcomes, AI summaries, ordered transcripts (`GET /v1/calls/{id}`), billing; lacks v1 WAV URL & bucketed analytics. |
| **MCP Server** (`/api/mcp`, Streamable HTTP) | **2 – Ready**<br>18 business + 42 partner tools (`lsk_`, `lsa_`, partner `lsp_`); refuses host `PLATFORM_API_KEYS` (`mcp/handler.ts#L180-L184`). | **2 – Ready**<br>Direct tool delegation for bookings, availability, contacts, hours, FAQs (`mcp/tools.ts#L159-L417`). | **3 – Extensible**<br>Shares transactional `idempotency_keys` & canonical body hash with REST (`mcp/server.ts#L140-L150`); `actor: "mcp"` audit trail. | **1 – Partial**<br>Stateless tool reads only; no MCP streaming resource subscriptions (`mcp/route.ts#L6-L11`). | **2 – Ready**<br>`list_calls` & `get_call` return daily call summaries & transcripts for CEO briefs (`mcp/tools.ts#L202-L230`). |
| **Webhooks & Realtime Streams** (`whsec_`, `/api/realtime`) | **0 – Absent**<br>Outbound emitters only; inbound webhooks restricted to signed carriers/providers. | **1 – Partial**<br>Pushes upward escalations (`message.taken`, `call.completed`), no downward task webhook. | **2 – Ready**<br>Savepoint outbox + `webhooks` queue + 9 retries (~23h); SSRF guard blocks private Docker IPs (`webhookNetwork.ts#L16-L62`). | **2 – Ready**<br>6 signed domain events; `/api/realtime` SSE (13 events) is cookie-only & inbound SMS lacks a webhook. | **1 – Partial**<br>Full v1 resource snapshot per event; historical aggregates require REST or finance export. |
| **CLI, Zapier & Export Adapters** (`cli`, `zapier`, `finance/export`) | **2 – Ready**<br>24 CLI groups + `lobbystack onboard` YAML manifest engine (`cli/src/commands.ts#L189-L374`). | **2 – Ready**<br>Built-in `--wait` polling helpers (`cli/src/waits.ts`) & Zapier actions (`zapier/index.js`). | **2 – Ready**<br>Idempotent declarative workspace bootstrapping (`packages/shared/src/businessSetup.ts`). | **1 – Partial**<br>Point-in-time CLI status inspection only. | **3 – Extensible**<br>`GET /api/internal/finance/export` (`FINANCE_EXPORT_TOKEN`) exports daily `metrics` & per-call `usage` (`costUsd`). |
| **Voice, Telephony & Widget Runtime** (`gpt-live-1`, SIP/WebRTC) | **1 – Partial**<br>Inbound-only voice/chat runtime (`0` outbound dialer endpoints); steered via rules/snapshots. | **2 – Ready**<br>Sideband `ToolLoopAgent` delegation, `SIP REFER` human transfer, & `inbox_items` capture. | **2 – Ready**<br>30s Redis attach lock, 1-min `live.recoverOrphans`, 31-min graceful deploy drain (`liveCalls.ts`). | **2 – Ready**<br>`live.*` structured telemetry, Redis voice presence, W3C `traceparent` OTLP spans. | **2 – Ready**<br>Turn transcripts, stereo WAV archival (`call.saveRecording`), AI summaries, unit-economics rows. |

---

## Key Registers & Findings

### Top Verified Gaps (`FACT`)
- **`GAP-01` (Read-Only Taken Messages & No Machine Loop Closure / SMS Reply):** `apps/admin/app/api/v1/messages/route.ts#L7-L13` rejects `POST/PATCH/PUT/DELETE` (`405`); completing follow-ups (`PATCH /api/calls/[callId]`, `apps/admin/app/api/calls/[callId]/route.ts#L17-L24`) and sending SMS replies (`POST /api/messages`, `apps/admin/app/api/messages/route.ts#L48-L59`) are locked behind browser `operatorRoute` cookies.
- **`GAP-02` (Webhook SSRF Guard Blocks Private Docker Compose CoS URLs):** `packages/domain/src/server/publicApi/webhookNetwork.ts#L16-L62` rejects `http://` outside `NODE_ENV=development` and blocks all RFC1918/private DNS resolutions (`BlockedAddressError`), preventing direct push to `http://chief-of-staff:8000` inside Docker Compose without an allowlist.
- **`GAP-03` (Missing Inbound SMS Webhook & Cookie-Only `/api/realtime` SSE):** `webhookEventTypes` (`packages/shared/src/publicApi/constants.ts#L127-L135`) omits inbound customer SMS (`docs/specs/ai-sms-replies.md#L91`), and 13-event `GET /api/realtime` SSE requires operator session cookies (`apps/admin/app/api/realtime/route.ts#L9`).
- **`GAP-04` (Host `PLATFORM_API_KEYS` Blocked on `/api/mcp`):** `apps/admin/src/lib/mcp/handler.ts#L180-L184` refuses host `lsp_` keys (`partnerId === undefined`) with `403 forbidden`, whereas per-business `lsk_` keys and Partner `lsp_` keys work across both REST and MCP.
- **`GAP-05` & `GAP-07` (Multi-Agent v1 Write Parity & Zero Native CRM / Qdrant Sync):** `/api/v1/agents` is read-only (`/receptionist` and `/rules` mutate only the default agent, `operations.ts#L168-L176`), and runtime greps confirm `0` hits for `qdrant` or external CRM sync (`AgentSDR`, HubSpot, Salesforce, Shopify), requiring CoS orchestration.

### Top Risks & Mitigations
- **`RSK-01` (Voice/Telephony & Crawled Web Indirect Prompt Injection — High):** Callers or crawled pages could inject adversarial instructions into transcripts/summaries read by CoS. Mitigate via LobbyStack's `stepCountIs(4)` + `topicRule` (`packages/agent-core/src/instructions.ts#L82-L127`) and strict taint spotlighting in `chief-of-staff/` so untrusted caller text never drives unvalidated T2+ cross-agent mutations.
- **`RSK-02` (Call Recording PII & OpenAI 30-Day Irrevocable `store: true` Retention — High):** `packages/agent-core/src/live/session.ts#L37,#L49` sets `store: true`, causing OpenAI to retain live call audio for 30 days with no deletion API (`docs/voice/runtime.md#L264-L273`). Mitigate via tenant privacy disclosure or OpenAI Zero Data Retention (`OPEN-04`), plus PII redaction before indexing summaries into shared `Qdrant`.
- **`RSK-03` & `RSK-05` (Caller ID Spoofing & TCPA / A2P 10DLC SMS Compliance — High):** Enforce `verification_mode: "otp_required"` or scrypt `"passcode_required"` (`PATCH /api/v1/receptionist`) for appointment changes, keep `businesses.text_replies_enabled = false` until A2P registration is live, and never synthesize `sms_consent: true` without auditable opt-in.
- **`RSK-04` (Urgent Call HITL Escalation Black Hole on `70s` SIP REFER Timeout — High):** When live transfers time out (`70s`) and fall back to `takeMessage` (`docs/voice/runtime.md#L199-L204`), CoS must enforce a 5-minute T3 human escalation SLA on high-urgency `message.taken` events.
- **`RSK-06` & `RSK-07` (Shared `120 req/min` Redis Rate Limit & `403 key_owner_inactive` — Medium):** Set `PUBLIC_API_RATE_LIMIT_PER_MINUTE=600` in self-hosted Compose with CoS client `Retry-After` backoff, and issue `lsk_` keys under a dedicated `service-cos@<brand>` `business_owner` account (`packages/domain/src/server/publicApi/operations.ts#L252-L287`).

---

## Prioritized Engineering Roadmap

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Zero-Touch CoS Connectivity & CEO Brief ETL (Weeks 1-2)"]
        P1_1["Dedicated service-cos Owner & Scoped lsk_ API Key"]
        P1_2["Enable FINANCE_EXPORT_ENABLED & Rate-Limit Tuning"]
        P1_3["CoS MCP (/api/mcp) + REST (/api/v1) + Daily Metrics Brief"]
    end

    subgraph Phase2["Phase 2: Docker Webhook Push & CRM / Qdrant Sync (Weeks 3-4)"]
        P2_1["MP-02: WEBHOOK_ALLOWED_INTERNAL_ORIGINS in webhookNetwork.ts"]
        P2_2["Subscribe CoS to 6 Signed Standard Webhooks (whsec_)"]
        P2_3["Taint-Spotlighted Call Summary Sync to AgentSDR & Qdrant"]
    end

    subgraph Phase3["Phase 3: Bidirectional Open-Loop Closure & SMS Events (Weeks 5-6)"]
        P3_1["MP-03: PATCH /api/v1/messages/{id} & MCP resolve_message"]
        P3_2["MP-06: Outbound sms.received Webhook Event"]
        P3_3["5-Minute T3 HITL Escalation Ladder for Urgent Calls"]
    end

    subgraph Phase4["Phase 4: Analytics Parity & Observability Polish (Weeks 7-8)"]
        P4_1["MP-04/05: v1 Analytics, Recording URLs & Optional Host MCP"]
        P4_2["Externalize Worker @opentelemetry/* & Full CI Certification"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

1. **Phase 1: Zero-Touch CoS Connectivity & CEO Brief ETL (Weeks 1–2)**
   - **Goal:** Connect CoS to LobbyStack with zero repository changes for scheduling, knowledge updates, and daily CEO briefings.
   - **Steps:** Provision `service-cos@<brand>` (`business_owner`) and issue a scoped `lsk_` API key; set `FINANCE_EXPORT_ENABLED=true`, `FINANCE_EXPORT_TOKEN`, and `PUBLIC_API_RATE_LIMIT_PER_MINUTE=600`; wire CoS Python adapter to `/api/mcp`, `/api/v1/*`, and `/api/internal/finance/export?resource=metrics|usage`.
   - **Verification:** `GET /api/v1/me` returns 200; MCP `tools/list` exposes 18 tools; CoS brief metrics match `/api/internal/finance/export`.
2. **Phase 2: Internal Docker Webhook Push & Cross-Agent CRM / Qdrant Sync (Weeks 3–4)**
   - **Goal:** Replace polling with sub-second signed webhooks inside Docker Compose and fulfill *"Summary and next step saved to your CRM"* (`Agents info.md#L72`).
   - **Steps:** Land `MP-02` (`WEBHOOK_ALLOWED_INTERNAL_ORIGINS=http://chief-of-staff:8000` in `webhookNetwork.ts`); subscribe CoS to all 6 `whsec_` webhook events; route taint-isolated `call.completed` and `contact.created` payloads to `AgentSDR` and PII-redacted summaries to `PostgreSQL + Qdrant`.
   - **Verification:** `pnpm replacement:webhooks` passes and SSRF tests confirm unallowlisted private IPs remain blocked.
3. **Phase 3: Bidirectional Open-Loop Closure & Urgent Call HITL Escalation (Weeks 5–6)**
   - **Goal:** Allow CoS to close chased follow-up tasks back into LobbyStack's Inbox UI and monitor inbound SMS in real time.
   - **Steps:** Land `MP-03` (`PATCH /api/v1/messages/{message_id}` + MCP `resolve_message` wrapping `completeVoiceFollowUpTasks`) and `MP-06` (`sms.received` webhook); enforce 5-minute CoS T3 escalation SLA for urgent `message.taken` callbacks.
   - **Verification:** `pnpm test`, `pnpm test:reliability`, and OpenAPI contract suite (`apps/admin/src/lib/public-api/contract.test.ts`).
4. **Phase 4: Reporting Parity & Observability Polish (Weeks 7–8, Optional)**
   - **Goal:** Complete machine parity for bucketed analytics, signed WAV downloads, and worker OTLP provider spans.
   - **Steps:** Land `MP-05` (`GET /api/v1/analytics`, `GET /api/v1/calls/{call_id}/recording`), optional `MP-04` (`MCP_ALLOW_HOST_PLATFORM_KEYS`), and externalize `@opentelemetry/*` in `apps/worker/tsup.config.ts`.
   - **Verification:** Full CI gate (`pnpm db:verify-rls`, `pnpm telemetry:coverage`, `pnpm e2e:local`).

---

## Deliverables & Certified Artifacts

All technical R&D deliverables are compiled and verified in `MD Docs/agents/receptionist/`:

| Artifact File | Contents & Verification Highlights |
|---|---|
| [`cos-receptionist-rnd-execution-prompt.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-rnd-execution-prompt.md) | **Self-Contained R&D Execution Prompt** tailored to `lobbystack` (Sections `0`–`8` + `Appendix A` pre-survey baseline). |
| [`review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/review-report.md) | **Master R&D Report** synthesizing executive conclusions, 7-element mapping, interface inventory, `5×5` matrix, registers, and 4-phase roadmap. |
| [`source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/source-comprehension.md) | Normative 7-element extraction, 4-capability receptionist decomposition, `GLOSSARY.md` reconciliation, and `OPEN-01..05`. |
| [`receptionist-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/receptionist-architecture-mapping.md) | 7-element codebase mapping table (`EXISTS` / `PARTIAL` / `ABSENT`) and grounded element-by-element realization narratives. |
| [`project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/project-inspection.md) | Deep code inspection citing 40+ real files/lines: monorepo topology, 92 v1 REST routes, 18+42 MCP tools, 7 DB RLS roles, `gpt-live-1` pipeline, and 6 negative grep proofs. |
| [`integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/integration-assessment.md) | Complete 25-cell (`5×5`) CoS readiness matrix across 5 channels × 5 CoS lenses plus top-5 feasibility drivers. |
| [`gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/gap-risk-dependency-analysis.md) | 8 verified `GAP-*` items, 8 `RSK-*` items with code-grounded mitigations, 8 runtime dependencies, and 6 ranked minimal-touch modification points (`MP-01..06`). |
| [`worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/worklog.md) | ReAct Cycles 0–5, 3 Phase 6 adversarial refutation tests (`key_owner_inactive`, `/api/v1/messages`, `webhookNetwork.ts` Docker SSRF), 10-claim spot check, and acceptance checklist. |
