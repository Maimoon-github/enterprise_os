# Chief-of-Staff & Research (GPT-Researcher) Agent Master R&D Review

**Target System:** Research Agent — Autonomous Multi-Agent Deep Web & Hybrid Document Investigation Component (`business-os/agents/research/gpt-researcher`)  
**Underlying Repository:** `gpt-researcher` (`assafelovic/gpt-researcher`, PyPI `v0.17.0` / GitHub `v3.8.x` line, Apache-2.0 `LICENSE`; paired with sibling `yassnemo/compete`)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Certified & Grounded on Exhaustive Code Evidence  
**Artifact Directory:** [`cos-research-gpt-researcher-review/`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review)

---

## Executive Summary & Feasibility Verdict

We executed all phases of the R&D Execution Prompt directly against the checked-out `gpt-researcher` (`assafelovic/gpt-researcher`) repository, inspecting all 12 `.claude/references/*.md` developer specifications, `docs/docs/` architecture manuals, core `GPTResearcher` skills, `Jev`/BM25 context filters, 21 retrievers, 8 scrapers, 28 LLM providers, FastAPI/WebSocket handlers, LangGraph/AG2/`deepagents` multi-agent harnesses, Next.js 14 UI, and pytest CI suites, and running three adversarial refutation audits.

### Primary Takeaways:
1. **Extensible Autonomous Deep-Research Engine & Hierarchical Multi-Agent Teams (`EXISTS` / `READY` in Python SDK):** `GPTResearcher` (`gpt_researcher/agent.py#L39-L795`) plans sub-queries (`ResearchConductor`), retrieves across **21 web, scholarly, X/Twitter (`xquik`, `getxapi`), and outbound MCP sources** (`gpt_researcher/actions/retriever.py#L50-L138`), filters passages via **TypeSafe `Jev` (`73%` precision) or zero-key pure-Python BM25** (`gpt_researcher/context/select.py#L38-L101`), explores recursive breadth × depth trees (`DeepResearchSkill` in `gpt_researcher/skills/deep_research.py#L396-L595`), and runs an 8-node outer **LangGraph `ChiefEditorAgent`** (`multi_agents/agents/orchestrator.py#L65-L106`) with parallel per-section `Reviewer`/`Reviser` subgraphs and `FactCheckerAgent` across 28 LLM providers (including local **Ollama**).
2. **100% Symmetric `GPT-Researcher` vs. `Compete` Capability Arbitration (`PARTIAL` per-repo / Complete Pair):** Across the four Research Agent capabilities in `Agents info.md#L106-L118`, sibling **`compete`** owns continuous scheduled competitor URL diffing and DuckDB/dbt time-series marts (**C1** core) plus automated weekly change digests (**C4** *"what changed"*). **`gpt-researcher`** owns on-demand open-web/news/X-buzz trend discovery (**C2**), causal deep-dive investigations triggered whenever `compete` emits a `weighted_significance >= 4` signal (**C1** escalation), third-party public forum/review pain-point studies (**C3** external, paired with `reputation/OpenGMB` for first-party reviews), and cited hybrid strategic dossiers (**C4** deep synthesis via `VectorStoreWrapper` + `PostgreSQL + Qdrant`).
3. **Drifted FastAPI `POST /report/` Contract & Disconnected `ReportStore` Block Naive HTTP Delegation (`PARTIAL`):** Cross-checking `.claude/references/api-reference.md` against `backend/server/app.py#L53-L61,L335-L384` revealed that `ResearchRequest` requires legacy `repo_name`/`branch_name` fields, silently drops `source_urls` and `query_domains`, and when `generate_in_background=True` (default), **never writes to `ReportStore` (`data/reports.json`)** or exposes any job-status/cancellation endpoint — while `POST /api/multi_agents` (`backend/server/server_utils.py#L326-L332`) hardcodes `"Is AI in a hype cycle?"`.
4. **Asymmetric MCP Surface — Outbound Client `EXISTS`, Inbound Server `ABSENT` In-Repo (`PARTIAL`):** `gpt_researcher/mcp/` (`client.py#L20-L192`) is an *outbound* MCP client (`MCPRetriever`), whereas the *inbound* MCP server was extracted out of `mcp-server/` to external repository `assafelovic/gptr-mcp` (`mcp-server/README.md#L3`, `0` in-repo server hits) and `.mcp.json`'s `uvx gpt-researcher` lacks a `[project.scripts]` entrypoint in `pyproject.toml`.
5. **Showstopper RCE & Redirect-SSRF Gaps Require Posture B (`ABSENT` → Contract-First Additive Hardening + External FastMCP Adapter):** `GET /.well-known/agent-discovery.json` (`backend/server/agent_discovery.py#L26-L55`) declares `"auth": "none", "governance": "none"`. Unauthenticated `WS /ws` forwards client-supplied `mcp_configs` stdio commands (`server_utils.py#L432-L435` → `mcp/client.py#L95-L109`) inside a `user: root` container (`docker-compose.yml#L27`) while `MCP_ALLOWED_ROOT_PATHS` (`default.py#L47`) is unenforced dead config; HTTP `30x` redirects bypass `validate_url()` (`beautiful_soup.py#L84`, `online_document.py#L58`); and no hard per-task USD budget cap exists. We recommend **Option B: Contract-First Additive Hardening (~365 LOC across 4 additive changes) + External FastMCP/Qdrant/Redis Adapter (~220 LOC in `shared/integrations/`)**.

---

## 5×5 Integration Readiness Matrix

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Cancellable) | Monitoring (Events & State) | Reporting (Citations, Costs & Audit) |
|---|---|---|---|---|---|
| **FastAPI HTTP REST API** (`backend/server/app.py`, `agent_discovery.py`) | **1 – Partial**<br>`auth: "none"`, `POST /report/` requires `repo_name`/`branch_name` & drops `source_urls`/`query_domains` (`app.py#L53-L61,L340-L346`), `/api/multi_agents` hardcoded. | **1 – Partial**<br>`BackgroundTasks` (`app.py#L377-L380`) bypasses `ReportStore` (`0` upserts) and exposes no job status/error route. | **1 – Partial**<br>No `Idempotency-Key`, no HTTP cancel route, and shared mutable `DOC_PATH` (`./my-docs`) across uploads. | **1 – Partial**<br>No `GET /health` or SSE status feed; raw `outputs/task_*.json` static files only. | **1 – Partial**<br>`/api/reports` & `/api/reports/{id}/chat` work (`app.py#L183-L330`), but `/report/` never populates `ReportStore`. |
| **WebSocket Streaming Protocol** (`WS /ws`, `websocket_manager.py`, `server_utils.py`) | **1 – Partial**<br>`"start " + JSON` (`server_utils.py#L134-L187`) supports full params, but zero auth + client `mcp_configs` stdio RCE (`mcp/client.py#L95`). | **2 – Ready**<br>Per-socket `sender_tasks` queue (`websocket_manager.py#L53-L61`) ending with `{pdf, docx, md, json}` paths. | **2 – Ready**<br>1-task-per-socket lock, live `human_feedback` queue (`server_utils.py#L346`), and disconnect task cancellation (`server_utils.py#L419`). | **2 – Ready**<br>Real-time typed `logs` frames + persisted `CustomLogsHandler` JSON event log (`server_utils.py#L41-L88`). | **2 – Ready**<br>Streams cited Markdown, cost summary, and PDF/DOCX/MD/JSON artifact paths (`server_utils.py#L264-L273`). |
| **Python Async SDK, CLI & Multi-Agent Harnesses** (`GPTResearcher`, `cli.py`, `multi_agents/`, `deep_agents/`) | **3 – Extensible**<br>Full typed params (`agent.py#L55-L87`), 28 LLMs (incl. `ollama`), and 21+ entry-point retrievers (`actions/retriever.py#L140`). | **2 – Ready**<br>Native async coroutines (`conduct_research`, `write_report`, `quick_search`) + `on_progress` callback (`deep_research.py#L246`). | **2 – Ready**<br>`asyncio.Task.cancel()`, `visited_urls` dedupe, LangChain `VectorStoreWrapper` (`vector_store.py#L10`), bounded LangGraph loops. | **3 – Extensible**<br>Failure-isolated `ResearchObserver` (9 lifecycle events, `observability.py#L16-L37`) + LangSmith + Monocle OTel. | **3 – Extensible**<br>Cited MD/PDF/DOCX, `get_source_urls()`, `get_costs()`, `get_step_costs()` (`agent.py#L755-L786`), CLI YAML frontmatter. |
| **MCP Surfaces (Outbound Client vs. Inbound Server)** (`gpt_researcher/mcp/*`, `mcp-server/README.md`) | **1 – Partial**<br>Inbound MCP server = **`0 – Absent`** in-repo (`mcp-server/README.md#L3`); outbound `MCPRetriever` client = **`2 – Ready`**. | **0 – Absent**<br>No in-repo inbound MCP tools for CoS task handoff (`0` hits for `FastMCP\|mcp\.server`). | **1 – Partial**<br>Outbound 2-stage LLM tool selection + `fast`/`deep` cache (`skills/researcher.py#L45`); no inbound MCP workflows. | **1 – Partial**<br>Outbound `mcp_init` WS logs only (`websocket_manager.py#L127`); zero inbound MCP subscriptions. | **1 – Partial**<br>Normalizes outbound MCP tool results to `mcp://` citations (`mcp/research.py#L173`); no inbound MCP read tools. |
| **Webhooks & Event Bus** *(Negative Audit)* | **0 – Absent**<br>`0` inbound command webhooks or Redis consumers. | **0 – Absent**<br>`0` hits for `redis\|celery\|temporal\|dramatiq`. | **0 – Absent**<br>No transactional outbox or Redis pub/sub (`0` code hits). | **0 – Absent**<br>Emits zero Redis events or outbound status webhooks (`0` code hits). | **0 – Absent**<br>Writes local `outputs/` files only; zero completion webhooks (`0` code hits). |

---

## Key Registers & Findings

### Top Verified Gaps (`FACT`)
- **`GAP-01` (Drifted `POST /report/` Contract & Orphaned Background Jobs):** `ResearchRequest` (`backend/server/app.py#L53-L61`) mandates `repo_name`/`branch_name` and omits `source_urls`/`query_domains` (`app.py#L340-L346`); background `write_report()` never upserts into `ReportStore` (`0` calls) and exposes no job-status or cancellation endpoint, while `POST /api/multi_agents` (`server_utils.py#L329`) runs a hardcoded demo query.
- **`GAP-02` (Zero Inbound Auth, Governance, or Multi-Tenancy):** `backend/server/agent_discovery.py#L26-L55` advertises `"auth": "none", "governance": "none"` across all HTTP/WS routes (`0` hits for FastAPI auth guards or `tenant_id`/`org_id`).
- **`GAP-03` (Absent In-Repo Inbound MCP Server):** `mcp-server/README.md#L3` redirects to external `assafelovic/gptr-mcp` (`0` hits for `FastMCP|mcp\.server`), and `.mcp.json#L4-L7` calls `uvx gpt-researcher` without a `[project.scripts]` entry in `pyproject.toml`.
- **`GAP-04` (No `GET /health`, Redis Event Bus, Outbound Webhooks, or Cron Scheduler):** `0` code hits for `redis|celery|temporal` or `apscheduler|aiocron|crontab`; continuous scheduling is delegated by design to `compete` and `chief-of-staff/`.
- **`GAP-05` (Disconnected `PostgreSQL + Qdrant` Shared Intelligence & Global `DOC_PATH`):** `0` hits for `qdrant`; uploads share one mutable `./my-docs` folder (`server_utils.py#L303-L312`), though `VectorStoreWrapper` (`gpt_researcher/vector_store/vector_store.py#L10-L65`) makes external `QdrantVectorStore` injection trivial.
- **`GAP-06` & `GAP-07` (Unwired `multi_agents` Cost Callback, No USD Cap & Blocking `HumanAgent`):** `multi_agents/agents/utils/llms.py#L30` comments out `# cost_callback=cost_callback`, no `MAX_RESEARCH_COST_USD` guard exists, and `HumanAgent.review_plan` (`multi_agents/agents/human.py#L32,L46`) blocks without timeout on `queue.get()` / `input()`.

### Top Risks & Mitigations
- **`RSK-01` (Unauthenticated WebSocket `mcp_configs` RCE as `root` — Critical):** `/ws` passes client-supplied `mcp_configs` (`command`, `args`, `env`) straight to `MultiServerMCPClient` (`server_utils.py#L432-L435` → `gpt_researcher/mcp/client.py#L95-L109`) while `MCP_ALLOWED_ROOT_PATHS` (`default.py#L47`) is unenforced (`0` code uses) and `docker-compose.yml#L27` sets `user: root`. *Mitigation:* Enforce `X-GPTR-API-Key`, reject client-supplied `mcp_configs` (`ALLOW_CLIENT_MCP_CONFIGS=false`), and run container as non-root (`MP-01`).
- **`RSK-02` (Open-Web Indirect Prompt Injection & Lethal Trifecta — High):** Untrusted scraped webpages/tweets flow into planner, `ReportGenerator`, `ChatAgentWithMemory`, and `MCPResearchSkill` (`llm.bind_tools` at `mcp/research.py#L66`). *Mitigation:* Bind strictly read-only MCP tools, wrap scraped chunks in `<untrusted_source>` XML spotlighting tags (`MP-04`), tag Qdrant records `taint: "untrusted_external_web"`, and enforce CoS HITL gates before external actions.
- **`RSK-03` (SSRF via HTTP `30x` Redirects, MCP `connection_url` & `--no-sandbox` Chrome — High):** `BeautifulSoupScraper._fetch()` (`beautiful_soup.py#L84`) and `OnlineDocumentLoader` (`online_document.py#L58`) follow `30x` redirects without re-running `validate_url()`, and `MCPClientManager` (`mcp/client.py#L69-L84`) never validates `connection_url`. *Mitigation:* Validate every redirect `Location` hop and MCP URL via `validate_url()`, keep `ALLOW_PRIVATE_URLS=false`, and restrict container egress (`MP-01`).
- **`RSK-04` (Runaway Recursive `deep` / `multi_agents` Cost Burn — High):** Tree recursion (`breadth × depth`) + 10-attempt LLM retries (`gpt_researcher/utils/llm.py#L120`) + reasoning-token overhead can spike API spend. *Mitigation:* Enable `multi_agents` cost tracking, enforce `MAX_RESEARCH_COST_USD` in `add_costs()`, clamp depth/breadth, and route `FAST_LLM` to local Ollama (`MP-02`).
- **`RSK-05` & `RSK-06` (Unauthenticated Upload Overwrites & Headless HITL Deadlocks — Medium-High):** `tests/test_security_fix.py#L48-L51` is skipped after `08fd99ba` removed upload helpers, and headless `include_human_feedback=True` hangs forever. *Mitigation:* Restore upload size/MIME/path guards with per-run `doc_path` (`MP-01`, `MP-02`) and enforce `include_human_feedback=False` / `HITL_TIMEOUT_SEC` (`MP-03`).

---

## Prioritized Engineering Roadmap

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Security Boundary & Container Hardening (Week 1)"]
        P1_1["MP-01: X-GPTR-API-Key Auth on HTTP & WebSocket /ws"]
        P1_2["MP-01: Disable Client mcp_configs Stdio RCE & Non-Root User"]
        P1_3["MP-01: Redirect-Hop & MCP URL SSRF Validation + Upload Quotas"]
    end

    subgraph Phase2["Phase 2: Unified Async Job API & Cost Circuit Breakers (Week 2)"]
        P2_1["MP-02: POST /api/v1/research/runs + Status/Cancel + GET /health"]
        P2_2["MP-02: ReportStore Job Persistence & multi_agents Cost Attribution"]
        P2_3["MP-02/03/04: MAX_RESEARCH_COST_USD Cap, HITL Timeout & XML Spotlighting"]
    end

    subgraph Phase3["Phase 3: FastMCP Server, Redis Events & Qdrant Brand RAG (Week 3)"]
        P3_1["MP-05: FastMCP Research Adapter in shared/integrations/"]
        P3_2["MP-05: QdrantVectorStore Injection for Hybrid Brand Context"]
        P3_3["MP-05: ResearchObserver -> Redis Events & Tainted Dossier Indexing"]
    end

    subgraph Phase4["Phase 4: Multi-Agent Research Federation with Compete (Week 4)"]
        P4_1["CoS Escalates Compete sig >= 4 Signals to GPTR Deep Dives"]
        P4_2["Federate OpenGMB Reviews + GPTR Public Forum/X Pain Points"]
        P4_3["HITL-Gated Weekly CEO Brief ('What Changed & What To Do')"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

1. **Phase 1: Security Boundary & Container Hardening (Week 1)**
   - **Goal:** Eliminate RCE, redirect-SSRF, and unauthenticated file-mutation vectors before attaching `gpt-researcher` to `business-os/docker-compose.yml`.
   - **Steps:** Add `X-GPTR-API-Key` guard on HTTP routes and `/ws`; reject client-supplied `mcp_configs` (`ALLOW_CLIENT_MCP_CONFIGS=false`); validate `30x` redirect hops and remote MCP `connection_url` through `validate_url()`; enforce upload size/extension limits; drop `user: root` in `docker-compose.yml`.
   - **Verification:** `pytest` asserts `401`/`403` on unauthenticated calls, blocks `mcp_configs` stdio commands, blocks `302 -> http://169.254.169.254/` redirects, and passes offline CI across Python 3.12+.
2. **Phase 2: Unified Async Research Job API & Cost Circuit Breakers (Week 2)**
   - **Goal:** Resolve `POST /report/` contract drift (`GAP-01`) and enforce hard token/cost and HITL timeout bounds (`GAP-06`, `GAP-07`).
   - **Steps:** Add typed `POST /api/v1/research/runs`, `GET /api/v1/research/runs/{id}`, `POST /api/v1/research/runs/{id}/cancel`, and `GET /health` backed by `ReportStore` and per-run `doc_path`; enable `cost_callback` in `multi_agents/agents/utils/llms.py#L30` + `MAX_RESEARCH_COST_USD` cap; add `HITL_TIMEOUT_SEC` in `HumanAgent` and `<untrusted_source>` XML spotlighting.
   - **Verification:** `TestClient` tests verify async `queued` → `running` → `completed` transitions, `GET /api/reports/{id}` retrieval, task cancellation, and deterministic budget-cap termination.
3. **Phase 3: FastMCP Wrapper, Redis Telemetry & Shared Intelligence RAG (Week 3)**
   - **Goal:** Expose `gpt-researcher` on the Business OS MCP tool plane, Redis event bus, and `PostgreSQL + Qdrant` knowledge layer with zero core engine rewrites.
   - **Steps:** Build `business-os/shared/integrations/research_gptr_adapter.py` (`MP-05`) providing FastMCP tools (`research_quick_search`, `research_deep_dive`, `research_hybrid_brief`, `research_get_report`, `research_chat_followup`), injecting `QdrantVectorStore` into `GPTResearcher(vector_store=...)`, streaming `ResearchObserver` events to Redis (`research.gptr.*`), and indexing cited dossiers into `PostgreSQL + Qdrant` with `taint: "untrusted_external_web"`.
   - **Verification:** Contract tests confirm FastMCP tool execution, Redis JSON event schemas, and Qdrant brand-context retrieval + taint-filtered indexing.
4. **Phase 4: Symmetric `Compete` ↔ `CoS` ↔ `GPT-Researcher` Federation (Week 4)**
   - **Goal:** Deliver all four `Agents info.md` Research Agent capabilities (`C1`–`C4`) under `chief-of-staff/` orchestration.
   - **Steps:** Configure CoS LangGraph supervisor to route `compete` `weighted_significance >= 4` Redis signals into `gpt-researcher` causal deep-dives (`source_urls=[signal.page_url]`, `complement_source_urls=True`, `report_source="hybrid"`), combine `reputation/OpenGMB` first-party review themes with `gpt-researcher` public forum/X pain-point sweeps, and publish HITL-gated weekly CEO briefs.
   - **Verification:** End-to-end federated test validating `compete` high-significance alert → `gpt-researcher` cited dossier → CoS CEO brief strategic recommendation.

---

## Deliverables & Certified Artifacts

All certified technical review artifacts reside outside the target repository under `MD Docs/agents/research/gpt-researcher/`:

| Artifact File | Contents & Verification Highlights |
|---|---|
| [`cos-research-gpt-researcher-rnd-execution-prompt.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-rnd-execution-prompt.md) | Self-contained R&D Execution Prompt (Sections `0`–`8` + `Appendix A`) tailored to `gpt-researcher` and symmetric `compete` capability arbitration. |
| [`review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/review-report.md) | **Master R&D Report** synthesizing 7-element mapping, interface & security audit, `5×5` matrix, registers, ranked modification points, and Mermaid roadmap. |
| [`source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/source-comprehension.md) | Verbatim extraction of 7 elements, symmetric 4-capability decomposition (`compete` vs. `gpt-researcher` vs. `OpenGMB`), federated bridge flow, glossary, and 5 `OPEN` items. |
| [`research-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/research-architecture-mapping.md) | 7-element mapping table, element-by-element realization narratives, and explicit `Compete` vs. `GPT-Researcher` capability ownership statement. |
| [`project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/project-inspection.md) | Exhaustive `FACT` harvest citing 45+ repo files: all 12 `.claude/references/` cross-checks, 5 doc-vs-code drifts, 17 FastAPI/WS surfaces, 21 retrievers, LangGraph/AG2/`deepagents`, UIs, CI, and 10 negative grep proofs. |
| [`integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/integration-assessment.md) | Complete `5×5` CoS integration readiness matrix across all 25 channel × lens cells, deep-dive evaluations, and top-5 CoS feasibility drivers. |
| [`gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/gap-risk-dependency-analysis.md) | 8 verified Gaps (`GAP-01..08`), 8 Risks (`RSK-01..08` with code-grounded mitigations), 8 runtime/target dependencies, and 6 ranked modification points (`MP-01..06`). |
| [`worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/worklog.md) | ReAct execution cycles `0`–`5`, 3 executed Phase 6 adversarial refutation tests, 10-claim `FACT` spot-check, evidence ledger, and `A1`–`A8` checklist. |
