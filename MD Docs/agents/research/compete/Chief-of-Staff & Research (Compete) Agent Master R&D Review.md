# Chief-of-Staff & Research (Compete) Agent Master R&D Review

**Target System:** Research Agent — Continuous Competitive Surveillance Component (`business-os/agents/research/compete`)  
**Underlying Repository:** `compete` (`yassnemo/compete`, v0.1.0, MIT License; paired with sibling `gpt-researcher`)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Certified & Grounded on Exhaustive Code Evidence  
**Artifact Directory:** [`cos-research-compete-review/`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review)

---

## Executive Summary & Feasibility Verdict

We have executed all phases of the R&D Execution Prompt directly against the checked-out `compete` (`yassnemo/compete`) repository, inspecting every development document, ADR (`0001`–`0004`), FastAPI router, pipeline stage, dbt SQL mart, pytest module, and Next.js client surface, and running three adversarial refutation audits.

### Primary Takeaways:
1. **Deterministic Competitive Watchlist & Warehouse (`EXISTS`):** By explicit design (`docs/adr/0003-deterministic-pipeline.md#L14-L20`), `compete` is a reproducible 5-stage competitive-surveillance pipeline (`sync-competitors` → `collect` → `extract` → `dbt build` → `report` in `pipeline/cli.py#L129-L172`) rather than a free-roaming web agent. It monitors static HTML, Playwright JS pages, RSS feeds, and Greenhouse/Lever/Ashby job boards, gates LLM spend behind a two-stage snapshot diff (SHA-256 hash + 0.90 cosine similarity in `pipeline/detect/change.py#L41-L102`), enforces Pydantic `Signal` extraction via `instructor` with local **Ollama** support (`pipeline/extract/llm.py#L180-L197`), and runs 40+ dbt quality assertions over an embedded DuckDB + Parquet warehouse.
2. **Clear `Compete` vs. `GPT-Researcher` Domain Arbitration (`PARTIAL` per-repo / Complementary Pair):** Across the four Research Agent capabilities in `Agents info.md#L106-L118`, `compete` owns continuous competitor URL/pricing/launch/hiring surveillance (**C1**) and automated weekly change briefs (**C4** *"what changed"*). Sibling **`gpt-researcher`** owns on-demand open-web trend search (**C2**) and multi-source causal deep-dives, while customer review pain-point themes (**C3**) and brand-aware strategic counter-moves (**C4** *"what to do about it"*) are fulfilled by federating `reputation/OpenGMB`, `gpt-researcher`, and Shared Intelligence (`PostgreSQL + Qdrant`).
3. **Typed OpenAPI Reporting & Marts Surface (`READY`):** FastAPI exposes 11 read endpoints (`api/routers/{analytics,signals,competitors,reports}.py`) delivering paginated `Signal` and `Change` feeds with SQL-computed `weighted_significance` (`warehouse/dbt/models/marts/fct_changes.sql#L25-L33`), competitor pricing/hiring/cadence series, KPI rollups (`GET /stats/overview`), and weekly Markdown/PDF executive briefs (`GET /reports/{id}`, `GET /reports/{id}/pdf`) ready for immediate Chief of Staff (CoS) consumption.
4. **Split-Brain Config & Truncated REST Run Endpoint Block Dynamic Command (`PARTIAL`):** Code inspection uncovered two critical defects: (a) `POST /competitors` writes solely to `raw.competitors` (`api/repository.py#L105-L125`) while `collect_all` scrapes solely from `config/competitors.yaml` on disk (`pipeline/collect/dispatch.py#L66`), meaning REST-added competitors are never collected; and (b) `POST /pipeline/run` (`api/routers/pipeline.py#L14-L32`) triggers only `run_extraction` without `run_id` tracking — skipping collection, `dbt build` mart updates, and report generation.
5. **Security & Protocol Absences Require Posture B (`ABSENT` → Contract-First Additive Extension):** `compete` has zero API authentication or multi-tenancy (`api/deps.py#L10-L11`, `docs/ROADMAP.md#L400-L401`), zero SSRF filtering on `TrackedURLModel.url` (`api/schemas.py#L35`), zero MCP tools (`0` hits), and zero structured Redis/webhook JSON event push (`pipeline/report/alerts.py#L51`). We recommend **Option B: Contract-First Additive Extension** (~390 LOC across 5 additive in-repo changes + 1 external FastMCP/Qdrant adapter).

---

## 4×5 Integration Readiness Matrix

| Integration Channel \ CoS Capability Lens | Command (Issue / Authorize) | Delegation (Hand off & Track) | Orchestration (Multi-step & Idempotent) | Monitoring (Events & State) | Reporting (Stats & Audit) |
|---|---|---|---|---|---|
| **FastAPI REST HTTP API** (`api/main.py`, `api/routers/*`) | **1 – Partial**<br>CRUD & `/pipeline/run` exist, but zero auth, `competitors.yaml` split-brain (`dispatch.py#L66`), and partial run trigger. | **1 – Partial**<br>HTTP `202` `BackgroundTasks` (`pipeline.py#L25-L32`) returns no `run_id`, status endpoint, or cancel hook. | **1 – Partial**<br>Thread-locked `ApiDB` reads (`api/db.py#L28`), but `/pipeline/run` omits `collect`/`dbt`/`report` and lacks `Idempotency-Key` or mutex. | **1 – Partial**<br>Pull polling via `/health`, `/changes`, `/stats/overview`; no cursor feed, SSE, or failure route. | **2 – Ready**<br>Typed OpenAPI marts, filtered signals/changes, pricing/hiring/cadence series, and Markdown/PDF briefs. |
| **Typer CLI & Python Pipeline** (`pipeline/cli.py`, `pipeline/*`) | **2 – Ready**<br>9 non-interactive CLI subcommands (`run-all -p ollama -n 25`, `collect -c <id>`) with env `Settings`. | **1 – Partial**<br>Blocking synchronous subprocess execution only; Rich ANSI output without `--json`. | **2 – Ready**<br>`run-all` chains all 5 stages idempotently (`(url, source_hash)` skip + `INSERT OR REPLACE`), gated by single-writer DuckDB lock. | **1 – Partial**<br>`raw.llm_calls` logs tokens/latency/errors (`duckdb_store.py#L88-L100`), but `compete status` is human-only text. | **2 – Ready**<br>Materializes 6 dbt marts, `raw.reports` Markdown briefs, and `export_static_data.py` JSON bundles. |
| **MCP Server / Agent Tools** *(Negative Audit)* | **0 – Absent**<br>`0` hits for `\bmcp\b\|fastmcp\|modelcontextprotocol`. | **0 – Absent**<br>No MCP task leasing or async job tools (`0` hits). | **0 – Absent**<br>No MCP workflow tools (`0` hits). | **0 – Absent**<br>No MCP resource subscriptions (`0` hits). | **0 – Absent**<br>No MCP read tools over signals or briefs (`0` hits). |
| **Webhooks / Alerts & Event Bus** (`pipeline/report/alerts.py`) | **0 – Absent**<br>No inbound command webhook receiver (`0` routes). | **0 – Absent**<br>No Redis/queue task consumer (`0` hits for `redis\|celery`). | **0 – Absent**<br>No transactional outbox or Redis pub/sub (`0` hits). | **1 – Partial**<br>`notify()` (`alerts.py#L76-L105`) pushes `sig >= 4` alerts to Slack/SMTP, but only as unstructured human prose. | **0 – Absent**<br>Report generator (`generate.py#L116-L177`) emits no completion webhook or event. |

---

## Key Registers & Findings

### Top Verified Gaps (`FACT`)
- **`GAP-01` (Split-Brain Competitor Persistence):** `POST /competitors` writes only `raw.competitors` (`api/repository.py#L105-L125`), whereas `collect_all` (`pipeline/collect/dispatch.py#L66`) and `run_extraction` (`pipeline/extract/runner.py#L84`) read `config/competitors.yaml` from disk, causing REST-added competitors to never be scraped.
- **`GAP-02` (Incomplete `POST /pipeline/run` & Missing Async Job API):** `api/routers/pipeline.py#L14-L32` executes only `run_extraction()` in fire-and-forget `BackgroundTasks` without `collect`, `dbt build`, `report`, `run_id` tracking, or concurrency locking.
- **`GAP-03` (Zero Inbound Auth, Tenancy, or SSRF Filtering):** All 16 FastAPI endpoints run without authentication (`api/deps.py#L10-L11`), DuckDB tables lack tenant scoping (`docs/ROADMAP.md#L400-L401`), and `TrackedURLModel.url` (`api/schemas.py#L35`) accepts arbitrary internal URLs.
- **`GAP-04` (No MCP Tool Server):** Zero MCP server/tool definitions exist in `compete/` (`0` hits for `\bmcp\b|fastmcp`).
- **`GAP-05` (No Structured JSON Webhooks or Redis Event Bus):** `pipeline/report/alerts.py#L51` posts human Slack strings (`{"text": text}`) rather than typed JSON envelopes or Redis events (`0` hits for `redis`).
- **`GAP-06` & `GAP-07` (Unexposed `raw.llm_calls` Telemetry & Disconnected Shared Intelligence):** LLM token/failure logs have no REST route, and local DuckDB embeddings have zero sync to Business OS `PostgreSQL + Qdrant`.

### Top Risks & Mitigations
- **`RSK-01` (Scraped-Competitor Indirect Prompt Injection — High):** Untrusted scraped page text (6,000 chars) enters `LLMClient.extract_signal` (`pipeline/extract/llm.py#L71-L84`) and extracted titles enter `_llm_narrative` (`pipeline/report/generate.py#L69-L74`). *Mitigation:* XML spotlighting delimiters, URL/directive stripping on `Signal`, `taint: untrusted_external_web` tags in Qdrant, and HITL T2/T3 approval before acting on competitive alerts.
- **`RSK-02` (SSRF via Unvalidated `tracked_urls` in `httpx` & Headless Chromium — Critical):** `httpx.get(..., follow_redirects=True)` (`pipeline/collect/static.py#L42-L47`) and Playwright Chromium (`dynamic.py#L44-L55`) can probe internal Docker containers or cloud metadata IPs. *Mitigation:* Enforce `https://` + DNS/IP private-range blocking in `Collector` and isolate container egress.
- **`RSK-03` (DuckDB Single-Writer File-Lock Contention — High):** `compete-api` holds an open read-write `ApiDB` handle (`api/db.py#L26`), causing OS file-lock crashes if `compete run-all` is spawned externally. *Mitigation:* Execute all 5 pipeline stages in-process inside `compete-api` behind a singleton run lock (`MP-03`).
- **`RSK-04` (Unauthenticated API & Token Spend Amplification — High):** Open write endpoints allow competitor deletion or paid LLM loops. *Mitigation:* Mandatory `X-Compete-API-Key` header + daily token budget circuit breaker over `raw.llm_calls`.
- **`RSK-05` & `RSK-07` (Anti-Bot Scraping Blind Spots & Limited Upstream Maintenance — Medium-High):** `robots.txt`/WAF blocks fail silently (`dispatch.py#L87-L89`), and `yassnemo/compete` lacks PR CI (`docs/ROADMAP.md#L31-L34`). *Mitigation:* Surface per-URL fetch failure streaks so CoS delegates blocked domains to `gpt-researcher`, maintain fork under MIT, and add `.github/workflows/ci.yml`.

---

## Prioritized Engineering Roadmap

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Security Boundary & Containerization (Week 1)"]
        P1_1["MP-01: X-Compete-API-Key Auth Guard"]
        P1_2["MP-01: HTTPS + Private-IP SSRF Blocker"]
        P1_3["Dockerfile (Python 3.12 + Chromium) & CI Workflow"]
    end

    subgraph Phase2["Phase 2: Unified Command & In-Process Job Engine (Week 2)"]
        P2_1["MP-02: Unify Collectors on raw.competitors"]
        P2_2["MP-03: 5-Stage Async POST /pipeline/runs + Mutex"]
        P2_3["MP-04: Prompt-Injection Spotlighting & Structured Pricing"]
    end

    subgraph Phase3["Phase 3: Event Push, FastMCP & Shared RAG (Week 3)"]
        P3_1["MP-05: Redis & HMAC Webhook JSON Event Emitter"]
        P3_2["MP-06: FastMCP Research Adapter in shared/integrations/"]
        P3_3["Index Tainted Signals & Weekly Briefs into PostgreSQL + Qdrant"]
    end

    subgraph Phase4["Phase 4: Multi-Agent Research Federation (Week 4)"]
        P4_1["CoS Routes sig >= 4 Signals to GPT-Researcher Deep Dives"]
        P4_2["Combine OpenGMB Review Themes for Pain-Point Synthesis"]
        P4_3["HITL Approval Gate on CEO Brief Strategic Actions"]
    end

    Phase1 --> Phase2 --> Phase3 --> Phase4
```

1. **Phase 1: Security Boundary & Containerization (Week 1)**
   - **Goal:** Harden `compete-api` for safe deployment on the `business-os/docker-compose.yml` network.
   - **Steps:** Add `X-Compete-API-Key` dependency in `api/deps.py`; block non-HTTPS and RFC1918/loopback/link-local IPs in `pipeline/collect/base.py` (including redirect and Playwright interceptors); author `Dockerfile` with Python 3.12, `uv`, Playwright Chromium, and `NEXT_PUBLIC_STATIC_DATA=0`; add `.github/workflows/ci.yml`.
   - **Verification:** `pytest` asserts `401` on unauthenticated calls, `422`/`403` on `http://127.0.0.1` and `169.254.169.254` URLs, and 100% pass across Python + 40 dbt tests.
2. **Phase 2: Unified Command & In-Process 5-Stage Job Engine (Week 2)**
   - **Goal:** Eliminate split-brain competitor storage (`GAP-01`) and DuckDB cross-process locking (`RSK-03`) while unlocking full async CoS delegation (`GAP-02`).
   - **Steps:** Refactor `collect_all` and `build_hints` to read `raw.competitors` from DuckDB (`MP-02`); add `raw.pipeline_runs`, in-process mutex lock, `POST /pipeline/runs` (running `collect` → `extract` → `dbt build` → `report`), `GET /pipeline/runs/{id}`, and `GET /stats/llm-usage` (`MP-03`); add XML spotlighting and structured `pricing_tiers` (`MP-04`).
   - **Verification:** End-to-end `TestClient` test adds a competitor via `POST /competitors`, triggers `POST /pipeline/runs` (`provider="mock"`), polls `GET /pipeline/runs/{id}` to completion, and confirms populated `/changes` and `/reports`.
3. **Phase 3: Event Push, FastMCP Wrapper & Shared Intelligence Sync (Week 3)**
   - **Goal:** Connect `compete` to the Business OS Redis event bus, MCP tool plane, and `PostgreSQL + Qdrant` knowledge layer.
   - **Steps:** Extend `pipeline/report/alerts.py` and `generate.py` to emit HMAC-signed JSON webhooks and Redis `research.compete.*` events (`MP-05`); build `business-os/shared/integrations/research_compete_adapter.py` exposing FastMCP tools and indexing tainted signals/weekly briefs into `PostgreSQL + Qdrant` (`MP-06`).
   - **Verification:** Contract tests confirm Redis/webhook JSON schema fidelity and Qdrant retrieval with `taint: untrusted_external_web` metadata.
4. **Phase 4: Multi-Agent Research Federation (Week 4)**
   - **Goal:** Deliver all four `Agents info.md` Research capabilities (`C1`–`C4`) under Chief-of-Staff orchestration.
   - **Steps:** Configure CoS LangGraph workflow to trigger `gpt-researcher` deep-dive investigations whenever `compete` emits a `weighted_significance >= 4` change, merge customer pain-point themes from `reputation/OpenGMB`, and generate brand-contextualized *"what changed and what to do about it"* CEO briefs with HITL approval gates.
   - **Verification:** Federated integration scenario verifying high-significance competitor signal → `gpt-researcher` cited dossier → CoS CEO brief action proposal.

---

## Deliverables & Certified Artifacts

All certified technical review artifacts reside outside the target repository under `MD Docs/agents/research/compete/`:

| Artifact File | Contents & Verification Highlights |
|---|---|
| [`cos-research-compete-rnd-execution-prompt.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-rnd-execution-prompt.md) | Self-contained R&D Execution Prompt (Sections `0`–`8` + `Appendix A`) tailored to `compete` and Research capability arbitration. |
| [`review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/review-report.md) | **Master R&D Report** synthesizing 7-element mapping, interface audit, 4×5 matrix, registers, ranked modification points, and Mermaid roadmap. |
| [`source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/source-comprehension.md) | Verbatim extraction of 7 elements, 4-capability decomposition arbitrating `compete` vs. `gpt-researcher` vs. `OpenGMB`, glossary, and 5 `OPEN` items. |
| [`research-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/research-architecture-mapping.md) | 7-element mapping table, element-by-element realization narratives, and explicit `Compete` vs. `GPT-Researcher` capability ownership statement. |
| [`project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/project-inspection.md) | Exhaustive `FACT` harvest citing 40+ repo files: 16 FastAPI handlers, 9 CLI commands, 4 ADRs, 10 dbt models, 7 test files, UI views, and 8 negative grep proofs. |
| [`integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/integration-assessment.md) | Complete `4×5` CoS integration readiness matrix across all 20 channel × lens cells, deep-dive evaluations, and top-5 CoS feasibility drivers. |
| [`gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/gap-risk-dependency-analysis.md) | 8 verified Gaps (`GAP-01..08`), 8 Risks (`RSK-01..08` with code-grounded mitigations), 8 runtime/target dependencies, and 6 ranked modification points (`MP-01..06`). |
| [`worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/worklog.md) | ReAct execution cycles `0`–`5`, 3 executed Phase 6 adversarial refutation tests, 10-claim `FACT` spot-check, evidence ledger, and `A1`–`A9` checklist. |
