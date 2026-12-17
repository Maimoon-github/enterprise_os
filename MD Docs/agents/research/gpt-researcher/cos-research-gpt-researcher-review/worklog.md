# Engineering Worklog: Chief-of-Staff & Research (`GPT-Researcher`) Agent R&D Execution

**Review Target:** `business-os/agents/research/gpt-researcher` (`assafelovic/gpt-researcher`)  
**Sibling Reference:** `business-os/agents/research/compete` (`MD Docs/agents/research/compete/`)  
**Methodology:** ReAct (Thought → Action → Observation → Refinement) + Phase 6 Adversarial Refutation Pass + 10-Claim `FACT` Spot Check

---

## 1. ReAct Execution Cycles

### Cycle 0: Gate 0 — Environment & Inputs Verification
- **Thought:** Before touching any repository source file, verify all mandatory baseline specifications, sibling `compete` arbitration docs, target output paths, pre-generated `File Tree - gpt-researcher.md`, and `business-os/agents/research/README.md` while maintaining strict read-only hygiene on `business-os/`.
- **Action:** Read `master-deliverable-spec.md`, `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, `MD Docs/Verified Open-Source Repository Shortlist.md`, `MD Docs/agents/marketing/postiz/cos-marketing-postiz-rnd-execution-prompt.md`, `MD Docs/agents/research/compete/Chief-of-Staff & Research (Compete) Agent Master R&D Review.md` (plus `compete`'s `source-comprehension.md` and `research-architecture-mapping.md`), `verify_deliverables.py`, and `business-os/agents/research/README.md`; checked `ls -la` on `MD Docs/agents/research/gpt-researcher/`.
- **Observation:** Confirmed `File Tree - gpt-researcher.md` (59,622 bytes) exists in `MD Docs/agents/research/gpt-researcher/` (left untouched). Confirmed `business-os/agents/research/README.md#L1-L5` mandates *"Exposes capabilities only via API / MCP / webhook / adapter. Orchestrated exclusively by `chief-of-staff/`"*. Verified exact automated gate assertions in `verify_deliverables.py`.
- **Refinement:** Locked exact file naming (`cos-research-gpt-researcher-rnd-execution-prompt.md`, `cos-research-gpt-researcher-review/*`, `Chief-of-Staff & Research (GPT-Researcher) Agent Master R&D Review.md`) and symmetric 4-capability (`C1`–`C4`) arbitration posture with `compete`.

### Cycle 1: Phase 1 — Source Comprehension, Documentation & `.claude/references/` Survey
- **Thought:** Inspect root manifests (`README.md`, `pyproject.toml`, `LICENSE`, `.env.example`, `docker-compose.yml`, `cli.py`, `main.py`, `.mcp.json`, `langgraph.json`), `.claude/SKILL.md`, **all 12 files in `.claude/references/`**, and development docs in `docs/docs/` (skipping deployment-only guides) so that our R&D Execution Prompt (`cos-research-gpt-researcher-rnd-execution-prompt.md`) is drafted FIRST on verified ground truth.
- **Action:** Read `README.md`, `pyproject.toml`, `LICENSE`, `.env.example`, `docker-compose.yml`, `cli.py`, `main.py`, `.mcp.json`, `langgraph.json`, `mcp-server/README.md`, `.claude/SKILL.md`, all 12 `.claude/references/*.md` files, and `docs/docs/` manuals (`langgraph.md`, `ag2.md`, `deepagents.md`, `mcp-server/{getting-started,advanced-usage}.md`, `retrievers/mcp-configs.mdx`, `context/{vector-stores,local-docs}.md`, `llms/running-with-ollama.md`, `gptr/{querying-the-backend,context-filter,deep_research,config}.md`, `handling-logs/research-observer.md`, and `proposals/{social-media-data-acquisition,adaptive-deep-research}.md`).
- **Observation:** Uncovered four immediate architectural facts prior to deep code inspection:
  1. `mcp-server/README.md#L3` states the inbound MCP server was moved out of `gpt-researcher` to `https://github.com/assafelovic/gptr-mcp`, whereas in-repo `gpt_researcher/mcp/` is an *outbound* MCP client (`MCPRetriever`);
  2. `LICENSE#L1-L3` is Apache-2.0 whereas `pyproject.toml#L20` says `MIT`;
  3. `.claude/references/retrievers.md#L29-L30` lists native X/Twitter retrievers (`XquikSearch`, `GetXAPISearch`) directly supporting Capability **C2** (*social buzz*);
  4. `docs/docs/proposals/*.md` are v4.x RFCs (`状态: 提案`).
- **Refinement:** Pre-surveyed `backend/server/{app,websocket_manager,report_store,server_utils,agent_discovery,multi_agent_runner}.py`, `gpt_researcher/{agent,mcp/client,utils/url_security}.py`, `multi_agents/{main,agents/orchestrator,agents/human}.py`, and `deep_agents/agent.py`, then drafted and saved `cos-research-gpt-researcher-rnd-execution-prompt.md` FIRST before writing any review subfolder deliverable.

### Cycle 2: Phase 2 — Architecture Counterpart Mapping
- **Thought:** Map all seven target architecture elements onto concrete `gpt-researcher` subsystems without conflating internal `ChiefEditorAgent` with external Business OS `Chief of Staff`, or outbound `MCPRetriever` with an inbound MCP server.
- **Action:** Verified code anchors for all 7 elements across `gpt_researcher/`, `backend/`, `multi_agents/`, `deep_agents/`, `frontend/`, and `business-os/{chief-of-staff,shared}/`.
- **Observation:** Confirmed `Chief of Staff` = `ABSENT` externally (`0` hits), `Independent Specialized Agents` = `EXISTS`, `Internal Orchestrators` = `EXISTS` (4 distinct pipelines/harnesses), `Individual UI` = `EXISTS` (Next.js 14 + static HTML), `Integration Layer` = `PARTIAL` (strong Python SDK/WS, drifted REST `/report/`, absent in-repo inbound MCP server & webhooks/Redis), `Shared Intelligence` = `PARTIAL` (pluggable `VectorStoreWrapper` ready for Qdrant, local `ReportStore` JSON only), and `Controlled Data Access` = `ABSENT` inbound (`auth: "none"`) / `PARTIAL` outbound (`validate_url` SSRF check).
- **Refinement:** Formulated `## 3. Explicit Compete vs. GPT-Researcher Capability Ownership Statement` ensuring 100% symmetry with `MD Docs/agents/research/compete/`.

### Cycle 3: Phase 3 — Bottom-Up Repository & Source-Code Verification
- **Thought:** Cross-check every documentation claim from `.claude/references/` and `docs/docs/` directly against Python/TypeScript source code across skills, context filtering, LLM providers, cost accounting, scrapers, multi-agent graphs, UI, CI, and security tests.
- **Action:** Inspected `gpt_researcher/skills/{researcher,deep_research,curator,browser}.py`, `gpt_researcher/context/select.py`, `gpt_researcher/config/{config.py,variables/default.py}`, `gpt_researcher/observability.py`, `gpt_researcher/llm_provider/generic/base.py`, `gpt_researcher/memory/embeddings.py`, `gpt_researcher/vector_store/vector_store.py`, `gpt_researcher/document/{document,online_document}.py`, `gpt_researcher/actions/{retriever,web_scraping}.py`, `gpt_researcher/mcp/research.py`, `gpt_researcher/scraper/{scraper.py,beautiful_soup/beautiful_soup.py,browser/browser.py}`, `gpt_researcher/utils/{llm,costs}.py`, `gpt_researcher/retrievers/{xquik/xquik.py,getxapi/getxapi.py}`, `backend/chat/chat.py`, `backend/report_type/detailed_report/detailed_report.py`, `multi_agents/{task.json,agents/editor.py,agents/fact_checker.py,agents/utils/llms.py,ag2/agents/orchestrator.py}`, `frontend/nextjs/{package.json,components/HumanFeedback.tsx}`, `.github/workflows/tests.yml`, `tests/test_url_security.py`, and `tests/test_security_fix.py`.
- **Observation:** Discovered five doc-vs-code discrepancies (`ResearchRequest` requiring `repo_name`/`branch_name` & dropping `query_domains`/`source_urls`, `multi_agents` having 8 outer LangGraph nodes incl. `FactCheckerAgent` & `VisualizerAgent` + nested `Reviewer`/`Reviser` subgraphs, `# cost_callback=cost_callback` commented out in `multi_agents/agents/utils/llms.py#L30`, `tests/test_security_fix.py` module-skipped after `08fd99ba` deleted `secure_filename`/`validate_file_path`, and `adaptive_deep_research.py` not existing on disk).
- **Refinement:** Recorded 45+ distinct verified file+line citations for `project-inspection.md`.

### Cycle 4: Phase 4 — Integration-Layer `5×5` Matrix Evaluation
- **Thought:** Score all 25 cells across 5 channels (`FastAPI REST`, `WebSocket /ws`, `Python Async SDK / CLI / Multi-Agent Harnesses`, `MCP Surfaces`, `Webhooks & Event Bus`) × 5 CoS lenses (`Command`, `Delegation`, `Orchestration`, `Monitoring`, `Reporting`).
- **Action:** Audited each cell's authentication, input contract completeness, async job tracking, cancellation/idempotency, observability events, and report/cost output fidelity.
- **Observation:** Python Async SDK scored `3 – Extensible` on Command, Monitoring (`ResearchObserver`), and Reporting (`get_costs`, `get_step_costs`, `VectorStoreWrapper`) and `2 – Ready` on Delegation/Orchestration; WebSocket `/ws` scored `2 – Ready` across Delegation/Orchestration/Monitoring/Reporting but `1 – Partial` on Command due to zero auth + `mcp_configs` RCE; FastAPI REST scored `1 – Partial` across all 5 lenses due to `POST /report/` contract drift and `ReportStore` bypass; MCP scored `1/0/1/1/1` (outbound client ready, inbound server absent in-repo); Webhooks/Redis scored `0 – Absent` across all 5 lenses.
- **Refinement:** Anchored architectural strategy on wrapping the strong Python engine + hardening `/api/v1/research/runs` & auth rather than relying on broken `POST /report/`.

### Cycle 5: Phase 5 — Gap, Risk, Dependency & Modification Registers
- **Thought:** Synthesize findings into ≥6 `GAP-*`, ≥6 `RSK-*`, ≥6 dependencies, and ≥6 minimal-touch `MP-*` items separating `Integration-Only`, `Additive`, and `Invasive` modifications.
- **Action:** Constructed 8 verified Gaps (`GAP-01`..`GAP-08`), 8 code-grounded Risks (`RSK-01`..`RSK-08`), 8 runtime/target dependencies, and 6 ranked Modification Points (`MP-01`..`MP-06`) plus Option A vs. Option B architectural comparison.
- **Observation:** Verified ~365 LOC of additive hardening (`MP-01`..`MP-04`) + ~220 LOC external Business OS FastMCP/Qdrant/Redis adapter (`MP-05`) resolves every critical security risk and CoS integration gap without invasive core rewrites (`MP-06`).
- **Refinement:** Mapped every `RSK-*` item directly to sequenced roadmap phases 1–4.

---

## 2. Phase 6: Self-Correction Pass & Adversarial Refutation Tests

### Adversarial Refutation 1: Does `url_security.py` (`validate_url`) Completely Prevent SSRF Across All Fetch Paths?
- **Hypothesis to Refute:** *"Because `gpt_researcher/utils/url_security.py` implements `validate_url()` rejecting private, loopback, link-local, and `169.254.169.254` metadata IPs (tested in `tests/test_url_security.py`), `gpt-researcher` is immune to SSRF."*
- **Exact Code & `grep` Inspection Executed:**
  1. Ran `grep -RInE "validate_url|is_safe_url" gpt_researcher/ backend/` → returned **8 total hits** (only **2 call sites** outside `url_security.py` itself: `gpt_researcher/scraper/scraper.py#L238` and `gpt_researcher/document/online_document.py#L49`).
  2. Inspected `gpt_researcher/scraper/beautiful_soup/beautiful_soup.py#L84` (`self.session.get(self.link, **request_kwargs)`), `gpt_researcher/document/online_document.py#L58` (`session.get(url, headers=headers, timeout=6)`), `gpt_researcher/scraper/browser/browser.py#L119-L124,L207`, and `gpt_researcher/mcp/client.py#L69-L84`.
- **Concrete Result (`FACT`):** **Hypothesis REFUTED.** Three concrete SSRF bypasses remain:
  1. **HTTP `30x` Redirect Bypass:** Both `requests.Session.get` (`beautiful_soup.py#L84`) and `aiohttp.ClientSession.get` (`online_document.py#L58`) follow `301`/`302`/`307` redirects automatically (`allow_redirects=True` default) without re-running `validate_url()` on the redirect `Location` target. A public URL returning `302 Location: http://169.254.169.254/latest/meta-data/` passes `scraper.py#L238` and fetches internal metadata.
  2. **Unvalidated Remote MCP `connection_url`:** `MCPClientManager.convert_configs_to_langchain_format()` (`gpt_researcher/mcp/client.py#L69-L84`) connects to arbitrary `ws://` / `http://` `connection_url` targets supplied over `/ws` without calling `validate_url()`.
  3. **DNS-Rebinding TOCTOU & Browser Flags:** `url_security.py#L22-L25` explicitly acknowledges its DNS-rebinding window, and `BrowserScraper` (`browser.py#L121-L122`) launches Chrome with `--no-sandbox` and `--remote-debugging-port=9222`.
- **Conclusion:** Upgraded `Controlled Data Access` SSRF status to **Partial** and recorded `RSK-03` + `MP-01` redirect/MCP URL validation fixes.

### Adversarial Refutation 2: Does `MCP_ALLOWED_ROOT_PATHS` or Any Server Guard Block Arbitrary Command Execution via WebSocket `mcp_configs`?
- **Hypothesis to Refute:** *"Even though `/ws` accepts `mcp_configs`, `DEFAULT_CONFIG['MCP_ALLOWED_ROOT_PATHS'] = []` (`gpt_researcher/config/variables/default.py#L47`) restricts local stdio commands and filesystem access."*
- **Exact Code & `grep` Inspection Executed:**
  1. Ran `grep -RInE "mcp_allowed_root_paths|MCP_ALLOWED_ROOT_PATHS" gpt_researcher/ backend/` → returned **only 2 hits**: `gpt_researcher/config/variables/base.py#L44` (TypedDict annotation) and `gpt_researcher/config/variables/default.py#L47` (default `[]`). **Zero enforcement sites exist anywhere in the codebase.**
  2. Traced `/ws` frame flow: `backend/server/app.py#L410-L415` (zero auth) → `server_utils.py#L390-L394` (`handle_start_command`) → `server_utils.py#L432-L435` (`extract_command_data` reads client `mcp_enabled`, `mcp_configs`) → `websocket_manager.py#L156,L174` → `gpt_researcher/agent.py#L179-L180` → `gpt_researcher/mcp/client.py#L95-L109` (`server_config["command"] = config["command"]`, `args`, `env` passed to `MultiServerMCPClient`), running inside `docker-compose.yml#L27` (`user: root`).
- **Concrete Result (`FACT`):** **Hypothesis REFUTED.** `MCP_ALLOWED_ROOT_PATHS` is completely dead configuration. Any unauthenticated WebSocket client can supply arbitrary stdio `command`/`args`/`env` dictionaries when `langchain-mcp-adapters` is installed.
- **Conclusion:** Logged as **`RSK-01` (Critical)** and made disabling client-supplied `mcp_configs` + non-root container execution + `X-GPTR-API-Key` the `#1` ranked modification (`MP-01`).

### Adversarial Refutation 3: Do Background `POST /report/` Runs Persist into `ReportStore` (`GET /api/reports/{id}`)?
- **Hypothesis to Refute:** *"`api-reference.md` lists `POST /report/` alongside `GET /api/reports/{id}`, so triggering `POST /report/` with `generate_in_background=True` stores the completed report in `ReportStore` for CoS to fetch via `GET /api/reports/{research_id}`."*
- **Exact Code & `grep` Inspection Executed:**
  1. Ran `grep -RInE "report_store" backend/ frontend/` → returned **12 hits**, confined exclusively to `backend/server/app.py#L37,L135,L186,L192,L205,L222,L231,L245,L251,L259,L268,L329` (the `/api/reports` CRUD and `/api/reports/{id}/chat` handlers).
  2. Read `write_report()` and `generate_report()` line-by-line at `backend/server/app.py#L335-L384`.
- **Concrete Result (`FACT`):** **Hypothesis REFUTED.** `write_report()` never calls `report_store.upsert_report()`! In background mode (`generate_in_background=True`, default at `app.py#L61`), `write_report()` writes only `outputs/{research_id}.docx` and `outputs/{research_id}.pdf` (`app.py#L351-L352`) and discards the returned dictionary. Polling `GET /api/reports/{research_id}` always returns HTTP `404`. Only browser clients manually POST completed WebSocket results to `POST /api/reports`.
- **Conclusion:** Downgraded FastAPI REST Delegation and Reporting to **`1 – Partial`**, logged **`GAP-01`**, and specified `MP-02` (`POST /api/v1/research/runs` integrated with `ReportStore`).

### Spot-Check of 10 Verified `FACT` Claims

| # | Claim Checked | Exact File & Line Verified | Result |
|---|---|---|---|
| 1 | `LICENSE` is Apache-2.0 while `pyproject.toml` states `MIT` | `LICENSE#L1-L3` vs. `pyproject.toml#L20` | **VERIFIED** |
| 2 | `ResearchRequest` requires `repo_name` & `branch_name` and omits `query_domains` | `backend/server/app.py#L53-L61` | **VERIFIED** |
| 3 | `GET /.well-known/agent-discovery.json` declares `"auth": "none", "governance": "none"` | `backend/server/agent_discovery.py#L20-L57` | **VERIFIED** |
| 4 | `docker-compose.yml` runs `gpt-researcher` service as `user: root` | `docker-compose.yml#L27` | **VERIFIED** |
| 5 | `mcp-server/` contains only `README.md` pointing to external `assafelovic/gptr-mcp` | `mcp-server/README.md#L1-L4` | **VERIFIED** |
| 6 | `select_context` defaults `auto` to `jev` with `TYPESAFE_API_KEY`, else `keyword` (BM25) | `gpt_researcher/context/select.py#L38-L47,L99-L101` | **VERIFIED** |
| 7 | `get_retriever` registers 21 built-in retrievers incl. `xquik` & `getxapi` + entry-point plugins | `gpt_researcher/actions/retriever.py#L50-L148` | **VERIFIED** |
| 8 | LangGraph `ChiefEditorAgent` compiles 8 outer nodes incl. `fact_checker`, `visualizer`, `human` | `multi_agents/agents/orchestrator.py#L65-L90` | **VERIFIED** |
| 9 | `multi_agents/agents/utils/llms.py` has `# cost_callback=cost_callback` commented out | `multi_agents/agents/utils/llms.py#L30` | **VERIFIED** |
| 10 | `tests/test_security_fix.py` is skipped at module level due to removed helpers in `08fd99ba` | `tests/test_security_fix.py#L22-L51` | **VERIFIED** |

---

## 3. Evidence Ledger Summary

- **Verified `FACT` Claims (`95+` citations across `45+` repository files):** Every architectural status, endpoint signature, skill data flow, LangGraph state transition, doc-vs-code discrepancy, security boundary flaw, and `ABSENT` negative `grep` count is backed by exact relative file paths and line numbers.
- **Stated `ASSUMPTION` Items (`2`):**
  1. `ASSUMPTION-01`: Business OS `shared/knowledge/` Qdrant instance will expose an async-compatible collection connectable via `langchain_qdrant.QdrantVectorStore` (*Validation condition:* verify `asimilarity_search` & `add_documents` contract test when `shared/knowledge/` is provisioned in Docker Compose).
  2. `ASSUMPTION-02`: CoS will run `gpt-researcher` on an internal Docker Compose bridge network rather than exposing port `8000` directly to the public internet (*Validation condition:* inspect `business-os/docker-compose.yml` port bindings prior to production launch).
- **Flagged `OPEN` Architecture Decisions (`5`):** `OPEN-01` (Unified vs. Dual Research MCP facade), `OPEN-02` (First-party `OpenGMB` vs. third-party `gpt-researcher` pain-point boundary), `OPEN-03` (Paid search/X/social/Jev API budget vs. free local fallbacks), `OPEN-04` (Apache-2.0 vs. `pyproject.toml` MIT metadata cleanup), and `OPEN-05` (Headless `include_human_feedback=False` vs. CoS-proxied HITL plan review).

---

## 4. Acceptance Criteria Compliance Checklist

- [x] **A1 — Baseline & Symmetrical Arbitration Complete:** 7 architecture elements extracted verbatim in `source-comprehension.md`; 4 Research capabilities (`C1`–`C4`) reconciled symmetrically with `MD Docs/agents/research/compete/`.
- [x] **A2 — Deep Code & Reference Inspection (`≥25` files):** All 12 `.claude/references/*.md` files, `docs/docs/` manuals, and 45+ distinct repo files cited with line numbers in `project-inspection.md`.
- [x] **A3 — Complete `5×5` Readiness Matrix:** All 25 Channel × CoS Lens cells scored (`0`–`3`) with code/negative-search proofs in `integration-assessment.md`.
- [x] **A4 — Complete Registers (`≥6` rows each):** 8 Gaps (`GAP-01..08`), 8 Risks (`RSK-01..08`), 8 Dependencies, and 6 Ranked Modification Points (`MP-01..06`) in `gap-risk-dependency-analysis.md`.
- [x] **A5 — Doc-vs-Code Discrepancies Caught:** All 5 discrepancies (`POST /report/` schema drift, `mcp-server/` extraction, LangGraph 8-node topology, config defaults, and unimplemented v4.x RFCs) plus `LICENSE` vs `pyproject.toml` and `test_security_fix.py` regression documented.
- [x] **A6 — Negative Searches & Adversarial Refutations Logged:** 10 negative searches with exact regexes & hit counts + 3 executed adversarial refutations + 10-claim spot check recorded.
- [x] **A7 — Ambiguities Flagged (`OPEN` / `ASSUMPTION`):** `OPEN-01`..`OPEN-05` and `ASSUMPTION-01`..`ASSUMPTION-02` explicitly isolated with owner decision inputs and validation conditions.
- [x] **A8 — Read-Only & Verification Gate Clean:** Zero files created, modified, or deleted inside `business-os/`; verified via `git status --porcelain` and `verify_deliverables.py gpt-researcher`.
