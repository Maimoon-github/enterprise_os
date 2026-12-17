# Master R&D Report — Reputation Agent (`business-os/agents/reputation`) System Review & Chief-of-Staff Integration Readiness

**Target Agent:** Reputation / Reviews Agent (`business-os/agents/reputation`)  
**Underlying Repository:** `OpenGMB` ([`synectus/OpenGMB`](https://github.com/synectus/OpenGMB), Community Edition, MIT License)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Architectural Baseline:** `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, `MD Docs/Verified Open-Source Repository Shortlist.md`  
**Status:** Complete, Code-Verified & Certified (Zero Target-Repo Modifications)

---

## Executive Summary

We have completed a comprehensive, zero-fabrication R&D review of `OpenGMB` (`business-os/agents/reputation/OpenGMB`) to determine its operational maturity and integration readiness under a Python/LangGraph **Chief of Staff (CoS) Agent**. Every architectural claim has been verified directly against source files, Drizzle schemas, Vitest contract/parity tests, negative codebase `grep` audits, and upstream Google Business Profile (GBP) API specifications.

### Key Conclusions

1. **First-Class Agentic Surface Parity (`EXISTS / 3 – Extensible`):** Unlike conventional SaaS web applications with partial or bolted-on APIs, `OpenGMB` defines all **259 domain capabilities** (`117` read, `142` write) in a single typed registry (`packages/core/src/actions/index.ts#L425-L686`) and projects them with **100% test-enforced parity** (`apps/mcp/src/parity.test.ts#L45-L191`) across Next.js Server Actions, a stateless Streamable HTTP MCP server (`POST /mcp` + 3 JSON resources), and a JSON Schema-discoverable REST API v1 (`GET /v1/actions`, `POST /v1/actions/<name>`).
2. **Exemplary Public-Safety Guardrails & Non-Bypassable HITL Governance (`EXISTS`):** `OpenGMB` enforces 25 deterministic regex/lexicon guardrails (`universal`, `hipaa`, `legal_ethics` in `packages/core/src/guardrails/engine.ts#L57-L119`) including anti-copy-paste verification against a location's last 30 replies (`R6.duplicate`), a `WeakMap`-branded `GuardrailPassed` token required to call Google's reply writer (`packages/core/src/reviews/publish.ts#L10-L29`), and a hard legal gate (`EXTERNAL_EFFECT_ACTIONS` / Q33d in `packages/core/src/external-effects.ts#L14-L46`) that prevents any API token in any mode from directly approving or publishing 1–3★ review replies, starting email campaigns, or weakening workspace approval rules. Simultaneously, 4–5★ replies can auto-approve and auto-publish upon CoS `reviewReplies.submit` **if and only if** a human owner enables `autoApproveMinStars` and `autoPublish` (`packages/core/src/actions/reviewReplies.ts#L428-L453`).
3. **Post-Job SMS Delivery & Multi-Platform Boundaries (`PARTIAL / GAP-01 & GAP-02`):** Reconciling `Agents info.md#L121-L133` against `OpenGMB` shows native coverage of personalized replies (`C2`), fast bad-review flagging with suggested responses (`C3`), and 9-topic sentiment trend + monthly PDF reporting (`C4`). For post-job review requests (`C1`: *"Texts customers right after a finished job"*), `OpenGMB` implements paced **email** campaigns via Resend (`packages/core/src/review-requests/sweep.ts#L44-L211`) and tracked `/go/<slug>?s=sms` redirect links with 30-day SMS click attribution (`packages/core/src/actions/reviewLinks.ts#L19-L89`), **but has zero server-side SMS carrier SDK** (`0` hits for Twilio/Vonage) and covers **Google Business Profile exclusively**.
4. **Two Critical Code-Level Findings on Webhooks & Prompt Spotlighting (`FACT`):**
   - Outbound Standard Webhooks emit **only `review.created`** (`packages/core/src/config/webhooks.ts#L7`, missing rating-drop edits on existing reviews and reply/report state transitions) and enforce a non-bypassable SSRF block rejecting non-HTTPS:443 and all private Docker/RFC1918 IPs (`packages/core/src/webhooks/ssrf.ts#L4-L5,L106-L133`).
   - Unlike `reviews/topics.ts#L66` (which escapes `<` and `>` to `‹` and `›`), `packages/core/src/actions/aiReplies.ts#L78-L86` interpolates raw untrusted Google review text inside `<source>...</source>` without delimiter escaping — creating an indirect prompt-injection path if 4–5★ `autoPublish` is turned on.
5. **Recommended Integration Posture — Option B (Contract-First Additive Extension, Launching with Zero-Touch Adapter in Phase 1):** CoS should launch immediately with **zero `OpenGMB` code edits** using a `human_in_the_loop` `sgmb_*` Bearer token over internal Docker REST/MCP, a 60s delta-poller bridging new/edited negative reviews to Redis, and a shared Twilio SMS dispatcher in `shared/integrations/` using `OpenGMB`'s `/go/<slug>?s=sms` tracked links — followed by two small (~70-line) additive patches (`MP-03` `<source>` delimiter escaping and `MP-04` expanded lifecycle webhooks + opt-in internal Docker origin allowlist).

---

## 1. Architectural Baseline & 7-Element Mapping

### 1.1 Naming & Capability Reconciliation
Across the Business OS baseline documents, `"Reviews agent"` (`Agents info.md#L121`), `"reputation"` (`Recommended architecture.md#L20,L53`, `business-os/agents/reputation/README.md#L1`), and `"Reviews and Reputation Agent"` (`Verified Open-Source Repository Shortlist.md#L123`) refer to the single domain service housed at `business-os/agents/reputation/OpenGMB`.

| # | Fixed Architecture Element | `OpenGMB` Realization Summary | Status | Key Code Anchors (`FACT`) |
|---|---|---|---|---|
| 1 | **Chief of Staff (CoS) Agent** | External orchestrator (`chief-of-staff/`); `0` internal hits, plugs into `OpenGMB`'s MCP, REST v1, `mcp_proposals`, and webhooks receptacle. | `ABSENT` *(by design)* | `business-os/agents/reputation/README.md#L1-L5`; `apps/mcp/src/server.ts#L54-L108`; `packages/core/src/proposals.ts#L83-L124` |
| 2 | **Independent Specialized Agents** | `OpenGMB` (MIT Community Edition) managing GBP reviews, AI reply drafts, guardrails, email review requests, posts, health, rank tracking, and reports. | `EXISTS` | `README.md#L26-L33`; `packages/core/src/edition.ts#L1-L5`; `packages/core/src/actions/aiReplies.ts#L122-L337` |
| 3 | **Internal Orchestrators** | `apps/worker` running 20+ transactional `pg-boss` queues & UTC crons over PostgreSQL 16 (sync, Pub/Sub, draft-on-arrival, reply publish, email sweeps, topic sweeps, reports, webhooks). | `EXISTS` | `apps/worker/src/index.ts#L133-L560`; `packages/core/src/jobs.ts#L11-L64`; `packages/core/src/reviews/draft-on-arrival.ts#L45-L180` |
| 4 | **Individual UI per Agent** | `apps/web` (Next.js 16 App Router) with 37 authenticated operator pages (`/reviews`, `/approvals`, `/agents`, `/reports`, `/audit`, `/settings/*`) + 8 public/auth pages. | `EXISTS` | `apps/web/app/(app)/reviews/page.tsx`; `apps/web/app/(app)/approvals/page.tsx`; `apps/web/app/(app)/agents/page.tsx` |
| 5 | **Integration Layer** | Streamable HTTP MCP (`POST /mcp`, 259 tools + 3 resources), 1:1 REST v1 (`/v1/actions/*`), Standard Webhooks (`review.created`), Pub/Sub OIDC push, Zapier app, GBP/Resend adapters (**missing SMS & Redis**). | `PARTIAL` | `apps/mcp/src/http.ts#L51-L158`; `apps/mcp/src/rest.ts#L120-L182`; `packages/core/src/webhooks/deliver.ts#L125-L247`; `integrations/zapier/index.js#L1-L36` |
| 6 | **Shared Intelligence** | Local PostgreSQL 16 (101 tables: brand voice, reply templates, 9-topic sentiment `review_topics`, GBP performance); **no Qdrant or shared Postgres RAG connector**. | `PARTIAL` | `packages/db/src/schema/shared.ts`; `packages/core/src/ai/voice.ts#L6-L24`; `packages/core/src/reviews/topics.ts#L192-L212` |
| 7 | **Controlled Data Access** | Single executor, 5 roles × 29 permissions, `sgmb_*` & OAuth 2.1 tokens + mandatory owner TOTP 2FA, `EXTERNAL_EFFECT_ACTIONS` human gate, 25 deterministic guardrails, AES-256-GCM secrets, trigger-protected hash-chained `audit_log`. | `EXISTS` | `packages/core/src/executor.ts#L32-L159`; `packages/core/src/actor.ts#L45-L212`; `packages/core/src/external-effects.ts#L14-L46`; `packages/core/src/audit.ts#L105-L244` |

---

## 2. Technical Inspection: Runtime Topology, Interfaces & Boundaries

### 2.1 Runtime Topology
`OpenGMB` runs as three Node `>=22` services sharing one PostgreSQL `16` instance (`SETUP.md#L3,L16`, `package.json#L6-L9`):
- **`apps/web` (`:8080` host / `:3000` dev):** Next.js 16 operator UI, Better Auth + TOTP 2FA + OAuth 2.1 authorization server, public `/go/[slug]` & `/r/[token]` links, inbound `/webhooks/google-pubsub`, and reverse proxy for `/mcp` and `/api/v1/*`.
- **`apps/mcp` (`:8081` host / `:3100` internal):** Stateless HTTP server (`apps/mcp/src/http.ts#L51-L158`) terminating Bearer auth, rate limits (`300 req/min/token`, `10 bad-auth/min/IP`), Streamable HTTP MCP (`POST /mcp`), REST v1 (`GET /v1/actions`, `POST /v1/actions/<name>`), and `GET /healthz`.
- **`apps/worker` (`:8082` host / `:3200` internal):** `pg-boss` worker daemon (`apps/worker/src/index.ts#L133-L570`) plus HTTP receiver (`apps/worker/src/http.ts#L81-L111`) for `/healthz`, `/webhooks/google-pubsub`, and `/webhooks/dataforseo`.

### 2.2 Verified Interface Inventory

| Surface | Path / Transport | Authentication | Contract & Key Guarantees (`FACT`) |
|---|---|---|---|
| **MCP Server** | `POST /mcp` (`:3100` or `<WEB_URL>/mcp`) | `Bearer sgmb_*` (259 tools) or OAuth 2.1 JWT (240 directory tools) | Streamable HTTP (`enableJsonResponse: true`); 3 read resources (`opengmb://reviews/queue`, `opengmb://google/pending-updates`, `opengmb://audit/recent`); every write goes through `executeToolCall` and accepts `dryRun`. |
| **REST API v1** | `GET /v1/actions`<br>`POST /v1/actions/<name>` | `Bearer sgmb_*` only | Dynamic JSON Schema discovery (`z.toJSONSchema`), `1 MB` payload cap, `syngmb-api-version: 1`, calls `executeToolCall` identically to MCP (`apps/mcp/src/rest.ts#L21-L26,L120-L182`). |
| **Outbound Webhooks** | HTTPS `POST` (`port 443` only) | Standard Webhooks HMAC-SHA256 (`whsec_*`, 300s window) | Emits `review.created` (`packages/core/src/config/webhooks.ts#L7`); 8 retries; strict 2-layer DNS-rebinding SSRF block on private/non-443 targets (`packages/core/src/webhooks/ssrf.ts#L106-L159`). |
| **Inbound Webhooks** | `POST /webhooks/google-pubsub`<br>`GET\|POST /webhooks/dataforseo` | Google OIDC JWT (`googleJwks()`); per-task query secret | Real-time GBP review intake & DataForSEO Geo-Grid task pingbacks (`apps/worker/src/http.ts#L52-L96`). |
| **Public Short Links** | `GET /go/[slug]?s=link\|qr\|sms\|email`<br>`GET /e/[token][/unsubscribe]` | Public, IP rate-limited (`60/min`) | Non-bot source-attributed 302 redirect to Google review dialog (`apps/web/app/go/[slug]/route.ts#L1-L28`) and 1-click CAN-SPAM campaign opt-out. |

### 2.3 Authn/Authz, Tenancy & Licensing Boundaries
- **Principal & Token Safety:** `sgmb_*` tokens are stored as SHA-256 hashes (`packages/core/src/apiTokens.ts#L22-L28`), cannot mint new tokens (`#L92-L99`), and validate on every call that their owning user is active and has TOTP 2FA enabled (`#L319-L322`). Community Edition bootstraps a single `owner` user (`packages/core/src/owner-bootstrap.ts#L23-L59`), while multi-client isolation is enforced via `orgId` and `workspaceId` scoping across all 101 tables (`packages/core/src/actor.ts#L151-L166`).
- **Two-Layer Write Gate (`two_phase` vs `own_flow` & `EXTERNAL_EFFECT_ACTIONS`):** 93 `two_phase` write actions create expiring `mcp_proposals` rows (`packages/core/src/proposals.ts#L83-L124`), whereas 49 `own_flow` write actions enter domain state machines directly. Crucially, **31 `EXTERNAL_EFFECT_ACTIONS`** (`packages/core/src/external-effects.ts#L14-L46`, including `reviewReplies.approve`, `reviewReplies.publish`, `reviewRequests.start`, `workspaceSettings.update`, `reports.share`) are **hard-refused to API tokens in every mode** (`executor.ts#L148-L150`, `proposals.ts#L209-L211`), requiring a 2FA human session in `/approvals` or `/agents`.
- **Licensing (`LICENSE`, `TRADEMARKS.md`):** MIT code license (copyleft-free, actively checked against GPL/AGPL in CI), with a trademark reservation on the "OpenGMB" name/logo if distributing modified forks externally.

### 2.4 Internal Orchestrators & Workflows
- **Review → Guardrail → Publish Pipeline:** New/updated reviews synced via Pub/Sub or cron trigger `alertNegativeReviews` (`<= 3★`, `packages/core/src/reviews/negative-alert.ts#L12-L87`), `emitReviewCreated` (`webhooks/emit.ts#L24-L85`), and optional `enqueueArrivalDrafts` (`reviews/draft-on-arrival.ts#L45-L180`). Drafts submitted via `reviewReplies.submit` run 25 deterministic guardrails (`guardrails/engine.ts#L57-L119`), enforce manual human approval for all `1–3★` and HIPAA reviews (`reviews/workspace-settings.ts#L110-L127`), re-run guardrails in the worker to mint a `GuardrailPassed` proof (`reviews/publish.ts#L20-L29`), check optimistic concurrency against concurrent Google UI edits (`conflict` state), and throttle against PostgreSQL `google_rate_windows` (`300 QPM` project / `150 QPM` org / `10 edits/min/location`, `google/throttler.ts#L54-L113`).
- **Theme Classification & Reporting:** `reviews.classifyTopics` batches up to 20 reviews per Anthropic call (SHA-256 `textHash` deduplicated) into 9 canonical topics (`staff`, `wait_time`, `price_value`, `cleanliness`, `results_quality`, `communication`, `booking`, `location_parking`, `other`) with positive/negative/mixed sentiment (`packages/core/src/reviews/topics.ts#L52-L340`), queried at zero AI cost via `reviews.topicTrends` (`packages/core/src/actions/reviewTopics.ts#L167-L221`).

---

## 3. Integration Readiness Assessment (Matrix)

| Integration Channel \ CoS Capability Lens | Command (Issue & Authorize) | Delegation (Hand Off & Track) | Orchestration (Multi-Step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **REST API v1** (`/v1/actions/*`, `sgmb_*`) | **3 – Extensible**<br>259 actions + live JSON Schema catalog (`rest.ts#L107-L165`); scoped `sgmb_*` auth & Q33d human gates. | **3 – Extensible**<br>2-phase `mcp_proposals` + 9-state reply & async job status polling (`proposals.ts#L83-L124,L303-L336`). | **2 – Ready**<br>`dryRun` previews, proposal/campaign cancel, & DB conflict guards; lacks HTTP `Idempotency-Key` header. | **2 – Ready**<br>`/healthz`, `system.status`, `attention.counts`, `approvals.counts`, & cursor-paginated `reviews.list`. | **3 – Extensible**<br>`reviews.topicTrends`, `reviews.analytics`, `performance.summary`, PDF base64, & `audit.verify`. |
| **MCP Server (Streamable HTTP)** (`POST /mcp`) | **3 – Extensible**<br>Stateless HTTP MCP (`http.ts#L126-L137`); 259 tools (`sgmb_*`) / 240 tools (OAuth 2.1), pinned by `parity.test.ts`. | **3 – Extensible**<br>Propose/preview lifecycle, bulk `reviews_list_unreplied` + `ai_draftReplies`, & `reviewReplies_submit`. | **2 – Ready**<br>Universal `dryRun` flag on writes & per-review transaction commits in bulk AI drafts (`aiReplies.ts#L267`). | **2 – Ready**<br>3 MCP JSON resources (`opengmb://reviews/queue`, `pending-updates`, `audit/recent`, `resources.ts#L16-L50`). | **3 – Extensible**<br>1:1 structured JSON reporting parity (`reviews_topicTrends`, `audit_verify`, `reviewLinks_get`). |
| **Webhooks & Events** (Outbound HMAC, Inbound Pub/Sub) | **0 – Absent**<br>No inbound CoS command webhooks; inbound routes are Google Pub/Sub & DataForSEO only. | **0 – Absent**<br>No inbound task webhook; no outbound `approval.requested` or `proposal.created` events. | **1 – Partial**<br>Pub/Sub drives internal intake → draft chain, but zero Redis event bus integration (`0` hits). | **1 – Partial**<br>Standard Webhooks HMAC (`signing.ts#L17`), **but** `review.created` only & SSRF blocks Docker/non-443 (`ssrf.ts#L117`). | **1 – Partial**<br>`review.created` carries full single-review payload, no KPI/theme aggregates. |
| **Core Executor, CLI & Adapters** (`executor.ts`, GBP/Email) | **2 – Ready**<br>`pnpm token:create` CLI (`apiTokens.ts#L215`), `mock`/`live` mode & `GOOGLE_BUSINESS_WRITES` switch. | **1 – Partial**<br>Worker paces Resend email campaigns, **but server-side SMS adapter is `ABSENT`** (`/go/<slug>?s=sms` links only). | **2 – Ready**<br>Shared `PostgresRateLimiter` (300/150/10 QPM), 429 `deferOnRateLimit`, & `reply:<id>` publish idempotency. | **2 – Ready**<br>60s worker heartbeats, dead-letter job collection, & `ALERT_EMAIL` alerts (`apps/worker/src/index.ts#L533`). | **2 – Ready**<br>30d `/go/<slug>` click attribution (`sms`/`email`/`qr`/`link`) & micro-USD `ai_usage` ledger. |

---

## 4. Gap, Risk, and Dependency Registers

### 4.1 Verified Gap Register
- **`GAP-01` (No Server-Side SMS Dispatch — `FACT`):** `reviewRequests` is email-only (`Resend`); SMS carrier SDKs (`twilio|vonage|...`) have `0` hits (`packages/core/src/actions/reviewRequests.ts#L63`, `apps/web/lib/review-requests.ts#L11-L33`).
- **`GAP-02` (Google Business Profile-Only Lock-In — `FACT`):** Zero Yelp, Trustpilot, Meta, or Shopify product-review ingestion/reply adapters (`README.md#L32`, negative grep verified).
- **`GAP-03` (Single-Event Outbound Webhooks — `FACT`):** `WEBHOOK_EVENTS` (`packages/core/src/config/webhooks.ts#L7`) emits only `review.created`, missing rating-drop edits (`wasInserted === false`), reply approval/publish states, and report completions.
- **`GAP-04` (Non-Bypassable Public-HTTPS:443 SSRF Guard — `FACT`):** `packages/core/src/webhooks/ssrf.ts#L4-L5,L106-L133` blocks `http://`, non-`443` ports, and all private Docker/RFC1918 IPs with no env override.
- **`GAP-05` (No Native Redis or Shared PostgreSQL + Qdrant Connectors — `FACT`):** `0` hits for `ioredis|bullmq` and `0` code hits for `qdrant|pgvector`.
- **`GAP-06` (No Inbound HTTP `Idempotency-Key` Header — `FACT`):** `apps/mcp/src/http.ts` and `rest.ts` lack request-level idempotency headers (`0` inbound hits).
- **`GAP-07` (Unescaped `</source>` Prompt Tag in `aiReplies.ts` — `FACT`):** `packages/core/src/actions/aiReplies.ts#L78-L86` does not escape `<`/`>` in untrusted review text (unlike `reviews/topics.ts#L66`), and regex guardrails lack zero-width/spelled-out `"dot com"` obfuscation stripping (`guardrails/README.md#L99`).

### 4.2 Risk Register & Mitigations
- **`RSK-01` (Indirect Prompt Injection via Public Reviews + 4–5★ Auto-Publish — `Critical`):** Escape `<`/`>` in `aiReplies.ts` (`MP-03`), draft replies in a tool-less quarantined CoS prompt, and keep `autoPublish: false` until `MP-03` is applied.
- **`RSK-02` (Public Brand, HIPAA, or Legal-Ethics Harm — `High`):** Preserve `EXTERNAL_EFFECT_ACTIONS` and `decideApproval` (`1–3★` & HIPAA workspaces never auto-approve), and pre-flight every CoS draft through `reviewReplies.check`.
- **`RSK-03` (GBP `0`-Quota Lockout, 7-Day Testing OAuth Expiry & Rate Limits — `High`):** Stage in `GOOGLE_BUSINESS_API_MODE=mock`, complete Google Basic Access + OAuth verification before production, monitor `googleConnections.list` in CoS, and query cached Postgres reviews (`reviews.list`) instead of spamming `reviews.sync`.
- **`RSK-04` (Anti-Review-Gating & SMS TCPA Violations — `High`):** Never pre-screen customer sentiment before sending `/go/<slug>?s=sms`; enforce `08:00–21:00` local windows, `Reply STOP to opt out.`, and HIPAA outreach blocks in the CoS SMS dispatcher.
- **`RSK-05` (Missed Bad-Review Alerts on Local Docker Networks — `Medium-High`):** Run a 60s CoS delta-poller over `reviews.list` (`ratings: [1, 2, 3], replied: false`) and `attention.counts` to catch both new negative reviews and rating-drop edits without depending on public-HTTPS webhooks.
- **`RSK-06` (Duplicate Proposals / Campaigns on Network Retries — `Medium`):** Check `mcp.proposals.list` / `reviewReplies.list` before retrying timeouts, and optionally add `Idempotency-Key` support (`MP-05`).
- **`RSK-07` (Single-Owner 2FA Coupling & `full_autonomy` Token Blast Radius — `Medium`):** Issue CoS a `read` token + a `human_in_the_loop` write token (sufficient for `reviewReplies.createDraft` + `reviewReplies.submit`), and denylist destructive workspace actions in the CoS client.

### 4.3 Runtime Dependency Analysis
`OpenGMB` depends on **PostgreSQL 16** (101 tables + `pg-boss` + `google_rate_windows`), **Google Business Profile APIs + Cloud Pub/Sub**, **Anthropic Claude API** (optional if CoS drafts externally, required for built-in `reviews.classifyTopics`), **Resend Email API** (for email campaigns/alerts), optional **DataForSEO + Maps JS**, and **Node 22 / Next.js 16 / Turborepo**. CoS integration adds external workspace connections to **Redis** (`shared/events/`), **Shared PostgreSQL + Qdrant** (`shared/knowledge/`), and **Twilio/SMS** (`shared/integrations/`).

---

## 5. Ranked Modification Points (Minimal-Touch Principle)

| Rank | Target Site | Change Summary | CoS Lens | Type |
|---|---|---|---|---|
| **1 (`MP-01`)** | `business-os/shared/integrations/reputation/` *(external Python CoS client)* | Consume `http://opengmb-mcp:3100/v1/actions/*` & `/mcp` with `human_in_the_loop` `sgmb_*` token; 60s negative-review & queue delta-poller → Redis; monthly `reviews.topicTrends` ETL → PostgreSQL + Qdrant. | Command, Delegation, Monitoring, Reporting | `Integration-Only` |
| **2 (`MP-02`)** | `business-os/shared/integrations/reputation/sms_dispatcher.py` *(external)* | Consume Redis `order.fulfilled` → fetch `/go/<slug>` via `reviewLinks.get` → send compliant anti-gating Twilio SMS with `?s=sms` (populating `OpenGMB` `clicks30d.sms`). | Command, Orchestration | `Integration-Only` |
| **3 (`MP-03`)** | `packages/core/src/actions/aiReplies.ts#L78-L86` & `guardrails/text.ts` | Escape `<`/`>` to `‹`/`›` inside `<source>` prompt wrapper (matching `reviews/topics.ts#L66`) and strip zero-width Unicode chars before guardrail checks. | Command / Security | `Additive` |
| **4 (`MP-04`)** | `packages/core/src/config/webhooks.ts` & `packages/core/src/webhooks/{emit.ts,ssrf.ts}` | Add `review.updated`, `reply.status_changed`, `report.completed` webhook events + opt-in `WEBHOOK_ALLOWED_INTERNAL_ORIGINS` env allowlist for Docker CoS push. | Monitoring, Orchestration | `Additive` |
| **5 (`MP-05`)** | `apps/mcp/src/{http.ts,rest.ts}` + `packages/db/src/schema/shared.ts` | Optional 24h `Idempotency-Key` request cache on `POST /v1/actions/<name>`. | Orchestration | `Additive` |
| **6 (`MP-06`)** | `packages/db` & `packages/core` multi-provider refactor | Generalize GBP schema for Yelp/Trustpilot/Shopify (**Defer** — implement non-GBP channels as separate sibling adapters instead). | Command, Reporting | `Invasive` |

---

## 6. Actionable Integration Roadmap & Risk Burn-Down

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Credentialing, Mock Validation & Delta-Poll Bridge (Weeks 1-2)"]
        P1A["Owner TOTP 2FA Enrolment & Mock/Live GBP Setup"]
        P1B["Mint Scoped sgmb_ Tokens (Read + HITL Write)"]
        P1C["CoS REST/MCP Client + 60s Redis Delta-Poller (MP-01)"]
    end

    subgraph Phase2["Phase 2: Post-Fulfillment SMS & Email Review Requests (Weeks 3-4)"]
        P2A["Configure Location Place IDs via reviewLinks.save"]
        P2B["Redis Order-Fulfilled -> CoS Twilio SMS with /go/slug?s=sms (MP-02)"]
        P2C["Optional Active Email Campaign Feed via reviewRequests.addRecipients"]
    end

    subgraph Phase3["Phase 3: Fast Bad-Review Escalation & Personalized Replies (Weeks 5-6)"]
        P3A["Quarantined Order-Aware Reply Drafting + reviewReplies.check"]
        P3B["1-3 Star Fast Escalation Alert + /approvals HITL Queue"]
        P3C["Escape </source> in aiReplies.ts (MP-03) Before Any 4-5 Star Auto-Publish"]
    end

    subgraph Phase4["Phase 4: Monthly Theme RAG ETL & Additive Webhook Push (Weeks 7-8)"]
        P4A["Daily/Monthly reviews.classifyTopics + reviews.topicTrends ETL"]
        P4B["Index Customer Love/Fix Themes into Shared PostgreSQL + Qdrant"]
        P4C["Expand Outbound Webhooks + Docker Origin Allowlist (MP-04 & MP-05)"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

### Sequenced Execution Phases & Risk Burn-Down

1. **Phase 1: Machine Identity, Governance Baseline & Zero-Touch Monitoring (Weeks 1–2)** — *Retires `RSK-03`, `RSK-05`, `RSK-07`*
   - **Goal:** Connect `chief-of-staff/` to `apps/mcp` (`:3100`) with zero `OpenGMB` modifications.
   - **Steps:** Complete owner sign-in + TOTP 2FA setup; mint one `read` `sgmb_*` token and one `human_in_the_loop` `read+write` `sgmb_*` token via `pnpm token:create`; deploy `MP-01` Python client polling `reviews.list`, `attention.counts`, and `googleConnections.list` every 60s into Redis while Google Basic API Access approval is in flight (`GOOGLE_BUSINESS_API_MODE=mock` → `live`).
   - **CoS Capabilities Unlocked:** Monitoring & Health observability, zero-touch read inspection.
   - **Verification:** Assert `200` on `GET /v1/actions`, `403 FORBIDDEN` on `POST /v1/actions/reviewReplies.approve` (`apps/mcp/src/tokenScopes.test.ts` baseline), and `<60s` Redis event emission on mock 1-star review sync.

2. **Phase 2: Post-Fulfillment SMS & Email Review Request Pipeline (Weeks 3–4)** — *Retires `RSK-04`*
   - **Goal:** Deliver Capability C1 (*"Texts customers right after a finished job"*) upon Shopify/service fulfillment.
   - **Steps:** Ensure every active location has a tracked slug (`reviewLinks.save`); build `MP-02` subscribing to Redis fulfillment events, enforcing anti-gating wording, `08:00–21:00` workspace timezone hours, HIPAA blocks, and `STOP` opt-outs, and texting `https://<WEB_URL>/go/<slug>?s=sms` via Twilio; optionally append customer emails to a human-started `OpenGMB` email campaign (`reviewRequests.addRecipients`).
   - **CoS Capabilities Unlocked:** Cross-agent Command & Orchestration from Business Platform → Reputation.
   - **Verification:** End-to-end test verifying order fulfillment dispatches 1 compliant SMS, opening `/go/<slug>?s=sms` 302-redirects to Google's review form, and `reviewLinks.get` increments `clicks30d.sms` by `1`.

3. **Phase 3: Quarantined Personalized Replies & Fast Bad-Review Triage (Weeks 5–6)** — *Retires `RSK-01`, `RSK-02`*
   - **Goal:** Deliver Capabilities C2 (*"Personal responses, never copy-paste"*) and C3 (*"Flags bad reviews fast: Alerts you with a suggested response"*).
   - **Steps:** Land 8-line additive fix `MP-03` (`aiReplies.ts` `<source>` delimiter escaping); implement CoS quarantined reply drafter pulling unreplied reviews (`reviews.list_unreplied`), checking `reviewReplies.check` (enforcing `R6.duplicate` 30-reply uniqueness and `U7.*`/`H2.*`), and submitting via `reviewReplies.createDraft` + `reviewReplies.submit`; route `1–3★` reviews immediately to the CEO/manager escalation channel with the draft preview and `/approvals` deep link; configure `4–5★` `autoApproveMinStars` / `autoPublish` per owner decision (`OPEN-04`).
   - **CoS Capabilities Unlocked:** Autonomous Delegation, Brand-Safe Reply Drafting, and Tiered HITL Escalation.
   - **Verification:** Adversarial prompt-injection test (`</source>` inside 5★ review) + `packages/core/src/guardrails` corpus tests + `reviewReplies.test.ts` confirming 1–3★ replies always halt at `pending_approval`.

4. **Phase 4: Monthly Theme RAG Synthesis & Event-Driven Push Extensions (Weeks 7–8)** — *Retires `RSK-06`*
   - **Goal:** Deliver Capability C4 (*"Reports themes monthly: What customers love and what to fix"*) into Shared Intelligence and upgrade local Docker monitoring from polling to push.
   - **Steps:** Enable daily topic classification (`reviewTopics.setAuto`) or monthly CoS trigger (`reviews.classifyTopics`); run 1st-of-month CoS ETL over `reviews.topicTrends`, `reviews.analytics`, and `performance.summary`, writing structured theme embeddings (`positiveShare` = what customers love, `negativeShare` = what to fix) into Shared PostgreSQL + Qdrant for the CEO scorecard; optionally land `MP-04` (expanded HMAC webhooks + `WEBHOOK_ALLOWED_INTERNAL_ORIGINS`) and `MP-05` (`Idempotency-Key`).
   - **CoS Capabilities Unlocked:** Shared Intelligence RAG synthesis & sub-second event push.
   - **Verification:** `pnpm gate` / Vitest suite passes (`parity.test.ts`, `restContract.test.ts`, `webhookDeliver.test.ts`, `reviewTopics.test.ts`), and monthly CEO brief reconciles 100% with `reviews.topicTrends` counts.

---

## 7. Ambiguities & Open Decisions for Architecture Owners (`OPEN`)

1. **`OPEN-01` (Centralized vs. Embedded SMS Gateway):** Confirm that Twilio/SMS carrier credentials and `STOP` opt-out ledgers belong centrally in Business OS `shared/integrations/` (serving Sales, Support, Receptionist, and Reputation via `MP-02` + `/go/<slug>?s=sms`), rather than adding an SMS subsystem inside `OpenGMB`.
2. **`OPEN-02` (Reputation vs. Research Theme-Reporting Split):** Confirm that `OpenGMB` (`reviews.topicTrends`) owns first-party Google Business Profile review theme reporting while the Research agent (`compete` / `gpt-researcher`) owns external/competitor third-party review & social comment mining (`Agents info.md#L114-L115` vs `#L131-L132`).
3. **`OPEN-03` (E-Commerce Product Reviews vs. GBP Location Reviews):** Clarify whether the target brand requires Shopify product-review management (e.g., Judge.me/Yotpo adapter alongside `OpenGMB`) in addition to Google Business Profile location reviews.
4. **`OPEN-04` (4–5★ Auto-Publish Policy):** Decide whether non-HIPAA brand locations should keep `autoPublish: false` (all public replies human-approved in `/approvals`, HITL Tier T3) or enable `autoApproveMinStars: 5, autoPublish: true` once `MP-03` prompt-injection escaping is deployed (HITL Tier T1/T2 for 5★, Tier T3 mandatory for 1–3★).
5. **`OPEN-05` (Local Docker Webhook Push vs. 60s Polling):** Decide whether Phase 1's 60-second local REST poller (`MP-01`) is fast enough for `"Flags bad reviews fast"`, or whether to approve `MP-04` (`WEBHOOK_ALLOWED_INTERNAL_ORIGINS`) for instant container-to-container webhook push.
