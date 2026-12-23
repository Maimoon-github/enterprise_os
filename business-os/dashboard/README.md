# Business OS Dashboard

Operator control-plane UI for the Business OS Chief of Staff orchestrator.

## Port & Network Invariant (`infrastructure/PORT_REGISTRY.md`)

- **Host Port Binding:** `127.0.0.1:13000:3000` (localhost-only, container port `3000`)
- **Docker Network:** `cos-mesh` ONLY
- **Isolation Rule:** The dashboard container sits strictly on `cos-mesh` and never connects to `cos-core` (`shared-postgres`, `shared-qdrant`, `shared-redis`) or any `net-<domain>` spoke network. All API calls pass through the Next.js server-side proxy at `/api/cos/[...path]`.

## Configuration

- `COS_API_URL`: Upstream Chief of Staff base URL (default: `http://chief-of-staff:8000`).

## Server-Side Proxy (`/api/cos/[...path]`)

Whitelisted upstream path prefixes forwarded to `COS_API_URL`:
- `health`
- `api/v1/workflows`
- `api/v1/approvals`
- `api/v1/briefs/daily`

Any `..` path traversal attempt or non-whitelisted path is rejected with HTTP `403`.

## Development

```bash
npm run dev
```
