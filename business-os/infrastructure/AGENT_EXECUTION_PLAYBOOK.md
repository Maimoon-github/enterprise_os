# AGENT EXECUTION PLAYBOOK
## Canonical 7-Agent Follow Pattern & Enforcement Contract

---

## Table of Contents
1. [Overview](#overview)
2. [Sequential Stage Order & Permissions](#sequential-stage-order--permissions)
3. [Ollama Runtime & Hygiene](#ollama-runtime--hygiene)
4. [JSON Delegation Brief & Handoff Envelope Schema](#json-delegation-brief--handoff-envelope-schema)
5. [Phases 3-5 Conflict-Resolution Rules](#phases-3-5-conflict-resolution-rules)
6. [Enforcement Contract](#enforcement-contract)

---

## Overview

This playbook defines the canonical execution pattern for a 7-agent enterprise OS infrastructure system, establishing strict sequential permissions, runtime constraints, and conflict resolution protocols.

---

## Sequential Stage Order & Permissions

Agents execute in strict sequential order with defined read/write permissions:

| Stage | Agent Name | Permission | Scope Notes |
|-------|------------|------------|-------------|
| 1 | `agent-runtime-sre` | Read-only | Infrastructure health monitoring |
| 2 | `agent-architect` | Read-only | System architecture review |
| 3 | `agent-memory-rag-engineer` | Read-only | Memory/RAG context analysis |
| 4 | `quarantined-research-reader` | Read-only | Research quarantine inspection |
| 5 | `ollama-coding-engineer` | **Writable** (bounded) | Workspace modifications only |
| 6 | `agent-security-auditor` | Read-only + **Veto** | Security audit with veto power |
| 7 | `agent-eval-verifier` | Read-only + **Veto** | Evaluation verification with veto power |

### Stage-5 Writable Scope Rules
- **Stage-5 agents ONLY**: `ollama-coding-engineer` has writable permissions
- **All other stages**: `writable_scope == []` (fail-closed)
- Disjoint scopes enforced across all non-Stage-5 agents

---

## Ollama Runtime & Hygiene

### Model Configuration
```json
{
  "model": "qwen3.5:9b-q4_K_M",
  "num_ctx": null,  // omit to match loaded context (default 65536)
  "compact": true
}
```

### Runtime Constraints
| Parameter | Value | Notes |
|-----------|-------|-------|
| `max_concurrent_workers` | 1 (default) | Hard cap: 2 on disjoint workspaces |
| `max_turns` | 8-12 | Per task execution |
| `single_layer_retry` | true | At orchestrator follow-up only |
| `max_followups` | 2 | Maximum retry attempts |
| `call_s` | 300 | Call timeout seconds |
| `step_s` | 920 | Step duration seconds |
| `task_deadline_s` | 960 | Task deadline seconds |

### Session Hygiene
- **Mandatory**: `ollama_end_session(delete_history=true)` after each task
- History deletion required for compliance

---

## JSON Delegation Brief & Handoff Envelope Schema

```json
{
  "task_id": "<unique-task-identifier>",
  "phase": "<phase-number>",
  "owner_agent": "<agent-name>",
  "workspace_path": "<workspace-root-path>",
  "writable_scope": ["<paths-if-stage-5>"],
  "readonly_scope": ["<all-other-paths>"],
  "forbidden_scope": ["<restricted-paths>"],
  "canonical_contract_version": "<version-string>",
  "acceptance_cmd": "<single-command-returning-exit-0>",
  "max_turns": 10,
  "rollback_rule": "revert-to-last-known-good-state-on-veto"
}
```

### Fail-Closed Rules
- `writable_scope == []` for all non-Stage-5 agents
- Disjoint scopes enforced across agent boundaries
- Veto agents (Stage-6, Stage-7) operate in read-only mode

---

## Phases 3-5 Conflict-Resolution Rules

### EventEnvelope v1 Locking
- **Lock before touching spokes**: EventEnvelope v1 must be locked before any spoke modifications
- **AgentAdapter ABC**: Abstract Base Class must be locked before spoke operations

### AGPL-3.0 Trees (Frozen Read-Only)
The following repositories are frozen read-only:
- `OpenBooks/*`
- `postiz-app/*`
- `inbox-zero/*`

### MIT/Apache Additive Patches (Isolated)
Patch domains (`MP-*/MOD-*`) follow these rules:
1. Isolated to **1 domain profile only**
2. Require ADR (Architecture Decision Record) documentation
3. Must include upstream compatibility tests
4. Contract tests mandatory
5. **Zero horizontal spoke edges** allowed

---

## Enforcement Contract

### Violation Penalties
| Violation Type | Penalty |
|----------------|---------|
| Stage-order violation | Immediate rollback + audit |
| Scope creep (non-Stage-5) | Task termination |
| Missing ollama_end_session | Compliance failure |
| Disjoint scope breach | Veto trigger |

### Audit Trail Requirements
- All agent actions logged with `task_id` correlation
- Veto decisions recorded with justification
- Rollback operations tracked for compliance

---

## Acceptance Command

```bash
test -s AGENT_EXECUTION_PLAYBOOK.md
```

**Expected Result**: Exit code 0 (file exists and is non-empty)

---

*Document Version: 1.0*  
*Canonical Contract: ENFORCEMENT-LEVEL-1*
