# Chief-of-Staff & Reputation Agent Master R&D Review

**Target System:** Reputation / Reviews Agent (`business-os/agents/reputation`)  
**Underlying Repository:** `OpenGMB` (`synectus/OpenGMB` — Google Business Profile Reviews & Reputation Platform, MIT License)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Certified & Grounded on Code + External GBP API Evidence  
**Artifact Directory:** [`cos-reputation-review/`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review)

---

## Executive Summary & Feasibility Verdict

We have executed all phases of the Reputation R&D Execution Prompt (`cos-reputation-rnd-execution-prompt.md`) directly against the `OpenGMB` monorepo (`344` automated test files, `101` PostgreSQL tables, `259` registered actions), supplemented by external Google Business Profile (GBP) API quota and policy verification and three Phase 6 adversarial refutation tests.

### Primary Takeaways:
1. **100% Registry Parity Across MCP & REST v1 (`EXISTS` / `READY`):** Every single capability in `OpenGMB` (**259 actions**: `117` read, `142` write) is defined once in `packages/core/src/actions/index.ts#L425-L686` and served identically over stateless Streamable HTTP MCP (`POST /mcp`, `apps/mcp/src/server.ts#L54-L108` + 3 JSON resources) and JSON Schema-discoverable REST API v1 (`GET /v1/actions`, `POST /v1/actions/<name>`, `apps/mcp/src/rest.ts#L107-L165`), locked to 1:1 parity by `apps/mcp/src/parity.test.ts#L45-L191`.
2. **Non-Bypassable HITL & Deterministic Public-Speech Guardrails (`EXISTS`):** Every write runs through `executeToolCall` (`packages/core/src/executor.ts#L131-L159`), 25 deterministic regex/lexicon guardrails (`universal` including `R6.duplicate` 30-reply anti-copy-paste, `hipaa`, and `legal_ethics` in `packages/core/src/guardrails/engine.ts#L57-L119`), and a PostgreSQL trigger-enforced SHA-256 hash-chained `audit_log` (`packages/db/drizzle/0001_audit_log_append_only.sql#L1-L13`). Under legal rule Q33d (`packages/core/src/external-effects.ts#L14-L46`), **no API token in any mode (`human_in_the_loop` or `full_autonomy`) can directly approve/publish 1–3★ review replies or start campaigns**, while 4–5★ replies can auto-publish on `reviewReplies.submit` only when a human owner pre-enables `autoApproveMinStars` + `autoPublish` (`packages/core/src/actions/reviewReplies.ts#L428-L453`).
3. **Post-Job SMS Delivery & GBP-Only Scope Reconciliation (`PARTIAL`):** Against the four `Agents info.md#L121-L133` capabilities, `OpenGMB` natively delivers personalized replies, fast `<= 3★` bad-review alerting with auto-drafts, and 9-topic sentiment trend reporting (`reviews.topicTrends`). However, server-side review requests (`packages/core/src/review-requests/sweep.ts#L44-L211`) are **email-only via Resend** (SMS exists only as tracked `/go/<slug>?s=sms` links and UI templates), and review sync is **Google Business Profile-only**.
4. **Webhook Local-Network Block & Prompt-Delimiter Finding (`PARTIAL`):** Outbound Standard Webhooks emit **only `review.created`** (`packages/core/src/config/webhooks.ts#L7`) and hard-block non-HTTPS:443 and private Docker/RFC1918 IPs (`packages/core/src/webhooks/ssrf.ts#L106-L133`). Additionally, `packages/core/src/actions/aiReplies.ts#L78-L86` does not escape `</source>` in untrusted review text (unlike `reviews/topics.ts#L66`).
5. **Integration Posture Verdict:** Adopt **Posture B: Contract-First Additive Extension** — launch **immediately with zero `OpenGMB` edits** (CoS `sgmb_*` REST/MCP adapter + 60s Redis delta-poller + external Twilio SMS dispatcher using `/go/<slug>?s=sms`), then land two surgical additive patches (`MP-03` `<source>` escaping and `MP-04` lifecycle webhooks + opt-in internal Docker origin allowlist).

---

## 4×5 Integration Readiness Matrix

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **REST API v1** (`apps/mcp/src/rest.ts`, `/v1/actions/*`) | **3 – Extensible**<br>All 259 actions + live JSON Schema catalog (`GET /v1/actions`); `sgmb_*` Bearer auth & Q33d human gates. | **3 – Extensible**<br>93 `two_phase` writes return `{ proposalId, preview }`; 9-state reply & async job polling (`proposals.ts#L83-L124`). | **2 – Ready**<br>`dryRun` previews, proposal/campaign cancellation, & DB conflict checks; lacks HTTP `Idempotency-Key`. | **2 – Ready**<br>`/healthz`, `system.status`, `attention.counts`, `approvals.counts`, & cursor-paginated `reviews.list`. | **3 – Extensible**<br>`reviews.topicTrends` (9 themes × 12w), `reviews.analytics`, `performance.summary`, PDF base64, & `audit.verify`. |
| **MCP Server** (`apps/mcp/src/server.ts`, `POST /mcp`) | **3 – Extensible**<br>Stateless Streamable HTTP MCP; 259 tools (`sgmb_*`) / 240 directory tools (OAuth 2.1), pinned by `parity.test.ts`. | **3 – Extensible**<br>Native propose/preview lifecycle, bulk `reviews_list_unreplied` + `ai_draftReplies`, & `reviewReplies_submit`. | **2 – Ready**<br>Universal `dryRun` flag on write tools; bulk AI drafts commit per review (`aiReplies.ts#L267`). | **2 – Ready**<br>3 read-only MCP resources (`opengmb://reviews/queue`, `pending-updates`, `audit/recent`, `resources.ts#L16-L50`). | **3 – Extensible**<br>Identical 1:1 `structuredContent` reporting toolset (`reviews_topicTrends`, `audit_verify`, `reviewLinks_get`). |
| **Webhooks / Events** (`packages/core/src/webhooks/*`, Pub/Sub) | **0 – Absent**<br>No inbound CoS command webhooks; inbound routes are Google Pub/Sub OIDC & DataForSEO only. | **0 – Absent**<br>No webhook task delegation; no outbound `approval.requested` or `proposal.created` webhook events. | **1 – Partial**<br>Pub/Sub drives internal sync → draft chain, but zero Redis event bus publisher (`0` hits). | **1 – Partial**<br>Standard Webhooks HMAC-SHA256 (`signing.ts#L17`), **but** `review.created` only & SSRF blocks Docker IPs (`ssrf.ts#L117`). | **1 – Partial**<br>`review.created` delivers full single-review payload, but no aggregate KPIs or monthly theme summaries. |
| **Core Executor, CLI & Adapters** (`executor.ts`, GBP/Resend) | **2 – Ready**<br>`pnpm token:create` CLI (`apiTokens.ts#L215`), `mock`/`live` mode & `GOOGLE_BUSINESS_WRITES` kill-switch. | **1 – Partial**<br>`sweepReviewRequests` paces Resend emails, **but server-side SMS adapter is `ABSENT`** (`/go/<slug>?s=sms` links only). | **2 – Ready**<br>Postgres `google_rate_windows` throttler (300/150/10 QPM), 429 deferral, & `reply:<id>` publish idempotency. | **2 – Ready**<br>60s worker heartbeats, failed-job collector, & `ALERT_EMAIL` alerts (`apps/worker/src/index.ts#L533`). | **2 – Ready**<br>30d `/go/<slug>` click counters by source (`sms`/`email`/`qr`/`link`) & micro-USD `ai_usage` ledger. |

---

## Key Registers & Findings

### Top Verified Gaps (`FACT`)
- **`GAP-01` (Absence of Server-Side SMS Dispatch):** `reviewRequests.*` (`packages/core/src/actions/reviewRequests.ts#L63,L199-L327`) accepts email recipients only and sends via Resend (`sweep.ts#L53`); negative search for `twilio|vonage|nexmo|messagebird|plivo|sinch` returned `0` hits. Only `/go/<slug>?s=sms` click tracking and browser copy-paste templates exist (`apps/web/lib/review-requests.ts#L11-L33`).
- **`GAP-02` (Google Business Profile-Only Lock-In):** Review sync and reply publishing talk exclusively to GBP APIs (`README.md#L32`); zero Yelp, Trustpilot, Meta, or Shopify product-review adapters exist.
- **`GAP-03` (Single-Event Outbound Webhooks):** `WEBHOOK_EVENTS` (`packages/core/src/config/webhooks.ts#L7`) emits only `["review.created"]`, missing rating-drop edits on existing reviews (`emit.ts#L33`), reply approval/publish/conflict transitions, and monthly report completions.
- **`GAP-04` (Public-HTTPS:443 SSRF Guard Blocks Local Docker Push):** `packages/core/src/webhooks/ssrf.ts#L4-L5,L106-L133` rejects `http://`, non-`443` ports, and all RFC1918/Docker IPs (`172.16.0.0/12`, `10.0.0.0/8`, `localhost`) with no env override.
- **`GAP-05` (Absence of Redis & Shared PostgreSQL + Qdrant Connectors):** `0` hits for `ioredis|bullmq` and `0` code hits for `qdrant|pgvector` across `apps/`, `packages/`, and `integrations/`.
- **`GAP-07` (Unescaped `</source>` Prompt Tag in `aiReplies.ts`):** `packages/core/src/actions/aiReplies.ts#L78-L86` injects raw review text into `<source>...</source>` without escaping `<`/`>` (unlike `packages/core/src/reviews/topics.ts#L66`).

### Top Risks & Mitigations
- **`RSK-01` (Indirect Prompt Injection via Public Reviews + 4–5★ Auto-Publish — Critical):** Escape `<`/`>` in `aiReplies.ts` (`MP-03`), generate CoS replies in a tool-less quarantined LLM call, and keep `autoPublish: false` until `MP-03` lands.
- **`RSK-02` (Public Brand, HIPAA, or Legal-Ethics Harm — High):** Preserve non-bypassable `EXTERNAL_EFFECT_ACTIONS` and `decideApproval` (`1–3★` and HIPAA workspaces always require human approval, `workspace-settings.ts#L110-L127`), and pre-check every draft via `reviewReplies.check`.
- **`RSK-03` (GBP `0`-Quota Lockout, 7-Day Testing OAuth Expiry & Rate Limits — High):** Run `GOOGLE_BUSINESS_API_MODE=mock` until Google Basic API Access + OAuth verification complete (`SETUP.md#L57-L58`); poll `googleConnections.list` in CoS; read cached Postgres reviews (`reviews.list`) instead of looping `reviews.sync`.
- **`RSK-04` (Anti-Review-Gating & SMS TCPA Violations — High):** Never filter unhappy customers before texting `/go/<slug>?s=sms`; enforce `08:00–21:00` local windows, `Reply STOP to opt out.`, and HIPAA outreach blocks in the CoS SMS bridge (`MP-02`).
- **`RSK-05` & `RSK-07` (Local Webhook Blind Spot & Single-Owner Token Scope — Medium-High):** Pair a 60s CoS delta-poller over `reviews.list` / `attention.counts` (`MP-01`) with least-privilege token separation (`read` token + `human_in_the_loop` write token, noting owner TOTP 2FA must stay enrolled per `apiTokens.ts#L319-L322`).

---

## Prioritized Engineering Roadmap

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Scoped Identity & Zero-Touch Delta-Poller (Weeks 1-2)"]
        P1_1["Owner TOTP 2FA Enrolment & Mock/Live GBP Setup"]
        P1_2["Mint Read + HITL Write sgmb_ Tokens"]
        P1_3["CoS REST/MCP Client + 60s Redis Delta-Poller (MP-01)"]
    end

    subgraph Phase2["Phase 2: Post-Fulfillment SMS & Email Outreach (Weeks 3-4)"]
        P2_1["Create Location Slugs via reviewLinks.save"]
        P2_2["Redis Order Fulfilled -> CoS Twilio SMS /go/slug?s=sms (MP-02)"]
        P2_3["Optional Active Email Campaign Feed (reviewRequests.addRecipients)"]
    end

    subgraph Phase3["Phase 3: Fast Bad-Review Triage & Safe AI Replies (Weeks 5-6)"]
        P3_1["Quarantined Reply Drafting + reviewReplies.check Pre-Flight"]
        P3_2["1-3 Star Fast Escalation Alert + /approvals HITL Sign-Off"]
        P3_3["Escape </source> in aiReplies.ts (MP-03) Before 4-5 Star Auto-Publish"]
    end

    subgraph Phase4["Phase 4: Monthly Theme RAG ETL & Webhook Push (Weeks 7-8)"]
        P4_1["Monthly reviews.classifyTopics + reviews.topicTrends ETL"]
        P4_2["Index Love/Fix Themes into Shared PostgreSQL + Qdrant"]
        P4_3["Expand Outbound Webhooks + Docker Origin Allowlist (MP-04 & MP-05)"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

1. **Phase 1: Scoped Machine Identity & Zero-Touch Delta-Poller (Weeks 1–2)**
   - **Goal:** Establish authenticated CoS command/monitoring over internal Docker HTTP (`http://opengmb-mcp:3100`) with zero repo changes.
   - **Steps:** Enrol owner TOTP 2FA; mint `read` and `human_in_the_loop` `read+write` `sgmb_*` tokens (`pnpm token:create`); deploy `MP-01` polling `reviews.list`, `attention.counts`, and `googleConnections.list` every 60s into Redis while GBP Basic API Access is pending.
   - **Verification:** Assert `200` on `GET /v1/actions` and `403 FORBIDDEN` on `POST /v1/actions/reviewReplies.approve` (`apps/mcp/src/tokenScopes.test.ts`).
2. **Phase 2: Post-Fulfillment SMS & Email Review-Request Pipeline (Weeks 3–4)**
   - **Goal:** Fulfill `"Texts customers right after a finished job"` (`Agents info.md#L125-L126`) with full anti-gating compliance.
   - **Steps:** Provision location slugs via `reviewLinks.save`; deploy `MP-02` consuming Redis `order.fulfilled` events and texting `https://<WEB_URL>/go/<slug>?s=sms` via Twilio within `08:00–21:00` local hours with `STOP` opt-out handling.
   - **Verification:** Simulated fulfillment sends 1 SMS, `/go/<slug>?s=sms` 302-redirects to Google, and `reviewLinks.get` increments `clicks30d.sms`.
3. **Phase 3: Fast Bad-Review Triage & Prompt-Injection-Hardened Replies (Weeks 5–6)**
   - **Goal:** Fulfill personalized non-copy-paste replies (`R6.duplicate`) and fast `<= 3★` escalation with suggested drafts.
   - **Steps:** Land 8-line `MP-03` (`aiReplies.ts` `<source>` delimiter escaping); wire CoS quarantined reply drafter (`reviewReplies.check` → `reviewReplies.createDraft` → `reviewReplies.submit`); alert owner immediately on `1–3★` reviews with `/approvals` deep link.
   - **Verification:** Adversarial `</source>` prompt-injection unit test + `guardrails` corpus suite + 1–3★ `pending_approval` invariant check.
4. **Phase 4: Monthly Theme RAG Synthesis & Additive Webhook Extensions (Weeks 7–8)**
   - **Goal:** Feed monthly *"what customers love and what to fix"* themes into Shared Intelligence (`PostgreSQL + Qdrant`) and enable direct Docker webhook push.
   - **Steps:** Automate monthly `reviews.classifyTopics` + `reviews.topicTrends` ETL into Qdrant and the CEO brief; optionally land `MP-04` (expanded HMAC webhook events + `WEBHOOK_ALLOWED_INTERNAL_ORIGINS`) and `MP-05` (`Idempotency-Key`).
   - **Verification:** `pnpm gate` / Vitest parity & webhook suites pass cleanly with zero schema drift.

---

## Deliverables & Certified Artifacts

All detailed technical deliverables are compiled and verified outside the target repository in `MD Docs/agents/reputation/`:

| Artifact File | Contents & Verification Highlights |
|---|---|
| [`cos-reputation-rnd-execution-prompt.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-rnd-execution-prompt.md) | **Self-Contained R&D Execution Prompt** grounded on the `OpenGMB` pre-survey (Sections `0`–`8` + `Appendix A`). |
| [`review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/review-report.md) | **Master R&D Report** synthesizing baseline mapping, runtime topology, 4×5 matrix, registers, modification spectrum, and 4-phase roadmap. |
| [`source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/source-comprehension.md) | 7-element normative baseline extraction, naming triad reconciliation, 4-capability decomposition (`C1`–`C4`), glossary, and 5 `OPEN` decisions. |
| [`reputation-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/reputation-architecture-mapping.md) | 7-row `OpenGMB` counterpart mapping table (`EXISTS` / `PARTIAL` / `ABSENT`) with verified line citations and element-by-element narratives. |
| [`project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/project-inspection.md) | Deep technical inspection citing 40+ repo files, GBP API web-verified constraints, 259-action interface inventory, RBAC/2FA/audit matrix, and 6 negative grep logs. |
| [`integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/integration-assessment.md) | Scored `4×5` readiness matrix across REST v1, MCP, Webhooks, and Core Executor/Adapters, per-lens deep dives, and Top-5 feasibility drivers. |
| [`gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/gap-risk-dependency-analysis.md) | 7 Verified Gaps (`GAP-01`..`GAP-07`), 7 Risks (`RSK-01`..`RSK-07`), 7 Runtime Dependencies, 6 Ranked Modification Points (`MP-01`..`MP-06`), and Option A vs. Option B analysis. |
| [`worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/worklog.md) | ReAct execution cycles `0`–`5` (including web-search verification), 3 Phase 6 Adversarial Refutation Tests, 10-claim `FACT` spot check, and acceptance checklist. |
