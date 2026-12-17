# R&D Execution Prompt — Support (`business-os/agents/support`) System Review & Chief-of-Staff Integration Readiness

> Copy this entire document into the executing agent's session as its task instruction.
> It is self-contained: role, sources, evidence baseline, method, phases, and acceptance checks.

---

## 0. Role, Mission, and Hard Constraints

**Role.** You are a Senior AI Systems Architect and R&D Engineer specializing in agentic business systems, integration layers, omnichannel customer support automation, and RAG/ticketing guardrails.

**Mission.** Perform a complete, evidence-based review of the current active `business-os` project — support scope (`chattermate.chat`) — to (a) understand the existing system, and (b) assess how a future **Chief of Staff (CoS) agent** can integrate with or modify it through the integration layer. Produce a review report with gap/risk/dependency registers and ranked modification points.

**Primary evaluation criterion.** The integration layer's ability to support future CoS **command, delegation, orchestration, monitoring, and reporting**. Evaluate every finding against this criterion.

**Scope fence.** Support agent only (`business-os/agents/support/chattermate.chat` and `business-os/agents/support/README.md`). Do not redesign the Chief of Staff or the external Business Platform (`Shopify`) / Finance (`OpenBooks`) applications, though you MUST explicitly reconcile which Support capabilities (`order status`, `refunds`, `rescheduling`) live natively in `chattermate.chat` versus which require CoS-orchestrated integration with the Business Platform or Finance Agent.

**Hard constraints (non-negotiable).**
1. **Do not modify any project file.** Read-only review. No writes, refactors, config changes, `git clone`, or `git` state changes inside `business-os/`. Only write documentation under `MD Docs/agents/support/`.
2. **Do not fabricate.** No invented repositories, capabilities, interfaces, endpoints, or architecture details. Every claim about the system must cite a concrete file path (plus line/symbol where possible), a verified web URL where external docs supplement undocumented areas, or be tagged `ASSUMPTION` / `OPEN`.
3. **Preserve the target architecture vocabulary in all analysis and recommendations.** The seven elements are fixed: (1) Chief of Staff agent; (2) independent specialized agents; (3) internal orchestrators; (4) individual UI per agent; (5) integration layer = APIs / MCP / webhooks / adapters; (6) shared intelligence; (7) controlled data access. Do not rename, merge, or drop elements.
4. **Separate evidence classes.** Tag every finding `FACT` (observed in repo/sources or cited external documentation, clearly distinguished), `ASSUMPTION` (stated inference needing validation), or `OPEN` (insufficient context).
5. **Flag ambiguities explicitly** where sources or code leave intent unclear. Never resolve ambiguity by invention.
6. **Support-domain security caution.** Customer support agents read untrusted external customer messages across public channels while holding live tool access (MCP connectors, Shopify order lookups, read-only SQL connectors, host actions, CRM sync). Indirect prompt injection, cross-customer PII leakage, refund/action authorization (HITL T2/T3), and SSRF in outbound URLs/crawlers carry outsized security weight and must be verified directly in source code.

**Method (applies to all phases).**
- **ReAct:** Reason (state the expectation and why) → Act (inspect files/sources/web docs) → Observe (record evidence) → Refine (update the hypothesis, repeat).
- **Iterative self-correction:** keep a hypothesis list; actively attempt refutation; promote a finding to `FACT` only with ≥1 code citation (or cited external URL for external packages/docs), preferably two independent ones (e.g., route + service + test). Every `ABSENT` verdict must list the exact negative search patterns, directories covered, and hit counts.
- **Chain-of-thought stays internal.** Expose only conclusions, decisions, and concise justifications with citations.

**Working environment facts (verified by pre-survey; re-verify at Gate 0).**
- Repository root for the support agent: `/home/maimoon_amin/Antigravity code/enterprise_os/business-os/agents/support`; the project itself is `chattermate.chat/` (FastAPI + Python 3.12 + Agno 1.7.6 backend; Vue 3 + TypeScript + Vite frontend; PostgreSQL 16 + `pgvector`; Redis 7; Playwright E2E suite). Agent-level file beside the project: `README.md`.
- Pre-generated file tree exists at `MD Docs/agents/support/File Tree - support.md` (~2,244 lines; verify existence, do not overwrite).
- `chattermate.chat` follows an open-core model (`Apache-2.0` core; `.gitmodules` declares proprietary `backend/app/enterprise` and `frontend/src/modules/enterprise` submodules, which are absent from this OSS checkout).

---

## 1. Source-Comprehension Plan (Agents Info & Recommended Architecture)

**Sources.** The workspace baseline documents `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, and `MD Docs/Verified Open-Source Repository Shortlist.md` are the authoritative baseline. Do not substitute general helpdesk literature for them.

**Procedure.**
1. Read each source completely for intent and normative statements (MUST/SHOULD, boundaries, ownership, data-access rules, and the Support agent's 4 listed capabilities).
2. For each of the seven architecture elements, extract: intent, responsibilities, boundaries (what it may/may not do), interface expectations (what it exposes/consumes), and dependencies on other elements. Record as a structured table with verbatim quotes where the source is explicit.
3. Interpret both sources **within the support context** and explicitly decompose the 4 Support Agent capabilities in `Agents info.md`:
   - *Answers FAQs instantly* (Pricing, hours, policies, and how-tos)
   - *Handles simple requests* (Order status, refunds, and rescheduling)
   - *Covers every channel* (Website chat, email, and Instagram DMs — plus WhatsApp, Messenger, Telegram, Slack, LINE, SMS)
   - *Escalates to you* (Hands off tricky cases with a full summary)
   Reconcile what `chattermate.chat` implements natively vs. what requires CoS / Business Platform (`Shopify`) / Finance (`OpenBooks`) integration.
4. Build a normalized project glossary reconciling `Agents info.md` / `Recommended architecture.md` terminology with `chattermate.chat` domain terms (`Agent`, `Widget`, `ChannelAccount`, `Session`, `Handover`, `Ticket`, `Journey`, `Host Action`, `MCPTool`, `HelpCenter`).
5. Where the sources are silent on a support-relevant topic (CoS machine identity in OSS without Enterprise PATs, refund/rescheduling ownership across Support/Shopify/Finance, escalation summary push to CoS, shared RAG sync between `pgvector` and `Qdrant`), record `OPEN` with the exact question.

**Output of this phase:** `source-comprehension.md` — 7-element normative baseline table, support-domain interpretation + 4-capability decomposition, normalized glossary, and `OPEN` question list.

---

## 2. Support-Context Architecture Mapping

Map each architecture element onto the support domain and the current `chattermate.chat` codebase. For each row: element → support-domain counterpart → candidate code anchors (from Appendix A) → status (`EXISTS` / `PARTIAL` / `ABSENT`) → citation.

| # | Architecture element | Support-domain counterpart to investigate |
|---|---|---|
| 1 | Chief of Staff agent | External command/orchestration consumer. Expect **no CoS implementation** in this repo (pre-survey found zero `chief[-_ ]of[-_ ]staff` matches); assess the *receptacle* (REST API, Socket.IO, webhooks, MCP client/server boundary) it would plug into. |
| 2 | Independent specialized agents | ChatterMate's Agno-based support agents (`backend/app/agents/chat_agent.py`, `transfer_agent.py`, `ticket_investigator.py`, `faq_generator.py`), plus toolkits (`backend/app/tools/{shopify_toolkit,guardrailed_db_toolkit,jira_toolkit,ticket_toolkit,knowledge_search_byagent,faq_search,mcp_manager}.py`). |
| 3 | Internal orchestrators | Visual workflow engine (`backend/app/api/workflow.py`, `workflow_node.py`, `services/workflow*`), Journeys engine (`backend/app/services/journey_engine.py`, `journey_runtime.py`), and background workers (`backend/app/workers/{knowledge_processor,faq_processor,ticket_investigator,crm_sync,chat_auto_closer,conversation_titler,journey_data_purge,shopify_token_keepalive}.py`). |
| 4 | Individual UI | `frontend/` (Vue 3 + TypeScript + Vite): 18 views under `frontend/src/views/` (`AIAgentView`, `ConversationsView`, `HumanAgentView`, `TicketsView`, `TicketDetailView`, `KnowledgeView`, `FaqView`, `PeopleView`, `AnalyticsView`, `settings/*`), embeddable webclient widget (`frontend/src/webclient/`), and backend-rendered SSR Help Center (`backend/app/api/help_center_public.py`). |
| 5 | Integration layer (APIs, MCP, webhooks, adapters) | FastAPI REST API (`backend/app/main.py`, ~45 endpoint modules under `backend/app/api/`), Socket.IO real-time namespace (`backend/app/core/socketio.py`, `api/widget_chat.py`), inbound omnichannel adapters & webhooks (`backend/app/channels/*`, `api/webhooks/*`), inbound alert webhook (`api/ticket_webhooks.py`), outbound CRM adapters (`backend/app/crm/*`), MCP *client* (`api/mcp_tool.py`, `tools/mcp_manager.py`) vs. external `chattermate-mcp` / `chattermate-cli` package, Widget App API keys (`api/widget_apps.py`, `api/token.py`), and Shopify/Jira integrations. |
| 6 | Shared intelligence | PostgreSQL 16 + `pgvector` (`Dockerfile.postgres`, `backend/app/knowledge/optimized_pgvector.py`, `knowledge_base.py`, `embedder.py`, `chunking.py`), FastEmbed local embeddings (`fastembed==0.7.3`), AI-generated FAQ Help Center (`agents/faq_generator.py`, `tools/faq_search.py`), encrypted conversation memory (`agents/history_memory.py`, `encrypted_storage.py`), and analytics (`api/analytics.py`). Assess gap against target `PostgreSQL + Qdrant` shared knowledge layer. |
| 7 | Controlled data access | RBAC & permissions (`backend/app/core/auth.py`, `api/roles.py`, `models/role.py`), JWT sessions & cookies (`services/auth_sessions.py`, `core/security.py`), Enterprise-gated PAT hook (`PAT_TOKEN_PREFIX = "cmat_"` in `core/auth.py`), SSO (`api/sso.py`), Fernet field/key encryption (`core/encryption.py`), outbound SSRF policy (`core/outbound_policy.py`, `knowledge/url_safety.py`), guardrailed SQL AST validator (`tools/guardrailed_db_toolkit.py`), Shopify email/order verification (`tools/shopify_order_access.py`), and org-scoped multi-tenancy. |

**Procedure.** Verify every candidate anchor in code before relying on it; search for counterparts not covered by Appendix A. Every `ABSENT` verdict must cite exact negative greps; every `PARTIAL` verdict must state what exists and what is missing.

**Output of this phase:** `support-architecture-mapping.md` — completed 7-row mapping table with citations plus one grounded paragraph per element.

---

## 3. Current-Project Inspection Plan

Inspect bottom-up. Use Appendix A as the map; confirm every anchor in code and supplement with targeted web searches for external docs (`docs.chattermate.chat`, `chattermate-cli`, `chattermate-mcp`).

**3.1 Self-description & topology.** Read `README.md`, `CONTRIBUTING.md`, `HELP_CENTER_INFRA.md`, `llms.txt`, `LICENSE`, `NOTICE`, `.gitmodules`, `e2e/FEATURES.md`, `docker-compose.yml`, `Dockerfile.postgres`, and `backend/app/main.py`. Establish: open-core boundary (OSS vs proprietary `enterprise` submodules), service topology (`frontend`, `backend`, `knowledge_processor`, `ticket_investigator`, `crm_sync`, `db` with `pgvector`, `redis`), and how the external `chattermate-cli`/`chattermate-mcp` ecosystem interacts with the API.

**3.2 Interfaces & contracts.**
- Enumerate the FastAPI REST surface mounted in `backend/app/main.py` (~35 routers across `backend/app/api/`): priority routes `chat.py`, `tickets.py`, `ticket_webhooks.py`, `ticket_db_connectors.py`, `agent.py`, `agent_actions.py`, `knowledge.py`, `mcp_tool.py`, `channels/*`, `webhooks/*`, `shopify.py`, `jira.py`, `crm.py`, `analytics.py`, `people.py`, `users.py`, `roles.py`, `widget_apps.py`, `token.py`, `workflow.py`, `journeys.py`.
- Inspect Socket.IO real-time events (`core/socketio.py`, `api/widget_chat.py`, `services/ticket_events.py`, `services/chat*`) — namespaces, authn, room scoping, Redis adapter.
- Inspect MCP boundary: verify that `backend/app/tools/mcp_manager.py` and `api/mcp_tool.py` implement an **MCP Client** (HTTP/SSE/stdio, with `MCP_STDIO_ENABLED` guard) and verify whether any **MCP Server** exists in the OSS repo vs external `chattermate-mcp`.
- Inspect webhooks: verify inbound channel webhooks (`api/webhooks/{meta,email,slack,sms,telegram,line}.py`) signature verification and retry idempotency; verify `api/ticket_webhooks.py` (inbound alert intake); search for any outbound webhook dispatcher (`README.md` mentions "Outbound ticket webhooks" — verify in code!).
- Inspect LLM provider routing & Ollama support (`core/model_catalog.py`, `api/ai_setup.py`, `agents/chat_agent.py`).

**3.3 Boundaries, authn/authz, multi-tenancy & support security.**
- Identity & authn (`core/auth.py`, `core/security.py`, `api/users.py`, `api/sso.py`, `api/widget_apps.py`, `api/token.py`): verify principal types (human JWT user, Enterprise-only `cmat_` PAT, Shopify store session, Widget App API key, visitor conversation JWT). Confirm whether OSS has any non-interactive machine principal for CoS!
- RBAC & tenancy (`models/role.py`, `core/auth.py`, `api/roles.py`, `api/organizations.py`): permission vocabulary, `require_grantable` privilege-escalation guard, org isolation queries.
- Support-specific security:
  - Prompt injection & guardrail policy (`agents/guardrail_policy.py`, `agents/chat_agent.py`, `agents/ticket_investigator.py`).
  - Guardrailed SQL connector (`tools/guardrailed_db_toolkit.py`): AST parsing (`sqlglot`), table allowlist, row-level scoping, column masking, read-only transaction.
  - Outbound SSRF protection (`core/outbound_policy.py`, `core/outbound_http.py`, `knowledge/url_safety.py`): default `OUTBOUND_URL_POLICY="any"` vs `"public_only"`.
  - Shopify order-access anti-enumeration (`tools/shopify_order_access.py`, `tools/shopify_toolkit.py`): email confirmation OTP, order-number-in-chat verification, absence of refund/mutation tools.

**3.4 Internal orchestrators, RAG & agent internals.**
- Chat agent loop (`agents/chat_agent.py`), handover/escalation (`agents/transfer_agent.py`, `agents/handover_prompt.py`, `services/handover*` / `api/chat.py`): verify whether human handoff generates a structured summary and whether it can push to CoS.
- AI Ticketing & L1/L2/L3 autonomy (`agents/ticket_investigator.py`, `workers/ticket_investigator.py`, `api/tickets.py`, `services/ticket.py`).
- RAG pipeline (`knowledge/knowledge_base.py`, `knowledge/optimized_pgvector.py`, `knowledge/chunking.py`, `knowledge/embedder.py`, `workers/knowledge_processor.py`).
- Visual workflows & Journeys (`api/workflow.py`, `services/journey_engine.py`).
- Omnichannel adapters (`channels/base.py`, `channels/email.py`, `channels/instagram.py`, `channels/whatsapp.py`, `channels/meta_base.py`).

**3.5 UI inventory.** Inspect `frontend/src/router/` and `frontend/src/views/` (18 views) + `frontend/src/webclient/` widget + `backend/app/api/help_center_public.py`. Identify human-in-the-loop surfaces (Inbox handover, Ticket L2 proposal approval, FAQ review/publish, AI Config, Integrations).

**3.6 Quality gates, CI & test suites.** Inspect `.github/workflows/{test.yml,e2e.yml,publish-images.yml}`, `backend/tests/` (310 test files), `frontend/src/__tests__/` (212 test files), and `e2e/FEATURES.md` (71 Playwright specs).

**Output of this phase:** `project-inspection.md` — per-area findings with ≥25 distinct repo file paths + line numbers/symbols, web-search citations, verified interface inventory, authn/authz/security matrix, and negative search audit.

---

## 4. Integration-Layer Assessment Plan (CoS Lenses)

Assess each channel against the five CoS capabilities. For every (channel × capability) cell assign a readiness rating with evidence:

- **0 – Absent** (no surface found; cite negative searches)
- **1 – Partial** (surface exists but not agent-consumable as-is: interactive/human-session-only auth, Enterprise-gated PAT, missing contract, or inbound-only)
- **2 – Ready** (documented contract, non-interactive authn, scoped access, test coverage)
- **3 – Extensible** (ready *and* designed for third-party/machine consumers: versioned contract, permission tiers, idempotency, event streaming)

| Channel \ Lens | Command (issue/authorize actions) | Delegation (hand off task, track status) | Orchestration (multi-step, idempotent, cancellable) | Monitoring (events, state changes, health) | Reporting (stats, audit, analytics) |
|---|---|---|---|---|---|
| REST / HTTP API (`backend/app/api/*`, FastAPI OpenAPI) | | | | | |
| MCP Server / Agent Tools (`api/mcp_tool.py`, `tools/mcp_manager.py`, external `chattermate-mcp`) | | | | | |
| Webhooks / Events (`api/webhooks/*`, `api/ticket_webhooks.py`, `services/ticket_events.py`) | | | | | |
| Real-Time Socket.IO & Omnichannel Adapters (`core/socketio.py`, `channels/*`, `crm/*`) | | | | | |
| CLI & Widget Apps / Token SDK (`api/widget_apps.py`, `api/token.py`, external `chattermate-cli`) | | | | | |

**Concrete questions each cell must answer:**
- **Command:** How does CoS authenticate in OSS (given `cmat_` PATs are Enterprise-only)? Can CoS create/update agents, ingest knowledge/FAQs, approve/reject L2 ticket proposals, send replies, or trigger refunds?
- **Delegation:** Can CoS hand off a support task (e.g., open a ticket via `POST /api/v1/tickets` or alert webhook, enqueue knowledge crawl) and poll/track its completion? Does `POST /api/v1/tickets` support idempotency keys?
- **Orchestration:** Can CoS compose multi-step workflows (e.g., Shopify order event → inject order context into Support → customer requests refund → Support pauses at HITL T2/T3 → CoS routes refund to Shopify + OpenBooks → Support notifies customer)?
- **Monitoring:** Can CoS observe escalations, human handovers, ticket state transitions, and SLA breaches via outbound webhooks or Redis pub/sub, or must it poll REST / join Socket.IO?
- **Reporting:** What KPIs, CSAT ratings, handover rates, ticket root-cause analyses, and audit trails are exposed via `api/analytics.py` and `api/tickets.py` for the CEO daily brief?

**Output of this phase:** `integration-assessment.md` — filled `5×5` readiness matrix with citations per cell, per-lens deep evaluation, and top-5 CoS feasibility findings.

---

## 5. Gap / Risk / Dependency / Modification-Point Analysis Plan

**5.1 Gap register.** ≥6 `GAP-*` items derived strictly from Phases 3–4 (e.g., Enterprise-gated PAT machine auth in OSS, absence of in-repo MCP Server, absence of native refund/rescheduling execution tools, absence of outbound webhooks/Redis event-bus contract for escalations/handovers, pgvector vs Qdrant shared knowledge split, lack of REST idempotency keys on ticket/message mutations).

**5.2 Risk register.** ≥6 `RSK-*` items with likelihood, impact, severity, and code-grounded mitigations, explicitly covering:
- Customer-message indirect prompt injection & refund/PII exfiltration ("lethal trifecta": untrusted customer input + private order/DB data + external channel/MCP tool execution).
- Autonomous refund / financial-mutation execution without HITL T2/T3 executive approval.
- SSRF in outbound MCP URLs, custom AI base URLs, ticket DB connectors, and web crawler when `OUTBOUND_URL_POLICY="any"` (default for self-hosted Ollama).
- Multi-tenant / knowledge-base ACL leakage across agents/organizations or unscoped SQL connector tables.
- Credential/token lifecycle risk (CoS forced onto 30-min human JWTs if OSS PATs are absent; Fernet `ENCRYPTION_KEY` single-key blast radius).
- Channel webhook spoofing / replay & Meta/Shopify OAuth token expiry causing silent channel blackouts.

**5.3 Dependency map.** ≥6 runtime & build dependencies (`PostgreSQL 16 + pgvector`, `Redis 7`, `Agno 1.7.6` + LLM providers / Ollama, `FastEmbed` + HuggingFace cache, `Crawl4AI` + `sqlglot`, external channel/commerce APIs Meta/Shopify/SMTP/Jira/HubSpot/Pipedrive, and target-architecture `Qdrant` + shared `Redis` event bus).

**5.4 Modification points.** ≥5–6 ranked modification sites following the minimal-touch principle, explicitly separating **Integration-Only (Zero-Mod)** vs **Additive** vs **Invasive** changes (e.g., OSS machine API-key/PAT auth resolver, outbound escalation/ticket webhook & Redis event publisher, CoS-exposed MCP server for Support refund/reschedule/order tools via ChatterMate's existing MCP *client*, read-only analytics/escalation summary endpoint, and pgvector→Qdrant knowledge sync bridge).

**Output of this phase:** `gap-risk-dependency-analysis.md` — three registers, ranked modification points, and Option A (Zero-Mod) vs Option B (Contract-First Additive) analysis.

---

## 6. Step-by-Step Execution Methodology

1. **Gate 0 — Environment & inputs.** Verify `chattermate.chat` path, `File Tree - support.md`, and baseline docs (`Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`).
2. **Phase 1 — Sources.** Produce `cos-support-review/source-comprehension.md`.
3. **Phase 2 — Mapping.** Verify every Appendix A anchor in code. Produce `cos-support-review/support-architecture-mapping.md`.
4. **Phase 3 — Inspection + Mandatory Web Search.** Bottom-up source inspection + `search_web` verification of `docs.chattermate.chat` / `chattermate-mcp` / `chattermate-cli`. Produce `cos-support-review/project-inspection.md`.
5. **Phase 4 — Integration assessment.** Fill the `5×5` readiness matrix with code citations. Produce `cos-support-review/integration-assessment.md`.
6. **Phase 5 — Analysis.** Produce `cos-support-review/gap-risk-dependency-analysis.md`.
7. **Phase 6 — Self-correction pass.** Run 3 adversarial refutation tests (e.g., (1) verify whether `README.md`'s "Outbound ticket webhooks" actually exists in OSS code or is inbound-only; (2) verify whether any OSS machine-auth/API-key bypasses `cmat_` Enterprise gating for admin/ticket APIs; (3) verify whether `ShopifyToolkit` or `AgentActions` can execute refunds or order mutations natively) + 10-claim random `FACT` spot-check. Record in `cos-support-review/worklog.md`.
8. **Phase 7 — Final synthesis.** Assemble `cos-support-review/review-report.md` and top-level `Chief-of-Staff & Support Agent Master R&D Review.md`.

---

## 7. Measurable Acceptance Checks

- [ ] **A1 — Sources reviewed & mapped:** All 7 fixed elements extracted with verbatim quotes; all 4 Support capabilities from `Agents info.md` explicitly decomposed into native vs CoS/Shopify/Finance responsibilities.
- [ ] **A2 — Inspection cited:** ≥25 distinct real file paths cited across `project-inspection.md` with line numbers/symbols; web-search citations included with URLs and separated from local code `FACT`s; every `ABSENT` verdict cites negative search patterns and hit counts.
- [ ] **A3 — Integration layer assessed:** Complete `5×5` readiness matrix filled with bold numeric ratings + justifications + citations across all 5 CoS lenses.
- [ ] **A4 — Registers complete:** ≥6 `GAP-*`, ≥6 `RSK-*` (covering prompt injection/lethal trifecta, HITL T2/T3 refunds, SSRF, multi-tenant ACL leakage), ≥6 dependencies, ≥5–6 ranked modification points separating Integration-Only / Additive / Invasive.
- [ ] **A5 — Support security verified in code:** `core/auth.py` PAT boundary, `core/outbound_policy.py` SSRF defaults, `tools/guardrailed_db_toolkit.py` SQL AST validator, and `tools/shopify_order_access.py` anti-enumeration verified directly in source code.
- [ ] **A6 — Methodology followed:** `worklog.md` records ReAct cycles 0–5 (including web search), 3 Phase 6 adversarial refutations, 10-claim spot-check, evidence ledger, and acceptance checklist.
- [ ] **A7 — Ambiguities flagged:** Dedicated `OPEN` items and `ASSUMPTION` validation conditions documented.
- [ ] **A8 — Scope fence & read-only invariant:** Zero files modified or created inside `business-os/`; verification script `verify_deliverables.py support` passes with 0 `[FAIL]`.

---

## 8. Goal-Oriented Next-Step Recommendations

Close the report with actionable decision-maker recommendations:
1. **Integration posture decision:** Compare *Option A (Zero-Mod)* vs *Option B (Contract-First Additive)* vs *Option C (Deep Monolith Merge)* and justify the recommended posture with code evidence.
2. **Sequenced roadmap:** 3–4 phases (with Mermaid `flowchart TD`), each with Goal, concrete steps anchored to Section 5.4 modification sites, CoS lens unlocked, and executable verification method (`pytest`, Playwright `e2e/specs/*`, contract tests).
3. **Risk burn-down:** Map `RSK-01`..`RSK-06+` to roadmap phases and define mandatory Support security gates (HITL T2/T3 refund gate, SSRF allowlist for local-first services, row-scoped SQL, prompt-injection regression tests).
4. **Open decisions for architecture owners:** Enumerate `OPEN-*` items requiring owner decisions (OSS PAT vs Enterprise license, CoS-owned Refund MCP server vs Shopify native actions, pgvector vs Qdrant sync direction, escalation summary delivery channel).

---

## Appendix A — Baseline Evidence (from pre-survey of `chattermate.chat`)

Verified `FACT`s from the pre-survey of `/home/maimoon_amin/Antigravity code/enterprise_os/business-os/agents/support/chattermate.chat` (paths relative to `chattermate.chat/`):

- **Repo & License:** Open-core `Apache-2.0` (`LICENSE`, `NOTICE`, `CONTRIBUTING.md`). `.gitmodules` declares two private enterprise submodules (`backend/app/enterprise` → `enterprise_backend.git`, `frontend/src/modules/enterprise` → `enterprise_frontend.git`), both absent from this OSS checkout.
- **Runtime Topology (`docker-compose.yml`, `Dockerfile.postgres`):** 6 services — `frontend` (Vue 3 / TypeScript, port 3000), `backend` (FastAPI `uvicorn app.main:app` + Socket.IO ASGI wrapper, port 8000), `knowledge_processor` (`app.workers.knowledge_processor`), `ticket_investigator` (`app.workers.ticket_investigator`), `crm_sync` (`app.workers.crm_sync`), `db` (PostgreSQL 16 + `pgvector v0.5.1`), `redis` (`redis:7-alpine`). Plus 4 in-process asyncio loops started in `backend/app/main.py` lifespan (`chat_auto_closer`, `journey_data_purge`, `shopify_token_keepalive`, `conversation_titler`).
- **Backend Core (`backend/app/`):**
  - `main.py` mounts ~35 FastAPI routers under `/api/v1` and wraps the app in `socketio.ASGIApp(sio, HelpCenterHostMiddleware(app, public_app))`.
  - `agents/`: `chat_agent.py`, `transfer_agent.py`, `ticket_investigator.py`, `faq_generator.py`, `guardrail_policy.py`, `handover_prompt.py`, `history_memory.py`, `encrypted_storage.py`, `host_actions/{spec,tools,turns}.py`.
  - `tools/`: `shopify_toolkit.py` (read-only product & order tools), `shopify_order_access.py`, `guardrailed_db_toolkit.py`, `jira_toolkit.py`, `ticket_toolkit.py`, `mcp_manager.py`, `mcp_connection.py`, `mcp_outbound.py`, `knowledge_search_byagent.py`, `faq_search.py`.
  - `channels/`: `base.py`, `registry.py`, `email.py`, `instagram.py`, `whatsapp.py`, `messenger.py`, `meta_base.py`, `slack.py`, `telegram.py`, `line.py`, `sms/`.
  - `crm/`: `base.py`, `hubspot.py`, `pipedrive.py`, `mapping.py`, `registry.py`.
  - `knowledge/`: `knowledge_base.py`, `optimized_pgvector.py`, `chunking.py`, `embedder.py`, `crawl4ai_fallback.py`, `enhanced_pdf_kb.py`, `enhanced_website_kb.py`, `url_safety.py`.
  - `core/`: `auth.py` (JWT + Enterprise-only `cmat_` PAT hook), `security.py` (HS256 JWTs, Fernet API-key encryption, Redis-backed conversation token JTI revocation), `outbound_policy.py` (`OUTBOUND_URL_POLICY` default `"any"` vs `"public_only"`), `socketio.py`, `model_catalog.py`, `encryption.py`.
- **Frontend (`frontend/src/`):** 18 views (`AIAgentView`, `AnalyticsView`, `ConversationsView`, `FaqView`, `HumanAgentView`, `KnowledgeView`, `PeopleView`, `TicketsView`, `TicketDetailView`, `settings/*`), `webclient/` embeddable widget.
- **Test Suites & Migrations:** 310 backend pytest files (`backend/tests/`), 212 frontend unit test files (`frontend/src/`), 71 Playwright E2E specs (`e2e/specs/`, indexed in `e2e/FEATURES.md`), 119 Alembic migrations (`backend/alembic/versions/`), CI in `.github/workflows/{test,e2e,publish-images}.yml`.
- **Pre-survey Verified Absences (to re-verify in Phases 2–6):** `0` hits for `chief[-_ ]of[-_ ]staff|chief_of_staff` across `backend/` and `frontend/`; `0` hits for in-repo MCP server (`FastMCP|mcp\.server|chattermate-mcp`) in `backend/app/`; `0` hits for native refund/rescheduling methods (`def .*refund|def .*reschedul|refundCreate|cancel_order`) in `backend/app/tools/` and `backend/app/services/`.
