# Engineering Worklog: Chief-of-Staff & Research (Compete) Agent R&D Execution

**Review Target:** `business-os/agents/research/compete` (`yassnemo/compete`)  
**Execution Methodology:** ReAct (Thought → Action → Observation → Refinement) + Phase 6 Adversarial Self-Correction  
**Repository Mutation Check:** Strict Read-Only (`0` files modified in `business-os/`)

---

## 1. ReAct Execution Cycles

### Cycle 0: Gate 0 — Environment & Inputs Verification
- **Thought:** Before inspecting `compete` internals, verify all normative baseline documents (`Agents info.md`, `Recommended architecture.md`, `Verified Open-Source Repository Shortlist.md`), the pre-generated `File Tree - compete.md`, the sibling `gpt-researcher` directory, and parent `business-os/` infrastructure stubs.
- **Action:** Read `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, `MD Docs/Verified Open-Source Repository Shortlist.md`, `MD Docs/agents/research/compete/File Tree - compete.md`, `business-os/agents/research/README.md`, and `business-os/agents/research/gpt-researcher/README.md#L1-L180`; executed `ls -la` on `business-os/{chief-of-staff,shared/*}` and `cat business-os/docker-compose.yml`.
- **Observation:**
  - `File Tree - compete.md` exists (292 lines) and maps the compact `compete/` layout (`api/`, `pipeline/`, `warehouse/dbt/`, `web/`, `config/`, `docs/`, `scripts/`, `tests/`).
  - Both `compete/` and `gpt-researcher/` exist side-by-side under `business-os/agents/research/`.
  - `business-os/chief-of-staff/` and `business-os/shared/{knowledge,events,integrations}/` contain only `.gitkeep` stubs, and `business-os/docker-compose.yml` defines `services: {}` (`FACT`).
- **Refinement:** Gate 0 passed. All baseline sources and target trees are verified on disk; `gpt-researcher` will be scoped strictly to capability-split arbitration per project rules.

### Cycle 1: Phase 1 — Source Comprehension & Capability Decomposition
- **Thought:** `Agents info.md#L106-L118` defines four Research Agent capabilities (`Tracks competitors`, `Spots trends early`, `Finds customer pain points`, `Writes a weekly brief`), whereas `Recommended architecture.md#L19` pairs `Compete + GPT Researcher`. We must verify `compete`'s own architectural philosophy to avoid misattributing open-web search or review-mining capabilities to it.
- **Action:** Read `README.md`, `docs/ARCHITECTURE.md`, `docs/DATA_MODEL.md`, `docs/AGENTS.md`, `docs/ROADMAP.md`, `docs/RUNBOOK.md`, `docs/adr/0001..0004`, and `blog/watching-the-competition.mdx` (skipping deployment-only `docs/DEPLOYMENT.md`). Also executed `search_web` for `"yassnemo/compete" OR "compete.yerradouani.me"` to confirm external upstream context.
- **Observation:**
  - `docs/adr/0003-deterministic-pipeline.md#L14-L20` and `blog/watching-the-competition.mdx#L23-L43` explicitly state that `compete` is **not** an autonomous web-roaming agent; it is a deterministic 5-stage pipeline over configured URLs (`config/competitors.yaml`).
  - `compete` implements competitor URL monitoring (**C1** core: pricing, launches, press, blog, jobs) and weekly brief generation (**C4** *"what changed"*), but intentionally performs no open-web search (**C2** search trends belong to `gpt-researcher`) and has no customer-review collectors (**C3**) or ad-library scrapers.
- **Refinement:** Formalized the 4-capability ownership split across `compete`, `gpt-researcher`, `reputation/OpenGMB`, and `chief-of-staff` in `source-comprehension.md`, logging 5 `OPEN` architectural questions (`OPEN-01`..`OPEN-05`).

### Cycle 2: Phase 2 — Architecture Counterpart Mapping
- **Thought:** Map all 7 fixed target architecture elements against concrete files in `compete/` and determine whether local DuckDB + embeddings qualify as Shared Intelligence (`Element 6`) and whether `RobotsCache` qualifies as Controlled Data Access (`Element 7`).
- **Action:** Cross-referenced `pipeline/storage/duckdb_store.py`, `pipeline/extract/embeddings.py`, `api/main.py`, `api/deps.py`, `pipeline/collect/base.py`, and `docs/ROADMAP.md#L398-L408`, and ran negative regex scans across the entire repository for MCP, auth, Redis, Qdrant, and PostgreSQL markers.
- **Observation:**
  - `Element 2` (Independent Specialized Agents), `Element 3` (Internal Orchestrators), and `Element 4` (Individual UI) are fully realized (`EXISTS`).
  - `Element 5` (Integration Layer) is `PARTIAL`: typed FastAPI + Typer CLI + Slack/SMTP alerts exist, while MCP and structured webhooks/Redis events return `0` hits.
  - `Element 6` (Shared Intelligence) is `PARTIAL` locally (DuckDB + Parquet + dbt + local embeddings) and `ABSENT` centrally (`0` hits for PostgreSQL/Qdrant/Redis).
  - `Element 7` (Controlled Data Access) has polite outbound scraping (`RobotsCache`, `Throttler`), but **enterprise inbound authn/authz/tenancy is completely `ABSENT`** (`0` hits; explicitly out-of-scope in `docs/ROADMAP.md#L400-L401`).
- **Refinement:** Recorded exact status distinctions and drafted the explicit `Compete` vs. `GPT-Researcher` capability ownership statement in `research-architecture-mapping.md`.

### Cycle 3: Phase 3 — Bottom-Up Repository & Documentation Inspection
- **Thought:** Inspect every Python module in `api/`, `pipeline/`, `scripts/`, and `tests/`, every dbt SQL/YAML file in `warehouse/dbt/`, `.github/workflows/pipeline.yml`, and the Next.js client/views in `web/src/` to verify actual code behavior rather than trusting docs.
- **Action:** Read all 10 files in `api/`, all 18 files in `pipeline/`, all 13 SQL/YAML files in `warehouse/dbt/`, 4 operational scripts in `scripts/`, all 7 test modules in `tests/`, and 11 core files in `web/` (`package.json`, `next.config.mjs`, `src/lib/{api,static-store,hooks,types}.ts`, `src/components/{app-shell,run-pipeline-button}.tsx`, `src/app/(dashboard)/{dashboard,settings,reports,changes,signals,competitors/[id]}/*.tsx`).
- **Observation:** Uncovered four major code-vs-assumption discrepancies:
  1. **Split-Brain Competitor Bug:** `POST /competitors` writes `raw.competitors` (`api/repository.py#L105-L125`), while `collect_all` (`pipeline/collect/dispatch.py#L66`) reads `config/competitors.yaml`!
  2. **Incomplete `POST /pipeline/run`:** `api/routers/pipeline.py#L14-L32` runs only `run_extraction()`, omitting `collect_all()`, `build_marts()`, and `build_weekly_report()`.
  3. **UI Hardcoding & Stale Hints:** `RunPipelineButton` (`web/src/components/run-pipeline-button.tsx#L14`) hardcodes `{ provider: "mock" }`, and `SettingsPage` (`web/src/app/(dashboard)/settings/page.tsx#L244-L300`) stores alert toggles only in browser `localStorage` while hinting `COMPETE_SLACK_WEBHOOK` instead of `pipeline/config.py#L68`'s `SLACK_WEBHOOK_URL`.
  4. **Unimplemented `REMOVED` Change Detection:** `ChangeType.REMOVED` is declared in `pipeline/schemas.py#L41`, but `detect_changes` (`pipeline/detect/change.py#L67-L100`) only ever emits `NEW` or `UPDATED`.
- **Refinement:** Documented all 16 FastAPI route handlers, 9 CLI commands, 10 dbt models, 7 test files, UI views, and 8 negative regex audits (citing 40+ distinct repo paths) in `project-inspection.md`.

### Cycle 4: Phase 4 — Integration-Layer 5-Lens Matrix Evaluation
- **Thought:** Score all 20 cells of the `4×5` integration matrix (`FastAPI REST`, `Typer CLI & Python Pipeline`, `MCP Server`, `Webhooks / Alerts & Event Bus` × `Command`, `Delegation`, `Orchestration`, `Monitoring`, `Reporting`) strictly from code evidence.
- **Action:** Evaluated each channel's exact input validation, return payload, state persistence, concurrency behavior (`ApiDB` persistent read-write DuckDB handle vs. OS-level DuckDB file locks), and observability.
- **Observation:**
  - `Reporting` over REST and CLI scores **`2 – Ready`** thanks to typed OpenAPI schemas (`OverviewStats`, `Page[Change]`, `Page[Signal]`, `PricingPoint`, `HiringRow`, `Report`, PDF bytes).
  - `Command` and `Orchestration` on CLI score **`2 – Ready`**, whereas on REST they drop to **`1 – Partial`** due to the `competitors.yaml` split-brain (`GAP-01`), single-stage `/pipeline/run` (`GAP-02`), DuckDB cross-process locking (`RSK-03`), and missing auth (`GAP-03`).
  - `MCP` scores **`0 – Absent`** across all 5 lenses.
- **Refinement:** Compiled the full `4×5` matrix, per-lens deep dives, and top-5 CoS feasibility drivers in `integration-assessment.md`.

### Cycle 5: Phase 5 — Gap, Risk, Dependency & Modification Registers
- **Thought:** Synthesize findings into complete, actionable registers covering agentic security (scraped-web indirect prompt injection, SSRF), operational reliability (DuckDB single-writer contention, anti-bot blocking, sparse regex pricing), and minimal-touch additive modification points.
- **Action:** Drafted 8 verified gaps (`GAP-01`..`GAP-08`), 8 risks (`RSK-01`..`RSK-08`), 8 dependencies, and 6 ranked modification points (`MP-01`..`MP-06`), separating Option A (zero-modification) from Option B (contract-first additive extension).
- **Observation:** Total in-repo additive changes required for Option B (`MP-01`..`MP-05`) are under ~400 LOC across isolated files, keeping DuckDB + dbt intact (`ADR 0001`) while routing MCP, Qdrant RAG indexing, and `gpt-researcher` handoffs through an external `shared/integrations/` adapter (`MP-06`).
- **Refinement:** Saved complete registers and modification analysis to `gap-risk-dependency-analysis.md`.

---

## 2. Phase 6: Self-Correction Pass & Adversarial Refutation Tests

To prevent confirmation bias or false-negative claims, three targeted adversarial refutation scripts were executed directly against `/home/maimoon_amin/Antigravity code/enterprise_os/business-os/agents/research/compete`.

### Adversarial Refutation 1: Hidden Sync or Fallback Between `raw.competitors` and `config/competitors.yaml`
- **Hypothesis to Refute:** Our strongest Command-lens finding (`GAP-01`) asserts that competitors created via `POST /competitors` are never scraped by `collect_all()`. Could `collect_all()`, `load_competitors()`, or an API helper actually read `raw.competitors` or write back to `config/competitors.yaml`?
- **Exact Code Search Executed:** Case-insensitive Python regex scan for `load_competitors|competitors\.yaml|raw\.competitors` across `api/`, `pipeline/`, `scripts/`, `tests/`, and `web/src/`.
- **Concrete Result (`24` total line hits inspected):**
  - Every `raw.competitors` write occurs strictly in `api/repository.py:117` (`INSERT INTO raw.competitors`), `api/repository.py:129` (`DELETE`), and `pipeline/storage/duckdb_store.py:170` (`upsert_competitor`). Zero code in `api/` touches `competitors.yaml` or `DEFAULT_COMPETITORS_PATH`.
  - Every collection and hint-building call in `pipeline/collect/dispatch.py:66` (`cfg = load_competitors()`) and `pipeline/extract/runner.py:63,84` (`hints = build_hints(load_competitors())`) reads strictly from `DEFAULT_COMPETITORS_PATH = REPO_ROOT / "config" / "competitors.yaml"` (`pipeline/config.py:16,98-105`). `raw.competitors` is queried in `pipeline/` **only** to map `competitor_id -> display name` (`pipeline/extract/runner.py:53`, `pipeline/report/generate.py:62`).
- **Conclusion:** Refutation **failed**; `GAP-01` is 100% confirmed as a genuine split-brain defect (`FACT`).

### Adversarial Refutation 2: Hidden FastAPI Security Dependencies, Middleware, or URL/SSRF Validators
- **Hypothesis to Refute:** `GAP-03` and `RSK-02` claim zero authentication on FastAPI endpoints and zero SSRF validation on `TrackedURLModel.url`. Could a Starlette middleware, `Depends(...)` guard, or Pydantic URL validator enforce host/scheme/token checks?
- **Exact Code Search Executed:** Case-insensitive regex scan for `Depends\(|add_middleware|security|TrackedURL` across `api/` and `pipeline/`.
- **Concrete Result (`20` total line hits inspected):**
  - The sole `app.add_middleware` call is `CORSMiddleware` at `api/main.py:45`.
  - Every single `Depends(...)` occurrence (`12` total across `analytics.py`, `competitors.py`, `reports.py`, `signals.py`; `0` in `pipeline.py`) is `Depends(get_db)`.
  - `api/schemas.py:34-37` defines `class TrackedURLModel(BaseModel): url: str` (plain `str`, not even `HttpUrl`), whereas `pipeline/schemas.py:88-89` uses `HttpUrl` (which permits `http://127.0.0.1`, `http://169.254.169.254`, and internal Docker hostnames without IP filtering).
- **Conclusion:** Refutation **failed**; `GAP-03`, `RSK-02`, and `RSK-04` are verified (`FACT`).

### Adversarial Refutation 3: Hidden Outbound JSON Webhooks, Callbacks, or Event Push Surfaces
- **Hypothesis to Refute:** `GAP-05` claims `compete` lacks structured machine-consumable outbound webhooks. Could `alerts.py`, `generate.py`, or `scripts/` post JSON payloads to a generic callback URL?
- **Exact Code Search Executed:** Case-insensitive regex scan for `webhook|httpx\.post|callback|\bnotify\(` across `api/`, `pipeline/`, `scripts/`, `tests/`, and `web/src/`.
- **Concrete Result (`12` total line hits inspected):**
  - `httpx.post` appears at **exactly one line** in the entire repository: `pipeline/report/alerts.py:51` (`resp = httpx.post(s.slack_webhook_url, json={"text": text}, timeout=10.0)`), where `text` is the human bullet string from `build_message()`.
  - `notify()` is called only in `pipeline/extract/runner.py:175` and CLI `alert-test` (`pipeline/cli.py:200`), never in `pipeline/report/generate.py`.
- **Conclusion:** Refutation **failed**; `GAP-05` is verified (`FACT`).

### Spot-Check of 10 Verified `FACT` Claims

| # | Claim Checked | Cited File & Line Range | Verification Outcome |
|---|---|---|---|
| 1 | Python version pinned to `>=3.12,<3.13` under MIT license | `pyproject.toml#L6-L7`, `LICENSE#L1-L21` | **Exact match** |
| 2 | Weekly GitHub Actions schedule fires Mondays `07:00 UTC` and commits `web/public/api-static` | `.github/workflows/pipeline.yml#L5-L6,L63-L73` | **Exact match** |
| 3 | `POST /pipeline/run` returns `202` and invokes only `run_extraction` via `BackgroundTasks` | `api/routers/pipeline.py#L14-L32` | **Exact match** |
| 4 | Snapshot-diff cosine similarity threshold defaults to `0.9` | `pipeline/config.py#L54`, `pipeline/detect/change.py#L82-L87` | **Exact match** |
| 5 | `LLMClient.extract_signal` executes at most 2 attempts (`for attempt in (1, 2):`) | `pipeline/extract/llm.py#L107-L124` | **Exact match** |
| 6 | `OllamaClient` defaults to `http://localhost:11434/v1` and `llama3.1` via OpenAI client + `instructor` | `pipeline/config.py#L41-L42`, `pipeline/extract/llm.py#L180-L197` | **Exact match** |
| 7 | `fct_changes.sql` boosts `funding_news`, `product_launch`, `pricing_change`, `leadership_change` by `+1` capped at `5` | `warehouse/dbt/models/marts/fct_changes.sql#L25-L33` | **Exact match** |
| 8 | `fct_signal_duplicates.sql` uses `list_cosine_similarity(a.embedding, b.embedding) >= 0.95` | `warehouse/dbt/models/marts/fct_signal_duplicates.sql#L9,L23-L29` | **Exact match** |
| 9 | `build_weekly_report` uses `LOOKBACK_DAYS = 14` and `TOP_CHANGES = 8` | `pipeline/report/generate.py#L22-L23,L35-L42` | **Exact match** |
| 10 | `docs/ROADMAP.md` explicitly designates auth/multi-tenancy as out of scope | `docs/ROADMAP.md#L398-L401` | **Exact match** |

---

## 3. Evidence Ledger Summary

- **Verified `FACT` Claims:** `92+` code-, ADR-, schema-, test-, and negative-grep-backed facts across all deliverables (zero unverified assertions).
- **Stated `ASSUMPTION` Items (with Validation Conditions):**
  - **`ASM-01`:** In Business OS production deployment, `compete` will run one container instance per brand/workspace (single-tenant deployment model), validating that file-level DuckDB isolation (`COMPETE_DUCKDB_PATH`) suffices without invasive row-level `tenant_id` schema rewrites. *Validation condition:* Confirm single-brand-per-stack deployment topology with Business OS infrastructure owners.
  - **`ASM-02`:** Local Ollama models (e.g., `llama3.1` or `qwen2.5` via `OLLAMA_BASE_URL`) reliably satisfy `instructor.Mode.JSON` validation for the 6-field `Signal` Pydantic schema within the 2-attempt retry budget. *Validation condition:* Run `uv run compete extract -p ollama -n 20` against seeded snapshots and verify `<5%` `ok=False` rate in `raw.llm_calls`.
- **Unresolved `OPEN` Items Escalated to Architecture Owners:** `5` items (`OPEN-01` unified vs. dual Research MCP facade; `OPEN-02` first-party vs. third-party customer pain-point ownership across `OpenGMB`, `compete`, and `gpt-researcher`; `OPEN-03` paid ad-library/social API budget approval; `OPEN-04` local DuckDB retention alongside PostgreSQL + Qdrant sync; `OPEN-05` Reviews vs. Reputation naming normalization).

---

## 4. Acceptance Criteria Compliance Checklist

- [x] **A1 — Normative sources extracted & 4 capabilities arbitrated:** Completed in `source-comprehension.md` Sections 1–2 with verbatim quotes and explicit `Compete` vs. `GPT-Researcher` vs. `OpenGMB`/`CoS` arbitration.
- [x] **A2 — Exhaustive inspection (≥25 distinct file citations):** `project-inspection.md` cites 40+ distinct file paths with line numbers across `api/`, `pipeline/`, `warehouse/dbt/`, `docs/adr/`, `scripts/`, `tests/`, `config/`, `.github/workflows/`, and `web/src/`, excluding deployment-only `docs/DEPLOYMENT.md`.
- [x] **A3 — Complete 4×5 CoS readiness matrix:** All 20 cells rated (`0–3`) and justified with exact citations in `integration-assessment.md`.
- [x] **A4 — Complete registers & ranked modifications:** `gap-risk-dependency-analysis.md` documents 8 `GAP-*`, 8 `RSK-*` (including indirect prompt injection, SSRF, scraping fragility, auth/tenancy, DuckDB locking, upstream maintenance), 8 dependencies, and 6 ranked modification points (`MP-01`..`MP-06`).
- [x] **A5 — Sibling GPT-Researcher & CoS status explicitly stated:** Documented in `research-architecture-mapping.md` Section 3 and verified against `business-os/agents/research/gpt-researcher/README.md` and `business-os/chief-of-staff/.gitkeep`.
- [x] **A6 — ReAct worklog & 3 adversarial refutations:** Logged in `worklog.md` Sections 1–2 with exact regex patterns, hit counts, and 10-claim spot-check table.
- [x] **A7 — Evidence tagging (`FACT` / `ASSUMPTION` / `OPEN`):** Enforced consistently across all files and summarized in Section 3 above.
- [x] **A8 — Valid Mermaid roadmap diagrams:** Included with quoted node labels in `review-report.md` and `Chief-of-Staff & Research (Compete) Agent Master R&D Review.md`.
- [x] **A9 — Zero repo modifications:** `business-os/agents/research/compete` untouched (`git status --porcelain` clean).
