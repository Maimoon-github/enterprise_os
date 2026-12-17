# SECURITY_BOUNDARIES.md

## 1. Hub-and-Spoke Zero-Direct-Spoke Invariant

### Forbidden Direct Bridges
- **Chopify -> Postiz**: Direct integration bridges are PROHIBITED. No direct API calls, webhook endpoints, or shared credential stores between Chopify (spoke) and Postiz (spoke).
- **compete -> gpt-researcher**: Direct communication paths are PROHIBITED. No direct imports, URL sharing, or cross-spoke credential passing.

### Spoke-to-Spoke Isolation
- Zero spoke-to-spoke credentials, URLs, environment variables, or package imports allowed.
- All inter-spoke communication MUST route exclusively via `chief-of-staff` over `cos-mesh`.
- `cos-mesh` provides the only approved mesh layer for spoke isolation and policy enforcement.

---

## 2. AGPL-3.0 Boundary & DEC-02 P0 Gate

### Frozen Readonly Components (AGPL-3.0)
The following components are designated `frozen_readonly`:
- **OpenBooks**: No code imports, no database sharing, no binary distribution. HTTP/MCP/webhook boundary only.
- **postiz-app**: No code imports, no database sharing, no binary distribution. HTTP/MCP/webhook boundary only.
- **inbox-zero**: No code imports, no database sharing, no binary distribution. HTTP/MCP/webhook boundary only.

### DEC-02 P0 Gate (`inbox-zero`)
`inbox-zero` enforces strict licensing boundaries under `LICENSE#L15-L30`:
- **Commercial monetization ban**: Commercial monetization is prohibited without explicit licensing.
- **Enterprise threshold**: `>=5`-user enterprise license requirement applies per `LICENSE#L15-L30`.
- **Boundary enforcement**: Container, network, and DB isolation via HTTP/MCP/webhook boundary only; no shared state, no shared DB access, and no Python/Node package imports.

---

## 3. Lethal Trifecta & Prompt-Injection Defense

### External Data Taint Levels
All external data sources MUST be marked: `taint_level: untrusted_external`

### Quarantined Drafting Protocol
- Use quarantined tool-less LLM drafting inside `<untrusted_source>...</untrusted_source>` XML bounds.
- Never pass external input directly to generation pipelines.
- Strip all metadata before processing user content.

### Mandatory Escape Sequence (`OpenGMB` `MP-03`)
- Mandatory 8-line `OpenGMB` `MP-03` `</source>` escape check/sanitization before any 4-5 star auto-publish action.

---

## 4. Transport & RCE/SSRF Gates

### chattermate Hard Gate
- `MCP_STDIO_ENABLED=false` enforced at all times.
- Row scope pre-flight check required for all external data transfers.

### `gpt-researcher` Phase 5.8 Hard Gate
- **Non-root user**: MUST run as an unprivileged non-root container user.
- **Disable WS `mcp_configs` stdio RCE**: Disable WebSocket `mcp_configs` stdio execution paths.
- **Fix 30x redirect SSRF**: Validate/block unsafe 30x HTTP redirects against SSRF rules.
- **Fix `/upload/` traversal**: Reject path traversal attempts on `/upload/` endpoints.

### `compete` Phase 5.8 Hard Gate
- **Bearer auth**: Require bearer authentication on API endpoints.
- **IP-pinned SSRF**: Enforce IP-pinned SSRF validation on outbound fetches.
- **DuckDB single-writer mutex**: Enforce a single-writer mutex around DuckDB writes.

### SSRF Prevention Priority
- **Prefer adapter polling** over wildcard SSRF bypasses.
