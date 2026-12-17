# Phase 3: Current-Project Inspection Plan (FACT Harvest)

**Review Target:** `business-os/agents/research/gpt-researcher` (`assafelovic/gpt-researcher`)  
**Inspection Scope:** Root manifests, all 12 `.claude/references/*.md` developer guides, `docs/docs/` architecture manuals (excluding cloud-deployment-only guides), `gpt_researcher/` core SDK, `backend/` FastAPI & WebSocket server, `multi_agents/` (LangGraph & AG2), `deep_agents/`, `mcp-server/`, `frontend/`, `.github/workflows/`, and `tests/`.

---

## 1. Self-Description, Structure & Runtime Topology

### 1.1 Repository Layout & Subsystem Inventory (`FACT`)
`gpt-researcher` is a polyglot Python 3.12+ and TypeScript/Next.js 14 repository organized into seven primary functional subsystems (`FACT`):

| Subsystem Path | Runtime Role | Key Entrypoints & Technologies |
|---|---|---|
| `gpt_researcher/` | Publishable PyPI async research SDK (`gpt-researcher` v0.17.0 in `pyproject.toml#L16-L17`; upstream release line v3.8.x) | `gpt_researcher/agent.py` (`GPTResearcher`), 7 skills (`gpt_researcher/skills/`), 5-mode context filter (`gpt_researcher/context/`), 21 retrievers (`gpt_researcher/retrievers/`), 8 scrapers (`gpt_researcher/scraper/`), 28 LLM providers (`gpt_researcher/llm_provider/`), 22 embedding providers (`gpt_researcher/memory/embeddings.py`), outbound MCP client (`gpt_researcher/mcp/`), `VectorStoreWrapper` (`gpt_researcher/vector_store/vector_store.py`). |
| `backend/` | FastAPI HTTP REST + WebSocket streaming API, report export (PDF/DOCX/MD), chat-with-report agent, and local JSON `ReportStore` | `main.py#L31-L37` / `backend/server/app.py#L97` (`FastAPI`), `backend/server/websocket_manager.py`, `backend/server/server_utils.py`, `backend/server/report_store.py`, `backend/server/agent_discovery.py`, `backend/chat/chat.py` (`ChatAgentWithMemory`), `backend/report_type/{basic_report,detailed_report,deep_research}/`. |
| `multi_agents/` | Two multi-agent editorial report frameworks: **LangGraph** (default) and **AG2 / AutoGen** (optional fallback) | `langgraph.json#L6-L8` (`./multi_agents/agent.py:graph`), `multi_agents/main.py#L69-L80` (`run_research_task`), `multi_agents/agents/orchestrator.py` (`ChiefEditorAgent` + 9 specialized agent classes), `multi_agents/ag2/agents/orchestrator.py`. |
| `deep_agents/` | LangChain `deepagents` harness wrapping `GPTResearcher` `quick_search` & `deep_research` tools over `FilesystemBackend`, plus DeepResearch Bench harness | `deep_agents/agent.py#L63-L89` (`build_agent`), `deep_agents/tools.py`, `deep_agents/main.py`, `deep_agents/BENCHMARK.md` (+89% verified FACT citations: `35.2` vs `18.6` raw search). |
| `cli.py` | Standalone non-interactive CLI generating YAML-frontmatter Markdown + WeasyPrint PDF + `python-docx` Word reports in `outputs/` | `cli.py#L31-L362` (`python cli.py "<query>" --report_type ... --report_source ... --query_domains ...`). |
| `frontend/` | Dual web UIs: (1) classic static HTML/JS/Bootstrap app mounted by FastAPI, and (2) Next.js 14 workspace + NPM React component `gpt-researcher-ui` | `frontend/index.html`, `frontend/scripts.js`; `frontend/nextjs/package.json#L2-L4` (`v0.1.74`), `frontend/nextjs/src/GPTResearcher.tsx`. |
| `mcp-server/` & `.claude/` & `skills/` | Agent skill definitions (`.claude/SKILL.md`, `skills/gpt-researcher/SKILL.md`, `.codex-plugin/plugin.json`), 12 `.claude/references/*.md` developer specs, and external MCP redirect notice | `mcp-server/README.md#L3` (server extracted to `https://github.com/assafelovic/gptr-mcp`), `.mcp.json#L1-L10`. |

### 1.2 Container Topology (`FACT`)
`docker-compose.yml#L1-L86` defines four services:
1. **`gpt-researcher` (`lines 2–31`):** Builds root `Dockerfile` on port `8000:8000`, bind-mounts `./my-docs`, `./outputs`, and `./logs` (`:rw`), and **runs as `user: root` (`docker-compose.yml#L27`)**.
2. **`gptr-nextjs` (`lines 32–52`):** Builds `frontend/nextjs/Dockerfile.dev` on port `3000:3000`, mounting `./outputs:/app/outputs`.
3. **`gpt-researcher-tests` (`lines 53–71`):** Profile `["test"]` running pytest over report-types and vector-store suites.
4. **`discord-bot` (`lines 73–86`):** Optional profile `["discord"]` running `docs/discord-bot` on port `3001:3000`.
`Dockerfile.fullstack` provides an alternative single-container Nginx + Supervisor build bundling FastAPI and Next.js.

### 1.3 Documentation Cross-Verification Audit (`.claude/references/` & `docs/docs/` vs. Code — `FACT`)
All 12 files in `.claude/references/` (`architecture.md`, `api-reference.md`, `components.md`, `config-reference.md`, `deep-research.md`, `flows.md`, `mcp.md`, `multi-agents.md`, `prompts.md`, `retrievers.md`, `adding-features.md`, `advanced-patterns.md`) and `docs/docs/` manuals were cross-checked against source code, revealing **five material doc-vs-code discrepancies**:
1. **`POST /report/` Schema Drift (`.claude/references/api-reference.md#L17-L29` vs. `backend/server/app.py#L53-L61,L335-L349`):** `api-reference.md` documents `source_urls` and `query_domains` in the JSON body and omits `repo_name`/`branch_name`. In actual code, `ResearchRequest` **mandates** `repo_name: str` and `branch_name: str` (causing HTTP `422` if omitted) and **silently drops** `source_urls`, `document_urls`, and `query_domains` (`write_report()` hardcodes `source_urls=[]`, `document_urls=[]`, `query_domains=[]`).
2. **Environment-Mutation Fix vs. Stale Reference (`.claude/references/flows.md#L39-L43` vs. `backend/server/websocket_manager.py#L121-L125` & `gpt_researcher/agent.py#L301-L327`):** `flows.md` claims `run_agent` mutates `os.environ["RETRIEVER"]` when MCP is enabled; actual code explicitly fixed issue `#1676` to mutate instance-scoped `self.cfg.retrievers` so concurrent sessions do not pollute global `os.environ`.
3. **LangGraph Node Topology Drift (`.claude/references/multi-agents.md#L19-L45` vs. `multi_agents/agents/orchestrator.py#L54-L106`):** Reference docs omit `FactCheckerAgent` (`fact_checker` node) and `VisualizerAgent` (`visualizer` node), which are wired into the live 8-node outer LangGraph state machine (`browser` → `planner` → `human` → `researcher` [nested `Reviewer`/`Reviser` subgraph] → `writer` → `fact_checker` → `visualizer` → `publisher`).
4. **Config Default Drift (`.claude/references/config-reference.md#L28-L32,L88-L90,L109` vs. `gpt_researcher/config/variables/default.py#L8-L43`):** `config-reference.md` lists `gpt-4o-mini`/`gpt-4o`/`o3-mini`, `TOTAL_WORDS=1000`, `CURATE_SOURCES=true`, and `DEEP_RESEARCH_BREADTH=4`. Actual `DEFAULT_CONFIG` sets `FAST_LLM="openai:gpt-5.4-mini"`, `SMART_LLM="openai:gpt-6-sol"`, `STRATEGIC_LLM="openai:gpt-5.4"`, `TOTAL_WORDS=1200`, `CURATE_SOURCES=False`, and `DEEP_RESEARCH_BREADTH=3`.
5. **Unimplemented v4.x RFC Proposals (`docs/docs/proposals/`):** `adaptive-deep-research.md` (`gpt_researcher/skills/adaptive_deep_research.py` does not exist) and `social-media-data-acquisition.md` (Apify/Bright Data connectors do not exist) are design RFCs (`状态: 提案`), not shipped code.

---

## 2. Interfaces & Contracts Inventory

### 2.1 FastAPI HTTP REST & Static Mounts (`backend/server/app.py` — `FACT`)

| Method & Path | Handler & File Citation | Auth Guard | Request Contract | Response / Persistence Behavior |
|---|---|---|---|---|
| `GET /` | `serve_frontend` (`backend/server/app.py#L147-L160`) | None | None | Serves `frontend/index.html` (`HTMLResponse`). |
| `GET /.well-known/agent-discovery.json` | `agent_discovery` (`backend/server/app.py#L162-L172`, `backend/server/agent_discovery.py#L12-L68`) | None (`CORS: *`) | HTTP `Host` + `AGENT_DISCOVERY_CONTACT` env | Agent Discovery Protocol v0.1 JSON advertising `research`, `reports`, `chat`, and `research_stream` with `"auth": "none", "governance": "none"`. |
| `POST /report/` | `generate_report` → `write_report` (`backend/server/app.py#L53-L61,L335-L384`) | None | `ResearchRequest`: `task`, `report_type`, `report_source`, `tone`, `headers`, **`repo_name` (req)**, **`branch_name` (req)**, `generate_in_background: bool = True` | If `generate_in_background=True` (default): queues `BackgroundTasks`, returns `{"message": ..., "research_id": "task_<ts>_<md5>"}` — **never updates `ReportStore`**, writes only `outputs/{id}.docx` & `.pdf`, and provides no job status endpoint. If `False`: blocks synchronously and returns `{research_id, research_information, report, docx_path, pdf_path}` (returns empty `"report": ""` when `report_type == "multi_agents"` at `app.py#L369`). |
| `GET /report/{research_id}` | `read_report` (`backend/server/app.py#L174-L179`) | None | Path param `research_id` | Returns `FileResponse("outputs/{research_id}.docx")` or HTTP `200` `{"message": "Report not found."}` (not HTTP `404`!). |
| `GET /api/reports` | `get_all_reports` (`backend/server/app.py#L183-L187`) | None | Optional query `report_ids` (CSV) | Reads `ReportStore` (`data/reports.json`), returns `{"reports": [...]}`. |
| `GET /api/reports/{research_id}` | `get_report_by_id` (`backend/server/app.py#L190-L195`) | None | Path param `research_id` | Returns `{"report": {...}}` from `ReportStore` or HTTP `404`. |
| `POST /api/reports` | `create_or_update_report` (`backend/server/app.py#L198-L226`) | None | Raw JSON `{id, question, answer, orderedData, chatMessages, timestamp, brief?}` | Upserts record into `data/reports.json` (`backend/server/report_store.py#L44-L48`). |
| `PUT /api/reports/{research_id}` | `update_report` (`backend/server/app.py#L229-L246`) | None | Path param + partial JSON | Merges fields into existing `ReportStore` record or HTTP `404`. |
| `DELETE /api/reports/{research_id}` | `delete_report` (`backend/server/app.py#L249-L254`) | None | Path param `research_id` | Deletes record from `data/reports.json` or HTTP `404`. |
| `GET /api/reports/{research_id}/chat` | `get_report_chat` (`backend/server/app.py#L257-L262`) | None | Path param `research_id` | Returns `{"chatMessages": [...]}` from `ReportStore`. |
| `POST /api/reports/{research_id}/chat` | `research_report_chat` (`backend/server/app.py#L265-L330`) | None | `{messages}` or `{role, content}` | Runs `ChatAgentWithMemory` (`backend/chat/chat.py#L55-L276`) with `select_context` + optional Tavily `quick_search` tool, persists chat turn to `ReportStore`. |
| `POST /api/chat` | `chat` (`backend/server/app.py#L64-L69,L423-L465`) | None | `ChatRequest`: `{report: str, messages: list}` | Stateless report Q&A via `ChatAgentWithMemory`; returns `{"response": ...}` (or HTTP `200` `{"error": ...}` on exception). |
| `POST /api/multi_agents` | `run_multi_agents` (`backend/server/app.py#L395-L397`, `server_utils.py#L326-L332`) | None | None (ignores request body!) | Demo stub: picks `manager.active_connections[0]` and runs hardcoded query `"Is AI in a hype cycle?"`, or returns `400` if no WebSocket is connected. |
| `GET /files/` | `list_files` (`backend/server/app.py#L386-L392`) | None | None | Lists filenames in shared `DOC_PATH` (`./my-docs`). |
| `POST /upload/` | `upload_file` (`backend/server/app.py#L400-L402`, `server_utils.py#L303-L312`) | None | `multipart/form-data` `file` | Writes `os.path.basename(file.filename)` to `DOC_PATH` (no size/extension check, overwrites collisions) and runs `DocumentLoader(DOC_PATH).load()` across the **entire folder** on every upload. |
| `DELETE /files/{filename}` | `delete_file` (`backend/server/app.py#L405-L407`, `server_utils.py#L315-L324`) | None | Path param `filename` | Deletes `os.path.join(DOC_PATH, os.path.basename(filename))`. |
| Static `/outputs`, `/site`, `/static` | `app.mount(...)` (`backend/server/app.py#L75,L129-L130`) | None | HTTP `GET` | Exposes all generated `.md`/`.pdf`/`.docx`/`.json` execution logs and images under `outputs/` publicly without auth. |

*Note: FastAPI automatically serves OpenAPI 3.1 schema at `GET /openapi.json` and Swagger UI at `GET /docs`, though several endpoints (`POST /api/reports`, `PUT /api/reports/{id}`, `POST /api/reports/{id}/chat`) parse raw `await request.json()` instead of typed Pydantic models.*

### 2.2 WebSocket Streaming Protocol (`WS /ws` — `FACT`)
`backend/server/app.py#L410-L421`, `backend/server/websocket_manager.py#L21-L183`, and `backend/server/server_utils.py#L134-L263,L342-L436` implement the primary interactive/streaming transport:
- **Inbound Text Commands:**
  1. `"ping"` → replies `"pong"` (`server_utils.py#L373-L374`).
  2. `"start " + JSON` (`server_utils.py#L134-L187,L422-L436`): Accepts `{task, report_type, source_urls, document_urls, tone, headers, report_source, query_domains, mcp_enabled, mcp_strategy, mcp_configs, max_search_results}` — **supporting all parameters that REST `POST /report/` drops!** Spawns a background `asyncio.Task` (`running_task`), writes structured event telemetry to `outputs/task_<ts>_<md5>.json` via `CustomLogsHandler` (`server_utils.py#L41-L88`), streams JSON frames (`type: "logs" | "report" | "human_feedback" | "path" | "error"`), exports PDF/DOCX/MD files, and emits `{"type": "path", "output": {"pdf", "docx", "md", "json"}}`.
  3. `{"type": "human_feedback", "content": "..."}` while `running_task` is active (`server_utils.py#L335-L339,L375-L376`): Enqueues plan feedback onto `websocket.state.human_feedback` (`asyncio.Queue`) consumed by `multi_agents/agents/human.py#L31-L36`. *(Conversely, top-level `"human_feedback ..."` when idle invokes `handle_human_feedback` at `server_utils.py#L189-L193`, which is an unimplemented `# TODO` stub that only `print()`s!)*
  4. `"chat " + JSON` (`server_utils.py#L195-L262`): Runs `ChatAgentWithMemory` over WebSocket.
- **Concurrency & Cancellation Semantics:** One WebSocket connection allows **at most one active `running_task`** (`server_utils.py#L377-L388` rejects concurrent commands with `"Task already running. Please wait."`). Closing the WebSocket cancels `running_task` (`finally: running_task.cancel()` at `server_utils.py#L418-L420`).

### 2.3 Python SDK, CLI & MCP Surfaces (`FACT`)
- **Python Async SDK (`gpt_researcher/agent.py`):** `GPTResearcher` is the cleanest, full-featured programmatic contract: supports `conduct_research(on_progress=...)`, `write_report(custom_prompt=...)`, `quick_search(query, query_domains=..., aggregated_summary=..., all_retrievers=...)` (`agent.py#L541-L593`), `vector_store` injection (`agent.py#L159`), `mcp_configs` (`agent.py#L178-L180`), `research_observer` (`agent.py#L174,L349-L351`), `get_source_urls()`, `get_research_sources()`, `get_costs()`, and `get_step_costs()`.
- **Multi-Agent Python Entrypoints:** `multi_agents.main.run_research_task(query, websocket, stream_output, tone, headers)` (`multi_agents/main.py#L69-L80`) and `langgraph.json` (`./multi_agents/agent.py:graph`) for LangGraph Server/Studio deployment; `deep_agents.agent.build_agent(task, run_dir)` (`deep_agents/agent.py#L63-L89`).
- **CLI (`cli.py#L31-L362`):** Supports `query`, `--report_type` (all 7 `ReportType` enum values), `--tone` (15 tones), `--query_domains`, `--report_source`, `--encoding`, `--no-pdf`, `--no-docx`. Generates an LLM filename title and prepends rich **YAML frontmatter** (`task_id`, `title`, `query`, `report_type`, `report_source`, `tone`, `query_domains`, `created_at`, `sources_count`, `total_cost_usd` at `cli.py#L209-L245`). *(Note: `pyproject.toml` defines no `[project.scripts]` console script, so CLI is invoked via `python cli.py`.)*
- **MCP Surfaces (Outbound Client `EXISTS` vs. Inbound Server `ABSENT` in-repo):**
  - **Outbound MCP Client (`gpt_researcher/mcp/`):** `MCPClientManager` (`client.py#L20-L192`) wraps `langchain_mcp_adapters.client.MultiServerMCPClient` across `stdio`, `websocket`, and `streamable_http` transports; `MCPToolSelector` (`gpt_researcher/mcp/tool_selector.py`) uses an LLM to pick the top 3 relevant tools; `MCPResearchSkill` (`gpt_researcher/mcp/research.py#L34-L157`) binds those tools (`llm.bind_tools`) and normalizes tool outputs into `{title, href: "mcp://...", body}` records under `mcp_strategy` (`"fast"` cached once vs `"deep"` per sub-query vs `"disabled"`).
  - **Inbound MCP Server (`mcp-server/README.md#L3`):** Extracted out of this repo to `https://github.com/assafelovic/gptr-mcp` (`deep_research`, `quick_search`, `write_report`, `get_research_sources`, `get_research_context`). `.mcp.json#L3-L8` references `"command": "uvx", "args": ["gpt-researcher"]`, which fails against this checkout because `pyproject.toml` has no `[project.scripts]` entrypoint.

---

## 3. Boundaries, Authentication, Authorization & Multi-Tenancy

### 3.1 Principal Identity, Auth & Tenancy Matrix (`FACT`)

| Surface / Resource | Authentication | Authorization / Scopes | Tenant / Session Isolation | Code Evidence |
|---|---|---|---|---|
| All FastAPI HTTP Routes (`/report/`, `/api/reports*`, `/api/chat`, `/api/multi_agents`) | **None** | **None** | Global shared `data/reports.json` & `outputs/` directory | `backend/server/agent_discovery.py#L26-L47` (`"auth": "none", "governance": "none"`); `backend/server/app.py#L135,L183-L465`. |
| WebSocket `/ws` (`start`, `chat`, `human_feedback`) | **None** | **None** (even allows arbitrary `mcp_configs` subprocess spawning!) | Per-socket `asyncio.Queue` & `running_task`, but writes to shared `outputs/` | `backend/server/app.py#L410-L421`; `backend/server/server_utils.py#L134-L186,L432-L435`. |
| Local Document Corpus (`/files/`, `/upload/`, `/files/{filename}`) | **None** | **None** | Single global `DOC_PATH` (`./my-docs`); any caller can read/overwrite/delete any uploaded doc | `backend/server/app.py#L138,L386-L408`; `backend/server/server_utils.py#L303-L324`. |
| Per-Request Upstream API Keys (`headers` dict) | Caller-supplied dictionary | Overrides retriever/API keys per `GPTResearcher` instance | Isolated per `GPTResearcher` instance (`agent.py#L169,L305-L325`); warning: `server_utils.update_environment_variables` (`server_utils.py#L298-L300`) mutates global `os.environ` if called | `gpt_researcher/agent.py#L169,L305-L309`; `backend/server/server_utils.py#L298-L300`. |

### 3.2 Security & SSRF Boundary Audit (`FACT`)
1. **Unauthenticated WebSocket `mcp_configs` RCE + Root Container (`CRITICAL`):** `handle_start_command` (`backend/server/server_utils.py#L135-L181`) extracts `mcp_enabled` and `mcp_configs` from unauthenticated `/ws` frames and passes them to `MCPClientManager.convert_configs_to_langchain_format()` (`gpt_researcher/mcp/client.py#L95-L109`), which forwards `command`, `args`, and `env` straight to `MultiServerMCPClient` stdio execution with zero allowlist. Even though `DEFAULT_CONFIG` defines `"MCP_ALLOWED_ROOT_PATHS": []` (`gpt_researcher/config/variables/default.py#L47`), negative `grep` proved it is **never read or enforced anywhere in code**, and `docker-compose.yml#L27` runs the backend container as `user: root`.
2. **SSRF Pre-Fetch Guard vs. Redirect / DNS-Rebinding / Browser Gaps (`HIGH`):** `validate_url()` (`gpt_researcher/utils/url_security.py#L60-L116`) rejects non-`http(s)` schemes and private/loopback/link-local/cloud-metadata IPs at `scraper.py#L238` and `online_document.py#L49`. However:
   - `BeautifulSoupScraper._fetch()` (`gpt_researcher/scraper/beautiful_soup/beautiful_soup.py#L84`) uses `self.session.get(self.link, timeout=10)` (`allow_redirects=True` default) without validating `30x` redirect targets;
   - `OnlineDocumentLoader._download_and_process()` (`gpt_researcher/document/online_document.py#L58`) uses `aiohttp` `session.get(url)` (`allow_redirects=True` default) without redirect validation or response byte caps;
   - `MCPClientManager` (`gpt_researcher/mcp/client.py#L69-L84`) never passes remote `connection_url` (`ws://`, `http://`) through `validate_url()`;
   - `BrowserScraper.setup_driver()` (`gpt_researcher/scraper/browser/browser.py#L119-L124`) launches Chrome on Linux with `--no-sandbox` and `--remote-debugging-port=9222`;
   - `url_security.py#L22-L25` explicitly notes its own DNS-rebinding TOCTOU window between `socket.getaddrinfo()` and the HTTP client's socket connect.
3. **Regressed File-Upload Hardening (`MEDIUM-HIGH`):** `tests/test_security_fix.py#L22-L51` documents that commit `08fd99ba` deleted `secure_filename()` and `validate_file_path()` from `server_utils.py`. While `os.path.basename()` prevents `../` directory escape, `handle_file_upload` lacks file-size limits, extension allowlists, empty/dot filename rejection, and collision renaming.

### 3.3 License Boundary Check (`FACT`)
- Root `LICENSE#L1-L3` and `README.md#L357` license the repository under **Apache License 2.0**, while `pyproject.toml#L20` and `frontend/nextjs/package.json#L102` carry `"MIT"` package metadata (`OPEN-04`). Both licenses are permissive commercial-friendly FOSS licenses with zero AGPL/GPL network-copyleft infection on `chief-of-staff/` or sibling Business OS services.

---

## 4. Internal Orchestrators, Workflows & Agent Internals

1. **Three-Tier LLM Role Routing & Retry/Cost Mechanics (`FACT`):**
   - `Config` (`gpt_researcher/config/config.py#L83-L89`) separates `FAST_LLM` (summarization/titles, default `openai:gpt-5.4-mini`, `6,000` max output tokens), `SMART_LLM` (report synthesis/curation, default `openai:gpt-6-sol`, `12,000` tokens), and `STRATEGIC_LLM` (planning/deep-research/MCP tool binding, default `openai:gpt-5.4`, `8,000` tokens, `reasoning_effort="medium"`).
   - `GenericLLMProvider` (`gpt_researcher/llm_provider/generic/base.py#L19-L48,L159-L250`) supports **28 providers** (including local `ollama`, `vllm_openai`, `litellm`, `openai`, `anthropic`, `google_genai`, `groq`, `deepseek`, `openrouter`) and wraps every call in an idle/response timeout (`LLM_TIMEOUT=300`s default).
   - `create_chat_completion()` (`gpt_researcher/utils/llm.py#L120-L164`) retries failed or empty non-streaming calls **up to 10 times** with capped exponential backoff (`min(2**(attempt-1), 8)`s) and bills every attempt (including prompt-cache discounts for OpenAI `0.5x` and Anthropic `0.1x` read / `1.25x` write) via `calculate_llm_cost()` (`gpt_researcher/utils/costs.py#L273-L325`). *Note: `multi_agents/agents/utils/llms.py#L30` has `# cost_callback=cost_callback` commented out, so LangGraph `multi_agents` node calls do not accumulate into `GPTResearcher.get_costs()`!*
2. **Scraper Quality Gates & Concurrency (`FACT`):**
   - `Scraper` (`gpt_researcher/scraper/scraper.py#L41-L114,L229-L364`) deduplicates URLs, throttles requests through `WorkerPool(max_workers=15, rate_limit_delay=0.0)` (`gpt_researcher/skills/browser.py#L32-L35`), drops responses `< 100` chars or `> 10 MB` (`beautiful_soup.py#L12,L119`), rejects Cloudflare/Anubis/bot-challenge interstitials (`_looks_like_block_page`), rejects 200k+ char punctuation-less word dumps (`_looks_like_word_list`), and auto-detects raw `%PDF-` / `/FlateDecode` binary streams on extensionless URLs to retry transparently with `PyMuPDFScraper` (`_retry_as_pdf`).
3. **Context Filtering (`Jev` → BM25 → Embeddings — `FACT`):**
   - `select_context()` (`gpt_researcher/context/select.py#L53-L101`) passes small corpora (`< 8,000` chars) straight through, otherwise routes `auto` to TypeSafe `JevContextCompressor` (`JEV_MIN_SCORE=1.5`, concurrency `64`) when `TYPESAFE_API_KEY` is set, degrading automatically on any `JevError` or missing key to local pure-Python BM25 (`LexicalContextCompressor`, `KEYWORD_RELATIVE_THRESHOLD=0.5`, top `25` chunks) with zero embedding API dependency.
4. **LangGraph `ChiefEditorAgent` Bounded Loops (`FACT`):**
   - `multi_agents/agents/orchestrator.py#L65-L136` and `multi_agents/agents/editor.py#L131-L165` enforce bounded cyclic edges on all three feedback loops — plan review (`human` ⇄ `planner`, `max_plan_revisions=3` in `multi_agents/task.json#L4`), section draft review (`reviewer` ⇄ `reviser`, `DEFAULT_MAX_DRAFT_REVISIONS`), and whole-report fact verification (`fact_checker` ⇄ `writer`, `DEFAULT_MAX_FACT_CHECK_REVISIONS`) — catching `Max*RevisionsExceededError` to force-accept rather than crashing the graph.

---

## 5. Individual UI Inventory

- **Next.js 14 App (`frontend/nextjs/`):**
  - `app/page.tsx` & `app/(gr)/`: Main multi-pane research cockpit (query bar, report type/source/tone selectors, live streaming research logs & source cards, rendered Markdown report with citations and copy/PDF/DOCX download controls, and follow-up report chat drawer).
  - `components/Settings/`: Client configuration modal (report source `web`/`local`/`hybrid`, tone, retrievers, and MCP server JSON editor).
  - `components/HumanFeedback.tsx#L11-L44`: Renders inline textarea approval card whenever WebSocket emits `{"type": "human_feedback", "content": "request"}` from LangGraph `HumanAgent`.
  - `hooks/useResearchHistory.ts` & `actions/apiActions.ts`: Syncs completed WebSocket runs into FastAPI `POST /api/reports` and loads prior sessions + report chat threads (`/api/reports/{id}/chat`).
  - `src/GPTResearcher.tsx`: Rollup-bundled standalone React widget (`npm run build:lib`).
- **Classic Static UI (`frontend/index.html`, `frontend/scripts.js`):** Lightweight single-page WebSocket client with agent persona avatars (`frontend/static/*Avatar.png`), Showdown Markdown rendering, DOMPurify sanitization (`frontend/vendor/js/purify.min.js`), and file upload/download triggers.

---

## 6. Quality Gates, CI & Test Suite Findings

- **GitHub Actions CI (`.github/workflows/` — `FACT`):**
  1. `tests.yml#L1-L140`: Enforces `GPTR_BLOCK_NETWORK="1"` offline determinism across Python **3.12, 3.13, and 3.14** in three stages: (a) `imports` (walks every submodule in `gpt_researcher` + imports `backend.server.app:app`), (b) `collect` (`pytest tests/ --collect-only` guarding against broken test imports), and (c) `unit` (`pytest tests/ --timeout=60` with WeasyPrint system libs and pre-warmed `tiktoken` caches, deselecting 3 live-API tests).
  2. `llm-costs.yml`: Validates `OPENAI_MODEL_PRICING` and `ANTHROPIC_MODEL_PRICING` tables (`gpt_researcher/utils/costs.py#L31-L70`).
  3. `plugin-quality-gate.yml`: Validates Claude/Codex plugin & skill packaging (`.claude/SKILL.md`, `skills/gpt-researcher/SKILL.md`, `.codex-plugin/plugin.json`).
  4. `docker-build.yml` & `docker-publish.yml`: Container build verification and Docker Hub publishing.
- **Test & Eval Coverage (`tests/` & `evals/` — `FACT`):** Over **120+ `test_*.py` modules** cover SSRF URL validation (`tests/test_url_security.py`), `ReportStore` concurrency (`tests/test_report_store.py`), WebSocket lifecycle (`tests/test_websocket_manager.py`), MCP client/retriever edge cases (`tests/test_mcp_*.py`), LangGraph bounded loops & `None` sentinels (`tests/test_fact_checker_*.py`, `tests/test_plan_review_*.py`, `tests/test_draft_review_*.py`), scraper block-page/PDF recovery (`tests/test_scraper_*.py`), and reproducible benchmarks (`evals/context_filter/`, `evals/hallucination/`, `deep_agents/BENCHMARK.md`). However, **`tests/test_security_fix.py#L48-L51` is module-skipped**, and there are **zero tests enforcing HTTP/WS authentication or `POST /report/` background-to-`ReportStore` roundtrips**.

---

## 7. Verified Absences & Negative Search Audit

All `ABSENT` claims were verified via explicit case-insensitive regex searches (`grep -RInE`) excluding `.git`, `node_modules`, `.next`, `vendor`, `dist`, `build`, `__pycache__`, and `benchmark_results`:

| Audited Capability / Component | Exact Regex Pattern | Directories Searched | Hit Count | Architectural Implication (`FACT`) |
|---|---|---|---|---|
| **Chief of Staff Implementation** | `chief[-_ ]of[-_ ]staff` | `gpt_researcher/`, `backend/`, `multi_agents/`, `deep_agents/` | **`0` hits** | Orchestrated externally by `business-os/chief-of-staff/` (`README.md#L5`). |
| **In-Repo Inbound MCP Server** | `FastMCP\|mcp\.server\|from mcp\.server\|@mcp\.tool` | `gpt_researcher/`, `backend/`, `multi_agents/`, `deep_agents/`, `mcp-server/` | **`0` hits** | Only outbound `MCPRetriever` client exists in-repo; inbound MCP server lives externally at `assafelovic/gptr-mcp` (`mcp-server/README.md#L3`). |
| **Native Qdrant Integration** | `\bqdrant\b` | `gpt_researcher/`, `backend/`, `multi_agents/`, `deep_agents/` | **`0` hits** | Requires passing `langchain_qdrant.QdrantVectorStore` into `VectorStoreWrapper` via external adapter. |
| **Redis / Task Queue / Event Bus** | `\b(redis\|celery\|temporal\|dramatiq\|bullmq\|rabbitmq)\b` | `gpt_researcher/`, `backend/`, `multi_agents/`, `deep_agents/` (excl. `benchmark_results/`) | **`0` hits** | No durable job queue or event bus; async HTTP jobs use in-memory FastAPI `BackgroundTasks`. |
| **Built-In Cron / Scheduler** | `\b(apscheduler\|aiocron\|celery_beat\|crontab)\b\|schedule\.every` | `gpt_researcher/`, `backend/`, `multi_agents/`, `deep_agents/` | **`0` hits** | Purely on-demand engine; relies on `compete` + CoS for scheduled cadences. |
| **Inbound FastAPI Auth Middleware** | `HTTPBearer\|OAuth2PasswordBearer\|APIKeyHeader\|APIKeyQuery\|x-api-key\|jwt\.decode` | `backend/`, `gpt_researcher/` | **`0` hits** | Confirmed `"auth": "none"` across all HTTP/WS surfaces (`agent_discovery.py#L26-L55`). |
| **Multi-Tenant Data Scoping** | `\b(tenant_id\|organization_id\|org_id\|workspace_id)\b` | `backend/`, `gpt_researcher/`, `multi_agents/` | **`0` hits** | Single-tenant shared `data/reports.json`, `outputs/`, and `./my-docs`. |
| **Paid Ad-Library & Review Connectors** | `\b(ad_library\|facebook_ads\|meta_ads\|trustpilot\|capterra\|g2_crowd)\b` | `gpt_researcher/`, `backend/` | **`0` hits** | Relies on general web/X search retrievers or external MCP servers for review/ad research. |
| **`MCP_ALLOWED_ROOT_PATHS` Enforcement** | `mcp_allowed_root_paths\|MCP_ALLOWED_ROOT_PATHS` | `gpt_researcher/`, `backend/` | **`2` decl hits (`0` enforcement)** | Declared in `variables/base.py#L44` and `variables/default.py#L47` only; never enforced. |
| **`AdaptiveDeepResearchSkill` Code** | File read `gpt_researcher/skills/adaptive_deep_research.py` | `gpt_researcher/skills/` | **`0` (File absent)** | `docs/docs/proposals/adaptive-deep-research.md` is an unimplemented v4.x RFC. |
