# Engineering Worklog: Chief-of-Staff & Reputation Agent R&D Execution

**Review Target:** Reputation / Reviews Agent (`business-os/agents/reputation/OpenGMB`)  
**Methodology:** ReAct (Thought → Action → Observation → Refinement) + Phase 6 Adversarial Self-Correction  
**Read-Only Integrity:** Strictly enforced (`git status --porcelain` = empty on `business-os/agents/reputation/OpenGMB`).

---

## 1. ReAct Execution Cycles

### Cycle 0: Gate 0 — Environment & Inputs Verification
- **Thought:** Before touching the repository or drafting deliverables, I must read the master deliverable specification, all three Business OS baseline files (`Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`), the calibration Finance artifacts, and `verify_deliverables.py`, then confirm `File Tree - reputation.md` and `OpenGMB/` exist without reading lockfiles or modifying `business-os/`.
- **Action:** Read `master-deliverable-spec.md`, `Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`, `cos-finance-rnd-execution-prompt.md`, `Chief-of-Staff & Finance Agent Master R&D Review.md`, `verify_deliverables.py`, and `business-os/agents/reputation/README.md`; listed `MD Docs/agents/reputation/` and `business-os/agents/reputation/OpenGMB/`.
- **Observation:** `File Tree - reputation.md` (92,681 bytes) exists in `MD Docs/agents/reputation/`. `business-os/agents/reputation/README.md` (5 lines) confirms `reputation` exposes capabilities exclusively via API/MCP/webhook/adapter to `chief-of-staff/`. `OpenGMB/` is checked out cleanly with `README.md`, `SETUP.md`, `CONTRIBUTING.md`, `SECURITY.md`, `TRADEMARKS.md`, `LICENSE` (MIT), `apps/{web,mcp,worker}`, `packages/{core,db}`, `integrations/zapier`, `scripts/`, and `.github/workflows/`.
- **Refinement:** Noted naming triad across baseline sources (`"Reviews agent"` in `Agents info.md#L121`, `"reputation"` in `Recommended architecture.md#L20`, `"Reviews and Reputation Agent"` in `Shortlist.md#L123`) and excluded `deploy/` per deployment-exclusion rule. Drafted and saved `cos-reputation-rnd-execution-prompt.md` first before proceeding to Phases 1–7.

### Cycle 1: Phase 1 — Source Comprehension & Capability Decomposition
- **Thought:** `Agents info.md#L121-L133` specifies four concrete outcomes: (1) *"Requests reviews: Texts customers right after a finished job"*, (2) *"Replies to every review: Personal responses, never copy-paste"*, (3) *"Flags bad reviews fast: Alerts you with a suggested response"*, and (4) *"Reports themes monthly: What customers love and what to fix"*. I expect `OpenGMB` to cover GBP review replies, bad-review flagging, and reporting strongly, while potentially diverging on SMS vs. email and multi-platform e-commerce reviews.
- **Action:** Cross-referenced `OpenGMB/README.md`, `SETUP.md`, `.env.example`, and pre-survey greps for `sms`/`twilio` against `Agents info.md` and `Recommended architecture.md`.
- **Observation:** Pre-survey grep for `sms` matched `apps/web/lib/review-requests.ts` (`SMS_TEMPLATE`, `smsLength`, `Source = "link" | "qr" | "sms" | "email"`), whereas `twilio` had `0` hits and `.env.example` configures only `RESEND_API_KEY` for messaging. Also noted potential overlap between Reputation's *"Reports themes monthly"* and Research's *"Finds customer pain points: Pulls themes from reviews and comments"* (`Agents info.md#L114-L115`).
- **Refinement:** Scheduled deep code inspection of `packages/core/src/actions/reviewRequests.ts`, `review-requests/sweep.ts`, `actions/reviewLinks.ts`, `reviews/topics.ts`, and `actions/reports.ts` to establish exact code-level facts for all 4 capabilities, and logged `OPEN-01`..`OPEN-05` in `source-comprehension.md`.

### Cycle 2: Phase 2 — Architecture Counterpart Mapping
- **Thought:** Map all 7 fixed Business OS elements onto `OpenGMB`. Expect Element 1 (CoS) to be `ABSENT` internally, Elements 2/3/4/7 to be `EXISTS`, and Elements 5/6 to be `PARTIAL` due to missing Redis/Qdrant/SMS adapters.
- **Action:** Inspected `packages/core/src/{registry.ts,executor.ts,actor.ts,permissions.ts,apiTokens.ts,edition.ts,audit.ts}`, `packages/db/README.md`, `packages/db/drizzle/0001_audit_log_append_only.sql`, and ran negative greps for `chief|of-staff`, `qdrant|pgvector|embedding`, and `ioredis|bullmq`.
- **Observation:** Confirmed `0` CoS hits, `0` Redis/BullMQ hits (queueing uses `pg-boss` inside PostgreSQL transactions via `packages/core/src/jobs.ts#L11-L25`), and `0` Qdrant/pgvector code hits. Discovered an exceptionally rigorous single-executor architecture (`executeAction` / `executeToolCall` in `executor.ts`) where every write action must write `>= 1` hash-chained `audit_log` row or roll back (`executor.ts#L111-L113`), backed by PostgreSQL append-only triggers (`0001_audit_log_append_only.sql`).
- **Refinement:** Recorded complete 7-row mapping and grounded element narratives in `reputation-architecture-mapping.md`.

### Cycle 3: Phase 3 — Bottom-Up Repository Inspection & Mandatory Web-Search Cycle
- **Thought:** Because `OpenGMB` lacks a local `docs/` tree (pointing to `opengmb.synectus.com/docs`) and depends heavily on Google Business Profile API rules, I must run targeted `search_web` queries alongside deep code reads of `apps/mcp`, `apps/worker`, `apps/web`, `packages/core/src/{external-effects.ts,proposals.ts,approvals.ts,guardrails/*,ai/*,reviews/*,webhooks/*,google/*,oauth/*}`, `integrations/zapier`, `.github/workflows/ci.yml`, and `scripts/gate.mjs`.
- **Action (Web Search + Code Inspection):**
  1. Ran 3 `search_web` queries covering: (a) `synectus OpenGMB MCP server documentation architecture`, (b) `Google Business Profile API reviews reply quota rate limits basic access approval`, and (c) `Google Business Profile user contributed content policy review gating discouraging negative reviews`.
  2. Inspected 40+ source files across `apps/` and `packages/` and counted registered actions (`259`: `117` read, `142` write = `93` `two_phase` + `49` `own_flow`), test files (`344`), and Drizzle tables (`101` in `shared.ts`).
- **Observation:**
  - *Web-search facts:* Confirmed GBP projects start at `0 QPM` until manual Basic API Access approval (requires verified GBP active 60+ days + listed website); standard approved quota is `300 QPM` (`10 edits/min/location`, `4,096 bytes` max reply, `50` reviews/page); and Google's User Contributed Content Policy strictly bans review gating (penalized by review purge or profile suspension). All numbers cross-checked cleanly against `packages/core/src/config/google-limits.ts#L5-L95`!
  - *Major code discoveries:*
    1. `EXTERNAL_EFFECT_ACTIONS` (`packages/core/src/external-effects.ts#L14-L46`, 31 actions) blocks API tokens in **any** mode from running or applying external writes (`executor.ts#L148-L150`, `proposals.ts#L209-L211`), **while** `reviewReplies.submit` (`INTERNAL_ACTIONS`, `own_flow`) can trigger auto-approval + auto-publish on 4–5★ reviews if a human previously enabled `autoApproveMinStars` + `autoPublish` (`actions/reviewReplies.ts#L428-L453`, explicitly corroborated by `mcp-tool-meta.ts#L74-L77`).
    2. `actions/aiReplies.ts#L78-L86` does **not** escape `</source>` in untrusted review text (whereas `reviews/topics.ts#L66` escapes `<` and `>` to `‹` and `›`)!
    3. `config/webhooks.ts#L7` emits **only `["review.created"]`**, and `webhooks/ssrf.ts#L4-L5,L106-L133` blocks non-HTTPS, non-443, and all private Docker/RFC1918 IPs with no environment toggle!
- **Refinement:** Compiled full interface tables, auth/tenancy matrix, state-machine trace, web citations, and negative grep audit into `project-inspection.md`.

### Cycle 4: Phase 4 — Integration-Layer 5-Lens Matrix Evaluation
- **Thought:** Score all 20 cells (`4 channels × 5 CoS lenses`) strictly from verified code behavior, ensuring every subtlety (2FA requirement on token owner in `apiTokens.ts#L319-L322`, OAuth directory tool filtering `259 → 240`, SSRF impact on local Docker webhooks, lack of HTTP `Idempotency-Key`) is reflected accurately in the numeric `0–3` scores.
- **Action:** Evaluated `REST API v1`, `MCP Server (Streamable HTTP)`, `Webhooks & Events`, and `Core Executor, CLI & Provider Adapters` across Command, Delegation, Orchestration, Monitoring, and Reporting.
- **Observation:** MCP and REST v1 scored `3 – Extensible` on Command, Delegation, and Reporting (`2 – Ready` on Orchestration and Monitoring), whereas Webhooks scored `0` on Command/Delegation and `1 – Partial` on Orchestration/Monitoring/Reporting due to the single-event catalog and private-network SSRF block.
- **Refinement:** Documented all 20 scored cells, concrete workflow patterns, and Top-5 feasibility findings in `integration-assessment.md`.

### Cycle 5: Phase 5 — Gap, Risk, Dependency & Modification Registers
- **Thought:** Translate Phase 3–4 findings into actionable registers (`GAP-01`..`GAP-07`, `RSK-01`..`RSK-07`, 7 dependency rows, and 6 minimal-touch ranked modification points `MP-01`..`MP-06`) separating zero-touch external integration (`Option A`) from surgical additive hardening (`Option B`).
- **Action:** Authored `gap-risk-dependency-analysis.md` verifying that every gap cites negative searches/line numbers and every risk (prompt injection, public brand/HIPAA harm, GBP OAuth/quota fragility, anti-gating/TCPA compliance, SSRF blind spots, retry duplication, single-owner token blast radius) has code-grounded mitigations.
- **Observation:** Discovered that CoS does **not** even need a `full_autonomy` token for its primary reply-drafting loop: a safer `human_in_the_loop` `sgmb_*` token can still run `reviewReplies.createDraft` and `reviewReplies.submit` because both are `own_flow` internal actions without `review:approve`/`review:publish` permissions!
- **Refinement:** Incorporated least-privilege two-token separation (`read` token + `human_in_the_loop` write token) directly into `RSK-07` mitigation and the Phase 1 roadmap.

---

## 2. Phase 6: Self-Correction Pass & Adversarial Refutation Tests

To prevent confirmation bias or shallow surface assumptions, we executed three targeted **Adversarial Refutation Tests** against our core architectural claims.

### Adversarial Refutation 1: Can a `full_autonomy` `sgmb_*` Token Bypass Human Approval to Publish Replies or Start Campaigns?
- **Hypothesis to Refute:** Because `packages/core/src/actor.ts#L49` defines `TOKEN_MODES = ["human_in_the_loop", "full_autonomy"]` with the comment `"full_autonomy: acts with its owner's rights"`, perhaps provisioning CoS with a `full_autonomy` `sgmb_*` token allows CoS to call `reviewReplies.approve`, `reviewReplies.publish`, or `reviewRequests.start` directly without human intervention.
- **Adversarial Code Inspection Run:** Traced both execution paths in `packages/core/src/executor.ts#L131-L159` (`executeToolCall`) and `packages/core/src/proposals.ts#L178-L212` (`applyProposal`) against `packages/core/src/external-effects.ts#L14-L46`.
- **Concrete Code Result:**
  1. For `own_flow` external actions (`reviewReplies.approve`, `reviewReplies.publish`), `executeToolCall` (`executor.ts#L145-L151`) executes **before** calling `executeAction`:
     `if (isExternalEffect(name)) { throw new AccessError("FORBIDDEN", personMustApproveMessage("approval", name)); }` — without checking `actor.tokenMode`!
  2. For `two_phase` external actions (`reviewRequests.start`, `workspaceSettings.update`, `reports.share`), `executeToolCall` creates a pending `mcp_proposals` row, and when the `full_autonomy` token subsequently calls `mcp.proposals.apply`, `applyProposal` (`proposals.ts#L151-L152,L209-L211`) computes `viaWeb = !viaToken && actor.surface === "ui" && actor.actorType === "user"` (`false` for any token!) and throws `FORBIDDEN: A person must approve this in OpenGMB... an API token cannot apply it, in any token mode.`
  3. *Subtle exception discovered:* `reviewReplies.submit` (`external-effects.ts#L141`) is in `INTERNAL_ACTIONS`, so a token **can** call it; for 1–3★ reviews `decideApproval` (`reviews/workspace-settings.ts#L119-L127`) unconditionally forces `pending_approval`, whereas for 4–5★ reviews it auto-approves/queues publish **only if** a human owner previously enabled `autoApproveMinStars` and `autoPublish` via the web UI.
- **Adversarial Conclusion:** **Hypothesis REFUTED for all 31 `EXTERNAL_EFFECT_ACTIONS` and all 1–3★ replies (`FACT`).** Even `full_autonomy` tokens cannot directly approve/publish replies or start campaigns; `full_autonomy` only unlocks self-applying *internal* 2-phase proposals (such as `reviewRequests.addRecipients` on an already-started campaign or `reviews.classifyTopics`).

### Adversarial Refutation 2: Does `OpenGMB` Hide a Server-Side SMS Review-Request Dispatcher Behind Its SMS Templates and Click Counters?
- **Hypothesis to Refute:** `apps/web/app/_generated/actions.ts#L287` mentions `link opens in the last 30 UTC days by source (link, qr, sms, email)`, and `apps/web/components/reviews/requests-forms.tsx#L100-L107` renders an `sms` `MessageComposer`. Perhaps `OpenGMB` has an SMS sending worker or webhook action that we missed under a different module name.
- **Adversarial Code Inspection Run:**
  1. Inspected every file in `packages/core/src/review-requests/` (`identity.ts`, `public.ts`, `pure.ts`, `sweep.ts`), `packages/core/src/actions/reviewRequests.ts`, `packages/core/src/actions/reviewLinks.ts`, `apps/web/lib/review-requests.ts`, and `apps/web/app/go/[slug]/route.ts`.
  2. Ran `grep -rn -E -i "twilio|vonage|nexmo|messagebird|plivo|sinch|sms" apps packages integrations`.
- **Concrete Code Result:** Every `sms` occurrence in `packages/core` and `apps/web` maps strictly to (a) `parseSource` on `GET /go/[slug]?s=sms` counting redirect clicks in `review_link_clicks` (`reviewLinks.ts#L16,L49`, `apps/web/app/go/[slug]/route.ts#L12`) and (b) pure browser-side string formatting (`SMS_TEMPLATE`, `smsLength` in `apps/web/lib/review-requests.ts#L11-L33`) for human copy-pasting. `reviewRequestRecipients` in `packages/core/src/actions/reviewRequests.ts#L63` validates `email: z.string()` only (no phone number field exists), and `sweepReviewRequests` (`packages/core/src/review-requests/sweep.ts#L53,L173`) calls `getEmailSender()` exclusively.
- **Adversarial Conclusion:** **Hypothesis REFUTED (`FACT`).** Server-side SMS dispatch is 100% absent (`GAP-01`), while `/go/<slug>?s=sms` provides a ready-made tracked redirect endpoint for an external CoS Twilio adapter (`MP-02`).

### Adversarial Refutation 3: Is REST v1 or MCP Only a Partial Subset of `OpenGMB`'s Web Capabilities, or Can REST v1 Bypass MCP's Two-Phase Gate?
- **Hypothesis to Refute:** In most web monorepos (including several sibling shortlist repos), the MCP server or REST API covers only 10–20% of UI routes, or REST endpoints mutate the database directly without MCP's proposal/approval guards. Perhaps `apps/mcp/src/rest.ts` calls `executeAction` directly or omits newer actions.
- **Adversarial Code Inspection Run:** Inspected `apps/mcp/src/rest.ts#L15-L26,L130-L165`, `apps/mcp/src/server.ts#L54-L92`, `apps/mcp/src/http.ts#L63,L114,L125-L126`, and `apps/mcp/src/parity.test.ts#L45-L191`.
- **Concrete Code Result:**
  1. Both `handleRest` (`rest.ts#L134,L163`) and `createMcpServer` (`server.ts#L61,L85`) iterate over the **exact same `actions` array** exported from `packages/core/src/actions/index.ts#L425-L686` (**259 actions**). Only OAuth 2.1 browser connectors receive the filtered 240-tool `directoryActions` subset (`http.ts#L125`), whereas `sgmb_*` Bearer tokens receive all **259 actions** on both `/mcp` and `/v1/actions/*`!
  2. Both `server.ts#L85` and `rest.ts#L163` call `executeToolCall` — never `executeAction` — and `parity.test.ts#L185-L190` + `rest.ts#L24-L25` enforce via automated tests that neither file ever invokes `executeAction(` directly!
- **Adversarial Conclusion:** **Hypothesis REFUTED (`FACT`).** 1:1 surface parity and identical safety gating across MCP and REST v1 are mathematically enforced by the shared registry and Vitest parity suite.

### Spot-Check of 10 Verified `FACT` Claims

| # | Claim Checked | Target File & Line Anchor | Verification Result |
|---|---|---|---|
| 1 | Community Edition hardcodes `EDITION = "community"` and `PRIVATE_ACTIONS = []` | `packages/core/src/edition.ts#L3`, `packages/core/src/actions/private.ts#L4` | **Verified** (`259` total community actions). |
| 2 | Every write action that writes 0 audit rows throws and rolls back | `packages/core/src/executor.ts#L111-L113` | **Verified** (`if (action.kind === "write" && auditRows === 0) throw new Error(...)`). |
| 3 | `audit_log` rejects SQL `UPDATE`, `DELETE`, and `TRUNCATE` at trigger level | `packages/db/drizzle/0001_audit_log_append_only.sql#L1-L13` | **Verified** (`audit_log_no_update_delete` & `audit_log_no_truncate`). |
| 4 | API token verification enforces 2FA enrollment on the token owner's user row | `packages/core/src/apiTokens.ts#L319-L322` | **Verified** (`requireAuthenticatedUser` called with `user.twoFactorEnabled`). |
| 5 | 1–3★ and unrated review replies can never be auto-approved or auto-published | `packages/core/src/reviews/workspace-settings.ts#L119-L127` | **Verified** (`if (rating === null || rating <= 3) return { autoApprove: false, autoPublish: false }`). |
| 6 | Duplicate reply guardrail checks last 30 replies and max reply bytes is 4,096 | `packages/core/src/config/google-limits.ts#L56-L61,L87-L95` | **Verified** (`REPLY_MAX_BYTES = 4096`, `DUPLICATE_WINDOW_REPLIES = 30`). |
| 7 | `aiReplies.ts` wraps raw review text in `<source>` without angle-bracket escaping | `packages/core/src/actions/aiReplies.ts#L78-L86` | **Verified** (contrasted directly with `reviews/topics.ts#L66`). |
| 8 | Outbound `WEBHOOK_EVENTS` contains only `["review.created"]` | `packages/core/src/config/webhooks.ts#L7` | **Verified** (`export const WEBHOOK_EVENTS = ["review.created"] as const`). |
| 9 | Outbound webhook SSRF guard requires `https:` port `443` and blocks RFC1918 IPs | `packages/core/src/webhooks/ssrf.ts#L16-L47,L117-L132` | **Verified** (`url.protocol !== "https:"`, `port !== 443`, `BLOCKED_V4`/`BLOCKED_V6`). |
| 10 | MCP rate limiter defaults to 300 req/min/token and 10 auth failures/min/IP | `apps/mcp/src/rateLimit.ts#L16-L22` | **Verified** (`MCP_REQUESTS_PER_MINUTE = 300`, `MCP_AUTH_FAILURES_PER_MINUTE = 10`). |

---

## 3. Evidence Ledger Summary

- **`FACT` Claims (`84+` verified citations):** Anchored to >40 distinct local source files in `business-os/agents/reputation/OpenGMB` with exact line numbers/symbols, 6 exhaustive negative `grep` audits across `apps/`, `packages/`, and `integrations/`, and 4 external web-verified Google Business Profile API / OpenGMB documentation facts.
- **`ASSUMPTION` Items (`3` explicit architectural inferences with validation conditions):**
  - `ASM-01`: Business OS deploys `OpenGMB` and `chief-of-staff` on a shared internal Docker Compose network where `chief-of-staff` can reach `http://opengmb-mcp:3100` directly (*Validation condition:* inspect parent `business-os/docker-compose.yml` during Phase 1 wiring).
  - `ASM-02`: A single `OpenGMB` `Organization` with one `Workspace` (or one `Workspace` per brand location group) maps to the target Business OS brand (*Validation condition:* confirm single-brand vs. agency multi-brand tenancy with product owner).
  - `ASM-03`: Business OS provisions a shared SMS carrier account (e.g., Twilio) in `shared/integrations/` rather than embedding separate carrier billing inside each domain repo (*Validation condition:* owner resolution of `OPEN-01`).
- **`OPEN` Decisions (`5` unresolved owner choices):** `OPEN-01` (SMS gateway placement), `OPEN-02` (Reputation vs. Research review-theme split), `OPEN-03` (GBP-only vs. e-commerce/Yelp review scope), `OPEN-04` (4–5★ auto-publish governance tier), and `OPEN-05` (TLS ingress vs. additive internal-host webhook allowlist).

---

## 4. Acceptance Criteria Compliance Checklist

- [x] **A1 — Baseline sources & naming reconciled:** All 7 fixed elements extracted with verbatim quotes; `"Reviews agent"` / `"reputation"` / `"Reviews and Reputation Agent"` and all 4 `Agents info.md` capabilities decomposed in `source-comprehension.md`.
- [x] **A2 — Deep code & web inspection cited:** 40+ distinct repo file paths with line numbers/symbols cited in `project-inspection.md`, paired with verified web URLs (`synectus/OpenGMB`, GBP API limits/prereqs/anti-gating) and 6 explicit negative grep audits.
- [x] **A3 — Complete 4×5 integration matrix:** All 20 cells in `integration-assessment.md` scored (`0–3`) with concrete code citations across REST v1, MCP Server, Webhooks/Events, and Core Executor/CLI/Adapters.
- [x] **A4 — Complete registers & ranked modifications:** `gap-risk-dependency-analysis.md` documents 7 `GAP-*`, 7 `RSK-*`, 7 dependency entries, and 6 ranked modification points (`MP-01`..`MP-06`) labeled `Integration-Only`, `Additive`, or `Invasive`.
- [x] **A5 — Guardrail & HITL invariants verified in code:** `EXTERNAL_EFFECT_ACTIONS` (`Q33d`), `decideApproval` (`1–3★` vs `4–5★`), `GuardrailPassed` `WeakMap` branding, and hash-chained `audit_log` triggers verified directly from source.
- [x] **A6 — ReAct worklog & 3 adversarial refutations:** Documented in Sections 1–2 of this `worklog.md`, plus the 10-claim `FACT` spot check.
- [x] **A7 — Ambiguities & assumptions isolated:** `OPEN-01`..`OPEN-05` and `ASM-01`..`ASM-03` explicitly separated from `FACT`s.
- [x] **A8 — Scope fence & read-only integrity:** Zero edits inside `business-os/`; verified via `git status --porcelain` and `verify_deliverables.py reputation`.
