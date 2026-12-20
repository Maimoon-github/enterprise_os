# Chief-of-Staff & Marketing Agent Master R&D Review

**Target System:** Marketing Agent (`business-os/agents/marketing/`)  
**Underlying Repositories:** `postiz-app` (`AGPL-3.0`, frozen consume-only) + `chopify` (`MIT`, local-first Python)  
**Parent Workspace:** `/home/maimoon_amin/Antigravity code/enterprise_os/business-os`  
**Execution Status:** Complete, Reconciled & Grounded on On-Disk Code + Policy Evidence  
**Phase Gate:** Mandatory Phase 4A Synthesis Gate ([`ENTERPRISE_OS_STRATEGY_AND_EXECUTION_PLAN.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/ENTERPRISE_OS_STRATEGY_AND_EXECUTION_PLAN.md))

---

## 1. Executive Summary & Defect Resolution Verdict

This unified Master R&D Review synthesizes the 18 existing Marketing inspection deliverables (`9` `postiz` + `9` `chopify`) against [`SECURITY_BOUNDARIES.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/business-os/shared/policies/SECURITY_BOUNDARIES.md), [`PORT_REGISTRY.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/business-os/infrastructure/PORT_REGISTRY.md), and on-disk repository inspection under `business-os/agents/marketing/`.

All four architectural defects blocking Phase 4/5.4 integration are resolved as follows:

1. **Licenses & AGPL-3.0 Boundary (`DEFECT-1` Resolved):** On-disk `LICENSE` files establish `postiz-app` as **`AGPL-3.0`** (`frozen_readonly`: HTTP/MCP/webhook boundary only; zero in-repo edits, code imports, or shared DB tables) and `chopify` as **`MIT`** (external `chopify/Dockerfile`, FastAPI/FastMCP adapter on `:18410`, `--json-summary`, and `killpg` cancellation permitted).
2. **Capability C4 Analytics Ownership (`DEFECT-2` Resolved):** Contradiction resolved — `chopify` has zero post-distribution analytics (`selection.json` holds pre-publish clip scores only), whereas `postiz-app` implements `GET /public/v1/analytics/:integration` and `GET /public/v1/analytics/post/:postId` (`T0` read-only, Rating `2 – Ready`). `postiz-app` owns raw metrics collection; `chief-of-staff` owns weekly scorecard synthesis.
3. **Prohibition of Direct `Chopify -> Postiz` Bridge (`DEFECT-3` Resolved):** The `agents/marketing/bridge/` proposal in both sub-reviews is **REVOKED**. Verified absent on disk (`business-os/agents/marketing/` contains only `.gitkeep`, `README.md`, `chopify/`, `postiz-app/`). All `Chopify -> Postiz` handoffs flow exclusively through `chief-of-staff` over `cos-mesh` with `T1`/`T2`/`T3` HITL gating and CoS-side Redis idempotency.
4. **Unified `OPEN` Decisions, Guardrails & 18-File Index (`DEFECT-4` Resolved):** Consolidates all open architecture decisions (`O1`–`O5` + Chopify/taxonomy items), enforces `DISABLE_SSRF_PROTECTION=false` (preferred with CoS polling `GET /public/v1/posts`) and Chopify UUID `--workdir` + `os.setpgrp()`/`killpg`, and indexes all 18 verified docs (correcting Chopify's broken `cos-marketing-review/` link to `cos-marketing-chopify-review/`).

---

## 2. Licenses, Boundary Isolation & Infrastructure Profile

### 2.1 On-Disk License & Boundary Matrix (`FACT`)
| Component | Path on Disk | Verified License & Evidence | Governance Posture (`SECURITY_BOUNDARIES.md`) | Permitted Integration Mechanism |
|---|---|---|---|---|
| **`postiz-app`** | `business-os/agents/marketing/postiz-app/` | **`AGPL-3.0`** ([`postiz-app/LICENSE`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/business-os/agents/marketing/postiz-app/LICENSE), [`package.json#L6`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/business-os/agents/marketing/postiz-app/package.json#L6); Node `22.23.4`, `pnpm@10.6.1`, `0` test files) | **`frozen_readonly`** — zero code imports, zero shared DB tables, zero binary distribution, zero unvetted internal edits | **Consume-Only + External Adapter** (`business-os/shared/integrations/adapters/marketing_postiz.py`) via `/public/v1/*` REST & `/mcp` |
| **`chopify`** | `business-os/agents/marketing/chopify/` | **`MIT`** ([`chopify/LICENSE`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/business-os/agents/marketing/chopify/LICENSE), Copyright (c) 2026 Mehbul Islam; Python `3.11+`, `275` pytest tests; no `Dockerfile` on disk yet) | **Permissive** — additive containerization and minimal CLI/HTTP extensions permitted | External `chopify/Dockerfile` + FastAPI/FastMCP adapter (`marketing_chopify.py`, `:18410`) + optional `--json-summary` / `cancel` |
| **`bridge/`** | *(Absent on disk)* | N/A | **PROHIBITED** (`SECURITY_BOUNDARIES.md#L5-L12`) | **Forbidden** — zero horizontal spoke-to-spoke credentials, URLs, or shared volumes |

> **Superseding Notice on `cos-postiz-review/review-report.md`:** In-repo modifications ranked `2`–`7` in `cos-postiz-review` (`tool.list.ts`, `post.activity.ts`, `webhook.url.validator.ts`, `posts.service.ts`, `integration.schedule.post.ts`, `schema.prisma`) are **deferred/withheld** under the `frozen_readonly` AGPL-3.0 boundary. Safety, idempotency, event emission, and SSRF resilience are enforced externally in `marketing_postiz.py` and `chief-of-staff/` unless AGPL-3.0 source disclosure is explicitly accepted (`OPEN-M1`).

### 2.2 Canonical Ports, Networks & Memory Budget (`PORT_REGISTRY.md`)
| Service | Host Binding (`127.0.0.1`) | Container Port | Docker Network Attachment | Profile & `mem_limit` |
|---|---|---|---|---|
| **`postiz-app`** | `127.0.0.1:18400:5000` | `5000` | `net-marketing` + adapter gateway on `cos-mesh` | `marketing` (**`6.5G` total cap**, HEAVY FLAG) |
| **`temporal-ui`** | `127.0.0.1:18401:8080` | `8080` | `net-marketing` only | `marketing` (shared `6.5G` cap) |
| **`chopify` (adapter/studio)** | `127.0.0.1:18410:8765` | `8765` | `net-marketing` + adapter gateway on `cos-mesh` | `marketing` (shared `6.5G` cap) |
| **Postiz Internal Infra** (`postiz-postgres` PG 17, `postiz-redis` 7.2, `temporal` `:7233`, `temporal-postgresql`, `temporal-elasticsearch`) | *(Unpublished on host)* | Internal only | **`net-marketing` strictly** (NEVER joins `cos-mesh` or `cos-core`) | `marketing` (shared `6.5G` cap) |

- **Workstation RAM Envelope:** Under the 30 GiB host policy (`core` `3.0G` + `dashboard` `1.0G` + 1–2 domain profiles `<= 21 GiB`), `marketing` (`6.5G`) fits comfortably alongside `core` + `dashboard` (`10.5G`) or one sibling profile (e.g., `+ support 4.5G = 15.0G <= 21 GiB`), but must be stopped when running unrelated heavy stages or `inbox` Next.js `16G` builds.

---

## 3. Marketing Capability Ownership (C1–C4) & C4 Analytics Resolution

Reconciled against `MD Docs/Agents info.md#L16-L28` and verified code anchors across both repositories:

| Capability | Specification (`Agents info.md`) | Canonical Owner | Secondary / Non-Owner Status | Verified Code & Contract Evidence |
|---|---|---|---|---|
| **C1: Create social posts** | Captions & carousels in brand voice | **`postiz-app`** | `chopify`: `.meta.json` clip titles/tags only | `POST /public/v1/posts` (`public.integrations.controller.ts:147`), `schedulePostTool` (`integration.schedule.post.ts:62`), `AgentGraphService` |
| **C2: Edit short-form videos** | Cut long videos into captioned reels | **`chopify`** (Local-First) | `postiz-app`: Cloud clipping (`clipping.workflow.ts`, RunPod/Deepgram/R2) **disabled/bypassed** | `chopify.py`, `projects.py:run_project()`, `score_clips.py`, `render_clips.py` (`275` tests; outputs `.mp4`, `.srt`, `.png`, `.meta.json`) |
| **C3: Schedule & publish** | Best-time multi-platform posting | **`postiz-app`** | `chopify`: Explicitly excluded (`"not_included"`) | Temporal `post.workflow.v1.1.2.ts` (`28+` social adapters), `GET /public/v1/find-slot/:id`; `chopify/docs/product.json:30` |
| **C4: Analyze metrics** | Weekly report on what worked & what's next | **`postiz-app`** *(Raw Metrics, `T0`)* + **`chief-of-staff`** *(Weekly Synthesis)* | `chopify`: Pre-publish candidate diagnostics only (`selection.json`) | `GET /public/v1/analytics/:integration` (`public.integrations.controller.ts:699-707`) & `GET /public/v1/analytics/post/:postId` (`:709-717`) |

---

## 4. Consolidated 4×5 Integration Readiness Summary

| Channel | Chopify (`chopify/`) | Postiz (`postiz-app/`) | Combined Marketing Posture via CoS Adapters |
|---|---|---|---|
| **REST / CLI** | CLI `2/1/2/1/2`, Loopback HTTP `2/2/1/1/2` (`127.0.0.1:8765`, `X-Chopify-Token`, `max_workers=1`) | REST+SDK `2/2/1/1/2` (`/public/v1/*`, `POST /posts`, `GET /posts`, `GET /analytics/*`; **no `Idempotency-Key`**) | **Primary Integration Surface:** `marketing_chopify.py` (`:18410`) + `marketing_postiz.py` (`:18400`) behind `AgentAdapter` ABC |
| **MCP** | `0 – Absent` (zero hits in repo) | `3/2/1/1/1` (`start.mcp.ts:150` protocol `2026-07-28`, `23` tools; `schedulePostTool` has `idempotentHint: false`) | External FastMCP wrapper for Chopify; Postiz REST preferred over raw MCP for idempotent CoS-enforced `draft` writes |
| **Webhooks / Events** | `0 – Absent` (zero Redis/webhook hits) | `1/1/0/1/0` (`PostActivity.sendWebhooks` publish-only, unsigned, swallowed errors; SSRF blocks RFC1918/HTTP) | **CoS Polling + Redis Streams:** Adapters poll Postiz/Chopify and publish normalized `EventEnvelope` v1 to `cos:events:domain:marketing` |
| **Internal Orchestrator** | `projects.py` 5-stage SHA-256 resumable pipeline | Temporal `1/2/1(CoS)/1/1` (`12` immutable workflow versions; `MonitorController` stub) | Strictly internal to each domain; CoS never injects Temporal signals or shares `project.json` state |

---

## 5. Mandatory CoS-Mediated Workflow & Security Guardrails

Direct `Chopify -> Postiz` communication is **strictly prohibited** (`SECURITY_BOUNDARIES.md#L5-L12`). Every video-to-social workflow MUST execute through `chief-of-staff` (`cos-mesh`) with explicit HITL risk tiers (`T0`–`T4`, timeout defaults to `DENY`):

```mermaid
sequenceDiagram
    autonumber
    participant CoS as chief-of-staff (:18000 / cos-mesh)
    participant Chop as chopify Adapter (:18410 / net-marketing)
    participant Redis as shared-redis (cos-core)
    participant HITL as Dashboard / Human Reviewer (:13000)
    participant Postiz as postiz-app (:18400 / net-marketing)

    CoS->>Chop: T1 Command: render job (UUID --workdir, validated brand preset)
    Chop-->>Chop: os.setpgrp() + run_project() -> .mp4, .srt, .png, .meta.json
    CoS->>Chop: Poll status / read run_summary.json & selection.json
    CoS->>Redis: Check & lock idempotency_key (marketing:post:<clip_sha256>)
    CoS->>Postiz: T2 Upload media (POST /public/v1/upload) + create post (type: "draft")
    CoS->>HITL: Request T3 Approval (draft preview + target channels + schedule)
    alt Approved within SLA
        HITL-->>CoS: Approve T3 transition
        CoS->>Postiz: Transition draft -> schedule/publish (POST /public/v1/posts)
        CoS->>Postiz: T0 Poll GET /public/v1/posts & GET /public/v1/analytics/*
        CoS->>Redis: XADD cos:events:domain:marketing (W3C traceparent)
    else Rejected or SLA Expired
        HITL-->>CoS: DENY (post remains draft; no external publish)
    end
```

### Enforced Domain Guardrails
1. **Postiz `type: 'draft'` & Redis Idempotency:** `marketing_postiz.py` MUST force `type: 'draft'` (`T2`) on all autonomous post submissions (`schedulePostTool` accepts `type: 'now'` with `destructiveHint: true` and `idempotentHint: false`). `chief-of-staff` enforces Redis-backed `idempotency_key` deduplication before calling `POST /public/v1/posts`. `type: 'schedule'`/`'now'` requires `T3` HITL approval; `deletePostTool` is withheld (`T4`).
2. **SSRF Protection vs. CoS Polling (`DISABLE_SSRF_PROTECTION=false` Preferred):** `postiz-app` enforces pinned-DNS SSRF validation in `webhook.url.validator.ts:77` and `ssrf.safe.dispatcher.ts:68-75` (default `DISABLE_SSRF_PROTECTION=false`). Per `SECURITY_BOUNDARIES.md#L64-L65`, keep **`DISABLE_SSRF_PROTECTION=false`** and have `marketing_postiz.py` poll `GET /public/v1/posts` and `GET /public/v1/media/:id/status`. *(Only if Postiz outbound webhook push is explicitly enabled inside isolated `net-marketing` as an interim zero-touch exception may `DISABLE_SSRF_PROTECTION=true` be scoped strictly to the `postiz-app` container.)*
3. **Chopify Concurrency, Path & Process Safety:** The external FastAPI/FastMCP adapter (`:18410`) MUST assign a unique `uuid4` `--workdir` / `--projects-dir` per CoS job (`projects.py:126` collision prevention), enforce an allowlisted media storage root on `/media/<id>/...`, validate brand presets via `branding.py:validate_brand()`, and spawn `chopify.py` in a new process group (`os.setpgrp()`) so job cancellation executes `os.killpg(..., SIGTERM)` without leaking orphaned `ffmpeg`/`yt-dlp` processes.
4. **Prompt-Injection / Taint Tagging:** Any social comments, trend inputs, or external URLs ingested back into CoS briefs carry `taint_level: untrusted_external` and pass through `<untrusted_source>` spotlighting before LLM synthesis.

---

## 6. Consolidated `OPEN` Decisions & Resolutions

| ID | Origin | Decision Topic | Status & Canonical Resolution |
|---|---|---|---|
| **M-DEC-01** | Chopify Q1 | Postiz container activation & port/memory layout | **RESOLVED:** `marketing` Compose profile (`PORT_REGISTRY.md`) — `18400:5000` (`postiz-app`), `18401:8080` (`temporal-ui`), `18410:8765` (`chopify`), `net-marketing`, `6.5G` cap. |
| **M-DEC-02** | Chopify Q2 | Capability C4 Analytics ownership | **RESOLVED:** `postiz-app` owns raw engagement analytics (`GET /public/v1/analytics/*`, `T0`); `chief-of-staff` aggregates weekly scorecards. |
| **M-DEC-03** | Chopify Q3 | Shared Intelligence (`brand.json` vs PG/Qdrant) | **RESOLVED:** Phase 2 deploys PG/Qdrant/Redis (`core`); CoS fetches brand context from Qdrant/PG and passes validated presets to Chopify (`--brand`) and Postiz. |
| **M-DEC-04** | Chopify Q4 | Cross-domain taxonomy ("Reviews agent" / "research") | **RESOLVED:** Canonical tree uses `agents/reputation/` (`OpenGMB`) and `agents/research/` (`compete` + `gpt-researcher`). |
| **M-DEC-05** | Postiz O1 | CoS connection authentication protocol | **RESOLVED:** Static Organization API Key (`PublicAuthMiddleware`) for Phase 5.4 pilot over `cos-mesh`; OAuth 2.0 PKCE (`pos_` token) optional (`client_credentials` unsupported). |
| **M-DEC-06** | Postiz O2 | Video clipping ownership (`Postiz` vs `Chopify`) | **RESOLVED:** `chopify` is sole local-first C2 engine; Postiz cloud clipping (`RunPod`/`Deepgram`/`R2`) stays unconfigured/bypassed. |
| **M-DEC-07** | Postiz O3 | Default publishing approval policy | **RESOLVED:** All CoS posts created as `type: 'draft'` (`T2`); `schedule`/`now` gated by CoS LangGraph `T3` HITL approval (`DENY` on expiry). |
| **M-DEC-08** | Postiz O4 | Event bus topology & SSRF guard | **RESOLVED:** Keep `DISABLE_SSRF_PROTECTION=false`; `marketing_postiz.py` polls `/public/v1/posts` and publishes to Redis Streams (`cos:events:domain:marketing`). |
| **M-DEC-09** | Postiz O5 | Multi-brand portfolio scoping | **RESOLVED:** One Postiz `Organization` per brand (`x-postiz-org` or per-org API key) paired with CoS-managed Chopify brand profiles. |
| **`OPEN-M1`** | AGPL Gate | Long-term Postiz modification policy | **OPEN (`DEC-02`):** Remain permanently `frozen_readonly` behind external adapters (default), or accept AGPL-3.0 source-disclosure if in-repo patches are ever needed. |
| **`OPEN-M2`** | `DEC-06` | Live social platform OAuth credentials | **OPEN:** Keep external social OAuth keys (Meta, X, LinkedIn, TikTok, YouTube) in mock/draft validation mode until Phase 6 `DEC-06` credential sign-off. |
| **`OPEN-M3`** | Host VRAM | Chopify whisper/ffmpeg compute mode | **OPEN:** Confirm CPU vs CUDA execution for `chopify` (`--device cpu|cuda|auto`) alongside host Ollama `8 GiB` VRAM budget during Phase 5.4 bring-up. |

---

## 7. Certified Marketing R&D File Index (18 Existing Deliverables)

*(Fixes the broken `cos-marketing-review/` directory reference in `chopify/cos-marketing-chopify-review/review-report.md` — the verified directory on disk is `cos-marketing-chopify-review/`.)*

### 7.1 Postiz Review Suite (`MD Docs/agents/marketing/postiz/`) — 9 Files
| File | Role |
|---|---|
| [`File Tree - postiz.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/File%20Tree%20-%20postiz.md) | Complete pre-review file inventory of `business-os/agents/marketing/postiz-app`. |
| [`cos-marketing-postiz-rnd-execution-prompt.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-marketing-postiz-rnd-execution-prompt.md) | 11-phase R&D execution prompt for Postiz inspection. |
| [`cos-postiz-review/review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/review-report.md) | Postiz R&D report (in-repo edit ranks `2`–`7` & direct bridge superseded by Sections 2 & 5 above). |
| [`cos-postiz-review/source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/source-comprehension.md) | Normative extraction, C1–C4 decomposition, CoS verb mapping, and `OPEN` items. |
| [`cos-postiz-review/marketing-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/marketing-architecture-mapping.md) | 7-element architecture mapping and Postiz vs. Chopify scope arbitration. |
| [`cos-postiz-review/project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/project-inspection.md) | Line-cited inspection of `start.mcp.ts`, 23 tools, Temporal `v1.1.2`, 33 controllers, SSRF, `0` tests. |
| [`cos-postiz-review/integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/integration-assessment.md) | 4×5 CoS readiness matrix across REST/SDK, MCP, Webhooks, and Temporal. |
| [`cos-postiz-review/gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/gap-risk-dependency-analysis.md) | Verified Gaps `G1`–`G7`, Risks `R1`–`R7`, dependency load profile, and modification rankings. |
| [`cos-postiz-review/worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/postiz/cos-postiz-review/worklog.md) | ReAct cycles `0`–`7` and 3 Phase 6 adversarial refutation tests. |

### 7.2 Chopify Review Suite (`MD Docs/agents/marketing/chopify/`) — 9 Files
| File | Role |
|---|---|
| [`File Tree - chopify.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/File%20Tree%20-%20chopify.md) | Complete pre-review file inventory of `business-os/agents/marketing/chopify`. |
| [`cos-marketing-chopify-rnd-execution-prompt.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-rnd-execution-prompt.md) | 11-phase R&D execution prompt for Chopify inspection. |
| [`cos-marketing-chopify-review/review-report.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/review-report.md) | Chopify R&D report (C4 "unimplemented" claim & Rank 6 direct bridge superseded by Sections 3 & 5 above). |
| [`cos-marketing-chopify-review/source-comprehension.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/source-comprehension.md) | Normative extraction, "chopigy" typo normalization, Postiz discovery, and capability mapping. |
| [`cos-marketing-chopify-review/marketing-architecture-mapping.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/marketing-architecture-mapping.md) | 7-element architecture mapping onto Chopify modules and loopback UI. |
| [`cos-marketing-chopify-review/project-inspection.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/project-inspection.md) | Inspection of 16 Python modules, 46 CLI args, `dashboard.py`, `275` tests, and negative search audit. |
| [`cos-marketing-chopify-review/integration-assessment.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/integration-assessment.md) | 4×5 CoS readiness matrix across CLI, loopback HTTP, Webhooks, and MCP. |
| [`cos-marketing-chopify-review/gap-risk-dependency-analysis.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/gap-risk-dependency-analysis.md) | Gaps `G1`–`G8`, Risks `R1`–`R7` (UUID `--workdir`, `os.setpgrp()`), dependencies, and modification rankings. |
| [`cos-marketing-chopify-review/worklog.md`](file:///home/maimoon_amin/Antigravity%20code/enterprise_os/MD%20Docs/agents/marketing/chopify/cos-marketing-chopify-review/worklog.md) | ReAct cycles `0`–`7`, CLI flag parity refutation, and acceptance checks `A1`–`A9`. |
