# Master R&D Report — Research (Compete) Agent (`business-os/agents/research/compete`) System Review & Chief-of-Staff Integration Readiness

**Target Agent:** Research Agent — Continuous Competitive Surveillance Component (`compete`)  
**Underlying Repository:** `yassnemo/compete` (`business-os/agents/research/compete`, v0.1.0, MIT License)  
**Sibling Domain Repository:** `assafelovic/gpt-researcher` (`business-os/agents/research/gpt-researcher`, Apache-2.0)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Architectural Baseline:** `MD Docs/Agents info.md`, `MD Docs/Recommended architecture.md`, `MD Docs/Verified Open-Source Repository Shortlist.md`  
**Status:** Certified Complete — Grounded on Exhaustive Code Inspection & Adversarial Refutation

---

## Executive Summary

`compete` (`yassnemo/compete`) is a compact, cleanly architected, MIT-licensed competitive-intelligence platform combining a Python 3.12 collection/extraction pipeline, an embedded **DuckDB + Parquet + dbt** analytical warehouse, a typed **FastAPI** service (16 HTTP route handlers), and a responsive **Next.js 14 + Tremor** dashboard. By explicit architectural design (`docs/adr/0003-deterministic-pipeline.md#L14-L20`), `compete` is **not** a free-roaming autonomous web agent: it executes a deterministic 5-stage pipeline (`sync-competitors` → `collect` → `extract` → `dbt build` → `report`) where LLM invocations are gated behind a two-stage snapshot diff (SHA-256 hash + 0.90 embedding cosine similarity) and constrained via `instructor` to a strict Pydantic `Signal` schema with a 2-attempt validation-retry loop. It supports local **Ollama** out of the box (`OLLAMA_BASE_URL`, `pipeline/extract/llm.py#L180-L197`).

### Key Conclusions
1. **Clean Division of Labor Within the Research Domain (`FACT`):** Across the four Research Agent capabilities in `Agents info.md#L106-L118`, `compete` is the **continuous competitive-watchlist and longitudinal warehouse** owning scheduled tracking of competitor pricing, launches, newsrooms, blogs, and ATS job boards (**C1**) plus deterministic weekly change briefs (**C4** *"what changed"*). Its sibling **`gpt-researcher`** owns on-demand open-web trend search (**C2**) and multi-source causal deep-dives, while customer review pain-point mining (**C3**) and brand-aware strategic prescriptions (**C4** *"what to do about it"*) require cross-agent synthesis across `reputation/OpenGMB`, `gpt-researcher`, and Shared Intelligence (`PostgreSQL + Qdrant`).
2. **Typed Reporting & Read APIs Are Immediately CoS-Ready (`2 – Ready`):** FastAPI exposes clean OpenAPI-typed endpoints (`GET /stats/overview`, `GET /changes`, `GET /signals`, `GET /competitors/{id}/{pricing-history,hiring,cadence}`, `GET /reports/{id}`, and `GET /reports/{id}/pdf`) backed by 40+ dbt data-quality assertions (`docs/DATA_MODEL.md#L68-L71`), allowing Chief of Staff (CoS) to pull competitive KPIs and weekly executive briefs immediately.
3. **Two Code-Verified Defects Block Dynamic REST Command & Delegation Today (`GAP-01`, `GAP-02`):** First, a **split-brain persistence bug** causes `POST /competitors` to write only to `raw.competitors` in DuckDB (`api/repository.py#L105-L125`) while `collect_all()` scrapes only `config/competitors.yaml` on disk (`pipeline/collect/dispatch.py#L66`). Second, `POST /pipeline/run` (`api/routers/pipeline.py#L14-L32`) triggers only `run_extraction()` in fire-and-forget `BackgroundTasks` — skipping collection, `dbt build` mart materialization, report generation, and any `run_id` status tracking.
4. **Hardening Inbound Auth, SSRF & Prompt-Injection Boundaries Is Mandatory Before Docker Federation (`GAP-03`, `RSK-01`, `RSK-02`):** `compete` currently exposes all 16 FastAPI endpoints with zero authentication (`api/deps.py#L10-L11`), accepts arbitrary `url: str` strings fetched by `httpx` (`follow_redirects=True`) and headless Chromium (`Playwright`), and interpolates 6,000 characters of untrusted competitor text into LLM prompts (`pipeline/extract/llm.py#L71-L84`).
5. **Recommended Integration Posture — Option B (Contract-First Additive Extension):** Five small, backward-compatible additive modifications (~390 LOC total across auth/SSRF middleware, DuckDB-backed competitor collection, an in-process 5-stage `/pipeline/runs` job endpoint solving DuckDB single-writer locking, prompt-injection spotlighting, and Redis/webhook JSON push) paired with an external `shared/integrations/` FastMCP adapter unlock full CoS orchestration without invasively replacing DuckDB.

---

## 1. Architectural Baseline & 7-Element Mapping

| # | Architecture Element | `compete` Counterpart | Status | Primary Evidence (`FACT`) |
|---|---|---|---|---|
| **1** | **Chief of Staff (CoS) Agent** | External Python/LangGraph supervisor (`business-os/chief-of-staff/`) | **ABSENT** | `business-os/chief-of-staff/.gitkeep`; `0` hits for `chief[-_ ]of[-_ ]staff\|\blanggraph\b`. |
| **2** | **Independent Specialized Agents** | `compete` deterministic surveillance app (+ sibling `gpt-researcher`) | **EXISTS** | `pyproject.toml#L1-L8`; `docs/adr/0003-deterministic-pipeline.md#L14-L20`. |
| **3** | **Internal Orchestrators** | 5-stage `run_all` pipeline, 2-attempt `instructor` retry, dbt runner, weekly cron | **EXISTS** | `pipeline/cli.py#L129-L172`; `pipeline/extract/llm.py#L102-L124`; `.github/workflows/pipeline.yml#L4-L83`. |
| **4** | **Individual UI per Agent** | Next.js 14 + Tailwind + shadcn + Tremor dashboard (Live & Static modes) | **EXISTS** | `web/package.json#L13-L36`; `web/src/app/(dashboard)/**`; `docs/adr/0004-static-snapshot-deploy.md#L27-L56`. |
| **5** | **Integration Layer** | FastAPI REST (16 handlers), Typer CLI (9 cmds), Slack/SMTP alerts; **no MCP or Redis push** | **PARTIAL** | `api/main.py#L38-L82`; `api/routers/*.py`; `0` hits for `\bmcp\b\|fastmcp` and `redis`. |
| **6** | **Shared Intelligence** | Embedded DuckDB + Parquet + dbt marts + local embeddings; **no PostgreSQL/Qdrant link** | **PARTIAL** *(Local Only)* | `pipeline/storage/duckdb_store.py#L25-L111`; `0` hits for `qdrant\|psycopg\|asyncpg\|sqlalchemy`. |
| **7** | **Controlled Data Access** | `RobotsCache` + `Throttler` on scraping; **zero API authn/authz, tenancy, or SSRF guards** | **ABSENT** *(Inbound Auth)* | `pipeline/collect/base.py#L48-L153`; `api/deps.py#L10-L11`; `docs/ROADMAP.md#L400-L401`. |

---

## 2. Technical Inspection: Runtime Topology, Interfaces & Boundaries

### 2.1 Runtime Topology
- **Data & Compute Spine:** Python `>=3.12,<3.13` managed via `uv` (`pyproject.toml#L6`), embedded single-file DuckDB (`data/compete.duckdb`), Hive-partitioned Parquet raw snapshots (`data/raw/competitor_id=<id>/dt=<YYYY-MM-DD>/*.parquet` via `pipeline/storage/parquet_store.py#L53-L67`), and `dbt-duckdb` materializing 4 `main_staging` views and 6 `main_marts` tables (`warehouse/dbt/dbt_project.yml#L19-L26`).
- **Dual Serving Posture (`ADR 0004`):** Supports **Live Mode** (Next.js `:3000` rewriting `/api/:path*` to FastAPI `:8000` in `web/next.config.mjs#L8-L11`) and **Static Demo Mode** (`scripts/export_static_data.py#L61-L103` baking JSON/PDFs into `web/public/api-static/` with a client-side `localStorage` CRUD overlay in `web/src/lib/static-store.ts#L51-L110`). Business OS integration requires **Live Mode**.

### 2.2 Verified Interface Inventory
| Surface | Count & Endpoints / Commands | Contract & Schema | Critical Audit Finding (`FACT`) |
|---|---|---|---|
| **FastAPI Read Routes** | `11` GET routes: `/health`, `/competitors`, `/competitors/{id}`, `/competitors/{id}/{pricing-history,hiring,cadence}`, `/signals`, `/changes`, `/stats/overview`, `/reports`, `/reports/{id}`, `/reports/{id}/pdf` | Typed Pydantic models (`Page[T]`, `OverviewStats`, `Report`, `application/pdf`, `ErrorEnvelope` in `api/schemas.py`) | Gracefully degrades to empty results if dbt marts are unbuilt (`api/db.py#L33-L35`, verified by `tests/test_api.py#L91-L96`). |
| **FastAPI Write Routes** | `5` routes: `POST /competitors`, `PATCH /competitors/{id}`, `DELETE /competitors/{id}`, `POST /pipeline/run` | `CompetitorCreate`, `CompetitorUpdate`, `PipelineRunRequest` (`provider?`, `limit=0`) | Unauthenticated; `competitors` CRUD writes only `raw.competitors` (ignored by collectors); `/pipeline/run` skips `collect`, `dbt`, and `report`. |
| **Typer CLI (`compete`)** | `9` commands: `init-db`, `sync-competitors`, `collect`, `detect`, `extract`, `run-all`, `report`, `alert-test`, `status` | Non-interactive flags (`-c`, `-n`, `-p`) + `.env` `Settings` (`pipeline/config.py#L19-L80`) | `run-all` runs all 5 stages deterministically, but collides with `compete-api`'s open read-write DuckDB file lock if run in a separate OS process. |
| **Outbound Alerts** | Slack webhook (`SLACK_WEBHOOK_URL`) + STARTTLS SMTP (`SMTP_HOST`) | Human bullet string (`pipeline/report/alerts.py#L39-L46`) when `significance >= 4` | Disabled by default (`COMPETE_ALERTS_ENABLED=false`); no structured JSON event schema or Redis publisher. |

### 2.3 Authn/Authz, Tenancy & Licensing Boundaries
- **Inbound Security (`ABSENT`):** `0` auth dependencies, `0` RBAC roles, `0` rate limiters, and `0` SSRF checks on `TrackedURLModel.url` (`api/schemas.py#L35`).
- **Tenancy:** Global single-tenant DuckDB tables (`raw.*`, `main_marts.*`). Multi-brand deployments require isolated DuckDB files/containers per brand (`ASM-01`).
- **Licensing:** Permissive **MIT License** (`LICENSE#L1-L21`), fully compatible with proprietary or commercial Business OS wrappers.

### 2.4 Internal Orchestrators & Workflows
1. **Collection (`pipeline/collect/`):** `CollectorRegistry` routes URLs across `StaticCollector` (`httpx` + `tenacity` + `trafilatura`), `DynamicCollector` (headless Playwright Chromium), `RSSCollector` (`feedparser`, up to 50 entries), and `JobsCollector` (Greenhouse, Lever, Ashby public JSON APIs + schema.org `JobPosting` JSON-LD fallback), enforcing per-host `RobotsCache` and `Throttler` (`2.0s` min interval).
2. **Diff Gate (`pipeline/detect/change.py`):** Skips already-extracted `(url, content_hash)` pairs and minor edits whose 256-dim feature-hashing (or MiniLM/Gemini) cosine similarity vs. the previous snapshot is `>= 0.9`.
3. **Extraction (`pipeline/extract/llm.py` & `runner.py`):** Calls Gemini Flash, Groq, local **Ollama**, or offline `MockClient` via `instructor` to produce a validated `Signal`, retrying once with the exact Pydantic `ValidationError` on failure and logging every call to `raw.llm_calls`.
4. **dbt Marts & Briefs (`warehouse/dbt/` & `pipeline/report/`):** `dbtRunner` builds `dim_competitors`, `fct_changes` (adding deterministic `weighted_significance`), `fct_hiring`, `fct_pricing_history`, `agg_weekly_competitor`, and `fct_signal_duplicates` (`cosine >= 0.95`), after which `build_weekly_report` stores a 14-day Markdown brief in `raw.reports` renderable to PDF via `fpdf2`.

---

## 3. Integration Readiness Assessment (Matrix)

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **FastAPI REST HTTP API** (`api/main.py`, `api/routers/*`) | **1 – Partial**<br>CRUD & `/pipeline/run` exist, but zero auth, `competitors.yaml` split-brain (`dispatch.py#L66`), and partial run trigger. | **1 – Partial**<br>HTTP `202` `BackgroundTasks` (`pipeline.py#L25-L32`) has no `run_id`, status endpoint, or cancellation. | **1 – Partial**<br>Thread-safe `ApiDB` reads, but `/pipeline/run` omits `collect`/`dbt`/`report` and lacks `Idempotency-Key` or run lock. | **1 – Partial**<br>Pull polling via `/health`, `/changes`, `/stats/overview`; no change-feed cursor, SSE, or failure route. | **2 – Ready**<br>Typed OpenAPI marts, filtered signals/changes, pricing/hiring/cadence series, and Markdown/PDF briefs. |
| **Typer CLI & Python Pipeline** (`pipeline/cli.py`, `pipeline/*`) | **2 – Ready**<br>9 non-interactive CLI subcommands with provider/limit flags and env settings. | **1 – Partial**<br>Blocking synchronous CLI only; no job queue or JSON completion output. | **2 – Ready**<br>`run-all` chains all 5 stages idempotently (`(url, source_hash)` skip + `INSERT OR REPLACE`), subject to single-writer DuckDB lock. | **1 – Partial**<br>`raw.llm_calls` logs tokens/errors, but `compete status` outputs human Rich ANSI tables only. | **2 – Ready**<br>Materializes 6 dbt marts, `raw.reports` briefs, and `export_static_data.py` JSON snapshots. |
| **MCP Server / Agent Tools** *(Negative Search)* | **0 – Absent**<br>`0` hits for `\bmcp\b\|fastmcp`. | **0 – Absent**<br>No MCP task leasing (`0` hits). | **0 – Absent**<br>No MCP workflow tools (`0` hits). | **0 – Absent**<br>No MCP subscriptions (`0` hits). | **0 – Absent**<br>No MCP reporting tools (`0` hits). |
| **Webhooks / Alerts & Event Bus** (`pipeline/report/alerts.py`) | **0 – Absent**<br>No inbound webhook routes. | **0 – Absent**<br>No Redis/queue consumer (`0` hits). | **0 – Absent**<br>No transactional outbox or Redis pub/sub (`0` hits). | **1 – Partial**<br>Optional Slack/SMTP high-sig (`>=4`) text alerts (`alerts.py#L76-L105`); not structured JSON. | **0 – Absent**<br>No report-completion event emission (`generate.py#L116-L177`). |

---

## 4. Gap, Risk, and Dependency Registers

### 4.1 Verified Gap Register
- **`GAP-01` (Command — Split-Brain Competitor Store, `FACT`):** `POST /competitors` writes `raw.competitors` (`api/repository.py#L117`), whereas `collect_all` reads `config/competitors.yaml` (`pipeline/collect/dispatch.py#L66`).
- **`GAP-02` (Delegation/Orchestration — Truncated `/pipeline/run` & No Job State, `FACT`):** `api/routers/pipeline.py#L25-L32` runs only `run_extraction` with no `run_id`, status polling, or mutex.
- **`GAP-03` (Controlled Data Access — Zero Auth, Tenancy, or SSRF Guard, `FACT`):** `api/deps.py#L10-L11` and `api/schemas.py#L34-L37` enforce zero credentials or IP allowlists.
- **`GAP-04` (Integration Layer — No MCP Server, `FACT`):** `0` hits for `\bmcp\b|fastmcp|modelcontextprotocol`.
- **`GAP-05` (Monitoring — No Structured JSON Webhooks or Redis Events, `FACT`):** `alerts.py#L51` posts human Slack strings only; `0` hits for `redis`.
- **`GAP-06` (Monitoring/Reporting — Unexposed `raw.llm_calls` Telemetry, `FACT`):** Token spend and error logs have no REST route.
- **`GAP-07` (Shared Intelligence — No PostgreSQL/Qdrant Link or Brand-Context Strategy, `FACT`):** `0` hits for `qdrant|psycopg|sqlalchemy`; `generate.py#L211-L220` outputs generic watch bullets.
- **`GAP-08` (Domain Coverage — No Review Mining, Ad Trackers, Removal Diffs, or Structured Prices, `FACT`):** Capabilities **C3** (customer pain points) and paid-ads sub-items are absent; `fct_pricing_history.sql#L34` uses a sparse USD regex.

### 4.2 Risk Register & Mitigations
- **`RSK-01` (Indirect Prompt Injection via Scraped Web Content — HIGH):** Adversarial competitor pages can hijack `Signal` significance/summaries (`pipeline/extract/llm.py#L71-L84`) and `_llm_narrative` (`generate.py#L69-L74`), poisoning CoS RAG and triggering false alerts. *Mitigation:* XML spotlighting delimiters, URL/directive stripping in `Signal` validators, `taint: untrusted_external_web` metadata in Qdrant, and HITL T2/T3 approval before acting on competitive signals.
- **`RSK-02` (SSRF via Unvalidated `tracked_urls` in `httpx` & Headless Chromium — CRITICAL):** Internal Docker services or metadata IPs can be probed via `POST /competitors`. *Mitigation:* `https://`-only schema + DNS/IP private-range blocker in `Collector` + redirect/Playwright route interception + egress-isolated Docker network.
- **`RSK-03` (DuckDB Single-Writer File-Lock Contention — HIGH):** Concurrent `compete-api` (holding open RW `ApiDB`) and external `compete run-all` CLI processes collide on OS file locks. *Mitigation:* Execute all pipeline stages in-process inside `compete-api` behind a singleton run lock.
- **`RSK-04` (Unauthenticated API & LLM Token Exhaustion — HIGH):** Open mutating routes allow unauthorized competitor deletion or LLM spend loops. *Mitigation:* `X-Compete-API-Key` FastAPI security dependency + daily token circuit breaker over `raw.llm_calls`.
- **`RSK-05` (Anti-Bot / `robots.txt` Blocking Causing Silent Blind Spots — MEDIUM-HIGH):** Blocked URLs silently increment `failed` counts. *Mitigation:* Persist per-URL fetch health and expose `blocked_urls` in `/stats/overview` so CoS can delegate blocked domains to `gpt-researcher` search indexing.
- **`RSK-06` (Sparse Heuristic Pricing Extraction — MEDIUM):** Regex pricing recovery misses non-USD and token-tiered plans. *Mitigation:* Add structured `pricing_tiers` optional sub-schema to `Signal`.
- **`RSK-07` (Limited Upstream Maintenance & Deprecated `google-generativeai` — MEDIUM):** Portfolio repo lacks PR CI workflow. *Mitigation:* Maintain internally under MIT license, default to local `ollama` or `google-genai`, and add `.github/workflows/ci.yml`.
- **`RSK-08` (Static-Mode Env Flag Silencing Live Dashboard Writes — LOW-MEDIUM):** `NEXT_PUBLIC_STATIC_DATA=1` routes writes to `localStorage`. *Mitigation:* Pin `NEXT_PUBLIC_STATIC_DATA=0` in Docker Compose and remove hardcoded `{ provider: "mock" }` in `RunPipelineButton`.

### 4.3 Runtime Dependency Analysis
Requires Python `3.12` (`uv`), DuckDB `>=1.0` + PyArrow `>=16.0` (persistent `./data` volume), `dbt-core` + `dbt-duckdb>=1.8`, Playwright Chromium binaries + system libs, `instructor>=1.3` + local `Ollama` (or Gemini/Groq), FastAPI/Uvicorn + `fpdf2`, Next.js `14.2.15`, and external Business OS `PostgreSQL + Qdrant` and `Redis` bridged via `shared/integrations/`.

---

## 5. Ranked Modification Points (Minimal-Touch Principle)

| Rank | Target Site | Proposed Change | CoS Lens Unlocked | Type |
|---|---|---|---|---|
| **`MP-01`** | `api/deps.py`, `api/main.py`, `api/schemas.py`, `pipeline/collect/base.py` | Add `X-Compete-API-Key` auth guard + `https://` & private-IP SSRF blocker across HTTP and Playwright collectors. | Command & Controlled Data Access | **Additive** |
| **`MP-02`** | `pipeline/collect/dispatch.py`, `pipeline/extract/runner.py`, `pipeline/cli.py` | Read active competitors/URLs from `raw.competitors` in DuckDB (seeding non-destructively from `config/competitors.yaml`). | Command & Orchestration | **Additive** |
| **`MP-03`** | `api/routers/pipeline.py`, `pipeline/storage/duckdb_store.py`, `api/schemas.py` | Implement in-process 5-stage async job runner (`POST /pipeline/runs`, `GET /pipeline/runs/{id}`, `GET /stats/llm-usage`) with `raw.pipeline_runs` and singleton lock. | Delegation, Orchestration & Monitoring | **Additive** |
| **`MP-04`** | `pipeline/extract/llm.py`, `pipeline/schemas.py`, `pipeline/report/generate.py` | Add XML prompt-injection spotlighting, `Signal` text sanitization, and optional structured `pricing_tiers` field. | Reporting & Security | **Additive** |
| **`MP-05`** | `pipeline/report/alerts.py`, `pipeline/report/generate.py` | Emit HMAC-signed JSON webhooks (`COMPETE_WEBHOOK_URL`) and optional Redis events (`research.compete.*`) on high-sig changes, brief completion, and run failures. | Monitoring & Reporting | **Additive** |
| **`MP-06`** | `business-os/shared/integrations/research_compete_adapter.py` + `compete/Dockerfile` | External FastMCP tool wrapper, Qdrant/PostgreSQL tainted-RAG indexer, and CoS workflow routing high-sig signals to `gpt-researcher`. | All 5 Lenses + Shared Intelligence | **Integration-Only / External** |

---

## 6. Actionable Integration Roadmap & Risk Burn-Down

```mermaid
flowchart TD
    subgraph P1["Phase 1: Security Boundary & Containerization (Week 1)"]
        P1A["MP-01: X-Compete-API-Key Middleware"]
        P1B["MP-01: HTTPS + Private-IP SSRF Blocker"]
        P1C["Author Dockerfile (Python 3.12 + Chromium) & CI Gate"]
    end

    subgraph P2["Phase 2: Unified Command & In-Process Job Engine (Week 2)"]
        P2A["MP-02: Unify Collectors on raw.competitors"]
        P2B["MP-03: 5-Stage Async POST /pipeline/runs + Mutex"]
        P2C["MP-04: Prompt-Injection Spotlighting & Structured Pricing"]
    end

    subgraph P3["Phase 3: Event Push, FastMCP & Shared RAG Sync (Week 3)"]
        P3A["MP-05: Redis & HMAC Webhook JSON Event Emitter"]
        P3B["MP-06: FastMCP Server in shared/integrations/"]
        P3C["Index Tainted Signals & Weekly Briefs into PostgreSQL + Qdrant"]
    end

    subgraph P4["Phase 4: Multi-Agent Research Federation (Week 4)"]
        P4A["CoS Escalates sig >= 4 Signals to GPT-Researcher Deep Dives"]
        P4B["Merge OpenGMB Review Themes for Customer Pain-Point Briefs"]
        P4C["HITL Approval Gate on Strategic CEO Brief Recommendations"]
    end

    P1 --> P2 --> P3 --> P4
```

### Sequenced Execution Phases
1. **Phase 1 — Security Boundary & Containerization (Week 1):** Land `MP-01` (`X-Compete-API-Key` + SSRF DNS/IP/redirect guard), add a multi-service `Dockerfile` (Python 3.12 + `uv` + Playwright Chromium + Next.js Live Mode `NEXT_PUBLIC_STATIC_DATA=0`), and add `.github/workflows/ci.yml`.
   - *Capabilities Unlocked:* Safe network exposure inside `business-os/docker-compose.yml`.
   - *Risks Retired:* `RSK-02` (SSRF), `RSK-04` (unauthenticated API), `RSK-07` (CI drift), `RSK-08` (static-mode mismatch).
   - *Verification:* Automated `TestClient` tests assert `401` without API key, `422`/`403` on `http://127.0.0.1` or `http://169.254.169.254` tracked URLs, and green CI across all pytest + 40 dbt tests.
2. **Phase 2 — Unified Command & In-Process Job Engine (Week 2):** Land `MP-02` (collectors read `raw.competitors`), `MP-03` (in-process 5-stage `POST /pipeline/runs` with `raw.pipeline_runs`, mutex lock, and `GET /stats/llm-usage`), and `MP-04` (XML spotlighting + structured pricing tiers).
   - *Capabilities Unlocked:* Full CoS REST Command, Delegation, Orchestration, and LLM cost/health monitoring.
   - *Risks Retired:* `RSK-01` (extraction prompt injection), `RSK-03` (DuckDB single-writer lock contention), `RSK-05` (per-URL fetch failure visibility), `RSK-06` (pricing fidelity).
   - *Verification:* Integration test creates a competitor via `POST /competitors`, calls `POST /pipeline/runs` (`provider="mock"`), polls `GET /pipeline/runs/{id}` to `succeeded`, and asserts non-empty `/changes` and `/reports`.
3. **Phase 3 — Event Push, FastMCP & Shared Intelligence Sync (Week 3):** Land `MP-05` (Redis/webhook JSON event emitter) and `MP-06` (`shared/integrations/research_compete_adapter.py` exposing MCP tools and indexing tainted signals/reports into `PostgreSQL + Qdrant`).
   - *Capabilities Unlocked:* Real-time event-driven CoS Monitoring, MCP tool discovery, and cross-agent RAG visibility.
   - *Verification:* Contract test verifies HMAC-signed JSON payload on `significance >= 4` extraction and Qdrant vector retrieval with `taint: untrusted_external_web` metadata.
4. **Phase 4 — Multi-Agent Research Federation (Week 4):** Wire CoS LangGraph workflow so high-significance `compete` events automatically delegate deep causal web research to `gpt-researcher`, combine customer review themes from `reputation/OpenGMB`, and synthesize brand-contextualized *"what changed and what to do about it"* briefs gated by HITL approval before executing downstream actions.
   - *Capabilities Unlocked:* 100% realization of `Agents info.md` Research Agent capabilities (`C1`–`C4`).
   - *Verification:* End-to-end federated run from simulated competitor pricing drop in `compete` → `gpt-researcher` dossier → CoS CEO brief action proposal.

---

## 7. Ambiguities & Open Decisions for Architecture Owners (`OPEN`)

1. **`OPEN-01` (Single Unified Research MCP Facade vs. Distinct `compete` & `gpt-researcher` Endpoints):** Confirm whether `shared/integrations/` should expose one unified `research.*` MCP server routing watchlist calls to `compete` and open-query calls to `gpt-researcher`, or two distinct agent toolsets.
2. **`OPEN-02` (First-Party vs. Third-Party Customer Pain-Point Ownership — Capability C3):** Confirm that `reputation/OpenGMB` owns first-party customer review themes while third-party competitor review mining (G2/Trustpilot/Reddit) is handled via scheduled `gpt-researcher` tasks (or an approved review collector in `compete`).
3. **`OPEN-03` (Approved Data Providers for Competitor Paid Ads & Social Buzz — Capabilities C1 & C2):** Decide whether Business OS authorizes paid scraping/API keys (e.g., Meta Ad Library API, SearchAPI/Apify) to cover ad-creative and social-buzz monitoring that `compete`'s `$0` `robots.txt`-compliant scrapers cannot access.
4. **`OPEN-04` (Confirmation of Local DuckDB Retention + Upstream Qdrant/PostgreSQL Sync):** Confirm that preserving `compete`'s embedded DuckDB + dbt warehouse locally while syncing curated signals/briefs to Shared Intelligence (`PostgreSQL + Qdrant`) is approved as the canonical pattern.
5. **`OPEN-05` (Taxonomy & Single-Brand Tenancy Assumption — `ASM-01`):** Confirm one `compete` container/DuckDB instance per brand workspace and standardize baseline references from *"Reviews agent"* (`Agents info.md`) to `agents/reputation` (`OpenGMB`).
