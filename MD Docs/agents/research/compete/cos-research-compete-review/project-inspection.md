# Phase 3: Current-Project Inspection Plan (FACT Harvest)

**Target Repository:** `business-os/agents/research/compete` (`yassnemo/compete`, version `0.1.0`)  
**Inspection Scope:** Exhaustive code, schema, dbt, test, CI, and UI audit (deployment-only `docs/DEPLOYMENT.md` excluded per Rule 2).

---

## 1. Self-Description, Structure & Runtime Topology

### 1.1 Upstream Origin & Maintenance Status
- **Author & License (`FACT`):** Created by Yassine Erradouani (`yassnemo` / `compete.yerradouani.me`, verified via `LICENSE#L3`, `README.md#L9`, `blog/watching-the-competition.mdx#L1-L18`, and GitHub search [yassnemo/compete](https://github.com/yassnemo/compete)), released under the permissive **MIT License** (`LICENSE#L1-L21`).
- **Maintenance Posture (`FACT`):** Listed in `MD Docs/Verified Open-Source Repository Shortlist.md#L109` as **Status: Limited maintenance | Fit: High**. `docs/ROADMAP.md#L1-L52` confirms Phases 0–7 were built as a single-author portfolio engineering showcase, leaving Phases 8–13 (PR CI workflow, frontend unit/E2E tests, signal diff UI, `Dockerfile`) on the backlog and explicitly declaring auth/multi-tenancy out of scope (`docs/ROADMAP.md#L398-L408`).

### 1.2 Monorepo / Package Layout & Toolchain
`compete` combines a Python 3.12 data/API backend and a Next.js 14 TypeScript frontend in one repository (`pyproject.toml#L1-L70`, `Makefile#L1-L63`):

| Module / Directory | Runtime Technology | Responsibility & Key Files (`FACT`) |
|---|---|---|
| `pipeline/` | Python `>=3.12,<3.13` (`uv`, Hatchling) | Core CLI (`pipeline/cli.py`), Pydantic settings (`pipeline/config.py`), canonical schemas (`pipeline/schemas.py`), 4 collectors (`pipeline/collect/*.py`), snapshot diffing (`pipeline/detect/change.py`), LLM extraction & embeddings (`pipeline/extract/*.py`), dbt runner (`pipeline/transform.py`), weekly brief/PDF/alerts (`pipeline/report/*.py`), and DuckDB/Parquet storage (`pipeline/storage/*.py`). |
| `warehouse/dbt/` | `dbt-core>=1.8`, `dbt-duckdb>=1.8` | Analytical SQL transformations over `data/compete.duckdb` (`warehouse/dbt/dbt_project.yml#L19-L26`, `warehouse/dbt/profiles.yml#L4-L13`): 4 `staging` views (`stg_*`) and 6 `marts` tables (`dim_*`, `fct_*`, `agg_*`) + 40+ schema assertions. |
| `api/` | `fastapi>=0.111`, `uvicorn[standard]>=0.30` | Typed HTTP REST server (`api/main.py`) exposing 13 endpoints across 5 routers (`api/routers/*.py`) backed by a thread-locked DuckDB connection (`api/db.py#L22-L58`). |
| `web/` | Next.js `14.2.15`, React `18.3.1`, TypeScript `5.6.3` | Responsive dashboard (`web/package.json#L13-L50`) using Tailwind CSS, Radix UI / shadcn primitives, TanStack Query v5, and Tremor v3 charts (`web/src/app/(dashboard)/**`). |
| `config/` | YAML (`pyyaml>=6.0`) | Declarative competitor watchlist (`config/competitors.yaml#L1-L51`) tracking Anthropic, Hugging Face, and Mistral AI out of the box. |
| `scripts/` | Python 3.12 utilities | `scripts/demo.py` (one-command API + Next.js launcher), `scripts/seed_demo.py` (curated 5-competitor demo warehouse seeder), `scripts/export_static_data.py` (TestClient-to-static-JSON baker), `scripts/inspect_marts.py`, and `scripts/screenshots.py`. |
| `tests/` | `pytest>=8.2`, `pytest-cov>=5.0` | 7 offline Python test modules (`tests/test_*.py`) exercising schemas, storage, collectors, diffing, mock/flaky LLM retry, report/PDF/alerts, and FastAPI endpoints. |

### 1.3 Dual Runtime Topology & Architectural Decision Records (ADRs)
All four ADRs in `docs/adr/` were inspected and verified against code:
1. **`docs/adr/0001-duckdb-over-postgres.md#L13-L37`:** Selects single-file embedded **DuckDB** (`data/compete.duckdb`) + partitioned **Parquet** (`data/raw/`) over hosted PostgreSQL for zero-cost local/CI columnar analytics and native vector array (`FLOAT[]`) cosine operations.
2. **`docs/adr/0002-snapshot-diffing.md#L14-L37`:** Gates LLM extraction behind a deterministic two-stage pre-filter (SHA-256 normalized text hash + embedding cosine similarity `< 0.9`) so LLM spend scales only with substantive page changes.
3. **`docs/adr/0003-deterministic-pipeline.md#L14-L41`:** Rejects free-roaming autonomous agents in favor of a fixed pipeline where the LLM performs only `instructor`-constrained `Signal` extraction with a 1-retry validation loop.
4. **`docs/adr/0004-static-snapshot-deploy.md#L27-L89`:** Supports two serving topologies:
   - **Live Backend Mode (Target for Business OS):** `compete-api` runs Uvicorn on `127.0.0.1:8000` (`pipeline/config.py#L76-L78`); Next.js rewrites `/api/:path*` to `http://127.0.0.1:8000/:path*` (`web/next.config.mjs#L8-L11`).
   - **Static Snapshot Mode (Public Portfolio Demo):** `scripts/export_static_data.py#L61-L103` drives FastAPI via Starlette `TestClient` to bake static JSON and PDFs under `web/public/api-static/`; with `NEXT_PUBLIC_STATIC_DATA=1`, `web/src/lib/api.ts#L34-L36` serves all reads statically and routes UI mutations to a browser `localStorage` overlay (`web/src/lib/static-store.ts#L11-L38`).

---

## 2. Interfaces & Contracts Inventory

### 2.1 Verified FastAPI HTTP / REST Endpoints (`api/`)
FastAPI auto-generates OpenAPI 3.1 schemas at `/openapi.json` and Swagger UI at `/docs` (`api/main.py#L38-L43`). Errors use a uniform `ErrorEnvelope` (`{"error": {"type": ..., "message": ...}}` in `api/main.py#L55-L73`, `api/schemas.py#L24-L30`).

| Method & Path | Router & Line Citation | Auth Guard | Request / Query Contract (`api/schemas.py`) | Response Schema & Status | Backing DuckDB Object (`api/repository.py`) |
|---|---|---|---|---|---|
| `GET /health` | `api/main.py#L75-L77` | **None** | None | `{"status": "ok"}` (`200`) | None (process liveness only) |
| `GET /competitors` | `api/routers/competitors.py#L22-L24` | **None** | None | `list[Competitor]` (`200`) | `raw.competitors` LEFT JOIN `raw.signals` (`api/repository.py#L47-L65`) |
| `POST /competitors` | `api/routers/competitors.py#L27-L43` | **None** | `CompetitorCreate` (`id?`, `name`, `domain?`, `industry?`, `tier=2`, `tracked_urls[]`) | `Competitor` (`201`, or `409` on duplicate slug) | `INSERT INTO raw.competitors ... ON CONFLICT DO UPDATE` (`api/repository.py#L105-L125`) |
| `GET /competitors/{competitor_id}` | `api/routers/competitors.py#L46-L51` | **None** | Path `competitor_id: str` | `Competitor` (`200`, or `404`) | `raw.competitors` LEFT JOIN `raw.signals` (`api/repository.py#L68-L87`) |
| `PATCH /competitors/{competitor_id}` | `api/routers/competitors.py#L54-L77` | **None** | Path `competitor_id`; Body `CompetitorUpdate` | `Competitor` (`200`, or `404`) | `upsert_competitor` into `raw.competitors` (`api/repository.py#L105-L125`) |
| `DELETE /competitors/{competitor_id}` | `api/routers/competitors.py#L80-L84` | **None** | Path `competitor_id` | Empty body (`204`, or `404`) | `DELETE FROM raw.competitors WHERE competitor_id = ?` (`api/repository.py#L128-L129`) |
| `GET /signals` | `api/routers/signals.py#L18-L39` | **None** | Query: `competitor?`, `signal_type?`, `min_significance?` (1–5), `date_from?`, `date_to?`, `limit=50` (1–200), `offset=0` | `Page[Signal]` (`200`) | `raw.signals` (`api/repository.py#L163-L196`) |
| `GET /changes` | `api/routers/signals.py#L42-L63` | **None** | Query: `competitor?`, `signal_type?`, `min_significance?` (1–5), `date_from?`, `date_to?`, `limit=50` (1–200), `offset=0` | `Page[Change]` (`200`; degrades to `items: []` if marts unbuilt) | `main_marts.fct_changes` (`api/repository.py#L199-L230`) |
| `GET /competitors/{competitor_id}/pricing-history` | `api/routers/analytics.py#L20-L23` | **None** | Path `competitor_id` | `list[PricingPoint]` (`200`, or `404` if competitor absent) | `main_marts.fct_pricing_history` (`api/repository.py#L234-L241`) |
| `GET /competitors/{competitor_id}/hiring` | `api/routers/analytics.py#L26-L29` | **None** | Path `competitor_id` | `list[HiringRow]` (`200`, or `404`) | `main_marts.fct_hiring` (`api/repository.py#L244-L252`) |
| `GET /competitors/{competitor_id}/cadence` | `api/routers/analytics.py#L32-L35` | **None** | Path `competitor_id` | `list[CadencePoint]` (`200`, or `404`) | `raw.signals` filtered to `blog_post`, `press_release`, `product_launch` (`api/repository.py#L255-L266`) |
| `GET /stats/overview` | `api/routers/analytics.py#L38-L40` | **None** | None | `OverviewStats` (`200`) | `raw.competitors`, `raw.signals`, `main_marts.fct_changes`, `main_marts.agg_weekly_competitor` (`api/repository.py#L269-L308`) |
| `GET /reports` | `api/routers/reports.py#L15-L17` | **None** | None | `list[ReportSummary]` (`200`) | `raw.reports` (`api/repository.py#L312-L316`) |
| `GET /reports/{report_id}` | `api/routers/reports.py#L20-L25` | **None** | Path `report_id` (e.g., `report-2026-06-01`) | `Report` including `body_md` (`200`, or `404`) | `raw.reports` (`api/repository.py#L319-L323`) |
| `GET /reports/{report_id}/pdf` | `api/routers/reports.py#L28-L41` | **None** | Path `report_id` | `application/pdf` binary bytes (`200`, or `404`) | `raw.reports` rendered on-the-fly by `render_report_pdf` (`pipeline/report/pdf.py#L33-L74`) |
| `POST /pipeline/run` | `api/routers/pipeline.py#L25-L32` | **None** | Body `PipelineRunRequest` (`provider?: str`, `limit: int = 0`) | `PipelineRunResponse` (`202`: `{"status": "accepted", "detail": "..."}`) | Spawns `run_extraction` in FastAPI `BackgroundTasks` (`pipeline/extract/runner.py#L69-L179`) |

*(Note: Total HTTP routes = 16 distinct route handlers across `api/main.py` and the 5 router modules.)*

### 2.2 Verified Typer CLI Entrypoints (`pipeline/cli.py`)
Console entrypoint `compete = "pipeline.cli:app"` (`pyproject.toml#L61`):
1. `compete init-db` (`pipeline/cli.py#L33-L41`): Creates data directories and bootstraps `raw.*` tables in DuckDB.
2. `compete sync-competitors` (`pipeline/cli.py#L44-L55`): Reads `config/competitors.yaml` and upserts rows into `raw.competitors`.
3. `compete collect [-c/--competitor ID] [-n/--limit N]` (`pipeline/cli.py#L58-L76`): Fetches tracked URLs from `config/competitors.yaml` into `raw.raw_pages` and `data/raw/*.parquet`.
4. `compete detect` (`pipeline/cli.py#L79-L100`): Dry-run change detection printing candidate counts and cosine similarities without calling an LLM.
5. `compete extract [-n/--limit N] [-p/--provider gemini|groq|ollama|mock]` (`pipeline/cli.py#L102-L127`): Runs `detect_changes` → `LLMClient.extract_signal` → `raw.signals`, `raw.changes`, `raw.llm_calls`, and optional alerts.
6. `compete run-all [-p/--provider] [-n/--limit]` (`pipeline/cli.py#L129-L172`): Full 5-stage sequence (`sync-competitors` → `collect` → `extract` → `dbt build` → `report`).
7. `compete report` (`pipeline/cli.py#L174-L186`): Builds and stores `Weekly Competitive Brief` in `raw.reports`.
8. `compete alert-test` (`pipeline/cli.py#L188-L202`): Dispatches a sample 2-item alert batch (dry-run if disabled/unconfigured).
9. `compete status` (`pipeline/cli.py#L204-L240`): Opens DuckDB `read_only=True` and prints row counts, cumulative `raw.llm_calls` tokens, and latest 15 signals as Rich console tables (human text, no `--json` flag).

### 2.3 Outbound Alerting & Adapter Contracts
- **Outbound Alerts (`pipeline/report/alerts.py#L49-L105`):** When `COMPETE_ALERTS_ENABLED=true` and `sig.significance >= COMPETE_ALERT_MIN_SIGNIFICANCE` (default `4`), `notify()` sends human-readable bullet text (`build_message`) to `SLACK_WEBHOOK_URL` via `httpx.post(..., json={"text": text})` (`alerts.py#L51`) and/or via STARTTLS SMTP email (`alerts.py#L59-L73`). No structured JSON event schema, signature header, or retry queue exists.
- **Critical Split-Brain Discovery (`FACT`):** `POST /competitors`, `PATCH /competitors/{id}`, and `DELETE /competitors/{id}` mutate **only** `raw.competitors` (`api/repository.py#L105-L129`), whereas `collect_all()` (`pipeline/collect/dispatch.py#L66`) and `run_extraction()` (`pipeline/extract/runner.py#L84`) call `load_competitors()` (`pipeline/config.py#L98-L105`), which reads **only** `config/competitors.yaml` from disk! Furthermore, step `1/5` of `compete run-all` (`pipeline/cli.py#L143-L148`) overwrites matching IDs in `raw.competitors` from `config/competitors.yaml`, and `collect_all` never crawls API-created competitors.

---

## 3. Boundaries, Authentication, Authorization & Multi-Tenancy

| Boundary Dimension | Observed Implementation (`FACT`) | Citation | CoS Security / Governance Implication |
|---|---|---|---|
| **Principal Identity & Authn** | **None (`0` guards).** No API keys, Bearer/JWT tokens, Basic auth, session cookies, or mTLS. Every router injects only `db: ApiDB = Depends(get_db)`. | `api/deps.py#L10-L11`, `api/main.py#L38-L82` | Any process reachable on the API network can delete competitors (`DELETE /competitors/{id}`) or trigger paid LLM runs (`POST /pipeline/run`). |
| **Authorization / Scopes** | **None.** No read vs. write vs. admin role separation or proposal/approval queue. | `api/routers/competitors.py#L27-L84`, `api/routers/pipeline.py#L25-L32` | Violates Controlled Data Access unless fronted by an authenticating reverse proxy or additive `X-API-Key` middleware. |
| **Multi-Tenancy / Brand Isolation** | **Single-tenant global tables.** Neither `raw.*` (`duckdb_store.py#L25-L111`) nor `main_marts.*` contains `tenant_id`, `org_id`, or `brand_id`. | `pipeline/storage/duckdb_store.py#L28-L110`, `docs/ROADMAP.md#L400-L401` | One `compete` instance = one brand/tenant (`COMPETE_DUCKDB_PATH` file-level isolation required if serving multiple brands). |
| **Network & SSRF Boundary** | `COMPETE_API_HOST` defaults to loopback `127.0.0.1:8000` (`pipeline/config.py#L76-L77`) with CORS restricted to `http://localhost:3000` (`config.py#L78`). However, `TrackedURLModel.url` is an unvalidated `str` (`api/schemas.py#L35`) and collectors fetch with `follow_redirects=True` or Chromium Playwright. | `api/schemas.py#L34-L37`, `pipeline/collect/static.py#L42-L47`, `pipeline/collect/dynamic.py#L44-L55` | High SSRF exposure inside Docker Compose if an untrusted caller registers `http://127.0.0.1:...`, cloud metadata `169.254.169.254`, or internal Business OS container URLs. |
| **DuckDB Concurrency Boundary** | `ApiDB` serializes intra-process FastAPI threads via `threading.Lock()` over a single read-write `duckdb.connect()` (`api/db.py#L25-L26`). However, DuckDB enforces OS-level single-writer file locking across *separate* processes. | `api/db.py#L22-L55`, `docs/adr/0001-duckdb-over-postgres.md#L27-L29` | Running `uv run compete run-all` or `dbt build` as a separate OS subprocess while `compete-api` holds an open read-write file handle on `data/compete.duckdb` risks DuckDB file-lock errors! |
| **License Boundary** | Permissive **MIT License** (`Copyright (c) 2026 Yassine Erradouani`); dependencies are MIT/Apache-2.0/BSD/LGPL (`fpdf2`, `trafilatura`). | `LICENSE#L1-L21`, `pyproject.toml#L7-L58` | Zero AGPL/copyleft contamination for commercial or proprietary Business OS extensions. |

---

## 4. Internal Orchestrators, Workflows & Agent Internals

### 4.1 Stage-by-Stage Pipeline Execution Analysis
1. **Collection (`pipeline/collect/`):**
   - `CollectorRegistry` (`pipeline/collect/dispatch.py#L21-L48`) lazily instantiates and caches four `Collector` subclasses sharing `RobotsCache` and `Throttler` (`pipeline/collect/base.py#L48-L153`):
     - `StaticCollector` (`pipeline/collect/static.py#L32-L92`): `httpx.get` with `tenacity` exponential backoff (3 attempts, 2–20s wait) + `trafilatura.extract(include_comments=False)` + SHA-256 `content_hash`.
     - `DynamicCollector` (`pipeline/collect/dynamic.py#L20-L80`): Headless Chromium via `playwright.sync_api`, `wait_until="networkidle"`, followed by `trafilatura.extract`.
     - `RSSCollector` (`pipeline/collect/rss.py#L48-L107`): `httpx` + `feedparser.parse`, expanding up to 50 feed entries into per-entry `RawPage` records keyed by entry link.
     - `JobsCollector` (`pipeline/collect/jobs.py#L46-L239`): Queries public ATS JSON endpoints directly for Greenhouse (`boards-api.greenhouse.io`), Lever (`api.lever.co`), and Ashby (`api.ashbyhq.com`), falling back to `script[type="application/ld+json"]` `JobPosting` extraction via `selectolax` (`parse_jsonld_jobs`).
   - Dual persistence: every `RawPage` is upserted into `raw.raw_pages` (`duckdb_store.py#L137-L157`) and appended to Hive-partitioned Parquet (`data/raw/competitor_id=<id>/dt=<YYYY-MM-DD>/part-<uuid>.parquet` in `parquet_store.py#L53-L67`).

2. **Two-Stage Change Detection (`pipeline/detect/change.py#L41-L102`):**
   - Queries `wh.latest_two_snapshots_per_url()` (`duckdb_store.py#L317-L332`, SQL `row_number() OVER (PARTITION BY url ORDER BY fetched_at DESC)`).
   - Skips any `(url, new_hash)` already present in `raw.signals` (`extracted_source_hashes()`), guaranteeing **extraction idempotency**.
   - First-seen URLs emit `ChangeType.NEW`. Updated URLs embed both `cur["clean_text"]` and `prev["clean_text"]` via `get_embedder()` (`pipeline/extract/embeddings.py#L113-L132`: offline 256-dim signed word/char-trigram `HashingEmbedder` by default, or `MiniLMEmbedder` / `GeminiEmbedder` with automatic fallback to hashing) and skip LLM calls when `cosine >= 0.9` (`COMPETE_DIFF_SIMILARITY_THRESHOLD`).
   - *Limitation (`FACT`):* Although `ChangeType.REMOVED` exists in `pipeline/schemas.py#L41` and dbt `accepted_values`, `detect_changes` never emits `REMOVED` rows (`fct_hiring.sql#L5-L6` explicitly notes removal detection is unimplemented).

3. **LLM Structured Extraction & Retry Loop (`pipeline/extract/llm.py` & `runner.py`):**
   - `build_messages` (`llm.py#L71-L84`) truncates page text to `COMPETE_LLM_MAX_INPUT_CHARS` (`6000` chars) and injects `competitor` + optional `signal_hint`.
   - `LLMClient.extract_signal` (`llm.py#L102-L124`) calls `_complete` with `response_model=Signal, max_retries=0`. If Pydantic `ValidationError` or `InstructorRetryException` occurs, it appends a correction user turn containing the exact validation error and retries once (max 2 attempts total).
   - Four swappable providers (`llm.py#L131-L295`): `GeminiClient` (`google-generativeai` + `instructor.from_gemini`), `GroqClient` (`instructor.from_groq`), `OllamaClient` (`openai.OpenAI(base_url=http://localhost:11434/v1)` + `instructor.from_openai`), and offline heuristic `MockClient`.
   - `run_extraction` (`pipeline/extract/runner.py#L69-L179`) persists `raw.signals`, `raw.changes`, and `raw.llm_calls` (capturing prompt/completion/total tokens, latency, and errors), then calls `notify(alert_items, s)` if `alerts_enabled`.

4. **Analytical Warehouse Transformation (`warehouse/dbt/` & `pipeline/transform.py`):**
   - `build_marts` (`pipeline/transform.py#L17-L29`) invokes `dbtRunner().invoke(["build", ...])`.
   - Materializes 4 `main_staging` views (`stg_raw_pages.sql`, `stg_competitors.sql`, `stg_signals.sql`, `stg_changes.sql`) and 6 `main_marts` tables:
     - `dim_competitors.sql`: Competitor attributes + `signal_count`, `high_significance_count`, `last_signal_at`.
     - `fct_changes.sql`: Joins changes with signals and computes deterministic `weighted_significance` (+1 boost for `funding_news`, `product_launch`, `pricing_change`, `leadership_change`, capped at 5).
     - `fct_hiring.sql`: Parses `Role (Location)` from first line of `source_type = 'jobs'` snapshots.
     - `fct_pricing_history.sql`: Regex-extracts `(Free|Basic|Starter|Plus|Pro|Premium|Team|Business|Scale|Max|Enterprise)` plan keywords and `$\s*([0-9]+(?:\.[0-9]{1,2})?)` USD prices from `pricing_change` signal titles/summaries (explicitly documented as sparse heuristic recovery).
     - `agg_weekly_competitor.sql`: Weekly per-competitor change and significance aggregations.
     - `fct_signal_duplicates.sql`: Flags near-duplicate signal pairs within `(competitor_id, signal_type)` where DuckDB `list_cosine_similarity(a.embedding, b.embedding) >= 0.95`.

5. **Weekly Brief & PDF Generation (`pipeline/report/generate.py` & `pdf.py`):**
   - `build_weekly_report` (`generate.py#L116-L177`) queries 14-day `main_marts.fct_changes` (falling back to top 50 historical changes if quiet), sends a compact JSON summary of top 8 changes to `_llm_narrative` (`generate.py#L66-L100`, falling back to `_templated_summary` for `mock` or errors), renders Markdown (`## Executive summary`, `## Top changes`, `## Per-competitor highlights`, `## What to watch`), and upserts `report-<YYYY-MM-DD>` into `raw.reports`.
   - `render_report_pdf` (`pipeline/report/pdf.py#L33-L74`) converts stored Markdown to A4 PDF bytes on demand using pure-Python `fpdf2` with Latin-1 punctuation sanitization.

---

## 5. Individual UI Inventory (`web/`)

| Route / View | Source File Citation | Data Hooks (`web/src/lib/hooks.ts`) | Human Interaction & CoS Replacement Relevance |
|---|---|---|---|
| `/` (Marketing Landing), `/docs`, `/notes` | `web/src/app/page.tsx`, `web/src/app/docs/page.tsx`, `web/src/app/notes/page.tsx` | Static / prefetch | Public product showcase, technical architecture documentation, and release notes. |
| `/dashboard` (Overview) | `web/src/app/(dashboard)/dashboard/page.tsx#L20-L230` | `useOverview()`, `useSignals({limit: 8})`, `useCompetitors()`, `useRunPipeline()` | Displays 4 KPI cards (`Competitors tracked`, `Signals this week`, `High significance`, `Active alerts`), `RunPipelineButton` (hardcoded to `{ provider: "mock" }` in `web/src/components/run-pipeline-button.tsx#L14`!), signal-type `DonutChart`, competitor sidebar, and weekly `AreaChart`. |
| `/competitors` & `/competitors/[id]` | `web/src/app/(dashboard)/competitors/page.tsx`, `web/src/app/(dashboard)/competitors/[id]/competitor-detail.tsx#L18-L209` | `useCompetitor(id)`, `usePricing(id)`, `useHiring(id)`, `useCadence(id)`, `useSignals()` | Per-competitor drill-down with `Pricing history` multi-plan line chart, `Hiring by location` horizontal bar chart, `Content cadence` weekly area chart, and chronological `Timeline`. |
| `/signals` & `/changes` | `web/src/app/(dashboard)/signals/page.tsx#L19-L154`, `web/src/app/(dashboard)/changes/page.tsx#L31-L240` | `useSignals(filters)`, `useChanges(filters)`, `useCompetitors()` | 4-control filter bar (competitor, signal type, min significance `>=2..5`, `date_from`) + sortable desktop `DataTable` / responsive mobile cards. Note: clicking a row does not yet show before/after HTML/text diffs (`docs/ROADMAP.md#L40-L43`). |
| `/reports` | `web/src/app/(dashboard)/reports/page.tsx#L19-L148` | `useReports()`, `useReport(selected)` | Two-pane weekly brief browser rendering `body_md` via `react-markdown` + `remark-gfm` and downloading `/reports/{id}/pdf`. |
| `/settings` | `web/src/app/(dashboard)/settings/page.tsx#L32-L395`, `web/src/components/competitor-form-dialog.tsx` | `useCompetitors()`, `useCreateCompetitor()`, `useUpdateCompetitor()`, `useDeleteCompetitor()` | Competitor CRUD dialog; `AlertsSection` (`settings/page.tsx#L244-L303`) persists toggle/threshold **only to browser `localStorage` (`compete.alerts`)** and displays a stale env hint (`COMPETE_SLACK_WEBHOOK` vs. actual `SLACK_WEBHOOK_URL` in `pipeline/config.py#L68`). |

---

## 6. Quality Gates, CI & Test Suite Findings

- **Python Test Suite (`tests/`, `FACT`):** 7 pytest modules covering unit and integration contracts completely offline via `MockClient` and temp DuckDB files:
  - `tests/test_schemas.py#L15-L77` (`Signal` bounds/entity dedup, `CompetitorsFile` validation, slug regex).
  - `tests/test_storage.py#L24-L49` (`Warehouse` bootstrap, `upsert_raw_page`, `latest_page_for_url`, `upsert_competitor`).
  - `tests/test_collect_base.py#L10-L33` (`content_hash` whitespace normalization, `make_page_id`, `Throttler` timing).
  - `tests/test_collect_sources.py#L40-L96` (RSS parsing, JSON-LD `JobPosting` extraction, `CollectorRegistry` caching, Parquet + DuckDB `read_parquet` round-trip).
  - `tests/test_extract.py#L22-L192` (`HashingEmbedder` determinism, cosine minor-vs-major edit separation, `MockClient`, `_FlakyClient` 2-attempt validation-retry recovery, `detect_changes` dedup, end-to-end `run_extraction`).
  - `tests/test_report.py#L15-L101` (`render_report_pdf` `%PDF` header & Unicode handling, `notify` gating/dry-run, `build_weekly_report` Markdown generation & DuckDB persistence).
  - `tests/test_api.py#L66-L129` (FastAPI `TestClient` covering `/health`, `/competitors` CRUD + `409`/`404` error envelopes, `/signals` filtering, and graceful empty degradation on `/changes` and `/stats/overview` when dbt marts are absent).
- **dbt Data Quality Tests (`warehouse/dbt/models/**`, `FACT`):** 40+ declarative `unique`, `not_null`, and `accepted_values` tests across `_sources.yml`, `_staging.yml`, and `_marts.yml` (`docs/DATA_MODEL.md#L68-L71`).
- **CI & Test Gaps (`FACT`):**
  1. `.github/workflows/pipeline.yml#L1-L83` is a **weekly data-refresh cron** (`0 7 * * 1`) that commits `web/public/api-static` back to git; there is **no push/PR CI workflow** running `pytest`, `ruff`, `mypy`, `dbt test`, or `next build` (`docs/ROADMAP.md#L31-L34`).
  2. **Zero frontend tests** exist under `web/` (`web/package.json#L5-L12` has no `test`, `vitest`, `jest`, or `@playwright/test` script).
  3. `POST /pipeline/run` has zero test coverage in `tests/test_api.py`.

---

## 7. Verified Absences & Negative Search Audit

All `ABSENT` determinations were verified via case-insensitive Python regex scans across `api/`, `pipeline/`, `warehouse/`, `scripts/`, `tests/`, `web/src/`, and `config/`:

| Architectural Capability Claimed `ABSENT` | Exact Regex Pattern Executed | Scope Searched | Hit Count & Audit Result | Architectural Implication for CoS |
|---|---|---|---|---|
| **Model Context Protocol (MCP) Server / Tools** | `\bmcp\b\|fastmcp\|modelcontextprotocol` | All `.py`, `.ts`, `.tsx`, `.sql`, `.yml`, `.yaml`, `.mjs`, `.json` | **`0` hits** (`FACT`) | CoS cannot discover or invoke `compete` via MCP without an additive FastMCP adapter. |
| **Authentication, API Keys, RBAC & Multi-Tenancy** | `\b(jwt\|oauth\|bearer\|api_key_header\|httpbearer\|x-api-key\|authorization\|rbac\|tenant_id\|org_id\|organization_id)\b` | Same full codebase scope | **`0` hits** (`FACT`) | All 16 FastAPI handlers are unauthenticated and single-tenant. |
| **HTTP Write Idempotency Headers** | `idempotency[-_]key` | Same full codebase scope | **`0` hits** (`FACT`) | `POST /competitors` rejects duplicates by slug (`409`), while `POST /pipeline/run` has no deduplication key or concurrency guard. |
| **Shared Intelligence & Event Bus Clients (PostgreSQL, Qdrant, Redis, Celery)** | `\b(redis\|qdrant\|psycopg\|asyncpg\|sqlalchemy\|celery\|bullmq)\b` | Same full codebase scope | **`0` hits** (`FACT`) | Completely disconnected from Business OS `shared/knowledge` and `shared/events`. |
| **Chief of Staff / LangGraph Hooks** | `chief[-_ ]of[-_ ]staff\|\blanggraph\b` | Same full codebase scope | **`0` hits** (`FACT`) | Agent is orchestration-agnostic; CoS integration must consume REST/CLI externally or via additive adapter. |
| **WebSocket / SSE Streaming Progress** | `\b(websocket\|eventsource\|server-sent\|StreamingResponse)\b` | Same full codebase scope | **`0` hits** (`FACT`) | Pipeline progress cannot be streamed; callers must poll REST endpoints. |
| **Customer Review / Social Pain-Point Collectors** | `\b(trustpilot\|g2\.com\|capterra\|reddit\|twitter\|instagram\|tiktok\|google_reviews\|pain_point\|sentiment)\b` | Same full codebase scope | **`0` functional hits** (`1` comment hit on `Twitter URLs` for SEO OG tags in `web/src/app/layout.tsx:22`) | Research Capability **C3** (*Finds customer pain points*) is unimplemented in `compete`. |
| **Container Manifests (`Dockerfile` / `docker-compose.yml`)** | `dockerfile\|docker-compose` + root file check | Entire `compete/` tree | **`0` files / `0` hits** (`FACT`) | Must author a `Dockerfile` (including Python 3.12 + Chromium for Playwright) to join `business-os/docker-compose.yml`. |
