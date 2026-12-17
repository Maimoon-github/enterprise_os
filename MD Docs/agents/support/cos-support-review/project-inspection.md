# Phase 3: Current-Project Inspection Plan (FACT Harvest)

**Target Repository:** `business-os/agents/support/chattermate.chat`  
**Inspection Mode:** Bottom-up code inspection + mandatory external documentation web search (clearly tagged as `[Local Code FACT]` vs `[External Web FACT]`).

---

## 1. Self-Description, Structure & Runtime Topology

### 1.1 Open-Core Structure & Commercial Boundaries `[Local Code FACT]`
- **License:** Open-source core licensed under **Apache-2.0** (`LICENSE#L1-L40`, `NOTICE#L1-L8`, `CONTRIBUTING.md#L6-L11`) with Developer Certificate of Origin (DCO 1.1) sign-off required (`DCO`, `CONTRIBUTING.md#L12-L38`).
- **Open-Core / Enterprise Split:** `.gitmodules#L1-L8` declares two private proprietary submodules: `backend/app/enterprise` (`enterprise_backend.git`) and `frontend/src/modules/enterprise` (`enterprise_frontend.git`). Both directories are **absent** from this OSS checkout (`ls backend/app/enterprise` → not found).
- **Graceful Community Degradation:** `backend/app/main.py#L65-L68,L181-L190` wraps enterprise imports in `try/except ImportError`, running in community edition mode where plan feature gates (`api/mcp_tool.py#L59-L62`, `api/widget_apps.py#L45-L48`, `HELP_CENTER_INFRA.md#L185-L186`) are bypassed — **except** Personal Access Tokens (`cmat_...`), whose resolver `_resolve_pat_user` returns `None` in OSS (`backend/app/core/auth.py#L36-L60`).

### 1.2 Runtime Service Topology (`docker-compose.yml`, `Dockerfile.postgres`, `backend/app/main.py`) `[Local Code FACT]`
- **`frontend` (Port `3000`):** Vue 3 + TypeScript + Vite SPA (`frontend/src/main.ts`, `frontend/src/App.vue`) plus compiled embeddable chat widget (`frontend/src/webclient/`).
- **`backend` (Port `8000`):** Python 3.12 + FastAPI (`fastapi==0.137.2`) served via `uvicorn app.main:app`, wrapped in `socketio.ASGIApp(sio, HelpCenterHostMiddleware(app, public_app))` (`backend/app/main.py#L450`). Also spawns 4 in-process asyncio loops on lifespan startup (`backend/app/main.py#L127-L133`): `run_auto_closer_loop` (`workers/chat_auto_closer.py`), `run_purge_loop` (`workers/journey_data_purge.py`), `run_keepalive_loop` (`workers/shopify_token_keepalive.py`), and `run_titler_loop` (`workers/conversation_titler.py`).
- **`knowledge_processor` worker:** `python -m app.workers.knowledge_processor` (`docker-compose.yml#L73-L114`). Runs website crawling (`crawl4ai>=0.9`), PDF/sitemap ingestion, `FastEmbed` (`fastembed==0.7.3`) vectorization, and FAQ generation (`workers/faq_processor.py`).
- **`ticket_investigator` worker:** `python -m app.workers.ticket_investigator` (`docker-compose.yml#L115-L146`). Polls investigation runs every 15s and SLA/lifecycle sweeps every 5 min (`README.md#L579-L588`).
- **`crm_sync` worker:** `python -m app.workers.crm_sync` (`docker-compose.yml#L147-L171`). Synchronizes captured leads to HubSpot/Pipedrive.
- **`db` (Port `5432`):** PostgreSQL 16 built with `pgvector v0.5.1` (`Dockerfile.postgres#L1-L31`, `backend/scripts/init-vector.sql`), managing **119 Alembic migrations** (`backend/alembic/versions/`).
- **`redis` (Port `6379`):** `redis:7-alpine` (`docker-compose.yml#L193-L206`) backing Socket.IO multi-process pub/sub (`AsyncRedisManager`, channel `'chattermate'`, `backend/app/core/socketio.py#L137-L140`), conversation JWT JTI revocation (`backend/app/core/security.py#L164,L190`), webhook deduplication, and rate limiting.

### 1.3 External Documentation & CLI/MCP Ecosystem `[External Web FACT]`
Because `chattermate.chat` has no local `docs/` directory (hosting documentation externally at `https://docs.chattermate.chat`, referenced in `llms.txt#L29-L44` and `README.md#L25`), targeted web searches verified the external developer ecosystem:
- **`chattermate-cli` & `chattermate-mcp` (External PyPI Package):** Installing `pip install chattermate-cli` provides two console scripts: `chattermate` (alias `cmate`) for account/agent/knowledge/widget automation and `chattermate-mcp`, an **external MCP server** that lets external AI agents (Claude Desktop/Code, Cursor) configure ChatterMate via its REST API (`https://docs.chattermate.chat/features/cli`, `https://docs.chattermate.chat/features/mcp-server`, `https://docs.chattermate.chat/features/agents-quickstart`, PyPI `chattermate-cli`).
- **Self-Hosted Redirection & PAT Caveat:** External docs confirm `CHATTERMATE_API_URL=http://localhost:8000` points `chattermate-cli`/`chattermate-mcp` at a self-hosted backend, and authentication uses Personal Access Tokens (`cmat_...`) minted via `chattermate token create` — **however**, local code inspection (`backend/app/core/auth.py#L36-L60`) proves `cmat_` PAT resolution is **Enterprise-only** and fails with `401` on self-hosted OSS installs.
- **Ollama / Local LLM Support:** Both external docs and local code (`backend/app/core/model_catalog.py#L227-L237`) confirm first-class support for `OPENAI_COMPATIBLE` endpoints (Ollama, vLLM, llama.cpp, OpenRouter, LiteLLM).

---

## 2. Interfaces & Contracts Inventory

All HTTP routers are mounted under `settings.API_V1_STR` (`/api/v1`) in `backend/app/main.py#L136-L375`. FastAPI generates live OpenAPI 3.x schemas automatically (no committed static `openapi.json` snapshot).

| Surface / Router | Path Prefix / Protocol | Key Endpoints / Methods | Auth Guard | Contract & Notes (`FACT`) | Verified File Path & Lines |
|---|---|---|---|---|---|
| **Health & TLS Ask** | `/`, `/health`, `/health/help-center-domain` | `GET /`, `GET/HEAD /health`, `GET /health/help-center-domain` | Unauthenticated | Liveness probe + Caddy on-demand TLS check | `backend/app/main.py#L377-L420` |
| **Users & Auth** | `/api/v1/users` | `POST /login`, `POST /refresh`, `POST /logout`, `GET /me`, CRUD `/`, `PUT /{id}` | Public (`login`/`refresh`); JWT cookie/Bearer (`get_current_user`) | Issues 30-min access JWT + 7-day refresh JWT (`HS256`) | `backend/app/api/users.py#L106-L660`, `backend/app/core/security.py#L35-L98` |
| **SSO & Identities** | `/api/v1/sso`, `/api/v1/users/{id}/identities` | OIDC Google/Microsoft callback; list/unlink identities | OIDC state + JWT admin | Links existing team members by verified email | `backend/app/api/sso.py`, `backend/app/api/user_identities.py`, `README.md#L264-L286` |
| **Roles & Orgs** | `/api/v1/roles`, `/api/v1/organizations`, `/api/v1/groups` | Role/permission CRUD, org settings, agent groups | `require_permissions` + `require_grantable` | Prevents privilege escalation (`core/auth.py#L73-L93`) | `backend/app/api/roles.py`, `backend/app/api/organizations.py`, `backend/app/api/user_groups.py` |
| **AI Agents & Actions** | `/api/v1/agent` | Agent CRUD, instructions, logo, lead capture, host actions (`GET/POST/PUT/PATCH/DELETE /{agent_id}/actions`), journeys | JWT + `manage_agents` / `view_agents` | Host actions execute in visitor browser (with `always_ask` gate), not server-side refunds | `backend/app/api/agent.py`, `backend/app/api/agent_actions.py#L64-L174`, `backend/app/api/lead_capture.py`, `backend/app/api/journeys.py` |
| **AI Model Config** | `/api/v1/ai` | `GET /providers`, provider/API-key config, model validation | JWT + `manage_ai_config` | Supports OpenAI, Anthropic, Google, Mistral, Grok, DeepSeek, Groq, `OPENAI_COMPATIBLE` (Ollama) | `backend/app/api/ai_setup.py`, `backend/app/core/model_catalog.py#L121-L237` |
| **Knowledge & Help Center** | `/api/v1/knowledge`, `/api/v1/help-center` | Ingest URL/PDF/text/sitemap, link to agent, FAQ generation, branding, custom domain, public SSR `/ask` | JWT + `manage_knowledge` (admin); unauthenticated (public Help Center) | Queues async ingestion for `knowledge_processor` worker | `backend/app/api/knowledge.py`, `backend/app/api/help_center/{faqs,generation,branding,domain}.py`, `backend/app/api/help_center_public.py` |
| **Chats & Handover** | `/api/v1/chats`, `/api/v1/sessions` | `GET /chats/recent`, `GET /chats/{session_id}`, `POST /sessions/{id}/takeover`, `POST /sessions/{id}/route-to-human`, `POST /sessions/{id}/reassign` | `get_unified_auth` + `INBOX_PERMISSIONS` / `CHAT_MANAGE_PERMISSIONS` | Supports JWT, PAT (Enterprise), or Shopify session token | `backend/app/api/chat.py#L41-L155`, `backend/app/api/session_to_agent.py#L107-L213` |
| **AI Ticketing & Proposals** | `/api/v1/tickets` | `GET/POST /`, `GET /stats`, `GET/PUT /settings`, `PATCH /{id}`, `POST /{id}/comments`, `POST /{id}/resolve`, `POST /{id}/investigate`, `POST /{id}/proposal/approve`, `POST /{id}/proposal/reject`, `POST /{id}/rca/send-customer` | `view_tickets`, `manage_tickets`, `approve_ticket_actions` | Separate approval trust boundary (`approve_ticket_actions`) for L2 proposals | `backend/app/api/tickets.py#L91-L96,L150-L714` |
| **Ticket DB Connectors** | `/api/v1/ticket-db-connectors` | CRUD & test read-only Postgres/MySQL connectors | JWT + `manage_ticket_connectors` | Enforces `require_public_target` under `public_only` policy | `backend/app/api/ticket_db_connectors.py`, `backend/app/tools/guardrailed_db_toolkit.py` |
| **Ticket Alert Webhook (Inbound)** | `/api/v1/tickets/webhooks` | `POST /alerts/{org_id}/{secret}` | Per-org URL secret (`py_secrets.compare_digest`) | **Inbound only** (Grafana/Datadog/CloudWatch → ticket with 0.95 cosine dedup) | `backend/app/api/ticket_webhooks.py#L43,L82-L141` |
| **MCP Client Connectors** | `/api/v1/mcp-tools` | `POST/GET/PUT/DELETE` MCP connectors (HTTP/SSE/STDIO), assign to agent, test connection | JWT + `manage_agents` | **MCP Client only**; `MCP_STDIO_ENABLED` gate + `require_public_target` | `backend/app/api/mcp_tool.py#L46-L150`, `backend/app/tools/mcp_manager.py#L132-L150` |
| **Omnichannel Config & Webhooks** | `/api/v1/channels`, `/api/v1/webhooks` | Connect/configure 9 channels; inbound webhooks `POST /webhooks/{meta,email,slack,sms,telegram,line}` | JWT (`manage_organization`) for config; provider HMAC/secret for webhooks | Meta HMAC (`verify_meta_signature`), Redis retry dedup (`is_duplicate_message`) | `backend/app/api/channels/*.py`, `backend/app/api/webhooks/{meta,email,slack,sms,telegram,line}.py` |
| **Commerce, CRM & Jira** | `/api/v1/shopify`, `/api/v1/crm`, `/api/v1/jira` | Shopify OAuth/link, HubSpot/Pipedrive OAuth & sync, Jira OAuth & issue creation | JWT / Shopify session | Shopify tools are read-only (products & order lookup) | `backend/app/api/shopify.py`, `backend/app/api/crm.py`, `backend/app/api/jira.py`, `backend/app/crm/{hubspot,pipedrive}.py` |
| **Analytics & People** | `/api/v1/analytics`, `/api/v1/people` | `GET /analytics`, `/agent-performance`, `/customer-analytics`, `/sentiment`, `/session-sentiment/{id}`; People CRUD | JWT + `view_analytics` / `PEOPLE_READ_PERMISSIONS` | Time-windowed KPIs (`24h`/`7d`/`30d`/`90d`), ratings, sentiment | `backend/app/api/analytics.py#L75-L639`, `backend/app/api/people.py` |
| **Widget Apps & Visitor Tokens** | `/api/v1/widget-apps`, `/api/v1/widgets`, `/api/v1/token` | Mint Widget App API keys (`manage_organization`); issue/refresh/revoke visitor conversation JWTs (`validate_api_key`) | JWT admin (for apps); Widget App Bearer API key (for `/token` only) | Widget App API keys are **strictly scoped to visitor token minting**, not admin/ticket APIs | `backend/app/api/widget_apps.py#L63-L145`, `backend/app/api/token.py#L51-L120` |
| **Workflows & Files** | `/api/v1/workflow`, `/api/v1/files` | Visual workflow & node CRUD; signed chat attachment upload/download | JWT / signed file URL | Magic-byte validation + local/S3 storage | `backend/app/api/workflow.py`, `backend/app/api/workflow_node.py`, `backend/app/api/file_upload.py` |
| **Socket.IO Real-Time** | `/socket.io` (`/widget`, `/agent`) | Live visitor chat, host actions, journeys, `ticket_update` frames (`org_tickets_{org_id}`) | Visitor conversation JWT (`/widget`); dashboard cookie/JWT (`/agent`) | Backed by `socketio.AsyncRedisManager` on Redis channel `'chattermate'` | `backend/app/core/socketio.py#L43-L140`, `backend/app/api/widget_chat.py`, `backend/app/services/ticket_events.py#L29-L55` |

---

## 3. Boundaries, Authentication, Authorization & Multi-Tenancy

### 3.1 Principal Identity Matrix `[Local Code FACT]`
1. **Human Dashboard User (JWT):** Authenticated via `POST /api/v1/users/login` (`api/users.py#L473`), issuing 30-min `access_token` and 7-day `refresh_token` (`HS256`, `core/security.py#L35-L37`) delivered as `HttpOnly; Secure; SameSite=None` cookies or `Authorization: Bearer` (`core/auth.py#L173-L217`). Sessions are revocable server-side via `services/auth_sessions.py` (`live_payload`).
2. **Personal Access Token (`cmat_...`):** Checked in `core/auth.py#L278-L286,L393-L406`, **but `_resolve_pat_user` returns `None` in OSS** because `app.enterprise.services.pat` is proprietary (`core/auth.py#L36-L60`).
3. **Widget App Machine Key:** Minted via `POST /api/v1/widget-apps` (`api/widget_apps.py#L63-L103`), validated via `validate_api_key` (`api/token.py#L104-L120`) **exclusively** for generating/revoking visitor conversation JWTs (`create_conversation_token`, 30-day TTL with Redis JTI tracking in `core/security.py#L122-L197`).
4. **Shopify Store Session:** Authenticated via `get_unified_auth` (`core/auth.py#L355-L448`) when `/shopify` or `shop`/`host` params are present; carries `organization_id` with `current_user = None` (bypasses per-user RBAC in `_authorize_unified#L440-L442`).
5. **Inbound Webhook Callers:** Authenticated via provider HMAC (`api/webhooks/meta.py#L26,L69`) or per-org URL secret (`api/ticket_webhooks.py#L96`).

### 3.2 Authorization, Multi-Tenancy & Support Security Controls `[Local Code FACT]`
- **RBAC Vocabulary:** 24 explicit permissions in `backend/app/models/permission.py#L53-L86`, including `view_tickets`, `manage_tickets`, `approve_ticket_actions`, `manage_ticket_connectors`, `view_analytics`, `manage_agents`, `manage_knowledge`, `manage_ai_config`, and `super_admin`. `require_grantable` (`core/auth.py#L73-L93`) blocks non-super-admins from granting permissions they do not hold.
- **Multi-Tenant Isolation:** Every ORM query scopes by `organization_id` (e.g., `TicketRepository.get_by_id(ticket_id, user.organization_id)` in `api/tickets.py#L142-L144`), and RAG creates per-org vector tables (`OptimizedPgVector` in `knowledge/optimized_pgvector.py#L80-L101`).
- **Prompt Injection Defense:** `backend/app/agents/guardrail_policy.py#L41-L134` prepends a code-owned `PLATFORM POLICY (v1)` block that tenants cannot edit, scrubs `<<<` / `>>>` fence delimiters (`scrub_delimiters`), embeds `CANARY_STRINGS` for output-leak detection, and reuses `INJECTION_CLAUSE` across chat, transfer, FAQ, and help-center surfaces.
- **SQL Connector Guardrails:** `backend/app/tools/guardrailed_db_toolkit.py#L20-L169` enforces 4 layers outside the LLM: `sqlglot` AST validation (plain `SELECT` only, table allowlist, masked columns blocked even in `WHERE`, forced `LIMIT`), read-only DB transaction + statement timeout, result-side column masking, and mandatory row-level customer scoping (`_scope_value` fails closed on `None` when configured; note `README.md#L247-L251` warns row-scoping is off per table until an operator configures it).
- **Shopify Anti-Enumeration:** `backend/app/tools/shopify_toolkit.py#L38-L47` + `tools/shopify_order_access.py` refuse order lookups without customer email, refuse order numbers not written by the customer in chat, and require email OTP confirmation before `list_my_orders` (`e2e/FEATURES.md#L104`).
- **SSRF Outbound Policy:** `backend/app/core/outbound_policy.py#L17-L119` supports `"any"` (default, for self-hosted Ollama/private MCP) and `"public_only"` (DNS-pinned `vetted_addresses` + `pin_outbound_target` rejecting private/loopback/link-local/cloud-metadata IPs).

---

## 4. Internal Orchestrators, Workflows & Agent Internals

- **Chat Agent Execution (`backend/app/agents/chat_agent.py#L19-L200`):** Instantiates an Agno `Agent` with `EncryptedPostgresAgentStorage`, `BoundedHistoryMemory` (`run_with_overflow_recovery`), `KnowledgeSearchByAgent`, `ShopifyTools`, `JiraTools`, `ChatAgentMCPMixin` (15s live connect budget in `tools/mcp_manager.py#L57`), and structured `ChatResponse` output (including a dedicated `json` tool workaround for Groq models `#L74-L146`).
- **Human Handover (`backend/app/agents/transfer_agent.py#L40-L150`, `services/handover_payload.py#L26-L33`):** When `transfer_to_human=True`, `TransferResponseAgent` checks business hours (`utils/business_hours.py`) and online teammates, crafts a contextual customer reply using the last 5 messages, and transitions the session to the human queue (`api/session_to_agent.py`). Notably, `handover_payload` only emits `{'state': 'connecting'|'offline'}` — it does **not** emit a structured escalation summary webhook to external supervisors.
- **AI Ticket Investigation & Staged Autonomy (`backend/app/workers/ticket_investigator.py#L262-L324`):** Runs hypothesis-driven investigation using connected MCP tools and `GuardrailedDBTools`, producing a versioned RCA document. `_apply_autonomy` enforces staged autonomy in code: **L1** = RCA only; **L2** = creates a `Proposal` requiring `POST /api/v1/tickets/{id}/proposal/approve` (`approve_ticket_actions`); **L3** = auto-resolves only if run is non-partial, ≥1 hypothesis is `VALIDATED`, `rca.confidence >= min_confidence_to_auto_resolve`, and customer is reachable — otherwise falls back to L2.
- **RAG Pipeline (`backend/app/knowledge/optimized_pgvector.py`, `chunking.py`, `embedder.py`, `workers/knowledge_processor.py`):** Crawls websites (`crawl4ai_fallback.py`, `url_safety.py`), parses sitemaps/PDFs, chunks content, embeds locally with `FastEmbed`, and upserts into per-org PostgreSQL `pgvector` HNSW tables.

---

## 5. Individual UI Inventory

- **Operator Dashboard (`frontend/src/views/`, 18 Vue 3 views):** `SetupView`, `LoginView`, `AIAgentView`, `ConversationsView` (unified omnichannel inbox), `HumanAgentView` (live takeover), `TicketsView`, `TicketDetailView` (RCA evidence + L2 proposal approve/reject), `KnowledgeView`, `FaqView`, `PeopleView` (lead directory), `AnalyticsView`, `UserSettingsView`, `403`, and 5 settings views (`settings/AIConfigSettings`, `IntegrationsSettings`, `OrganizationSettings`, `TicketingSettings`, `WidgetAppsSettings`).
- **Embeddable Chat Widget (`frontend/src/webclient/`, `api/widget_frame.py`):** Framed cookieless widget with strict-CSP fallback, JS API (`open`, `close`, `identify`, `logout`), host actions (`always_ask` confirmation card), and guided visitor Journeys.
- **Public SSR Help Center (`backend/app/api/help_center_public.py`, `core/help_center_host.py`):** Host-dispatched `{slug}.help.<domain>` or custom domain with AI search (`/ask`) and embedded chat widget.

---

## 6. Quality Gates, CI & Test Suite Findings

- **Backend Unit/Integration Tests:** **310** pytest files under `backend/tests/`. CI (`.github/workflows/test.yml#L15-L42`) runs `pytest tests/ -v --cov=app --cov-fail-under=65` on Python 3.12 with read-only `GITHUB_TOKEN`.
- **Frontend Unit Tests:** **212** test files under `frontend/src/`. CI (`.github/workflows/test.yml#L44-L66`) runs `npm run test:unit` and `npm run type-check` on Node 20.
- **Playwright E2E Suite:** **71** spec files under `e2e/specs/` indexed in `e2e/FEATURES.md#L1-L113` (CI in `.github/workflows/e2e.yml`), covering auth/sessions/SSO, RBAC permissions, host actions, journeys, widget CSP/framing, handover, knowledge RAG, AI ticketing, MCP connectors, all 9 omnichannel webhooks (including forged-webhook refusal and Redis retry dedup), HubSpot/Pipedrive CRM sync, Jira, and Shopify order/cart flows.

---

## 7. Verified Absences & Negative Search Audit

| Claimed Absence (`ABSENT`) | Exact Search Pattern / Command | Directories Searched | Hit Count | Architectural Implication |
|---|---|---|---|---|
| **Chief of Staff code / hooks** | `grep -rn -iE "chief[-_ ]of[-_ ]staff\|chief_of_staff"` | `backend/`, `frontend/` | **0** | Pure specialized agent; CoS must integrate externally via REST/events. |
| **In-repo MCP Server** | `grep -rn -E "FastMCP\|mcp\.server\|chattermate-mcp"` | `backend/app/` | **0** | Repo only implements an **MCP Client** (`tools/mcp_manager.py`). `chattermate-mcp` is external and requires Enterprise PATs. |
| **Outbound ticket/escalation webhooks** | `grep -rn -iE "outbound.*webhook\|webhook_deliver\|post_webhook\|fire_webhook\|notify_webhook"` + full `grep -rn -i "webhook"` audit of `services/`, `workers/`, `models/` | `backend/app/` | **0** | Refutes `README.md#L342`; all webhooks in code are **inbound** (channels + alert intake). |
| **Native refund / rescheduling tools** | `grep -rn -iE "def .*refund\|def .*reschedul\|refundCreate\|cancel_order"` | `backend/app/tools/`, `backend/app/services/` | **0** | `ShopifyTools` is read-only; refunds & rescheduling require CoS-mediated MCP tools + HITL approval. |
| **REST `Idempotency-Key` middleware** | `grep -rn -i "idempotency-key\|idempotency_key"` | `backend/app/` | **0** | Retried CoS mutations (`POST /tickets`, `/comments`) risk duplicates without client-side dedup or additive middleware. |
| **Qdrant vector store integration** | `grep -rn -i "qdrant"` | `backend/app/` | **0** | RAG is strictly `pgvector`; requires a sync bridge to Enterprise OS `PostgreSQL + Qdrant`. |
| **OSS Personal Access Token resolver** | `ls backend/app/enterprise` + `core/auth.py#L36-L60` | `backend/app/` | **Absent** | `cmat_` tokens fail with 401 in OSS; CoS needs an OSS machine-token resolver or JWT login/refresh loop. |
