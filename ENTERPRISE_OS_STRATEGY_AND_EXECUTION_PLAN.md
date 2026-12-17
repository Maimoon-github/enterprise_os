# `business-os` — Strategic Architecture & Multi-Agent Execution Plan

**Document Role:** Single Source of Truth for Architecture, Decisions, Sequencing, Governance, Multi-Agent Delegation & Verification  
**Repository Root:** `/home/maimoon_amin/Antigravity code/enterprise_os` (branch `brand-operations-os`)  
**Target System:** `business-os/` — Local-First Federated Multi-Agent Enterprise Business OS  
**Status:** `[RECOMMENDATION]` Strategy Blueprint — **Awaiting User Sign-Off Before Phase 0/1 Execution**  
**Baseline Date:** 2026-12-17  

---

## 1. Document Governance, Scope & Epistemic Legend

### 1.1 Epistemic Status Tags
Every non-trivial claim in this strategy uses explicit status tags so verified reality is never conflated with plans or open questions:
- **`[FACT]`** — Directly observed in files under `MD Docs/`, cloned repositories under `business-os/agents/`, or host/git/Ollama CLI output during this audit.
- **`[ASSUMPTION]`** — Reasonable planning baseline not yet verified at runtime (e.g., future host Docker provisioning, external API sandbox availability).
- **`[RECOMMENDATION]`** — Evidence-backed architectural, protocol, or sequencing proposal from the Lead Orchestrator and Ollama Architecture Coordinator.
- **`[UNRESOLVED DECISION]`** — Policy, licensing, budget, or infrastructure choice requiring explicit user sign-off (`DEC-01`..`DEC-06` in Section 10).

### 1.2 Verified Audit Coverage
- `[FACT]` **101 / 101** Markdown documents under `MD Docs/` inspected: 3 top-level governance documents (`Recommended architecture.md`, `Agents info.md`, `Verified Open-Source Repository Shortlist.md`) and 98 domain R&D files across 10 repository suites.
- `[FACT]` **10 / 10** cloned repositories under `business-os/agents/` verified directly on disk (directory presence, `.git` boundary, `LICENSE*`, manifests/lockfiles, Docker/Compose files, MCP servers, OpenAPI specs, and port bindings).
- `[FACT]` This document **links** to source R&D documents instead of duplicating their line-by-line inventories, and **supersedes** conflicting or outdated claims identified across the `MD Docs/` corpus (Section 2.3).

### 1.3 Multi-Agent Orchestration Operating Charter
- **Role Separation (`[RECOMMENDATION]` + Mandatory User Rule):**
  - **Lead Orchestrator (Parent Agent):** Owns global planning, scope governance, dependency ordering, conflict resolution, HITL escalation, and independent verification of real diffs and test outputs. Never accepts unverified sub-agent claims.
  - **Custom Local Ollama Sub-Agents (Exclusive Execution Workforce):** All delegated codebase research, architecture stress-testing, code/config implementation, and independent QA review are routed **exclusively** to the custom Ollama sub-agents (`ollama-coordinator`, `ollama-research-analyst`, `ollama-coding-engineer`, `ollama-reviewer-tester`) via the `ollama-agent` MCP server. Built-in cloud `research` or `self` sub-agents MUST NOT be invoked.
- **Host & Ollama Resource Guardrails (`[FACT]` + `[RECOMMENDATION]`):**
  - Host hardware: Linux, 12 vCPU, 30 GiB RAM (`~21 GiB` available), `161 GiB` free disk, `8.0 GiB` GPU VRAM (`~6.0 GiB` Ollama budget).
  - Ollama engine (`v0.40.22`): `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_NUM_PARALLEL=3`. All concurrent workers in a batch MUST share **one model** (`qwen3.5:9b-q4_K_M`, ~75% GPU / partial CPU offload) and **identical `num_ctx`** (omit `num_ctx` or pin identically to avoid 10–30s reload stalls).
  - Concurrency & Hygiene: Max **1–2 concurrent Ollama workers** on **disjoint `workspace_path`s** (never `/` or `$HOME`); `max_turns` 8–12; compact structured JSON/summary reports only; mandatory `ollama_end_session` at task completion.

---

## 2. Verified Current-State Audit & Cross-Document Discrepancies

### 2.1 Host Toolchain & Runtime Audit (`[FACT]`)
| Component | Observed Host State | Impact on `business-os` |
|---|---|---|
| **Python / Node** | `python3 3.14.4`, `node v26.13.1`, `npm`, `corepack` installed | Version skew vs repo pins (`compete` `>=3.12,<3.13`, `chattermate` `3.12`, `OpenBooks`/`OpenGMB`/`postiz` Node `22`, `inbox-zero` Node `24`) — resolve via Docker containers, not host globals. |
| **Ollama** | `ollama v0.40.22` active at `http://127.0.0.1:11434`, `qwen3.5:9b-q4_K_M` loaded | Ready for local agent execution and Ollama-capable agents (`chattermate`, `chopify`, `inbox-zero`, `compete`, `gpt-researcher`). |
| **Container & Build Tools** | `docker`, `podman`, `nerdctl`, `docker compose`, `psql`, `redis-cli`, `qdrant`, `uv`, `poetry`, `pip`, `pnpm`, `yarn`, `ffmpeg` **NOT installed** | **Phase 0 Hard Blocker (`DEC-03`):** Containers and multi-runtime agents cannot boot or verify locally until Docker Engine + Compose v2 (plus `uv`/`ffmpeg` if running host-side CLI tests) are provisioned. |

### 2.2 Repository Boundary & Scaffold Reality (`[FACT]`)
- `business-os/chief-of-staff/`, `business-os/dashboard/`, `business-os/infrastructure/`, and `business-os/shared/{knowledge,events,integrations}/` contain **only `.gitkeep`**; `business-os/docker-compose.yml` is an empty stub (`version: "3.9"`, `services: {}`).
- `enterprise_os` (`brand-operations-os` branch) tracks **17,828 files** under `business-os/agents/` directly in one parent Git tree, with **0 `.gitmodules` files** and **0 nested `.git` directories/files** across all 10 repos.
- *Governance Note:* This physical layout diverges from [Recommended architecture.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/Recommended%20architecture.md) (*"parent workspace with independently version-controlled repositories"*). Until `DEC-04` decides whether to convert them to submodules/subtrees, Phase 0 must record an upstream provenance manifest (`repo_url`, tag/license, patch policy) and forbid unapproved edits inside vendored directories.

### 2.3 Master Cross-Document Contradictions & Code-vs-Doc Discrepancies (`[FACT]`)
| # | Affected Domain / Doc | Verified Contradiction or Gap Found on Disk | Governing Architectural Resolution (`[RECOMMENDATION]`) |
|---|---|---|---|
| **1** | **Inbox (`inbox-zero`)** | Review docs mention AGPL-3.0 + separate `ee/` billing license but omit **lines 10–35 of `inbox-zero/LICENSE`**: an explicit **Commercial Monetization Restriction** and **Enterprise Use Limitation (>=5 employees/contractors/users)** requiring a paid Inbox Zero Inc. license. Also `apps/web/package.json` `build` sets `NODE_OPTIONS=--max_old_space_size=16384`. | Flag as **P0 Gate `DEC-02`**. Keep strictly isolated via HTTP/OAuth PKCE; isolate Next.js builds from concurrent heavy containers on the 30 GiB host. |
| **2** | **Marketing (`postiz-app`, `chopify`) & Finance (`OpenBooks`)** | All 10 Finance docs, all 9 Postiz docs, and all 9 Chopify docs omit the repo license name. On-disk `LICENSE` files prove **`OpenBooks` = `AGPL-3.0-only`**, **`postiz-app` = `AGPL-3.0`**, **`chopify` = `MIT`**. Postiz's `review-report.md` recommends editing 6+ files inside `postiz-app` without AGPL-3.0 analysis. | Enforce **container/network-boundary isolation** for all 3 AGPL-3.0 repos (`OpenBooks`, `postiz-app`, `inbox-zero`). Default Postiz to **Consume-Only + external `shared/integrations/` adapter** unless source-disclosure compliance is explicitly accepted. |
| **3** | **Marketing (`postiz` vs `chopify`)** | (a) `chopify/review-report.md` claims C4 analytics is unimplemented across the marketing tree, contradicting `postiz/review-report.md` (`GET /public/v1/analytics/*`, Rating 2 Ready). (b) **Both** marketing `review-report.md` files propose a direct `Chopify -> Postiz` bridge in `agents/marketing/bridge/`, violating `Recommended architecture.md` (*"Agents don't need to know each other"*). (c) Neither has a top-level `Master R&D Review.md`; Chopify's report mislinks `cos-marketing-review/`. | Synthesize **one unified `Chief-of-Staff & Marketing Agent Master R&D Review.md`** at the start of Phase 4 (**Decision #4**): **Chopify = C2**, **Postiz = C1/C3 + C4 raw metrics**, and **CoS mediates every Chopify -> Postiz handoff** (no direct bridge). |
| **4** | **Research (`compete` vs `gpt-researcher`)** | `compete` docs name the high-significance alert `research.compete.signal_detected`, whereas `gpt-researcher` docs name it `research.compete.high_significance_signal`. Also `compete` route counts vary (`13` vs `16`). | Standardize the canonical Redis Streams event name in Phase 1/3 to **`research.compete.signal_detected`** with `significance >= 4` in the payload. |
| **5** | **Support (`chattermate.chat`)** | Upstream `README.md#L342` claims *"Outbound ticket webhooks"* (**refuted**: 0 outbound dispatchers in OSS code). Upstream docs instruct `cmat_` PAT usage, which fails `401` in OSS because `app.enterprise.services.pat` is in absent private submodules. Shopify store auth sets `current_user = None`, bypassing per-user RBAC. | Never depend on `cmat_` PATs or native outbound webhooks; use service-user JWT + custom OSS RBAC role (`Phase 5.2`) and reverse-MCP Commerce/Calendar server hosted by CoS. |
| **6** | **Research (`gpt-researcher`)** | Root `LICENSE` is `Apache-2.0` while `pyproject.toml`/`package.json` declare `MIT`; `Dockerfile` uses `python:3.14-slim-bookworm` vs `.python-version` `3.12.1`; `mcp-server/` has only a README (moved to external `gptr-mcp`). **Critical security blockers:** Compose runs `user: root`, WS `mcp_configs` enables unauthenticated stdio RCE (`MCP_ALLOWED_ROOT_PATHS` unenforced), 30x redirects bypass `validate_url()` SSRF checks, `/upload/` path safety regressed, `POST /report/` drifts from WS params. | **Hard Gate before Phase 5.8:** Harden image (`non-root`), disable WS `mcp_configs` stdio execution, enforce redirect-safe SSRF + upload path sanitization, and disable `POST /report/` drift in favor of WS/SDK wrapped by `research_gptr_adapter.py`. |
| **7** | **Finance (`OpenBooks`)** | Docs claim zero LLM credentials (`D-100`), while `providers/extraction/anthropic.ts` exists on disk (verified as a **throwing unimplemented stub**; self-host uses `deterministic.ts`). Docs cite phantom `providers/queue/sqs.ts` (SQS exists in Terraform only). `GAP-05`/`GAP-07` IDs drift across docs; Master Review contains stale `/home/maimoon-amin/Research/...` links. | Use `EXTRACTION_PROVIDER=deterministic` and `QUEUE_PROVIDER=in-process`; rely on `gap-risk-dependency-analysis.md` register IDs (`GAP-01`..`GAP-07`). |
| **8** | **Inbox (`inbox-zero`)** | Master R&D Review leaks 99 lines of raw execution logs (`#L1-L99`), misstates 11 vs 8 phases, and has stale links. Review docs omit built-in Ollama (`ollama-guidance.ts`), public booking links (`packages/scheduling`), and local emulators (`emulate:{google,microsoft,llm}`), and conflict on `MAIL_OPERATIONS` vs `MAIL_EXECUTE` and `OPEN-03`. `redis/subscriber.ts` exists (internal SSE, not cross-agent bus). | Standardize scope name to **`MAIL_EXECUTE`**; leverage `emulate:*` scripts in offline Phase 5.6 CI; bridge rule `CALL_WEBHOOK` (with SSRF allowlist or CoS relay) into Redis Streams. |
| **9** | **Sales (`AgentSDR`)** | `gap-risk-dependency-analysis.md` ASCII diagram vs table swap `MOD-05` and `MOD-06`. Verified `/api/debug-env/route.ts` IS protected by `withOrgContext` (not unauthenticated). `internalScheduler.ts` lacks distributed locks. | Pin `AgentSDR` to **`replicas: 1`**; follow the table/Master Review `MOD-01..MOD-05` definitions; never bypass `channelRules` or human-send CRM invariants. |
| **10** | **Reputation (`OpenGMB`) & Receptionist (`lobbystack`)** | `OpenGMB` `aiReplies.ts#L78-L86` fails to escape `</source>` in untrusted reviews. `lobbystack` hardcodes `store: true` on OpenAI `gpt-live-1` (30-day OpenAI audio retention unless ZDR is enabled, which breaks WAV recording archival) and rejects host `PLATFORM_API_KEYS` (`403`) on `/api/mcp`. **Four repos** (`OpenGMB`, `lobbystack`, `postiz-app`, `inbox-zero`) block RFC1918/Docker HTTP webhooks via SSRF guards. | Land `OpenGMB` 8-line `MP-03` before any 4–5★ auto-publish; resolve `lobbystack` `DEC-05` (ZDR vs retention); use adapter polling or explicit internal-network SSRF allowlists across Phase 3/5. |

---

## 3. Target Hub-and-Spoke System Architecture

### 3.1 Six-Layer Hub-and-Spoke Topology

```mermaid
flowchart TD
    BP["Layer 1: Business Platform (Shopify-Parity Simulator -> Live Shopify)"]
    SI["Layer 2: Shared Intelligence (PostgreSQL 16 + Qdrant + Redis 7 Streams)"]
    IL["Layer 3: Integration Layer (AgentAdapter ABC, Event Envelope, Auth/HITL, Polling/SSRF Bridge)"]
    COS["Layer 4: Chief of Staff (Python 3.12 + LangGraph + FastAPI Orchestrator)"]
    UI["Layer 6: Executive Control Surface (Next.js + TypeScript Dashboard)"]

    subgraph Spokes["Layer 5: Isolated Autonomous Spokes (Private Docker Networks, Zero Direct Edges)"]
        F["5.1 Finance: OpenBooks (AGPL-3.0, MCP + REST)"]
        S["5.2 Support: chattermate.chat (Apache-2.0, REST + Reverse MCP)"]
        R["5.3 Reputation: OpenGMB (MIT, MCP + REST)"]
        M["5.4 Marketing: chopify (MIT) + postiz-app (AGPL-3.0)"]
        SA["5.5 Sales: AgentSDR (MIT, REST, replicas=1)"]
        IN["5.6 Inbox: inbox-zero (AGPL-3.0 + Commercial Terms, OAuth MCP + REST)"]
        RE["5.7 Receptionist: lobbystack (MIT, MCP + REST)"]
        RS["5.8 Research: compete (MIT) + gpt-researcher (Apache-2.0)"]
    end

    BP -->|"Signed Webhook / Parity Events"| COS
    UI <-->|"REST / SSE / HITL Approvals"| COS
    COS <-->|"State, Vector RAG, Durable Streams"| SI
    COS <-->|"Uniform AgentAdapter Calls"| IL
    IL <-->|"MCP / REST / Polling"| F
    IL <-->|"REST + CoS MCP Server"| S
    IL <-->|"MCP / REST + Poller"| R
    IL <-->|"CLI-HTTP / REST draft-only"| M
    IL <-->|"REST + Event Poller"| SA
    IL <-->|"OAuth MCP / REST / Webhook"| IN
    IL <-->|"MCP / REST + Export"| RE
    IL <-->|"Hardened REST / WS / SDK"| RS
```

### 3.2 Strict Isolation & License-Containment Invariants (`[RECOMMENDATION]`)
1. **Zero Horizontal Spoke Communication:** No department container may hold credentials, URLs, network routes, or Python/TS imports for any other department. Both `Chopify -> Postiz` (Marketing) and `compete -> gpt-researcher` (Research) MUST flow exclusively through **Chief of Staff**.
2. **Docker Network Segmentation:** Create one shared `cos-mesh` bridge network plus 8 isolated internal networks (`net-finance`, `net-support`, `net-reputation`, `net-marketing`, `net-sales`, `net-inbox`, `net-receptionist`, `net-research`). Each agent's internal DB (MySQL/Postgres/DuckDB), Redis, Elasticsearch, and workers attach **only** to their domain's private network; **only** each agent's HTTP/MCP/adapter boundary joins `cos-mesh`.
3. **AGPL-3.0 Process & Data Boundary:** `OpenBooks`, `postiz-app`, and `inbox-zero` run strictly as separate network containers with their own databases. `chief-of-staff/` and `dashboard/` communicate with them solely across HTTP/MCP/webhook APIs — never via shared source imports or shared DB tables.

### 3.3 Canonical Non-Overlapping Host Port Allocation & Compose Profiles (`[RECOMMENDATION]`)
Because multiple upstream Compose files collide on host ports `3000`, `8000`, `8080`, `5432`, `6379`, and `80`, the root `business-os/docker-compose.yml` + `infrastructure/compose/*.yml` MUST standardize all host bindings (binding `127.0.0.1` by default) and gate departments behind Docker Compose **`profiles`**:

| Compose Profile | Service(s) | Host Port Mapping (`127.0.0.1`) | Internal Container Port / Network Note |
|---|---|---|---|
| `core` | `shared-postgres` (PG 16) | `15432:5432` | Core shared state/ledger on `cos-core` |
| `core` | `shared-qdrant` | `16333:6333`, `16334:6334` | Shared RAG vectors (HTTP + gRPC) |
| `core` | `shared-redis` (Redis 7) | `16379:6379` | Durable Streams (`XADD`/`XREADGROUP`), locks, idempotency |
| `core` | `platform-simulator` | `18010:8010` | Local Shopify-parity webhook & order state simulator |
| `core` | `chief-of-staff` (FastAPI/LangGraph) | `18000:8000` | Central hub on `cos-core` + `cos-mesh` |
| `dashboard` | `dashboard` (Next.js/TS) | `13000:3000` | Executive UI talking strictly to `chief-of-staff` |
| `finance` | `openbooks-web` / `openbooks-api` | `18100:80`, `18101:3000` | Internal MySQL 8.4 (`net-finance`, optional dev `13307:3306`) |
| `support` | `chattermate-ui` / `chattermate-api` | `18200:3000`, `18201:8000` | Internal PG+pgvector & Redis unpublished (`net-support`) |
| `reputation` | `opengmb-web` / `opengmb-mcp` / `worker` | `18300:3000`, `18301:3100`, `18302:3200` | Internal PG unpublished (`net-reputation`) |
| `marketing` | `postiz-app` / `temporal-ui` / `chopify` | `18400:5000`, `18401:8080`, `18410:8765` | Temporal (`7233`), ES, PG, Redis unpublished (`net-marketing`) |
| `sales` | `agentsdr-app` (`replicas: 1`) | `18500:3000` | Internal PG 18 unpublished (`net-sales`) |
| `inbox` | `inbox-zero-web` | `18600:3000` | Internal PG/Redis/SRH unpublished (`net-inbox`) |
| `receptionist` | `lobbystack-admin` / `worker` | `18700:3000`, `18701:3002` | Internal PG+pgvector/Redis/MinIO unpublished (`net-receptionist`) |
| `research` | `compete-api` / `ui` / `gptr-api` / `ui` | `18800:8000`, `18801:3000`, `18810:8000`, `18811:3000` | DuckDB internal to `compete`; `gptr` hardened non-root |

**30 GiB RAM / 8 GiB VRAM Resource Policy (`[RECOMMENDATION]` + `[ASSUMPTION]`):** Never start all 10 repos simultaneously on this workstation. `[ASSUMPTION]` Based on ~21 GiB available RAM, running `core` + `dashboard` + **1–2 active department profiles** concurrently stays within budget once `mem_limit` caps are verified at runtime; never run `inbox-zero`'s `16384 MB` Next.js build concurrently with Postiz's 9-service Temporal+Elasticsearch stack or heavy Ollama workloads.

---

## 4. Master Repository, License, Runtime & Integration Inventory

Ordered strictly in Phase 5 integration sequence (`[FACT]` + `[RECOMMENDATION]`):

| Order | Domain & Repo | Verified License & Flag | Stack / DB / Container Status | Native MCP / REST / Outbound Events | Posture (`[RECOMMENDATION]`) | Top P0/P1 Gate |
|---|---|---|---|---|---|---|
| **5.1** | **Finance**<br>`OpenBooks` | **`AGPL-3.0-only`** (`LICENSE`) | Node `22` / Yarn 4 / Fastify / Kysely / MySQL 8.4; `Dockerfile` + `compose` present; 2,859 tests (`ci.yml.disabled`) | **MCP Host** (`POST /mcp`, 8 propose-only tools); **OpenAPI** 3.1 (`openapi.json`, 222 paths, `Idempotency-Key`); **Pull-only** `GET /v1/change-feed` | **Posture B (Isolated)** — Day-1 zero-mod `obk_` API + MCP, later additive MCP/outbox PRs | AGPL container boundary; `actorType='automation'`; withhold `disbursements.issue` |
| **5.2** | **Support**<br>`chattermate.chat` | **`Apache-2.0`** Open-Core (`LICENSE` + DCO) | Python `3.12` / FastAPI / Agno / Vue 3 / PG 16+`pgvector` / Redis 7; 7-service compose; **no Python lockfile** | **MCP Client only** (`0` inbound MCP server); ~35 REST routers; **0 outbound webhooks** (README refuted) | **Posture B** — Service-user JWT + CoS-hosted reverse MCP Server; later additive signed webhooks | Absent enterprise submodules (`cmat_` PAT 401); no native refunds/reschedule; SSRF default `"any"` |
| **5.3** | **Reputation**<br>`OpenGMB` | **`MIT`** (`TRADEMARKS.md` rules) | Node `>=22` / pnpm 10 / Next 16 / PG 16 + `pg-boss`; compose present; 344 test files; Anthropic-only AI | **MCP Server** (`POST /mcp`, 259 tools, Q33d HITL gates); **REST v1** (`/v1/actions/*`); `review.created` webhook (SSRF-blocked on Docker) | **Posture B** — Zero-mod `sgmb_` + 60s poller + CoS Twilio SMS, then 8-line `MP-03` + `MP-04` | Escaping `</source>` in `aiReplies.ts` before 4–5★ auto-publish; GBP 0-QPM approval (`mock` mode first) |
| **5.4a** | **Marketing (Pub)**<br>`postiz-app` | **`AGPL-3.0`** (`LICENSE`, omitted in docs) | Node `22.23` / pnpm 10 / NestJS / Next 14 / PG 17 / Redis 7 / **Temporal + ES** (9-svc compose); **0 test files** | **MCP Server** (`/mcp`, 23 tools, no analytics); **REST** (`/public/v1/*`, 34 routes incl. analytics); unsigned publish-only webhook (SSRF-blocked) | **Consume-Only + External Adapter** (protect AGPL boundary; `type:'draft'` only) | **Unified Master Review first**; zero approval gate (`type:'now'`) & zero idempotency; kill direct Chopify bridge |
| **5.4b** | **Marketing (Video)**<br>`chopify` | **`MIT`** (`LICENSE`, omitted in docs) | Python `3.11+` stdlib HTTP (`127.0.0.1:8765`), FFmpeg, `faster-whisper`, OpenCV, Ollama; **no Dockerfile, no lockfile**; 275 tests | **0 MCP / 0 Webhooks**; 46-flag `--no-input` CLI + loopback HTTP `ThreadPoolExecutor(1)` | **Posture B** — Wrap in new `Dockerfile` + FastAPI/FastMCP adapter + `--json-summary` + `cancel` | No container/auth; dir collision (enforce UUID `--workdir`); `killpg` on cancel; FFmpeg CPU/GPU contention |
| **5.5** | **Sales**<br>`AgentSDR` | **`MIT`** (`LICENSE`) | Bun `1.3` / Next 16 / Drizzle / PG 18 (`SKIP LOCKED`, no Redis); 2-svc compose (+ Playwright `call-worker`); 922 tests | **0 MCP / 0 OpenAPI / 0 `/api/health`**; 3 email-only `/api/v1/*` routes (`asdr_`); 246 CSRF-locked routes; **0 outbound webhooks** | **Posture B** — External `sales_adapter` on `/api/v1/campaigns*`, then additive scoped keys + `/v1/events` | `replicas: 1` (un-locked scheduler); Gmail webhook lacks auth; human-send CRM invariant; no SMS |
| **5.6** | **Inbox**<br>`inbox-zero` | **`AGPL-3.0` + Commercial Ban & >=5-User Enterprise Terms** (`LICENSE`) | Node `24` / pnpm 12 / Next 15 / Prisma / PG / Redis BullMQ / QStash / Tinybird; **16 GB Next build**; built-in emulators | **MCP Server** (`/api/mcp-server`, 11 tools, **OAuth PKCE only**); 5 REST `/api/v1/*` routes (`openapi.json`); rule-only `CALL_WEBHOOK` (1s timeout, SSRF-blocked) | **Consume-Only + External Adapter** until `DEC-02` resolves license; pre-auth PKCE + rule webhook relay | **P0 License gate (`DEC-02`)**; cookie wall on `mail/v1/operations`; `mcp:send` isolation; 16 GB build footprint |
| **5.7** | **Receptionist**<br>`lobbystack` | **`MIT`** (`LICENSE`) | Node `>=26.0` / pnpm 12 / Next 16 / PG 16+`pgvector` (7 RLS roles) / Redis BullMQ; 9-svc compose; 761 tests; **OpenAI SIP `gpt-live-1` required** | **MCP Server** (`/api/mcp`, 18+42 tools; rejects `PLATFORM_API_KEYS`); 92 REST `/api/v1/*` + internal `/finance/export`; 6 HMAC webhooks (SSRF-blocked) | **Posture B** — Day-1 `lsk_` + `FINANCE_EXPORT_TOKEN`, then internal SSRF allowlist + `PATCH /messages` | OpenAI `store: true` 30-day audio retention (`DEC-05`); `service-cos@` key owner; `70s` transfer fallback |
| **5.8a** | **Research (Monitor)**<br>`compete` | **`MIT`** (`LICENSE`) | Python `3.12` (`uv.lock`) / FastAPI / DuckDB + dbt / Playwright / Next 14 / Ollama; **no Dockerfile**; limited maintenance | **0 MCP / 0 Auth / 0 Webhooks**; 16 REST endpoints (`POST /pipeline/run` extracts only); optional Slack/SMTP prose alerts | **Posture B (Fork/Harden)** — Author `Dockerfile` + bearer auth + SSRF validator + in-process mutex + FastMCP adapter | **Split-brain store** (`POST /competitors` vs `competitors.yaml`); **Critical SSRF**; DuckDB file-lock crash |
| **5.8b** | **Research (Deep)**<br>`gpt-researcher` | **`Apache-2.0`** (`LICENSE`; `MIT` in pkg metadata) | Python `3.12` (`Dockerfile` uses `3.14`) / FastAPI / LangGraph / Next 14 / JSON `ReportStore`; **no lockfiles**; 28 LLMs incl. Ollama | **MCP Client only** (`mcp-server/` moved to `gptr-mcp`); `WS /ws` (full params) + Python SDK (`VectorStoreWrapper`); drifted `POST /report/` | **Posture B (Mandatory Hardening First)** — Fix root/RCE/SSRF/upload bugs, then external FastMCP + Qdrant/Redis adapter | **Critical WS `mcp_configs` RCE as `root`**, 30x redirect SSRF, unauth `/upload/`, headless `HumanAgent` hang |

---

## 5. Four Core Architectural Decisions (Evidence-Based Recommendations)

### Decision 1 — Build Strategy: Complete Horizontal Layers vs. Thin Vertical Slice
- **Options Evaluated:**
  - *Option A (Complete Horizontal Layers):* Finish all of Phase 1 (full e-commerce schema), Phase 2 (complete shared knowledge/RAG), Phase 3 (all 10 agent adapters), Phase 4 (full CoS graphs), and then integrate Phase 5.
  - *Option B (Phased Thin Vertical Slice First):* Lock Phase 0 governance/infra, define thin canonical contracts and `core` infrastructure (Phases 1–3), stand up the minimal CoS kernel (Phase 4), and prove the entire end-to-end loop with **Finance (`OpenBooks`)** in Stage 5.1 before broadening Phase 4 features and rolling sequentially through Stages 5.2–5.8 and Phase 6.
- **Evidence & Trade-Offs:** `[FACT]` Host lacks Docker/CLI tooling, all non-agent `business-os/` directories are `.gitkeep` stubs, and all 10 repos vary widely in runtime (Node 22/24/26, Bun 1.3, Python 3.11/3.12/3.14, MySQL/PG/DuckDB/Temporal/ES). Building all 10 adapters horizontally before proving one live event trace guarantees schema rework and simultaneous 30 GiB RAM exhaustion. Conversely, `OpenBooks` is uniquely suited for the vertical proof: its container stack already builds via `docker-compose.yml`, its API is OpenAPI 3.1 pinned (`222` paths, `Idempotency-Key`), and its 8 native MCP tools are **propose-only** (`D-60`), validating CoS HITL and AGPL isolation safely.
- **`[RECOMMENDATION]`:** Adopt **Option B — Phased Thin Vertical Slice First**, preserving the exact Phase 0 → Phase 6 sequence by locking canonical contracts (Phases 1–4) up front and completing Stage 5.1 (`OpenBooks`) as the **Vertical Slice Gate** prior to enabling Stages 5.2–5.8.

### Decision 2 — Business Data Source: Live Shopify vs. Local Canonical Event/Webhook Simulator
- **Options Evaluated:**
  - *Option A (Live Shopify Development Store):* Wire real Shopify Admin API + webhooks in Phase 1.
  - *Option B (Local Event/Webhook Simulator with Canonical Shopify-Parity Envelopes):* Build a containerized `platform-simulator` (`core` profile, `:18010`) backed by Shared PostgreSQL canonical tables (`products`, `customers`, `orders`, `fulfillments`) that emits real HMAC-signed Shopify-compatible webhook requests (`X-Shopify-Topic`, `X-Shopify-Hmac-Sha256`, `X-Shopify-Shop-Domain`, `X-Shopify-Webhook-Id`) into CoS's ingress endpoint.
- **Evidence & Trade-Offs:** `[FACT]` Live Shopify requires store provisioning, public HTTPS tunnel ingress (`ngrok`/Cloudflare), OAuth app credentials, and rate-limited manual test orders, slowing deterministic CI/replay testing. Under `Recommended architecture.md`, CoS sits downstream of the Business Platform webhook/event boundary. `[ASSUMPTION]` Assuming the live Shopify store emits standard signed `X-Shopify-Topic` / `X-Shopify-Hmac-Sha256` payloads matching our simulator's canonical normalizer, switching from simulator to live Shopify in Phase 6 is a pure config/credential swap.
- **`[RECOMMENDATION]`:** Adopt **Option B (Local Canonical Simulator with Shopify Wire-Parity)** for Phases 1–5 and deterministic CI replay; swap credentials and webhook secret to Live Shopify in Phase 6 / Production with **zero adapter or CoS workflow refactor**.

### Decision 3 — Integration Protocol: MCP+Redis vs. REST+Redis vs. Shared Python `AgentAdapter` ABC + Redis Streams
- **Options Evaluated:**
  - *(a) Pure MCP + Redis Events:* CoS speaks MCP to every agent.
  - *(b) Pure REST Adapters + Redis Events:* CoS speaks only HTTP REST to every agent.
  - *(c) Agent-Specific Adapters behind a Shared Python `AgentAdapter` Protocol/ABC + Durable Redis Streams Bus.*
- **Comparative Evidence (`[FACT]`):**

| Criterion | (a) MCP + Redis Alone | (b) REST + Redis Alone | (c) `AgentAdapter` ABC + Redis Streams |
|---|---|---|---|
| **Coverage of all 10 repos** | **Fails on 5/10 repos** with 0 inbound MCP servers (`chattermate`, `chopify`, `AgentSDR`, `compete`, `gpt-researcher`) | **Partial** — breaks or degrades on `chopify` (loopback HTTP/CLI) and `gpt-researcher` (drifted `POST /report/`, needs WS/SDK) | **10/10** — uniform CoS interface (`execute`, `poll_events`, `health`, `capabilities`) over optimal per-repo transport |
| **Native tool leverage** | Loses `postiz` analytics, `inbox-zero` bulk jobs, `OpenBooks` reports | Wastes 259 `OpenGMB` tools, 60 `lobbystack` tools, `OpenBooks` `work_queue` | **100%** — uses MCP (`OpenBooks`/`OpenGMB`/`lobbystack`), OAuth PKCE MCP+REST (`inbox-zero`), REST (`AgentSDR`/`postiz`), WS/SDK (`gpt-researcher`), CoS-hosted reverse MCP (`chattermate`) |
| **AGPL-3.0 & SSRF resilience** | Blocked where MCP lacks idempotency (`postiz`) or requires PKCE (`inbox-zero`) | Forces per-call boilerplate across CoS LangGraph nodes | **Centralized in base layer**: container-network boundary, `Idempotency-Key`, W3C `traceparent`, T0–T4 HITL gate, taint tagging, polling/SSRF bridge |

- **`[RECOMMENDATION]`:** Adopt **(c) Agent-Specific Adapters behind a unified `shared/integrations/` Python `AgentAdapter` ABC/Protocol + Durable Redis Streams (`XADD`/`XREADGROUP`/`XACK` + DLQ)** (never ephemeral Redis Pub/Sub).

### Decision 4 — Marketing Documentation Gap (`marketing/{chopify,postiz}`)
- **Options Evaluated:**
  - *Option A:* Accept `cos-postiz-review/review-report.md` and `cos-marketing-chopify-review/review-report.md` as direct substitutes for a Marketing Master R&D Review.
  - *Option B:* Re-run full 7-phase repository inspections for both Marketing repos from scratch.
  - *Option C:* Synthesize **one unified `MD Docs/agents/marketing/Chief-of-Staff & Marketing Agent Master R&D Review.md`** at the start of Phase 4 (before any Marketing integration code), synthesizing the existing 18 marketing docs plus on-disk license verification.
- **Evidence (`[FACT]`):** Both 7-document review suites (`cos-postiz-review/` and `cos-marketing-chopify-review/`) already contain deep line-level code evidence, 4×5 matrices, and Phase 6 refutations. However, direct `review-report.md` substitution fails on **4 concrete defects**: (1) **Omitted AGPL-3.0 vs MIT licenses**, leaving Postiz's in-repo edit recommendations unvetted; (2) **Capability C4 contradiction** (`chopify` report marks C4 unimplemented across marketing while `postiz` report verifies `GET /public/v1/analytics/*` as Rating 2 Ready); (3) **Illegal direct `Chopify -> Postiz` bridge** proposed in both reports (`agents/marketing/bridge/`), violating CoS-only mediation; and (4) **Unconsolidated `OPEN` decisions & broken folder link** (`cos-marketing-review/` instead of `cos-marketing-chopify-review/`).
- **`[RECOMMENDATION]`:** Adopt **Option C** — keep existing inspection artifacts and synthesize **one unified Marketing Master R&D Review** as a mandatory Phase 4 gate (using `ollama-research-analyst` + `ollama-reviewer-tester`), resolving all 4 defects cleanly without redundant re-inspection.

---

## 6. Phase-by-Phase Execution Plan (Phases 0–6)

```mermaid
flowchart LR
    P0["Phase 0: Governance & Host Prereqs"] --> P1["Phase 1: Business Platform"]
    P1 --> P2["Phase 2: Shared Intelligence"]
    P2 --> P3["Phase 3: Integration Layer"]
    P3 --> P4["Phase 4: Chief of Staff + Marketing Doc Gate"]
    P4 --> P51["Phase 5.1: Finance Vertical Proof (OpenBooks)"]
    P51 -->|"Vertical Slice Gate Passed"| P52["Phase 5.2-5.8: Support -> Research"]
    P52 --> P6["Phase 6: Dashboard & Full E2E Replay"]
```

### Phase 0 — Governance & Environment Lock
- **Objective:** Lock scope, runtime toolchain, port registry, AGPL boundaries, and upstream provenance before writing application code.
- **Entry Dependencies:** User sign-off on `DEC-01`..`DEC-06` (Section 10). `[ASSUMPTION]` Host OS permits installing Docker Engine + Compose v2 (`DEC-03`) or pointing `DOCKER_HOST` to an authorized remote Linux daemon.
- **Deliverables:**
  - Provision Docker Engine + Compose v2 (or verified remote Docker daemon per `DEC-03`), `uv`, and `ffmpeg` (if running host checks).
  - `business-os/infrastructure/PORT_REGISTRY.md` & `business-os/infrastructure/REPO_PROVENANCE.yaml` (documenting upstream URLs, commit/tag snapshots, licenses, and read-only lock on vendored AGPL directories).
  - `business-os/shared/policies/hitl_risk_tiers.yaml` & `SECURITY_BOUNDARIES.md`.
- **Ollama Delegation:** `ollama-coordinator` audits port/network matrix; `ollama-coding-engineer` authors `REPO_PROVENANCE.yaml` and `hitl_risk_tiers.yaml`; `ollama-reviewer-tester` validates against Section 3.3 & Section 7.
- **Acceptance Criteria:** `docker compose version` succeeds; zero host port collisions across all 10 profiles; `git status` clean outside `infrastructure/` and `shared/policies/`.

### Phase 1 — Business Platform (`business-os/shared/platform/` & Simulator)
- **Objective:** Define canonical e-commerce domain contracts and stand up the local Shopify-parity event simulator (**Decision #2**).
- **Deliverables:**
  - Canonical Pydantic v2 + SQL schemas (`Product`, `Customer`, `Order`, `OrderLineItem`, `Fulfillment`, `RefundRequest`) under `business-os/shared/integrations/schemas/business_platform.py`.
  - Canonical Event Catalog (`order.created`, `order.paid`, `order.fulfilled`, `order.refunded`, `customer.created`, `job.completed`) + HMAC-signed Shopify-parity webhook simulator service (`business-os/shared/platform/`).
  - Seed scenario fixtures (`happy_order_to_review`, `refund_escalation`, `vip_lead_inquiry`).
- **Ollama Delegation:** `ollama-coding-engineer` implements schemas + FastAPI simulator + pytest fixtures; `ollama-reviewer-tester` verifies HMAC signature parity against Shopify webhook headers and JSON Schema validation.
- **Acceptance Criteria:** `pytest` passes 100% of canonical schema + HMAC parity tests; simulator emits reproducible signed events to a mock receiver.

### Phase 2 — Shared Intelligence (`business-os/shared/{knowledge,events}/`, `infrastructure/`)
- **Objective:** Deploy PostgreSQL 16, Qdrant, and Redis 7 as the unified `core` Docker Compose stack and initialize durable memory/event schemas.
- **Deliverables:**
  - Root `business-os/docker-compose.yml` (`core`, `dashboard`, and modular `infrastructure/compose/<domain>.yml` profiles on isolated `net-*` + `cos-mesh` networks).
  - PostgreSQL 16 migrations (Alembic) in `business-os/shared/knowledge/`: `canonical_events`, `idempotency_keys`, `workflow_runs`, `hitl_approvals`, `agent_audit_log`, `brand_profiles`, `daily_scorecards`.
  - Qdrant collections (`brand_guidelines`, `support_policies`, `sales_playbooks`, `market_intel_tainted` with mandatory `taint_level` & `source_agent` metadata payloads).
  - Redis 7 Streams configuration (`cos:events:inbound`, `cos:events:domain:*`, `cos:dlq`) with consumer-group `XREADGROUP`/`XACK` helpers in `business-os/shared/events/`.
- **Ollama Delegation:** `ollama-coding-engineer` authors Compose `core` stack, Alembic migrations, Qdrant bootstrapper, and Redis Streams library (disjoint files); `ollama-reviewer-tester` runs live integration tests against containerized PG/Qdrant/Redis.
- **Acceptance Criteria:** `docker compose --profile core up -d` passes healthchecks on `15432`, `16333`, `16379`; Streams retry/DLQ test and Qdrant filtered-metadata upsert/search test pass.

### Phase 3 — Integration Layer (`business-os/shared/integrations/`)
- **Objective:** Implement the shared Python `AgentAdapter` Protocol/ABC (**Decision #3**), unified `EventEnvelope`, idempotency middleware, secret management, W3C `traceparent` propagation, taint spotlighting, and HITL T0–T4 policy gate.
- **Deliverables:**
  - `business-os/shared/integrations/base.py`: `AgentAdapter` ABC (`health()`, `capabilities()`, `execute_command()`, `poll_events()`, `fetch_metrics()`), `EventEnvelope` v1 (`event_id`, `parent_id`, `traceparent`, `idempotency_key`, `source`, `taint_level`, `timestamp`, `payload`).
  - `business-os/shared/integrations/security/`: Secret loader (env/Docker secrets, zero plaintext logs), T0–T4 Risk Gate (default-deny expiry), untrusted-text spotlighting helper (`<untrusted_source>`), and HTTP SSRF-safe client + polling adapter helper.
  - First concrete adapter: `business-os/shared/integrations/adapters/finance_openbooks.py` (for the Thin Vertical Slice).
- **Ollama Delegation:** `ollama-coding-engineer` implements core SDK + OpenBooks adapter; `ollama-reviewer-tester` runs contract tests with mocked MCP/REST fault injection (timeouts, 429s, idempotency collisions, T4 rejection).
- **Acceptance Criteria:** Contract & fault-injection pytest suite passes (`100%` pass, verifying `disbursements.issue` blocked at T4 and duplicate `idempotency_key` deduplicated).

### Phase 4 — Chief of Staff (`business-os/chief-of-staff/` + Marketing Doc Synthesis)
- **Objective:** Build the Python 3.12 + LangGraph + FastAPI executive orchestrator AND close the Marketing Master R&D documentation gap (**Decision #4**).
- **Deliverables:**
  - `business-os/chief-of-staff/`:
    - FastAPI ingress (`/webhooks/platform`, `/api/v1/workflows`, `/api/v1/approvals/{id}/{approve,reject}`, `/api/v1/briefs/daily`, `/health`).
    - LangGraph workflows: persistent PostgreSQL checkpointer, event router (`order.created` → Finance/Support, `order.fulfilled` → Marketing/Reputation, etc.), `open_loops` SLA tracker, HITL interrupt/resume (`T2`/`T3` expiry → deny), and CEO daily brief/weekly scorecard generator.
    - **Reverse MCP Server** (`cos-commerce-mcp`) for Support (`chattermate.chat`) exposing HITL-gated `propose_refund` and `request_reschedule`.
  - **Phase 4 Mandatory Doc Gate:** `MD Docs/agents/marketing/Chief-of-Staff & Marketing Agent Master R&D Review.md` synthesized via `ollama-research-analyst` + verified by `ollama-reviewer-tester` (resolving AGPL-3.0 vs MIT, C4 analytics ownership, CoS-only Chopify→Postiz flow, unified `OPEN` decisions, and 18-file index).
- **Ollama Delegation:** `ollama-research-analyst` drafts Marketing Master Review; `ollama-coding-engineer` builds CoS FastAPI + LangGraph core; `ollama-reviewer-tester` audits both code and the Marketing Master Review.
- **Acceptance Criteria:** CoS unit/graph tests pass (simulated webhook → Redis Stream → LangGraph checkpoint → HITL pause/approve/expire-deny); Marketing Master Review passes QA checklist.

### Phase 5 — Independent Agents (Strict Domain Order `5.1` → `5.8`)
Each stage follows the ReAct integration cycle: **Inspect Stage Docs (`File Tree`, `project-inspection`, `source-comprehension`, `integration-assessment`) → Deploy Isolated Docker Profile → Wire `AgentAdapter` → Run Domain Acceptance Checks (from `review-report.md` & `worklog.md`) → Teardown Profile Before Next Stage (30 GiB RAM rule) unless running joint E2E**. `[ASSUMPTION]` External third-party SaaS credentials (GBP Basic Access, Twilio, Social OAuth, Unipile, Tavily) remain staged in mock/emulator/local-Ollama mode during initial acceptance runs until explicitly enabled under `DEC-06`.

| Stage & Domain | Repo(s) & Profile | Concrete Deliverables (`business-os/`) | Domain-Specific Guardrails & Hard Fixes | Acceptance & Reference Docs |
|---|---|---|---|---|
| **5.1 Finance**<br>*(Vertical Slice Gate)* | `OpenBooks`<br>(`finance`) | Wire `finance` Compose profile (`18100`/`18101`); complete `finance_openbooks.py` (`obk_` API + `POST /mcp` `work_queue`/`journal.propose` + `/v1/change-feed` 60s cursor poller + Qdrant summary ETL). | **AGPL-3.0 isolation** (no shared imports); `EXTRACTION_PROVIDER=deterministic`; `QUEUE_PROVIDER=in-process`; **withhold `disbursements.issue` & `periods.close` (T4)**; enforce `Idempotency-Key`; document manual-posting change-feed blind spot (`GAP-07`). | Simulator `order.paid` → CoS → OpenBooks `journal.propose` draft + CEO brief cash snapshot passes; checks `A1`–`A9` in [finance worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/worklog.md). |
| **5.2 Support** | `chattermate.chat`<br>(`support`) | `support` Compose profile (`18200`/`18201`, pinned `uv`/pip constraints); `support_chattermate.py` (service-user JWT, `POST /api/v1/knowledge` Qdrant-to-pgvector delta sync, `POST /api/v1/tickets/webhooks/alerts`, `/api/v1/analytics/*`); attach CoS reverse MCP (`cos-commerce-mcp`). | Bypass absent proprietary `cmat_` PATs; keep `MCP_STDIO_ENABLED=false`; require `row_scope` pre-flight check on SQL connectors; set `OUTBOUND_URL_POLICY=public_only` + allowlist `cos-commerce-mcp`; lock billing tickets to L2 HITL (`T2/T3`). | FAQ RAG query + Shopify order lookup + AI ticket triggers T2 `propose_refund` via CoS MCP; checks `A1`–`A8` in [support worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/worklog.md). |
| **5.3 Reputation** | `OpenGMB`<br>(`reputation`) | `reputation` Compose profile (`18300`/`18301`/`18302`); `reputation_opengmb.py` (`sgmb_` read + HITL write tokens, 60s `reviews.list`/`attention.counts` poller, CoS Twilio SMS bridge sending `/go/<slug>?s=sms`, monthly `topicTrends` ETL). | Stage in **`GOOGLE_BUSINESS_API_MODE=mock`** until GBP Basic API Access approved; **mandatory 8-line `MP-03` (`</source>` escaping in `aiReplies.ts`)** before enabling any 4–5★ auto-publish; 1–3★ & HIPAA strictly human-approved; anti-gating TCPA SMS compliance. | Simulator `order.fulfilled` → CoS SMS `/go/slug?s=sms` (`clicks30d.sms` increments); 1★ mock review alerts CoS + `</source>` injection test fails to break prompt; checks `A1`–`A8` in [reputation worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/worklog.md). |
| **5.4 Marketing** | `postiz-app` + `chopify`<br>(`marketing`) | Gate on **Phase 4 Marketing Master Review**; author `chopify/Dockerfile` + FastAPI/FastMCP adapter (`18410`) + `--json-summary` + `cancel`; configure `postiz` (`18400`/`18401`) + `marketing_chopify.py` + `marketing_postiz.py` wired solely via CoS. | **Kill direct `Chopify -> Postiz` bridge**; keep `postiz-app` zero-touch (**AGPL-3.0**) with CoS adapter enforcing **`type: 'draft'`** + Redis idempotency; prefer CoS adapter polling (`GET /public/v1/posts`) while keeping `DISABLE_SSRF_PROTECTION=false` (or strictly scope `DISABLE_SSRF_PROTECTION=true` to isolated `net-marketing` as an interim zero-touch exception if Postiz webhook push is enabled); Chopify UUID `--workdir` + `os.setpgrp()`/`killpg`. | CoS commands Chopify (`--action all`) → receives `.mp4/.srt/.meta.json` → HITL approval → CoS uploads to Postiz as `draft` + pulls REST analytics; checks `A1`–`A9` in [postiz worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/worklog.md) & [chopify worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/worklog.md). |
| **5.5 Sales** | `AgentSDR`<br>(`sales`) | `sales` Compose profile (`18500`, **`replicas: 1`**); `sales_agentsdr.py` (`asdr_` `/api/v1/campaigns*` + additive `/api/health`, `GET /api/v1/events` cursor poller, `/api/v1/analytics/[view]`, `crm_knowledge_documents` push). | Enforce **`replicas: 1`** (single-instance scheduler); preserve **human-send-only CRM** (`crm:drafts:send` withheld); respect `channelRules` & DNC; add auth on Gmail Pub/Sub webhook if enabled; T3 HITL for AI voice calling launch. | Lead enrollment via `/api/v1/campaigns/:id/leads` + `crm_events` poller updates CoS + CRM draft stays human-gated; checks `A1`–`A7` in [sales worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/worklog.md). |
| **5.6 Inbox** | `inbox-zero`<br>(`inbox`) | Subject to **`DEC-02` license sign-off**; `inbox` Compose profile (`18600`, built offline via `emulate:*` if desired); `inbox_zero.py` (pre-authorized OAuth PKCE MCP client w/ rotating refresh token + `/api/v1/*` REST + rule `CALL_WEBHOOK` CoS listener). | **DO NOT modify `inbox-zero` or deploy >=5 business users without commercial license (`DEC-02`)**; isolate `mcp:send` under T3 HITL; build Next.js (`16384 MB`) solo with other heavy profiles stopped. | Triage rule webhook notifies CoS; CoS reads thread via MCP & creates **draft** (send blocked without T3 approval); checks `A1`–`A8` in [inbox worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/worklog.md). |
| **5.7 Receptionist** | `lobbystack`<br>(`receptionist`) | `receptionist` Compose profile (`18700`/`18701`); `receptionist_lobbystack.py` (dedicated `service-cos@` `lsk_` key for `/api/mcp` & `/api/v1/*` + `FINANCE_EXPORT_TOKEN` metrics/usage + `knowledge` push + webhook allowlist/poller). | Resolve **`DEC-05`** (`gpt-live-1` `store: true` 30d OpenAI audio retention vs ZDR); keep `text_replies_enabled=false` unless TCPA approved; CoS 5-min T3 escalation on `message.taken` (`70s` `SIP REFER` timeout); never use `PLATFORM_API_KEYS` on `/api/mcp`. | Book/reschedule appointment via `/api/mcp`, `call.completed` event logged to CoS + Qdrant/AgentSDR sync, usage metrics feed scorecard; checks `A1`–`A8` in [receptionist worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/worklog.md). |
| **5.8 Research** | `compete` + `gpt-researcher`<br>(`research`) | Author `compete/Dockerfile` (`18800`/`18801`, Python 3.12); harden `gpt-researcher` (`18810`/`18811`, align `3.12` non-root Dockerfile); external FastMCP + Qdrant/Redis adapters (`research_compete.py`, `research_gptr.py`). | **P0 Security Gates:** `compete` bearer auth + SSRF validator + in-process DuckDB mutex + `competitors.yaml`/DB unification; `gpt-researcher` **disable WS `mcp_configs` RCE**, non-root user, 30x redirect SSRF fix, `/upload/` path validation, `$` cost cap (`MAX_RESEARCH_COST_USD`), headless `HumanAgent` timeout. Canonical event: `research.compete.signal_detected`. | `compete` `significance>=4` signal → Redis → CoS enriches from Qdrant → dispatches `gpt-researcher` `hybrid` investigation → cited dossier stored w/ `taint: untrusted_external_web`; checks in [compete worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/worklog.md) & [gpt-researcher worklog.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/worklog.md). |

### Phase 6 — Control Surface (`business-os/dashboard/`) & Full Cross-Agent E2E Verification
- **Objective:** Build the Next.js + TypeScript executive control surface and execute end-to-end multi-agent verification.
- **Deliverables:**
  - `business-os/dashboard/` (`dashboard` profile, `:13000`): CEO Daily Brief & Weekly Scorecard view, Unified HITL Approval Inbox (`T2`/`T3` approve/reject with expiry countdown & audit diff), Agent Health & Rate-Limit Monitor, Live `traceparent` Event Timeline (talking **strictly** to `chief-of-staff` `:18000`).
  - End-to-end replay suite (`business-os/tests/e2e/`) exercising the canonical order lifecycle across CoS + staggered department profiles + Live Shopify shadow-mode checklist.
- **Ollama Delegation:** `ollama-coding-engineer` builds dashboard pages + Playwright/pytest E2E replay harness; `ollama-reviewer-tester` runs Playwright UI tests, cross-container isolation assertions, and final QA sign-off.
- **Acceptance Criteria:** Simulated `order.created` → `order.fulfilled` → `support_refund_request` → `competitor_price_drop` scenarios trace cleanly with one W3C `traceparent` in Shared PostgreSQL + Dashboard, zero horizontal agent-to-agent packets, and 100% HITL gate enforcement.

---

## 7. Cross-Cutting Security, HITL Risk Tiers & License Governance

### 7.1 HITL Risk Tiers (`T0`–`T4`, Expiry Defaults to `DENY`)
| Tier | Scope | Examples Across `business-os` | Enforcement |
|---|---|---|---|
| **`T0`** | Read-only telemetry & health | `reviews.list`, `accounts.list`, `analytics/*`, `FINANCE_EXPORT` | Autonomous, audit-logged |
| **`T1`** | Internal state, Qdrant indexing, draft prep | `journal.propose`, Qdrant knowledge upsert, `chopify` local render | Autonomous w/ `idempotency_key` + `traceparent` |
| **`T2`** | Reversible external/customer drafts | Postiz `type:'draft'`, `OpenGMB` 4–5★ draft (`post-MP-03`), `AgentSDR` CRM draft, `OpenGMB` 1–3★ triage | Draft-only via CoS; human reviews in native UI or Dashboard |
| **`T3`** | Irreversible external actions & spend | Shopify refund (`chattermate` MCP), Postiz `schedule`/`now`, `inbox-zero` `mcp:send`, `AgentSDR` AI calling launch, `LobbyStack` urgent SMS | **Paused in LangGraph checkpointer** until Dashboard/CLI approval within SLA (timeout = **Deny**) |
| **`T4`** | Financial disbursement, period close, secrets/DDL | `OpenBooks` `disbursements.issue` & `periods.close`, `deletePostTool`, DB schema changes | **Strictly withheld from CoS tokens** — human-only in native UI |

### 7.2 Prompt-Injection & "Lethal Trifecta" Controls (`[RECOMMENDATION]`)
- **Taint Tagging:** Every ingestion from public web (`gpt-researcher`, `compete`), public reviews (`OpenGMB`), customer chats (`chattermate`), voice transcripts (`lobbystack`), and inbound emails (`inbox-zero`) carries `taint_level: untrusted_external`.
- **Quarantined Drafting:** Tool-less LLM calls inside delimiters (`<untrusted_source>...</untrusted_source>` with `<`/`>` escaped, e.g. `OpenGMB` `MP-03`) prevent external strings from triggering privileged `T2`/`T3` tools.
- **Transport Hardening:** Keep `chattermate` `MCP_STDIO_ENABLED=false`; remove/disable `gpt-researcher` WebSocket `mcp_configs` stdio spawning; prefer adapter polling and enforce DNS-pinned SSRF checks with explicit internal Docker host allowlists rather than wildcard network bypasses.

### 7.3 Open-Source License Governance Matrix (`[FACT]` + `[RECOMMENDATION]`)
| License Class | Repos | Governing Rule for `business-os` |
|---|---|---|
| **`AGPL-3.0` + Additional Terms** | `inbox-zero` | **Strict commercial monetization ban + >=5 employees/contractors/users enterprise license requirement (`LICENSE#L10-L35`)**. Obtain commercial license or swap to MIT `mail-triage-agent` before >=5-user/commercial use (`DEC-02`). |
| **`AGPL-3.0` / `AGPL-3.0-only`** | `OpenBooks`, `postiz-app` | Isolate in separate Docker containers with independent DBs; zero library imports into `chief-of-staff/` or `dashboard/`. Prefer Consume-Only external adapters; disclose modified repo source if deploying modified AGPL code to external network users. |
| **`Apache-2.0` (Open-Core / Standard)** | `chattermate.chat` (DCO 1.1), `gpt-researcher` (check pkg MIT mismatch) | Permissive commercial use; preserve `NOTICE`/Apache headers; sign commits off (DCO) for upstream `chattermate` contributions; do not rely on absent proprietary submodules. |
| **`MIT`** | `OpenGMB` (`TRADEMARKS.md`), `chopify`, `AgentSDR`, `lobbystack`, `compete` | Permissive for internal/additive edits; follow `OpenGMB` `TRADEMARKS.md` (distinct branding if distributing modified forks externally). |

---

## 8. Master Risk Register

| ID | Risk | Severity | Affected Phase / Repos | Verified Evidence / Root Cause | Concrete Mitigation |
|---|---|---|---|---|---|
| **R-01** | `inbox-zero` >=5-user / commercial license violation | **P0 Critical** | Phase 0, 5.6 (`inbox-zero`) | `inbox-zero/LICENSE#L15-L29` bans monetization & requires enterprise license at >=5 users. | Gate Phase 5.6 on `DEC-02` (license purchase, `<5` internal exemption, or MIT `mail-triage-agent` swap). |
| **R-02** | Host lacks Docker & multi-runtime toolchain | **P0 Critical** | Phase 0–6 (All) | Host scan confirmed 0 container runtimes (`docker`/`podman` absent) & Python 3.14/Node 26 skew. | Install Docker Engine + Compose v2 in Phase 0 (`DEC-03`) before Phase 2. |
| **R-03** | 30 GiB RAM / 8 GiB VRAM OOM thrashing | **High** | Phase 1–6 (All + Ollama) | `qwen3.5:9b` uses ~6 GiB VRAM; `postiz` has 9 containers w/ ES; `inbox-zero` build takes 16 GiB RAM. | Modular Compose profiles (max 1–2 active + `core`), container `mem_limit`, serialized Ollama batches. |
| **R-04** | `gpt-researcher` RCE (`root` + WS `mcp_configs`) & SSRF | **P0 Critical** | Phase 5.8 (`gpt-researcher`) | `docker-compose.yml` sets `user: root`; `mcp_configs` runs arbitrary stdio; 30x SSRF bypass; `/upload/` regression. | Hard security gate before Phase 5.8 container boot (non-root, block `mcp_configs`, fix redirect SSRF/upload). |
| **R-05** | `compete` critical SSRF & DuckDB writer crash | **High** | Phase 5.8 (`compete`) | Unauthenticated API, unvalidated `TrackedURLModel.url`, single-writer DuckDB lock crash, `yaml` vs DB split-brain. | Add bearer auth, IP-pinned SSRF check, single-process pipeline mutex, DB-backed target list before Phase 5.8. |
| **R-06** | Rogue or duplicate external actions (`postiz`, `OpenGMB`, `AgentSDR`) | **High** | Phase 3–5 | `postiz` allows `type:'now'` w/ `idempotentHint: false`; `AgentSDR` scheduler lacks lock; `OpenGMB` lacks `</source>` escape. | CoS `Idempotency-Key` + `T2`/`T3` HITL gates, `AgentSDR` `replicas: 1`, `OpenGMB` `MP-03` before auto-publish. |
| **R-07** | Direct cross-agent coupling violating hub-and-spoke | **High** | Phase 4–5 (`marketing`, `research`) | Both marketing reviews propose direct `Chopify -> Postiz` bridge. | Enforce `cos-mesh` vs private `net-*` firewall rules + Phase 4 Marketing Master Review ban. |
| **R-08** | Local Docker webhook blackouts from SSRF validators | **Medium-High** | Phase 3–5 (`OpenGMB`, `lobbystack`, `postiz`, `inbox-zero`) | All 4 repos block RFC1918/HTTP webhook URLs in code. | Design `AgentAdapter` with 60s cursor pollers day-1 + scoped internal allowlists where needed. |
| **R-09** | `lobbystack` 30-day OpenAI audio retention (`store: true`) | **High** | Phase 5.7 (`lobbystack`) | `gpt-live-1` hardcodes `store: true` with no deletion API unless ZDR enabled (breaking WAV archival). | Resolve `DEC-05` before customer call routing; enforce `otp_required` / scrypt PINs. |
| **R-10** | Unauthenticated `cmat_` PAT failure & silent `support` SQL leak | **Medium-High** | Phase 5.2 (`chattermate.chat`) | `cmat_` PAT depends on absent private submodule (`401`); SQL connector `row_scope` defaults off. | Use service-user JWT + custom RBAC role; enforce pre-flight `row_scope` validation. |
| **R-11** | `chopify` directory collisions, orphaned `ffmpeg`, & long-render starvation | **Medium-High** | Phase 5.4 (`chopify`) | `dashboard.py` is `max_workers=1` loopback-only without cancel; concurrent runs corrupt `project.json`. | External FastAPI/MCP wrapper enforcing UUID `--workdir`, async jobs, `--json-summary`, and `killpg` cancel. |
| **R-12** | AGPL-3.0 contagion from in-repo edits (`OpenBooks`, `postiz`) | **Medium-High** | Phase 5.1, 5.4 | Postiz `review-report.md` proposes editing 6+ internal files without AGPL review. | Freeze AGPL trees read-only by default (`REPO_PROVENANCE.yaml`); isolate behind HTTP/MCP contracts. |

---

## 9. Multi-Agent Delegation Playbook & Verification Strategy

### 9.1 Custom Ollama Sub-Agent Playbook (`[RECOMMENDATION]`)
1. **Pre-Dispatch Capacity Check:** Run `check_ollama_capacity.py --ctx 16384 --workers 1` (or `2`); confirm `qwen3.5:9b-q4_K_M` is loaded and do not switch models or change `num_ctx`.
2. **Disjoint Scopes & Role Assignment:**
   - `ollama-coordinator`: Phase decomposition, cross-module interface checks, dependency resolution (`MD Docs/` or `business-os/infrastructure/`).
   - `ollama-research-analyst`: Read-only deep-dives (`MD Docs/agents/marketing/` synthesis, upstream schema/endpoint audits).
   - `ollama-coding-engineer`: Scoped implementation strictly inside disjoint target directories (e.g., Worker A on `shared/events/`, Worker B on `shared/knowledge/`).
   - `ollama-reviewer-tester`: Independent QA against acceptance criteria, static checks, `git diff` review, and pytest/Playwright/Compose health verification.
3. **Structured Brief & Verification Loop:** Every brief declares exact `GOAL`, `SCOPE` (writable vs read-only vs forbidden), `CONTEXT`, single exit-code `ACCEPTANCE` command, and `max_turns: 8–12`. The Lead Orchestrator inspects real `git diff` and reruns acceptance tests (max 2 follow-up iterations before manual intervention) and ensures `ollama_end_session` closes every worker session.

### 9.2 Four-Tier Verification Pyramid (`[RECOMMENDATION]`)
1. **Tier 1 — Static & Contract Gates:** Pydantic/JSON Schema contract checks, OpenAPI drift (`OpenBooks` `yarn spec --check`, `inbox-zero` `openapi.json`), link/lint checks, and secret/SSRF unit tests.
2. **Tier 2 — Adapter & Fault-Injection Harness:** Offline pytest suites with mocked HTTP/MCP servers verifying retries, 429 backoff, idempotency replay, T2/T3 HITL pause + expiry-deny, T4 hard blocks, and prompt-injection spotlighting.
3. **Tier 3 — Per-Domain Container Profile Verification:** Boot `core` + single domain profile (`finance`, `support`, ..., `research`), execute every check in that domain's certified `worklog.md` (`A1`–`A8`/`A9`), verify network isolation (`docker exec` cannot ping other domain DBs), then tear down profile before the next domain.
4. **Tier 4 — Phase 6 E2E Event Replay:** Replay full Shopify-parity order, refund, urgent call, marketing reel, and competitor alert scenarios end-to-end; validate one continuous W3C `traceparent` from `platform-simulator` → Redis Stream → CoS → spoke adapter → PostgreSQL `agent_audit_log` → Next.js Dashboard.

---

## 10. Consolidated Unresolved Decisions Register (`[UNRESOLVED DECISION]`)

| ID | Decision Topic | Options to Choose From | Recommended Option (`[RECOMMENDATION]`) | Blocking Gate |
|---|---|---|---|---|
| **`DEC-01`** | **Four Core Architecture Decisions** | Approve Section 5 recommendations (Thin Vertical Slice, Shopify-Parity Simulator, `AgentAdapter` ABC + Redis Streams, Phase 4 Unified Marketing Master Review) vs alternative | **Approve all 4 as specified in Section 5** | Phase 0 Exit |
| **`DEC-02`** | **License Posture (`inbox-zero` & AGPL-3.0)** | (a) Internal self-hosted use for `<5` users + strict HTTP isolation; (b) Purchase Inbox Zero Enterprise License + comply with AGPL if SaaS; (c) Replace `inbox-zero` with MIT `mail-triage-agent` | **(a) for `<5`-user internal brand ops; (b) or (c) if `>=5` users or commercialized** | Phase 0 / Phase 5.6 |
| **`DEC-03`** | **Host Containerization & Tooling** | (a) Install Docker Engine + Compose v2 + `uv`/`ffmpeg` on this Linux host; (b) Target a remote Docker host | **(a) Install Docker Engine + Compose v2 locally** | Phase 0 Exit |
| **`DEC-04`** | **Vendored Repo Governance** | (a) Retain single-repo snapshots with `REPO_PROVENANCE.yaml` + read-only freeze on AGPL trees; (b) Convert 10 repos into git submodules/subtrees | **(a) Retain vendored layout + `REPO_PROVENANCE.yaml` until upstream syncing is needed** | Phase 0 Exit |
| **`DEC-05`** | **Receptionist (`lobbystack`) Audio & SMS Policy** | (a) Keep OpenAI `store: true` (30d retention + WAV archival) vs OpenAI ZDR (disables WAV recording); (b) Keep `text_replies_enabled=false` vs enable TCPA-compliant outbound SMS | **Enable ZDR if regulated/PII-sensitive; keep `text_replies_enabled=false` until A2P 10DLC setup** | Phase 5.7 |
| **`DEC-06`** | **External SaaS API Budget vs Mock Staging** | Stage on local Ollama + `GOOGLE_BUSINESS_API_MODE=mock` + `emulate:*` vs immediately provision paid GBP Basic Access, Twilio, OpenAI Voice/Chat, Unipile, Tavily | **Mock/Ollama-first through Phase 5 integration tests; enable live paid APIs selectively per domain** | Phase 5.2–5.8 |

---

## 11. Linked Source Documentation Index (`MD Docs/`)

### 11.1 Top-Level Architecture & Shortlist Governance
- [Recommended architecture.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/Recommended%20architecture.md)
- [Agents info.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/Agents%20info.md)
- [Verified Open-Source Repository Shortlist.md](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/Verified%20Open-Source%20Repository%20Shortlist.md)

### 11.2 Domain R&D Documentation Suites (Ordered by Phase 5 Sequence)

1. **Finance (`OpenBooks`)**
   - [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/Chief-of-Staff%20%26%20Finance%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/File%20Tree%20-%20finance.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-rnd-execution-prompt.md)
   - [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/finance-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/finance/cos-finance-review/worklog.md)

2. **Support (`chattermate.chat`)**
   - [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/Chief-of-Staff%20%26%20Support%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/File%20Tree%20-%20support.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-rnd-execution-prompt.md)
   - [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/support-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/support/cos-support-review/worklog.md)

3. **Reputation (`OpenGMB`)**
   - [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/Chief-of-Staff%20%26%20Reputation%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/File%20Tree%20-%20reputation.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-rnd-execution-prompt.md)
   - [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/reputation-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/reputation/cos-reputation-review/worklog.md)

4. **Marketing (`postiz-app` & `chopify`)** — *Master R&D Review: `[MISSING — Synthesize unified MD Docs/agents/marketing/Chief-of-Staff & Marketing Agent Master R&D Review.md in Phase 4]`*
   - *Postiz:* [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/File%20Tree%20-%20postiz.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-marketing-postiz-rnd-execution-prompt.md) · [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/marketing-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/worklog.md)
   - *Chopify:* [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/File%20Tree%20-%20chopify.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-rnd-execution-prompt.md) · [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/marketing-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/worklog.md)

5. **Sales (`AgentSDR`)**
   - [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/Chief-of-Staff%20%26%20Sales%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/File%20Tree%20-%20sales.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-rnd-execution-prompt.md)
   - [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/sales-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/sales/cos-sales-review/worklog.md)

6. **Inbox (`inbox-zero`)**
   - [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/Chief-of-Staff%20%26%20Inbox%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/File%20Tree%20-%20inbox.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-rnd-execution-prompt.md)
   - [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/inbox-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/inbox/cos-inbox-review/worklog.md)

7. **Receptionist (`lobbystack`)**
   - [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/Chief-of-Staff%20%26%20Receptionist%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/File%20Tree%20-%20receptionist.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-rnd-execution-prompt.md)
   - [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/receptionist-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/receptionist/cos-receptionist-review/worklog.md)

8. **Research (`compete` & `gpt-researcher`)**
   - *Compete:* [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/Chief-of-Staff%20%26%20Research%20%28Compete%29%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/File%20Tree%20-%20compete.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-rnd-execution-prompt.md) · [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/research-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/compete/cos-research-compete-review/worklog.md)
   - *GPT-Researcher:* [Master R&D Review](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/Chief-of-Staff%20%26%20Research%20%28GPT-Researcher%29%20Agent%20Master%20R%26D%20Review.md) · [File Tree](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/File%20Tree%20-%20gpt-researcher.md) · [Execution Prompt](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-rnd-execution-prompt.md) · [source-comprehension](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/source-comprehension.md) · [architecture-mapping](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/research-architecture-mapping.md) · [project-inspection](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/project-inspection.md) · [integration-assessment](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/integration-assessment.md) · [gap-risk-dependency](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/gap-risk-dependency-analysis.md) · [review-report](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/review-report.md) · [worklog](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/research/gpt-researcher/cos-research-gpt-researcher-review/worklog.md)
