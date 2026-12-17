# PORT REGISTRY
## Canonical 26 Unique `127.0.0.1` Host Ports, 10 Docker Networks & Per-Profile Memory Limits

---

## Table of Contents
1. [Core Services (6 ports)](#core-services-6-ports)
2. [Dashboard (1 port)](#dashboard-1-port)
3. [Finance Profile (3 ports)](#finance-profile-3-ports)
4. [Support Profile (2 ports)](#support-profile-2-ports)
5. [Reputation Profile (3 ports)](#reputation-profile-3-ports)
6. [Marketing Profile (3 ports)](#marketing-profile-3-ports)
7. [Sales Profile (1 port)](#sales-profile-1-port)
8. [Inbox Profile (1 port)](#inbox-profile-1-port)
9. [Receptionist Profile (2 ports)](#receptionist-profile-2-ports)
10. [Research Profile (4 ports)](#research-profile-4-ports)
11. [Docker Networks (10 networks)](#docker-networks-10-networks)
12. [Per-Profile Memory Limits](#per-profile-memory-limits)
13. [Memory Budget Summary](#memory-budget-summary)
14. [Port Allocation Summary](#port-allocation-summary)

---

## Core Services (6 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:15432:5432` | 15432 | 5432 | `shared-postgres` | `core` |
| `127.0.0.1:16333:6333` | 16333 | 6333 | `shared-qdrant` (REST) | `core` |
| `127.0.0.1:16334:6334` | 16334 | 6334 | `shared-qdrant` (gRPC) | `core` |
| `127.0.0.1:16379:6379` | 16379 | 6379 | `shared-redis` | `core` |
| `127.0.0.1:18000:8000` | 18000 | 8000 | `chief-of-staff` | `core` |
| `127.0.0.1:18010:8010` | 18010 | 8010 | `platform-simulator` | `core` |

---

## Dashboard (1 port)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:13000:3000` | 13000 | 3000 | `dashboard` | `dashboard` |

---

## Finance Profile (3 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile | Notes |
|----------------------------|-----------|----------------|---------|---------|-------|
| `127.0.0.1:18100:80` | 18100 | 80 | `openbooks-web` | `finance` | |
| `127.0.0.1:18101:3000` | 18101 | 3000 | `openbooks-api` | `finance` | |
| `127.0.0.1:13307:3306` | 13307 | 3306 | `openbooks-mysql` | `finance` | Optional dev MySQL binding |

---

## Support Profile (2 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:18200:3000` | 18200 | 3000 | `chattermate-ui` | `support` |
| `127.0.0.1:18201:8000` | 18201 | 8000 | `chattermate-api` | `support` |

---

## Reputation Profile (3 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:18300:3000` | 18300 | 3000 | `opengmb-web` | `reputation` |
| `127.0.0.1:18301:3100` | 18301 | 3100 | `opengmb-mcp` | `reputation` |
| `127.0.0.1:18302:3200` | 18302 | 3200 | `opengmb-worker` | `reputation` |

---

## Marketing Profile (3 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:18400:5000` | 18400 | 5000 | `postiz-app` | `marketing` |
| `127.0.0.1:18401:8080` | 18401 | 8080 | `temporal-ui` | `marketing` |
| `127.0.0.1:18410:8765` | 18410 | 8765 | `chopify` | `marketing` |

---

## Sales Profile (1 port)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile | Constraints |
|----------------------------|-----------|----------------|---------|---------|-------------|
| `127.0.0.1:18500:3000` | 18500 | 3000 | `agentsdr-app` | `sales` | `replicas: 1` |

---

## Inbox Profile (1 port)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:18600:3000` | 18600 | 3000 | `inbox-zero-web` | `inbox` |

---

## Receptionist Profile (2 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:18700:3000` | 18700 | 3000 | `lobbystack-admin` | `receptionist` |
| `127.0.0.1:18701:3002` | 18701 | 3002 | `lobbystack-worker` | `receptionist` |

---

## Research Profile (4 ports)

| Host Binding (`127.0.0.1`) | Host Port | Container Port | Service | Profile |
|----------------------------|-----------|----------------|---------|---------|
| `127.0.0.1:18800:8000` | 18800 | 8000 | `compete-api` | `research` |
| `127.0.0.1:18801:3000` | 18801 | 3000 | `compete-ui` | `research` |
| `127.0.0.1:18810:8000` | 18810 | 8000 | `gptr-api` | `research` |
| `127.0.0.1:18811:3000` | 18811 | 3000 | `gptr-ui` | `research` |

---

## Docker Networks (10 networks)

### Core & Control-Plane Mesh Networks (2 networks)
| Network Name | Purpose | Attached Services |
|--------------|---------|-------------------|
| `cos-core` | Core shared infrastructure backbone | `shared-postgres`, `shared-qdrant`, `shared-redis`, `platform-simulator`, `chief-of-staff` |
| `cos-mesh` | Hub-and-spoke control plane mesh | `chief-of-staff`, `dashboard`, and domain spoke adapter gateways only |

### Private Domain Bridges (8 networks)
| Network Name | Purpose | Attached Profile |
|--------------|---------|------------------|
| `net-finance` | Finance internal bridge | `finance` |
| `net-support` | Support internal bridge | `support` |
| `net-reputation` | Reputation internal bridge | `reputation` |
| `net-marketing` | Marketing internal bridge | `marketing` |
| `net-sales` | Sales internal bridge | `sales` |
| `net-inbox` | Inbox internal bridge | `inbox` |
| `net-receptionist` | Receptionist internal bridge | `receptionist` |
| `net-research` | Research internal bridge | `research` |

### Attachment Invariants
- **Internal stateful/infra services** (domain DBs, Redis, Temporal, Elasticsearch, MinIO) **NEVER** join `cos-mesh` or `cos-core`; they attach strictly to their private `net-<domain>` bridge.
- **`dashboard`** talks **strictly** to `chief-of-staff` over `cos-mesh` and never connects directly to domain spokes or internal data stores.
- **Zero horizontal spoke edges**: domain profiles communicate only via `chief-of-staff` on `cos-mesh`, never directly across `net-<domain>` bridges.

---

## Per-Profile Memory Limits

| Profile | `mem_limit` Cap | Flags / Operational Notes |
|---------|-----------------|---------------------------|
| `core` | `3.0G` | Shared Postgres, Qdrant, Redis, Platform Simulator, Chief of Staff |
| `dashboard` | `1.0G` | Control-plane UI |
| `finance` | `3.0G` | OpenBooks web + API (+ optional dev MySQL) |
| `support` | `4.5G` | Chattermate UI + API |
| `reputation` | `2.5G` | OpenGMB web + MCP + worker |
| `marketing` | `6.5G` | **HEAVY FLAG**: `postiz-app` + Temporal stack + `chopify` |
| `sales` | `2.0G` | `agentsdr-app` (`replicas: 1`) |
| `inbox` | `3.75G` | **BUILD ISOLATION WARNING**: requires `16G` Next.js build isolation (do not build concurrently with heavy runtime profiles) |
| `receptionist` | `4.0G` | `lobbystack-admin` + `lobbystack-worker` |
| `research` | `3.5G` | `compete` + `gpt-researcher` |

---

## Memory Budget Summary

- **Sum across all 10 profile `mem_limit` caps:** `33.75 GiB` (must NOT all be run simultaneously on a 24-32 GiB workstation).
- **Always-on baseline (`core` + `dashboard`):** `4.0 GiB` (`3.0G + 1.0G`).
- **Concurrency envelope:** `core + dashboard + 1-2 active domain profiles <= 21 GiB` (e.g., `core + dashboard + marketing + support = 15.0 GiB <= 21 GiB`).
- **Build isolation rule:** `inbox` Next.js image builds require an isolated `16G` build window with heavy runtime profiles stopped.

---

## Port Allocation Summary

- **Total unique `127.0.0.1` host ports:** **26** (`0` duplicates).
- **Port list:** `13000, 13307, 15432, 16333, 16334, 16379, 18000, 18010, 18100, 18101, 18200, 18201, 18300, 18301, 18302, 18400, 18401, 18410, 18500, 18600, 18700, 18701, 18800, 18801, 18810, 18811`.

---

*Document Version: 1.0*  
*Canonical Contract: PORT-REGISTRY-V1*
