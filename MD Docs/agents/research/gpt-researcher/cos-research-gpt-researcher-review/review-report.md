# Master R&D Report — Research (`GPT-Researcher`) Agent (`business-os/agents/research/gpt-researcher`) System Review & Chief-of-Staff Integration Readiness

**Target Agent:** Research Agent — Autonomous Deep Web & Hybrid Document Investigation Component (`gpt-researcher`)  
**Underlying Repository:** `assafelovic/gpt-researcher` (PyPI `v0.17.0` / GitHub `v3.8.x` line, Apache-2.0 `LICENSE`; paired with sibling `yassnemo/compete`)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Architectural Baseline:** `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, `MD Docs/Verified Open-Source Repository Shortlist.md`  
**Status:** Complete, Code-Verified & Adversarial-Audited (`FACT` / `ASSUMPTION` / `OPEN`)

---

## Executive Summary

`gpt-researcher` (`assafelovic/gpt-researcher`) is a high-capability, Python 3.12+ autonomous deep-research engine and Next.js 14 application that complements its deterministic sibling `compete` (`yassnemo/compete`) inside `business-os/agents/research/`. Where `compete` operates as a low-cost, scheduled competitive-URL diffing radar and DuckDB/dbt time-series warehouse, `gpt-researcher` operates as an **on-demand multi-agent investigative analyst**: decomposing open-ended questions into planned sub-queries, retrieving across **21 search, academic, X/Twitter (`xquik`, `getxapi`), and outbound MCP sources**, filtering passages with **TypeSafe `Jev` (`73%` precision) or zero-key pure-Python BM25**, recursively exploring breadth × depth trees (`DeepResearchSkill`), and orchestrating hierarchical **LangGraph (`ChiefEditorAgent`)** editorial teams to produce cited Markdown, PDF, and DOCX strategic dossiers.

However, exhaustive cross-verification of all 12 `.claude/references/*.md` guides and `docs/docs/` manuals against source code uncovered **critical protocol drift and security boundary gaps** on its HTTP/WebSocket server surfaces that prevent naive "plug-and-play" network consumption. Chief-of-Staff integration is **highly feasible and recommended under Posture B (Contract-First Additive Hardening + External FastMCP/Qdrant/Redis Adapter, ~585 total LOC)**.

### Key Conclusions
1. **Extensible (`3/3`) Python Async SDK vs. Drifted (`1/3`) FastAPI REST Endpoint (`FACT`):** `GPTResearcher` (`gpt_researcher/agent.py#L39-L795`) and `multi_agents.main.run_research_task` (`multi_agents/main.py#L69-L80`) expose clean async coroutines, `VectorStoreWrapper` RAG injection (`gpt_researcher/vector_store/vector_store.py#L10-L65`), `ResearchObserver` lifecycle telemetry (`gpt_researcher/observability.py#L16-L37`), and step-level USD cost tracking (`get_costs()`, `get_step_costs()`). By contrast, FastAPI `POST /report/` (`backend/server/app.py#L53-L61,L335-L384`) mandates legacy `repo_name`/`branch_name` fields, drops `source_urls`/`query_domains`, and when `generate_in_background=True`, **never writes to `ReportStore` (`data/reports.json`)** and provides no job-status endpoint.
2. **Symmetric 4-Capability Division of Labor with `Compete` (`FACT`):** Across `Agents info.md#L106-L118`, `compete` owns continuous competitor URL/pricing/hiring surveillance (**C1** core) and weekly 14-day diff digests (**C4** *"what changed"*); `gpt-researcher` owns early open-web/news/X-buzz trend discovery (**C2**), causal deep-dives escalated from `compete` `weighted_significance >= 4` alerts (**C1** deep-dive), third-party public forum/review pain-point studies (**C3** external), and hybrid brand-contextualized strategic dossiers (**C4** deep synthesis), federated with `reputation/OpenGMB` (**C3** first-party reviews) and `PostgreSQL + Qdrant`.
3. **Asymmetric MCP Implementation — Outbound Client `EXISTS`, Inbound Server `ABSENT` In-Repo (`FACT`):** `gpt_researcher/mcp/` implements a 2-stage **outbound MCP client** (`MCPRetriever`) allowing `gpt-researcher` to query external MCP tools, whereas its **inbound MCP server** was moved out of `mcp-server/` into external repository `assafelovic/gptr-mcp` (`mcp-server/README.md#L3`, `0` in-repo server hits) and `.mcp.json`'s `uvx gpt-researcher` lacks a `pyproject.toml` `[project.scripts]` entrypoint.
4. **Showstopper Security Boundaries Must Be Hardened Before Network Exposure (`FACT`):** `GET /.well-known/agent-discovery.json` (`backend/server/agent_discovery.py#L26-L55`) advertises `"auth": "none", "governance": "none"`. Most critically, unauthenticated `WS /ws` accepts client-supplied `mcp_configs` stdio commands (`backend/server/server_utils.py#L432-L435` → `gpt_researcher/mcp/client.py#L95-L109`) inside a `user: root` container (`docker-compose.yml#L27`) while `MCP_ALLOWED_ROOT_PATHS` (`default.py#L47`) is unenforced dead config; HTTP `30x` redirects bypass `validate_url()` SSRF checks (`beautiful_soup.py#L84`, `online_document.py#L58`); and `tests/test_security_fix.py#L48-L51` is skipped after commit `08fd99ba` removed file-upload path helpers.
5. **Recommended Architecture Posture (`Option B`):** Apply 4 minimal-touch additive patches in-repo (~365 LOC: `X-GPTR-API-Key` + `mcp_configs` lock + redirect SSRF guard + non-root container; typed `/api/v1/research/runs` with `ReportStore` lifecycle & `MAX_RESEARCH_COST_USD` cap; `HumanAgent` timeout; XML prompt-injection spotlighting) paired with 1 external adapter (`business-os/shared/integrations/research_gptr_adapter.py`, ~220 LOC) exposing FastMCP tools, `QdrantVectorStore` brand RAG, and Redis events.

---

## 1. Architectural Baseline & 7-Element Mapping

| # | Target Architecture Element | `gpt-researcher` Counterpart | Status | Primary Evidence (`FACT`) |
|---|---|---|---|---|
| **1** | **Chief of Staff (CoS) Agent** | External `chief-of-staff/` supervisor *(distinct from internal `ChiefEditorAgent`)* | **ABSENT** | `business-os/chief-of-staff/.gitkeep`; `agents/research/README.md#L5`; `0` hits for `chief[-_ ]of[-_ ]staff`. |
| **2** | **Independent Specialized Agents** | Standalone Python 3.12 + Next.js 14 autonomous web & local/hybrid research engine | **EXISTS** | `gpt_researcher/agent.py#L39-L208`; `pyproject.toml#L15-L23`; `LICENSE#L1-L3` (Apache-2.0). |
| **3** | **Internal Orchestrators** | Core skill pipeline (`ResearchConductor`), `DetailedReport`, recursive `DeepResearchSkill`, and LangGraph/AG2/`deepagents` editorial teams | **EXISTS** | `gpt_researcher/skills/{researcher,deep_research}.py`; `backend/report_type/detailed_report/detailed_report.py`; `multi_agents/agents/{orchestrator,editor}.py`; `deep_agents/agent.py`. |
| **4** | **Individual UI per Agent** | Next.js 14 cockpit + NPM `<GPTResearcher />` widget (`gpt-researcher-ui`) + classic static HTML UI | **EXISTS** | `frontend/nextjs/package.json#L1-L50`; `frontend/nextjs/src/GPTResearcher.tsx`; `frontend/index.html`. |
| **5** | **Integration Layer** | FastAPI REST, WebSocket `/ws`, Agent Discovery JSON, Python SDK/CLI/`ResearchObserver`, 21 retrievers (incl. outbound MCP client); **no inbound MCP server, webhooks, or Redis** | **PARTIAL** | `backend/server/{app,websocket_manager,agent_discovery}.py`; `cli.py`; `gpt_researcher/mcp/client.py`; `mcp-server/README.md#L3` (`0` inbound MCP / Redis hits). |
| **6** | **Shared Intelligence** | Local `ReportStore` (`data/reports.json`), `DOC_PATH` (`./my-docs`), Jev/BM25 `select_context`, pluggable `VectorStoreWrapper`; **unwired to `PostgreSQL + Qdrant`** | **PARTIAL** | `backend/server/report_store.py#L7-L57`; `gpt_researcher/context/select.py`; `gpt_researcher/vector_store/vector_store.py#L10-L65` (`0` `qdrant` hits). |
| **7** | **Controlled Data Access** | Pre-fetch `validate_url` SSRF filter & optional LangGraph `HumanAgent`; **zero HTTP/WS auth, zero tenancy, WS `mcp_configs` RCE, redirect SSRF bypass, `user: root`** | **ABSENT** *(Inbound)* / **PARTIAL** *(Outbound)* | `gpt_researcher/utils/url_security.py#L60-L125`; `backend/server/agent_discovery.py#L26-L55`; `server_utils.py#L432-L435`; `docker-compose.yml#L27`. |

---

## 2. Technical Inspection: Runtime Topology, Interfaces & Boundaries

### 2.1 Runtime Topology
- **Backend (`main.py` → `backend/server/app.py`, port `8000`):** Single-process async FastAPI + Uvicorn server hosting REST endpoints, `/ws` WebSocket streaming, `ReportStore` (`data/reports.json`), static `outputs/` artifact serving, and classic `frontend/index.html`.
- **Frontend (`frontend/nextjs/`, port `3000`):** Next.js 14 App Router UI connecting to `NEXT_PUBLIC_GPTR_API_URL` (`http://localhost:8000` & `ws://localhost:8000/ws`), also buildable as Rollup React library `gpt-researcher-ui`.
- **SDK & CLI (`gpt_researcher/`, `cli.py`, `multi_agents/`, `deep_agents/`):** Direct async Python library supporting 28 LLM providers (including local **Ollama** via `FAST_LLM="ollama:..."`), 22 embedding providers, 21 search retrievers, and 8 web/document scrapers.

### 2.2 Verified Interface Inventory (Summary)
- **HTTP Discovery & Generation:** `GET /.well-known/agent-discovery.json` (Agent Discovery v0.1), `POST /report/` (drifted `ResearchRequest`: requires `repo_name` & `branch_name`, drops `query_domains`/`source_urls`, orphans background runs outside `ReportStore`), `GET /report/{research_id}` (returns `.docx` file or HTTP `200` not-found message), `POST /api/multi_agents` (demo stub hardcoded to `"Is AI in a hype cycle?"`).
- **HTTP Report Store & Chat:** `GET|POST /api/reports`, `GET|PUT|DELETE /api/reports/{research_id}`, `GET|POST /api/reports/{research_id}/chat`, and stateless `POST /api/chat` (`ChatAgentWithMemory` using `select_context` + optional Tavily `quick_search` tool).
- **HTTP Local Corpus & Static Files:** `GET /files/`, `POST /upload/`, `DELETE /files/{filename}` over shared `DOC_PATH` (`./my-docs`), plus unauthenticated static `/outputs/*`.
- **WebSocket (`WS /ws`):** Text-prefixed commands `start <json>` (full parameter support + streaming logs/chunks/file paths), `chat <json>`, `{"type": "human_feedback", ...}` (routed to active LangGraph `HumanAgent` queue), and `ping`/`pong`, with automatic task cancellation on socket disconnect (`server_utils.py#L418-L420`).
- **Python SDK & CLI:** `GPTResearcher.conduct_research()`, `write_report()`, `quick_search()`, `ResearchObserver` (`9` structured events), `multi_agents.main.run_research_task()`, and `python cli.py` (emitting YAML-frontmatter Markdown + PDF + DOCX).

### 2.3 Authn/Authz, Tenancy & Licensing Boundaries
- **Zero Auth & Zero Tenancy (`FACT`):** `0` hits for FastAPI auth guards or `tenant_id`/`org_id` fields across `backend/` and `gpt_researcher/`.
- **Security Findings (`FACT`):** Unauthenticated `/ws` `mcp_configs` stdio command execution as `root` (`RSK-01`); HTTP `30x` redirect and `MCPClientManager` `connection_url` SSRF bypasses (`RSK-03`); and skipped `tests/test_security_fix.py` after `08fd99ba` removed upload security helpers (`RSK-05`).
- **Permissive Licensing (`FACT`):** Root `LICENSE` is **Apache-2.0** (with `"MIT"` metadata string in `pyproject.toml#L20` and `frontend/nextjs/package.json#L102` — `OPEN-04`); zero copyleft contamination risk.

### 2.4 Internal Orchestrators & Workflows
- **Context Filtering (`gpt_researcher/context/select.py`):** Evaluates 1,000-char chunks via TypeSafe `Jev` (`73%` relevant passages kept) when `TYPESAFE_API_KEY` is present, falling back seamlessly to zero-dependency pure-Python **BM25** (`LexicalContextCompressor`, `51%` precision in ~20ms vs `46%` for embeddings) so runs never fail for lack of embedding keys.
- **Scraper Resilience (`gpt_researcher/scraper/scraper.py`):** Parallel `WorkerPool` (`15` workers), URL deduplication, `10 MB` cap, anti-bot challenge detection (`_looks_like_block_page`), word-list rejection, and automatic `PyMuPDFScraper` retry on extensionless PDF streams.
- **Hierarchical Multi-Agent Verification (`multi_agents/`):** Outer 8-node LangGraph `StateGraph(ResearchState)` (`ChiefEditorAgent`) + parallel inner 3-node `StateGraph(DraftState)` (`ResearchAgent` → `ReviewerAgent` ⇄ `ReviserAgent`) + whole-draft `FactCheckerAgent`, all protected by hard revision ceilings (`DEFAULT_MAX_*_REVISIONS`).

---

## 3. Integration Readiness Assessment (`5×5` Matrix)

| Channel \ CoS Lens | Command | Delegation | Orchestration | Monitoring | Reporting |
|---|---|---|---|---|---|
| **1. FastAPI HTTP REST API** | **1 – Partial** (`auth: none`, `/report/` schema drift) | **1 – Partial** (`BackgroundTasks` bypasses `ReportStore`, no status API) | **1 – Partial** (no idempotency key, cancel API, or isolated `DOC_PATH`) | **1 – Partial** (no `/health` or status stream) | **1 – Partial** (`/api/reports` & chat work, but `/report/` doesn't populate it) |
| **2. WebSocket (`/ws`)** | **1 – Partial** (full params, but zero auth + `mcp_configs` RCE) | **2 – Ready** (queued sender + completion file paths) | **2 – Ready** (1-task lock, `human_feedback` queue, disconnect cancel) | **2 – Ready** (live typed `logs` frames + `outputs/task_*.json`) | **2 – Ready** (streams cited MD + PDF/DOCX/MD/JSON paths) |
| **3. Python Async SDK, CLI & Harnesses** | **3 – Extensible** (full params, 28 LLMs incl. Ollama, 21+ retrievers) | **2 – Ready** (native `await` + `on_progress` callback) | **2 – Ready** (`Task.cancel()`, `visited_urls` dedupe, `VectorStoreWrapper`) | **3 – Extensible** (`ResearchObserver` 9 events + LangSmith + Monocle) | **3 – Extensible** (MD/PDF/DOCX, `get_source_urls`, `get_step_costs`, YAML frontmatter) |
| **4. MCP Surfaces** | **1 – Partial** (`0` inbound server in-repo; `2` outbound `MCPRetriever`) | **0 – Absent** (no in-repo inbound MCP task tools) | **1 – Partial** (outbound 2-stage `fast`/`deep` tool caching only) | **1 – Partial** (outbound `mcp_init` WS logs only) | **1 – Partial** (outbound `mcp://` citations only) |
| **5. Webhooks & Event Bus** | **0 – Absent** (`0` Redis/webhook hits) | **0 – Absent** (`0` queue consumer hits) | **0 – Absent** (`0` outbox/bus hits) | **0 – Absent** (`0` Redis/webhook push hits) | **0 – Absent** (`0` completion webhook hits) |

---

## 4. Gap, Risk, and Dependency Registers

### 4.1 Verified Gap Register (Summary)
- **`GAP-01` (`FACT`):** `POST /report/` contract drift (`repo_name`/`branch_name` required; `source_urls`/`query_domains` dropped), `BackgroundTasks` bypassing `ReportStore` with zero job-status/cancel routes, and hardcoded `POST /api/multi_agents`.
- **`GAP-02` (`FACT`):** Zero inbound authentication, RBAC scopes, or tenant isolation across all HTTP, WebSocket, and static `/outputs` endpoints.
- **`GAP-03` (`FACT`):** Inbound MCP server absent in-repo (`mcp-server/README.md` points to external `assafelovic/gptr-mcp`; `.mcp.json` `uvx` entrypoint missing from `pyproject.toml`).
- **`GAP-04` (`FACT`):** Absent `GET /health`, Redis event bus (`shared/events/`), outbound completion webhooks, and built-in cron scheduler.
- **`GAP-05` (`FACT`):** Unwired `PostgreSQL + Qdrant` Shared Intelligence (`0` `qdrant` hits) and shared mutable `DOC_PATH` (`./my-docs`).
- **`GAP-06` (`FACT`):** Commented-out `cost_callback` in `multi_agents/agents/utils/llms.py#L30` and no hard per-task `MAX_RESEARCH_COST_USD` circuit breaker.
- **`GAP-07` (`FACT`):** Unbounded blocking wait in `HumanAgent.review_plan` (`queue.get()` / `input()`) and unimplemented `# TODO` in top-level `handle_human_feedback`.
- **`GAP-08` (`FACT`):** No native paid Ad-Library connectors (**C1** ads) or login-wall social/review scrapers (**C2/C3** LinkedIn/Facebook/Instagram/G2).

### 4.2 Risk Register & Mitigations (Summary)
- **`RSK-01` (Critical — Unauthenticated WS `mcp_configs` RCE as `root`):** Require `X-GPTR-API-Key`, disallow client-supplied `mcp_configs` (`ALLOW_CLIENT_MCP_CONFIGS=false`), and drop `user: root` in Docker (`MP-01`).
- **`RSK-02` (High — Open-Web Indirect Prompt Injection & Lethal Trifecta):** Restrict outbound MCP to read-only tools, wrap scraped chunks in `<untrusted_source>` XML spotlighting tags (`MP-04`), tag Qdrant documents `taint: "untrusted_external_web"`, and gate external CoS actions on HITL approval.
- **`RSK-03` (High — SSRF via HTTP `30x` Redirects, MCP `connection_url` & `--no-sandbox` Chrome):** Validate every redirect hop and remote MCP URL via `validate_url()`, keep `ALLOW_PRIVATE_URLS=false`, block private/metadata egress in Docker, and avoid `BrowserScraper` port `9222` (`MP-01`).
- **`RSK-04` (High — Runaway Recursive `deep` / `multi_agents` Cost Burn):** Enable `multi_agents` cost tracking, enforce `MAX_RESEARCH_COST_USD` in `add_costs()`, clamp depth/breadth, and route `FAST_LLM` to local Ollama or mini models (`MP-02`).
- **`RSK-05` (High — Unauthenticated `/upload/` Overwrite & Cross-Run `DOC_PATH` Leakage):** Auth-gate `/upload/` & `/files/*`, enforce size/extension limits, and isolate uploads per `research_id` (`MP-01`, `MP-02`).
- **`RSK-06` (Medium-High — Lost Background Jobs & Headless HITL Deadlocks):** Persist job states in `ReportStore` + Redis and enforce `include_human_feedback=False` / `HITL_TIMEOUT_SEC` on server runs (`MP-02`, `MP-03`).
- **`RSK-07` & `RSK-08` (Medium — `ReportStore` Single-File Contention & Anti-Bot Blind Spots):** Persist canonical dossiers to `PostgreSQL + Qdrant` and monitor `ResearchObserver` `fetch_failed` rates (`MP-05`).

### 4.3 Runtime Dependency Analysis (Summary)
Core runtime requires **Python 3.12+**, **FastAPI/Uvicorn**, **WeasyPrint** native libs (`libpango`, `libharfbuzz`, `libffi`), at least one **LLM provider** (28 supported, including local **Ollama**), and one **Retriever** (`tavily` default or zero-key `duckduckgo`/`searx` + built-in **BM25** context filter). Target Business OS federation adds **`PostgreSQL + Qdrant`** (`langchain-qdrant` passed into `VectorStoreWrapper`), **`Redis`** (`redis.asyncio` in external adapter), and **`FastMCP`** (`business-os/shared/integrations/research_gptr_adapter.py`).

---

## 5. Ranked Modification Points (Minimal-Touch Principle)

```
[Integration-Only: External Adapter] ---> [Additive: Thin Guard / Endpoint] ---> [Invasive: Core Rewrite]
  MP-05 (FastMCP + Qdrant + Redis)          MP-01, MP-02, MP-03, MP-04             MP-06 (Rejected)
```

| Rank | Site | Change Summary | Type | CoS Value |
|---|---|---|---|---|
| **`MP-01`** | `backend/server/{app,server_utils}.py`, `scraper/beautiful_soup/`, `document/online_document.py`, `mcp/client.py`, `docker-compose.yml` | `X-GPTR-API-Key` on HTTP/WS, disable client `mcp_configs` stdio spawning, validate `30x` redirects & MCP URLs via `validate_url()`, upload size/MIME quotas, non-root Docker user (~120 LOC). | **Additive** | Closes `RSK-01`, `RSK-03`, `RSK-05`, `GAP-02`. |
| **`MP-02`** | `backend/server/{app,report_store}.py`, `multi_agents/agents/utils/llms.py`, `gpt_researcher/agent.py` | Typed async `POST /api/v1/research/runs`, `GET /api/v1/research/runs/{id}`, `POST .../cancel`, `GET /health`, automatic `ReportStore` persistence, per-run `doc_path`, `multi_agents` cost callback + `MAX_RESEARCH_COST_USD` cap (~160 LOC). | **Additive** | Unlocks full REST Command, Delegation, Reporting & Cost Governance (`GAP-01`, `GAP-06`, `RSK-04`). |
| **`MP-03`** | `multi_agents/agents/human.py`, `backend/server/server_utils.py` | Headless `include_human_feedback=False` guard + `HITL_TIMEOUT_SEC` on `queue.get()` (~45 LOC). | **Additive** | Prevents headless deadlocks (`GAP-07`, `RSK-06`). |
| **`MP-04`** | `gpt_researcher/prompts.py`, `gpt_researcher/context/select.py` | `<untrusted_source>` XML spotlighting around external scraped chunks (~40 LOC). | **Additive** | Hardens against indirect prompt injection (`RSK-02`). |
| **`MP-05`** | `business-os/shared/integrations/research_gptr_adapter.py` | External FastMCP server + `QdrantVectorStore` brand-RAG injector + `ResearchObserver` → Redis `research.gptr.*` event publisher (~220 LOC). | **Integration-Only** | Unlocks MCP Command/Delegation, Redis Monitoring & Shared Intelligence (`GAP-03..05`). |
| **`MP-06`** | Replace `ReportStore` & `outputs/` with multi-tenant SQL ORM + Celery | Full persistence/queue rewrite inside `gpt-researcher`. | **Invasive** *(Defer)* | Unnecessary fork drift under federated single-brand OS. |

---

## 6. Actionable Integration Roadmap & Risk Burn-Down

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Security Boundary & Container Hardening (Week 1)"]
        P1_1["MP-01: X-GPTR-API-Key on HTTP & WebSocket /ws"]
        P1_2["MP-01: Block Client mcp_configs Stdio RCE & Run Non-Root"]
        P1_3["MP-01: Redirect-Hop & MCP URL SSRF Validation + Upload Quotas"]
    end

    subgraph Phase2["Phase 2: Unified Async Job API & Cost Circuit Breakers (Week 2)"]
        P2_1["MP-02: POST /api/v1/research/runs + Status/Cancel + /health"]
        P2_2["MP-02: Persist Runs to ReportStore & Enable multi_agents Costs"]
        P2_3["MP-02/03/04: MAX_RESEARCH_COST_USD Cap, HITL Timeout & XML Spotlighting"]
    end

    subgraph Phase3["Phase 3: FastMCP Server, Redis Events & Qdrant Brand RAG (Week 3)"]
        P3_1["MP-05: FastMCP Adapter in business-os/shared/integrations/"]
        P3_2["MP-05: Inject QdrantVectorStore for Hybrid Brand-Contextualized Research"]
        P3_3["MP-05: ResearchObserver -> Redis Events & Tainted Dossier Indexing"]
    end

    subgraph Phase4["Phase 4: Compete <-> CoS <-> GPT-Researcher Federation (Week 4)"]
        P4_1["Redis Bridge: Compete sig >= 4 Change -> CoS -> GPTR Deep Dive"]
        P4_2["Merge OpenGMB First-Party Reviews + GPTR Forum/X Pain-Point Dossiers"]
        P4_3["Weekly CEO Brief Synthesis ('What Changed & What To Do') + HITL Gate"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

### Sequenced Execution Phases & Risk Burn-Down

1. **Phase 1: Security Boundary & Container Hardening (Week 1) — Retires `RSK-01`, `RSK-03`, `RSK-05`**
   - **Goal:** Make `gpt-researcher` safe to run on the `business-os` Docker Compose network alongside sibling services.
   - **Steps:** Implement `X-GPTR-API-Key` verification across HTTP and `/ws`; reject client-supplied `mcp_configs` (`ALLOW_CLIENT_MCP_CONFIGS=false`); enforce `validate_url()` on every HTTP `30x` redirect hop and remote MCP `connection_url`; enforce upload size/extension allowlists; switch `docker-compose.yml` to a non-root user.
   - **CoS Capabilities Unlocked:** Authenticated, RCE-safe Command & Controlled Data Access.
   - **Verification:** `pytest` security suite verifying `401`/`403` on unauthenticated REST/WS requests, rejection of `mcp_configs` command payloads, rejection of `302 -> http://169.254.169.254/` redirects, and clean offline CI pass.

2. **Phase 2: Unified Async Job API, Cost Governance & Prompt Spotlighting (Week 2) — Retires `RSK-02`, `RSK-04`, `RSK-06`**
   - **Goal:** Provide a durable, cancellable, budget-bounded async REST contract synchronized with `ReportStore`.
   - **Steps:** Add `/api/v1/research/runs` (`POST`, `GET /{id}`, `POST /{id}/cancel`) and `GET /health`; persist full Markdown, `source_urls`, `step_costs`, and PDF/DOCX/MD paths into `ReportStore`; isolate per-run `doc_path`; wire `cost_callback` in `multi_agents/agents/utils/llms.py` + `MAX_RESEARCH_COST_USD` circuit breaker; add `HITL_TIMEOUT_SEC` in `HumanAgent` and `<untrusted_source>` XML spotlighting in `select_context`/`prompts.py`.
   - **CoS Capabilities Unlocked:** Reliable async REST Delegation, Cancellation, Cost Accounting, and Reporting.
   - **Verification:** `TestClient` integration tests asserting async run lifecycle (`queued` → `running` → `completed`), `GET /api/reports/{id}` availability, mid-run cancellation, and deterministic `BudgetExceededError` abort when mock token spend exceeds cap.

3. **Phase 3: FastMCP Server, Redis Telemetry & `PostgreSQL + Qdrant` Brand RAG (Week 3) — Retires `RSK-07`, `RSK-08`**
   - **Goal:** Connect `gpt-researcher` to the Business OS MCP tool plane, Redis event bus, and Shared Intelligence RAG store without invasive core edits.
   - **Steps:** Build `business-os/shared/integrations/research_gptr_adapter.py` (`MP-05`) exposing FastMCP tools (`research_quick_search`, `research_deep_dive`, `research_hybrid_brief`, `research_get_report`, `research_chat_followup`), passing `QdrantVectorStore` (`shared/knowledge/`) into `GPTResearcher(vector_store=...)`, streaming `ResearchObserver` events (`fetch_failed` ratios, completion notifications) to Redis (`research.gptr.*`), and indexing cited dossiers into `PostgreSQL + Qdrant` with `taint: "untrusted_external_web"`.
   - **CoS Capabilities Unlocked:** First-class MCP Command/Delegation, Redis Event Monitoring, and Brand-Aware Hybrid Intelligence.
   - **Verification:** Contract tests validating FastMCP tool schemas, Redis event envelopes, and Qdrant similarity retrieval with taint metadata filters.

4. **Phase 4: Symmetric `Compete` ↔ `CoS` ↔ `GPT-Researcher` Domain Federation (Week 4)**
   - **Goal:** Operationalize all four `Agents info.md` Research Agent capabilities (`C1`–`C4`) under `chief-of-staff/` orchestration.
   - **Steps:** Wire CoS LangGraph workflow to subscribe to `compete` `weighted_significance >= 4` Redis alerts and trigger `research_hybrid_brief` deep-dives on `gpt-researcher`; schedule weekly niche trend (`C2`) and third-party customer pain-point (`C3`) sweeps merged with `reputation/OpenGMB` review themes; synthesize weekly *"what changed and what to do about it"* (`C4`) executive briefs behind CoS HITL approval.
   - **CoS Capabilities Unlocked:** End-to-end autonomous competitive, trend, customer pain-point, and weekly executive briefing loop.
   - **Verification:** End-to-end federated scenario test (`compete` pricing-change signal → CoS → `gpt-researcher` cited dossier + Qdrant brand context → HITL-gated CEO brief).

---

## 7. Ambiguities & Open Decisions for Architecture Owners (`OPEN`)

1. **`OPEN-01` (Unified vs. Split Research MCP Namespace):** Decide whether CoS calls `research.compete.*` and `research.gptr.*` as two explicit MCP toolsets or one unified `shared/integrations/research` facade routing continuous watchlists to `compete` and ad-hoc queries to `gpt-researcher`.
2. **`OPEN-02` (First-Party vs. Third-Party Review Pain-Point Ownership — C3):** Confirm that `reputation/OpenGMB` owns first-party Google Business Profile review themes while `gpt-researcher` owns third-party public market/competitor review & forum synthesis (Reddit, G2, Trustpilot, X/Twitter).
3. **`OPEN-03` (Paid Search, X/Social Buzz & Jev API Authorization — C1/C2):** Approve monthly API budget for commercial retrievers (`TAVILY_API_KEY`, `XQUIK_API_KEY` / `GETXAPI_API_KEY`, `TYPESAFE_API_KEY`, and optional Apify/SearchAPI ad-library MCP actors) vs. running zero-key local mode (`duckduckgo`/`searx` + BM25 `keyword` filter + local `ollama`).
4. **`OPEN-04` (Apache-2.0 vs. `pyproject.toml` MIT License Metadata):** Record root `LICENSE` (**Apache-2.0**) as the authoritative compliance license while noting `"MIT"` strings in `pyproject.toml#L20` and `frontend/nextjs/package.json#L102`.
5. **`OPEN-05` (HITL Plan Approval Policy for `multi_agents` Runs):** Confirm that CoS-triggered `multi_agents` investigations run headlessly (`include_human_feedback=False` with CoS supplying `guidelines`), reserving interactive HITL approval for final CEO-brief strategic recommendations.
