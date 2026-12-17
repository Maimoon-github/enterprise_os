# STATE AND MEMORY CONTRACT

Authoritative sections defining write ownership, payload contracts, stream durability, and erasure guardrails for the business OS data fabric.

---

## 1. Single-Writer Ownership Table

| Layer | Store / Surface | Artifact / Collection | Single Writer | Constraint / Contract |
|-------|-----------------|-----------------------|---------------|-----------------------|
| **Layer 1 (Business Platform)** | Platform Gateway | Platform core records | Business Platform | Authoritative external business truth; all mutations routed via platform APIs |
| **Layer 2a (`shared-postgres` PG 16)** | Relational State | `canonical_events` | `chief-of-staff` | Immutable canonical event log; append-only |
| | Relational State | `idempotency_keys` | `chief-of-staff` | Deduplication store; TTL `>=24h` |
| | Relational State | `workflow_runs` | `chief-of-staff` | Optimistic concurrency via `version` column |
| | Relational State | LangGraph checkpoints | `chief-of-staff` | Append-only workflow state persistence |
| | Relational State | `hitl_approvals` | `chief-of-staff` | HITL gate state machine; expiry defaults to `deny` |
| | Relational State | `agent_audit_log` | `chief-of-staff` | Immutable audit trail; append-only after write |
| | Relational State | `brand_profiles` | `chief-of-staff` | Curated brand context; spokes receive pushed deltas only |
| | Relational State | `daily_scorecards` | `chief-of-staff` | Daily telemetry rollups via CoS pipeline |
| **Layer 2b (`shared-qdrant`)** | Vector Store | `brand_guidelines`, `support_policies`, `sales_playbooks` | `chief-of-staff` (curated ingestion) | Strictly `taint_level: trusted_internal` |
| | Vector Store | `market_intel_tainted` | Research ingestion pipeline | Strictly `taint_level: untrusted_external` |
| **Layer 2c (`shared-redis` Streams)** | Event Bus | `cos:events:inbound` | Adapter gateways / Ingress | Inbound event stream into CoS |
| | Event Bus | `cos:events:domain:<domain>` | `chief-of-staff` router | Domain-scoped outbound command/event stream |
| | Event Bus | `cos:dlq` | Router / Consumer fail-over | Dead-letter stream for exhausted deliveries |
| **Layer 5 (Spokes)** | Domain Spokes | Private domain DBs & state | Respective domain spoke only | Zero direct DB queries by CoS; CoS pushes curated deltas down via APIs and pulls summaries up via `AgentAdapter` |

---

## 2. Qdrant Payload & ACL Contract

Mandatory payload fields per collection:

```json
{
  "doc_id": "...",        // Source document identifier
  "chunk_id": "...",      // Chunk/split within doc
  "source_agent": "...",   // Agent that ingested this
  "taint_level": "<trusted_internal | untrusted_external>",
  "pii_redacted": <true|false>,
  "schema_version": "...",  // Schema compatibility version
  "ingested_at": "ISO-8601 timestamp",
  "retention_ttl_days": <integer>,
  "tenant_id": "...",
  "access_level": "<public | internal | private>",
  "embedding_model": "...",   // Must be single per collection
  "embedding_dim": <integer>
}
```

**ACL Enforcement:**
- Single embedding model per collection enforced at ingestion time.
- Fail-closed: ACL filtering blocks access on any field mismatch.
- Cross-tenant queries denied by `tenant_id` validation in ACL layer.

---

## 3. Redis Streams Durability

| Consumer Group / Control | Target Stream | Rule / Parameter |
|--------------------------|---------------|------------------|
| `cg:cos:router` | `cos:events:inbound` | `XREADGROUP` consumer group routing inbound events |
| `cg:adapter:<domain>` | `cos:events:domain:<domain>` | `XREADGROUP` per-domain adapter delivery |
| `cg:cos:dlq-monitor` | `cos:dlq` | `XREADGROUP` monitoring & alerting on dead-lettered events |
| Stale claim recovery | All active streams | `XAUTOCLAIM` with `min_idle_ms=60000` |
| Stream trimming | Active / DLQ streams | `MAXLEN ~ 10000` / `50000` |
| Dead-letter threshold | `cos:dlq` | `max_deliveries=5` -> move to `cos:dlq` |

**Commit Semantics:**
- `XACK` invoked **post-commit** after durable Postgres/state persistence.
- Idempotent delivery enforced via `idempotency_keys` (`>=24h`) and consumer group tracking.

---

## 4. Retention, Erasure & PII Guardrails

| Rule | Enforcement Mechanism |
|------|-----------------------|
| `legal_hold` halts deletion | Active `legal_hold` flag blocks scheduled retention/erasure workflows |
| No raw `OpenBooks` PII or unposted drafts in Qdrant | Ingestion filter rejects raw `OpenBooks` PII and unposted financial drafts from Qdrant |
| `lobbystack` PII redaction & `DEC-05` | Pre-ingest PII redaction applied; explicit `DEC-05` pointer tracks 30-day OpenAI `gpt-live-1` `store: true` vs ZDR policy |

**Compliance:**
- All PII fields are redacted (`pii_redacted: true`) prior to Qdrant ingestion.
- Erasure workflows must verify `legal_hold` status before executing deletion.
- `DEC-05` governs external retention tradeoffs for `lobbystack` (`gpt-live-1` 30-day `store: true` vs Zero Data Retention).