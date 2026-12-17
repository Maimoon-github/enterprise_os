# Engineering Worklog: Chief-of-Staff & Receptionist Agent R&D Execution

**Review Target:** Receptionist Agent (`business-os/agents/receptionist/lobbystack`)  
**Methodology:** ReAct (Thought → Action → Observation → Refinement) + Phase 6 Adversarial Self-Correction  
**Repository Mutation Status:** Strictly Read-Only (`git status --porcelain` verified clean)

---

## 1. ReAct Execution Cycles

### Cycle 0: Gate 0 — Environment & Inputs Verification
- **Thought:** Verify that all mandatory baseline specifications, reference deliverables (`finance`), pre-generated `File Tree - receptionist.md`, and the `business-os/agents/receptionist/lobbystack` repository exist and are clean before inspecting code.
- **Action:** Read `master-deliverable-spec.md`, `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, `MD Docs/Verified Open-Source Repository Shortlist.md`, `MD Docs/agents/finance/cos-finance-rnd-execution-prompt.md`, `MD Docs/agents/finance/Chief-of-Staff & Finance Agent Master R&D Review.md`, and `verify_deliverables.py`; listed `MD Docs/agents/receptionist/` and `business-os/agents/receptionist/lobbystack/`.
- **Observation:** Confirmed `File Tree - receptionist.md` (293,786 bytes) is present in `MD Docs/agents/receptionist/` (not loaded in full to preserve context hygiene). Confirmed `business-os/agents/receptionist/README.md` (5 lines) and `lobbystack/` (MIT-licensed TypeScript pnpm workspace monorepo) are intact. Noted hard rule to skip `docs/deployment/`.
- **Refinement:** Proceeded to survey top-level manifests (`README.md`, `AGENTS.md`, `GLOSSARY.md`, `LICENSE`, `package.json`, `pnpm-workspace.yaml`, `server.json`) and `docs/` subdirectories (`adr/`, `architecture/`, `knowledge/`, `operations/`, `specs/`, `telemetry/`, `validation/`, `voice/`, plus root docs).

### Cycle 1: Phase 1 — Source Comprehension & Capability Decomposition
- **Thought:** Reconcile the 4 Receptionist capabilities in `Agents info.md` (`Answers every call`, `Books appointments`, `Routes urgent calls`, `Logs every call` to CRM) and the 7 fixed elements of `Recommended architecture.md` against LobbyStack's self-description and `GLOSSARY.md`.
- **Action:** Read `lobbystack/README.md`, `lobbystack/GLOSSARY.md`, `docs/architecture/overview.md`, `docs/adr/0001..0012`, and `docs/specs/{multi-agent-build,agent-knowledge,ai-sms-replies}.md`.
- **Observation:** Discovered two vital domain reconciliations: (1) `lobbystack/README.md#L44,#L64` explicitly states AI does not reply to texts by default (`businesses.text_replies_enabled` off, `docs/specs/ai-sms-replies.md`) and *"It doesn't sync with CRMs or practice-management software yet"*; (2) `GLOSSARY.md` reserves the term `Agent` for an internal channel-answering persona inside a `Business` (`Workspace`), whereas Business OS calls the entire `lobbystack` deployment the "Receptionist Agent".
- **Refinement:** Formulated 5 concrete `OPEN` items (`OPEN-01`..`OPEN-05`) covering CoS credential choice, Docker SSRF webhook routing, authoritative CRM target, OpenAI 30-day `store: true` retention, and two-way SMS policy.

### Cycle 2: Phase 2 — Architecture Counterpart Mapping
- **Thought:** Map each of the 7 fixed architectural elements to verified code modules in `lobbystack` and verify whether Shared Intelligence uses Qdrant or local `pgvector`.
- **Action:** Inspected `packages/db/src/schema/index.ts`, `docs/knowledge/architecture.md`, `docs/adr/0004-snapshot-based-voice-personalization.md`, `docs/adr/0005-structured-facts-over-rag.md`, and ran negative `grep` searches for `chief-of-staff`, `langgraph`, `a2a`, and `qdrant`.
- **Observation:** Confirmed `0` hits for `CoS`, `LangGraph`, `A2A`, and `Qdrant`. Verified local `vector(1536)` `pgvector` embeddings + fingerprint matching + compiled `business_context_snapshots` (`ADR 0004`). Confirmed `Integration Layer` and `Shared Intelligence` are `PARTIAL` (due to targeted v1 write/network gaps and local-only `pgvector`), `CoS` is `ABSENT` in-repo (with mature receptacles), and the other 4 elements (`Independent Specialized Agents`, `Internal Orchestrators`, `Individual UI`, `Controlled Data Access`) are `EXISTS`.
- **Refinement:** Anchored all 7 mapping rows to concrete file and line citations before drafting `cos-receptionist-rnd-execution-prompt.md` and `receptionist-architecture-mapping.md`.

### Cycle 3: Phase 3 — Bottom-Up Repository & Documentation Inspection
- **Thought:** Cross-verify every documented claim against source code across API routes, MCP server, webhooks, DB roles/RLS, voice/telephony runtime, worker queues, CLI/Zapier, UI pages, and CI tests.
- **Action:** Inspected `apps/admin/app/api/mcp/route.ts`, `apps/admin/src/lib/mcp/{handler,server,tools,partner-tools}.ts`, `packages/shared/src/publicApi/{constants,operations,schemas}.ts`, `apps/admin/src/lib/public-api/{http,rate-limit}.ts`, `packages/domain/src/server/publicApi/{apiKeys,idempotency,operations,webhooks,webhookTransport,webhookNetwork}.ts`, `apps/admin/app/api/{realtime,analytics,messages,inbox}/route.ts`, `apps/admin/app/api/calls/[callId]/{route,recording/route}.ts`, `apps/admin/app/api/internal/finance/export/route.ts`, `apps/admin/app/api/webhooks/openai/live/route.ts`, `packages/agent-core/src/{agent,capabilities,instructions,tools}.ts`, `packages/agent-core/src/live/session.ts`, `packages/db/src/{client,outbox,rls/context}.ts`, `packages/contracts/src/index.ts`, `packages/jobs/src/index.ts`, `apps/worker/src/{index,liveCalls}.ts`, `packages/cli/src/commands.ts`, `integrations/zapier/index.js`, and `.github/workflows/ci.yml`.
- **Observation:** Harvested exact metrics and hidden gems:
  - **111 `pgTable` definitions**, **213 SQL migrations** (through `0218_extra_numbers_monthly.sql`), **761 automated test files**, **7 PostgreSQL roles**, **5 BullMQ queues**.
  - **MCP Server:** 18 business tools + 42 partner tools, sharing canonical JSON SHA-256 `idempotency_keys` (`runIdempotentTool`) and `120 req/min` Redis rate limits with REST!
  - **Hidden Reporting Gem:** `GET /api/internal/finance/export` (`FINANCE_EXPORT_TOKEN`, `lobbystack_finance_export` role) exports microsecond-cursor-paginated `usage` (`costUsd`, tokens) and daily `metrics` (`callCount`, `voiceSeconds`, `bookingCount`).
  - **Voice Pipeline:** OpenAI `gpt-live-1` (`store: true`) terminates SIP/WebRTC audio; `apps/admin` accepts calls and attaches `apps/worker` (`/internal/live/attach`) over a sideband WebSocket with Redis `live-attach:<sessionId>` locks, `directToolAnswer` latency bypass, out-of-band scrypt DTMF keypad PIN checks, `SIP REFER` transfers, and 1-min `live.recoverOrphans` recovery.
- **Refinement:** Drafted and saved `cos-receptionist-rnd-execution-prompt.md` first, then compiled `project-inspection.md` citing 40+ distinct repository file paths with line numbers.

### Cycle 4: Phase 4 — Integration-Layer 5-Lens Matrix Evaluation
- **Thought:** Score all 5 integration channels (`v1 Public REST API`, `MCP Server`, `Webhooks & Realtime Streams`, `CLI / Zapier / Export Adapters`, `Voice / Telephony / Widget Runtime`) across the 5 CoS lenses (`Command`, `Delegation`, `Orchestration`, `Monitoring`, `Reporting`).
- **Action:** Verified exact auth guards, scope checks, idempotency behavior, error codes, and network policies for each of the 25 matrix cells.
- **Observation:** Identified why `/api/mcp` scores `2 – Ready` on Command (blocks host `PLATFORM_API_KEYS` and omits `/rules` & `/receptionist` tools) while scoring `3 – Extensible` on Orchestration (cross-transport shared `idempotency_keys` with REST), and why Webhooks score `2 – Ready` on Monitoring/Orchestration with an explicit Docker Compose SSRF caveat (`webhookNetwork.ts`).
- **Refinement:** Populated all 25 cells with bold numeric ratings and exact code citations in `integration-assessment.md`.

### Cycle 5: Phase 5 — Gap, Risk, Dependency & Modification Registers
- **Thought:** Synthesize findings into ≥6 verified gaps, ≥6 domain-specific risks (covering voice/RAG prompt injection, OpenAI 30-day audio PII retention, caller spoofing/TCPA, urgent transfer fallback SLAs, Redis fail-closed rate limits, and `key_owner_inactive`), ≥6 runtime dependencies, and ≥6 minimal-touch modification points.
- **Action:** Cross-referenced every gap and risk against concrete code lines and separated Option A (Zero-Modification) from Option B (Contract-First Additive Extension).
- **Observation:** Verified that 100% of recommended in-repo extensions (`MP-02`..`MP-06`) are pure additive wrappers around existing `packages/domain` functions (`completeVoiceFollowUpTasks`, `getAnalytics`, `callRecordingObject`, `emitWebhookEventInTransaction`, `webhookUrlPolicy`) with zero invasive edits to `LiveCallController`, RLS, or `pgvector` snapshots.
- **Refinement:** Authored `gap-risk-dependency-analysis.md` with 8 gaps (`GAP-01`..`GAP-08`), 8 risks (`RSK-01`..`RSK-08`), 8 dependencies, and 6 ranked modification points (`MP-01`..`MP-06`).

---

## 2. Phase 6: Self-Correction Pass & Adversarial Refutation Tests

To prevent confirmation bias or doc-to-code drift, we executed three targeted **Adversarial Refutation Tests** against our initial hypotheses:

### Adversarial Refutation 1: Does `key_owner_inactive` Kill *All* Per-Business API Key (`lsk_`) Requests When Its Human Creator Leaves?
- **Initial Hypothesis to Refute:** Reading `docs/adr/0010-partners-make-their-own-platform-keys.md#L33` (*"A business's own API key already fails with `key_owner_inactive` once its creator loses admin rights"*) suggested that `resolveApiKey` rejects *every* REST and MCP call made with an `lsk_` key if the human creator is demoted or removed.
- **Adversarial Code Inspection:** Grepped `resolve_api_key` across all 213 migrations (`packages/db/migrations/0066_public_api.sql#L119-L133`) and `key_owner_inactive` across `packages/` and `apps/` (`packages/domain/src/server/publicApi/operations.ts#L242-L291`).
- **Concrete Result:** **Hypothesis Refuted (Nuance Discovered)!** `app.resolve_api_key(p_key_hash)` in `0066_public_api.sql#L126-L133` checks **only** `key.revoked_at IS NULL AND business.status = 'active'`—it does *not* join `business_memberships`! Standard data operations (`listCallsForApi`, `createAppointmentForApi`, `listMessagesForApi`, `createKnowledgeEntryForApi`) run via `inBusiness(context, caller, ...)` (`operations.ts#L289-L291`) with `actorType: "worker"` and continue succeeding. Only user-acting or admin-gated operations that call `resolveActingUserId` or `requireKeyOwnerActive` (`operations.ts#L252-L287`—specifically phone number claims, Polar checkouts, team invitations, and setting/generating contact keypad PINs) verify `requireTeamMembership(..., minimumRole: "business_admin")` on `createdByUserId` and throw `403 key_owner_inactive`.
- **Refinement Applied:** Updated `project-inspection.md` Section 3.1, `integration-assessment.md` Section 3, and `RSK-07` in `gap-risk-dependency-analysis.md` to state this exact two-tier behavior accurately.

### Adversarial Refutation 2: Is There *Any* Hidden `/api/v1` or MCP Endpoint That Can Close Taken Follow-Up Messages or Reply to Inbound SMS?
- **Initial Hypothesis to Refute:** Perhaps follow-up messages (`inbox_items`) or SMS replies can be mutated via `/api/v1/calls/{call_id}`, `/api/v1/messages`, or an undocumented MCP tool, refuting `GAP-01`.
- **Adversarial Code Inspection:** Inspected `apps/admin/app/api/v1/messages/route.ts#L1-L13`, `apps/admin/app/api/v1/calls/[call_id]/route.ts`, `packages/shared/src/publicApi/operations.ts#L161-L297`, `apps/admin/src/lib/mcp/tools.ts#L65-L85`, and grepped `completeVoiceFollowUpTasks` and `appendMessage` across `apps/admin/app/api/`.
- **Concrete Result:** **Claim Confirmed (`GAP-01` Holds Solid)!** `apps/admin/app/api/v1/messages/route.ts#L7-L13` exports `GET = v1.listMessages` and binds `POST`, `PATCH`, `PUT`, and `DELETE` to `methodNotAllowed(["GET"])` (`405`). `completeVoiceFollowUpTasks` is called exclusively inside `apps/admin/app/api/calls/[callId]/route.ts#L17-L24` (`operatorRoute`), and `appendMessage` / `setAutomationState` are called exclusively inside `apps/admin/app/api/messages/route.ts#L48-L59` (`operatorRoute`).
- **Refinement Applied:** Anchored `MP-03` directly to `completeVoiceFollowUpTasks` as a clean additive v1/MCP wrapper.

### Adversarial Refutation 3: Can Outbound Webhooks Push Directly to `http://chief-of-staff:8000` Inside Docker Compose Without Code Changes?
- **Initial Hypothesis to Refute:** Since `Recommended architecture.md#L60` runs all services in Docker Compose, perhaps setting an env variable allows LobbyStack's `worker` to deliver outbound webhooks over `http://chief-of-staff:8000/webhooks/lobbystack` on the Docker bridge network.
- **Adversarial Code Inspection:** Read `packages/domain/src/server/publicApi/webhookNetwork.ts#L1-L63` and `packages/domain/src/server/publicApi/webhookTransport.ts#L64-L108` line by line.
- **Concrete Result:** **Hypothesis Refuted (`GAP-02` Discovered)!** `webhookUrlPolicy()` (`webhookNetwork.ts#L16-L18`) checks **only** `environment.NODE_ENV === "development"` for `allowHttp`—there is no env override! Worse, even in `NODE_ENV === "development"`, `createGuardedLookup` (`#L50-L62`) resolves all DNS A/AAAA records for `chief-of-staff` (which on a Docker bridge network resolves to `172.16.0.0/12` or `10.0.0.0/8`) and calls `isBlockedAddress(entry.address)`, throwing `BlockedAddressError("${hostname} resolves to a private or reserved address.")` on **every** webhook delivery attempt!
- **Refinement Applied:** Elevated this discovery to **`GAP-02`** and ranked **`MP-02`** (`WEBHOOK_ALLOWED_INTERNAL_ORIGINS` in `webhookNetwork.ts`) as the #1 additive modification point for Docker Compose deployments.

### Spot-Check of 10 Verified `FACT` Claims

| # | Claim Checked | Cited File & Lines | Verification Result |
|---|---|---|---|
| 1 | Repository license is permissive MIT | `LICENSE#L1-L21`, `package.json#L5` | **Verified (`MIT`)** |
| 2 | MCP server exposes 18 business tools & 42 partner tools at `/api/mcp` | `apps/admin/app/api/mcp/route.ts#L1-L11`, `apps/admin/src/lib/mcp/tools.ts#L159-L417`, `partner-tools.ts` | **Verified (`18` + `42`)** |
| 3 | Host `PLATFORM_API_KEYS` (`partnerId === undefined`) are refused on `/api/mcp` with `403` | `apps/admin/src/lib/mcp/handler.ts#L180-L184` | **Verified** |
| 4 | REST and MCP share 24h transactional `idempotency_keys` via canonical JSON SHA-256 hash | `packages/domain/src/server/publicApi/idempotency.ts#L42-L92`, `apps/admin/src/lib/mcp/server.ts#L140-L150` | **Verified** |
| 5 | Default API rate limit is `120 req/min` in Redis and fails closed (`503`) in production if Redis is missing | `packages/shared/src/publicApi/constants.ts#L173`, `apps/admin/src/lib/public-api/rate-limit.ts#L56-L62` | **Verified** |
| 6 | PostgreSQL runtime uses 7 roles and transaction-local `set_config(..., true)` RLS | `packages/db/src/client.ts#L14-L21,#L106-L109`, `packages/db/src/rls/context.ts#L14-L16` | **Verified** |
| 7 | GPT-Live sessions run on `gpt-live-1` with `delegation: { type: "client" }` and `store: true` | `packages/agent-core/src/live/session.ts#L7,#L29-L50` | **Verified** |
| 8 | Outbound Standard Webhooks cover 6 event types with 9 attempts across ~23 hours | `packages/shared/src/publicApi/constants.ts#L127-L135,#L204-L206` | **Verified** |
| 9 | `/api/internal/finance/export` exports cursor-paginated `usage`, `metrics`, `businesses`, `service-periods`, `transactions` | `apps/admin/app/api/internal/finance/export/route.ts#L11,#L60-L95` | **Verified** |
| 10 | Drizzle schema defines 111 `pgTable`s across 213 SQL migrations and 761 test files | `packages/db/src/schema/index.ts`, `packages/db/migrations/0001..0218` | **Verified (`111`, `213`, `761`)** |

---

## 3. Evidence Ledger Summary

| Evidence Class | Count Across Deliverables | Coverage & Validation Rules |
|---|---|---|
| **`FACT`** | **115+ verified claims** | Every architectural, API, schema, auth, queue, voice-pipeline, CI, and negative-grep claim is backed by ≥1 concrete file path + line/symbol citation in `lobbystack/`. |
| **`ASSUMPTION`** | **3 explicit assumptions** | 1. Self-hosted Business OS runs LobbyStack with `DEPLOYMENT_MODE` unset/self-hosted (yielding `Entitlement.source = "unlimited"` without Polar/Stripe billing, `docs/architecture/partners.md#L213`) — *validate in `infrastructure/docker-compose.yml`*.<br>2. Live phone voice calls will use OpenAI `gpt-live-1` over Twilio/Telnyx SIP rather than replacing the media plane — *validate against OpenAI SIP budget & `OPEN-04`*.<br>3. `PUBLIC_API_RATE_LIMIT_PER_MINUTE` can be raised above `120` in internal Docker Compose — *validate against Redis/DB pool sizing (`max: 12` per role)*. |
| **`OPEN`** | **5 architecture-owner decisions** | `OPEN-01` (CoS credential & single- vs. multi-workspace topology), `OPEN-02` (Docker internal webhook allowlist vs. HTTPS ingress), `OPEN-03` (canonical CRM target: `AgentSDR` vs. `PostgreSQL + Qdrant`), `OPEN-04` (OpenAI 30-day `store: true` audio retention vs. ZDR), `OPEN-05` (two-way AI/CoS SMS activation & A2P 10DLC). |

---

## 4. Acceptance Criteria Compliance Checklist

- [x] **A1 — Sources reviewed & mapped:** `Agents info.md`, `Recommended architecture.md`, and `Verified Open-Source Repository Shortlist.md` extracted verbatim in `source-comprehension.md`, 4 receptionist capabilities reconciled, glossary mapped against `GLOSSARY.md`, and `OPEN-01..05` documented.
- [x] **A2 — Inspection cited:** 40+ distinct repository file paths with line numbers/symbols cited across `project-inspection.md`; `docs/deployment/` strictly excluded; 6 negative searches logged with exact patterns and hit counts.
- [x] **A3 — Integration matrix complete:** Full `5×5` matrix (25 cells) in `integration-assessment.md`, every cell rated `0–3` with justification and code citation.
- [x] **A4 — Registers complete:** 8 `GAP-*` entries, 8 `RSK-*` entries (voice/RAG prompt injection, 30-day OpenAI audio PII, caller spoofing, urgent transfer HITL SLA, TCPA/A2P, rate limits, `key_owner_inactive`, OTLP worker spans), 8 dependencies, and 6 ranked minimal-touch modification points (`MP-01`..`MP-06`) in `gap-risk-dependency-analysis.md`.
- [x] **A5 — Voice, RLS & security invariants verified from code:** 7 PostgreSQL roles + transaction-local `set_config`, `gpt-live-1` sideband delegation + scrypt DTMF PIN isolation, cross-transport REST/MCP idempotency, and `webhookNetwork.ts` SSRF DNS pinning verified directly in source files.
- [x] **A6 — Methodology & adversarial refutations logged:** ReAct Cycles 0–5, 3 adversarial refutation tests, and 10-claim spot-check recorded in `worklog.md`.
- [x] **A7 — Ambiguities & assumptions isolated:** All 5 `OPEN` items and 3 `ASSUMPTION` conditions explicitly separated from `FACT`s.
- [x] **A8 — Scope fence & repo cleanliness:** Zero files modified, created, or deleted inside `business-os/` (`git status --porcelain` clean).
