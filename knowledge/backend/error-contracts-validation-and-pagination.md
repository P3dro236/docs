---
id: knowledge.backend.pagination
title: "HTTP Error Contracts (RFC 9457), Boundary Validation, and Cursor vs. Offset Pagination"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [error-contracts, rfc-9457, problem-details, validation, input-schemas, pagination, cursor-pagination, keyset-pagination, knowledge.backend.error-contracts, knowledge.backend.validation]
covers: [knowledge.backend.error-contracts, knowledge.backend.validation, knowledge.backend.pagination]
tags: [backend, error-contracts, validation, pagination, api-design]
depends_on: [core.security-policy, knowledge.backend.rest, knowledge.data.indexing]
related: [knowledge.security.cors, knowledge.security.authorization, knowledge.data.postgres]
sources: ["https://datatracker.ietf.org/doc/html/rfc9457", "https://use-the-index-luke.com/no-offset", "https://api-security.owasp.org/editions/2023/en/0x11-t10/"]
updated: 2026-12-21
---

# HTTP Error Contracts (RFC 9457), Boundary Validation, and Cursor vs. Offset Pagination

## Problem, Applicability, and Counterexamples

Eliminates inconsistent ad-hoc error JSON shapes, blocks invalid/mass-assigned inputs before they reach domain logic, and guarantees stable $O(1)$-indexed list endpoints that do not slow to a crawl or skip/duplicate items under concurrent inserts.

**When to use**: Every HTTP/RPC API endpoint accepting input parameters, returning errors, or listing collections of records.

**When to avoid / Counterexamples**:
- Never return unbounded arrays (`GET /v1/orders` with zero `limit`)—unbounded collections create instant memory/DB exhaustion vulnerabilities (OWASP `API4:2023` Unrestricted Resource Consumption).
- Never couple internal database error strings or stack traces into public HTTP error responses (leaks schema internals and breaks client error parsing).

## Mechanism and Worked Example

### Standardized Error Contracts (RFC 9457 Problem Details)
Adopt **RFC 9457** (superseding RFC 7807) returning `Content-Type: application/problem+json` for all `4xx`/`5xx` API errors:
- **Standard members**: `type` (stable URI identifying the problem class, e.g., `https://api.example.com/problems/validation-error`), `title` (short static summary per type), `status` (matching HTTP status code), `detail` (safe, instance-specific explanation), and `instance` (request path/URI).
- **Recommended extension members**: `request_id` / `trace_id` (correlates user bug reports directly to server logs/traces) and structured `errors[]` (`{ pointer: "/items/0/quantity", code: "min_value", message: "..." }` using RFC 6901 JSON Pointer) for form-field highlighting.
- **Security redaction rule**: For `500`/`503` errors in production, emit generic safe `detail` + `request_id` while logging the real exception privately server-side.

### Strict Boundary Schema Validation and BOPLA Defense
Validate and parse **every** untrusted ingress surface (path params, query params, headers, JSON bodies, multipart metadata) at the transport boundary using declarative schemas (**Zod**, **Valibot**, **Pydantic v2**, **AJV / JSON Schema**, **Bean Validation**):
1. **Parse, don't just validate**: Output a strictly typed domain DTO so downstream handlers never touch raw `req.body` or `any`.
2. **Strip or reject unknown properties (OWASP `API3:2023` BOPLA)**: Set `.strict()` / `additionalProperties: false` on write payloads so callers cannot inject `role: "admin"`, `tenantId`, or `isVerified: true` into ORM updates.
3. **Structural vs. Domain validation split**: Reject malformed syntax, missing fields, invalid UUIDs, out-of-range numbers, and oversized strings at the edge (`400`/`422`); validate stateful invariants (sufficient balance, valid state transition, uniqueness) inside the domain/DB layer (`409`/`422`).
4. **Input hygiene bounds**: Always set explicit `maxLength` on strings, `maxItems` on arrays, and payload byte-size caps at proxy + app middleware to prevent JSON-bomb CPU/RAM DoS.

### Keyset/Cursor vs. Offset Pagination
| Dimension | Keyset / Cursor Pagination *(Default)* | Offset / Page-Number Pagination |
|---|---|---|
| **Query mechanics** | `WHERE tenant_id = $1 AND (created_at, id) < ($2, $3) ORDER BY created_at DESC, id DESC LIMIT $4` | `OFFSET 100000 LIMIT 50` (engine must scan and discard 100,000 rows!) |
| **Performance at deep pages** | **$O(\log N)$ constant seek** via composite B-tree index | **$O(\text{offset})$ linear degradation** (kills DB CPU on deep pages) |
| **Consistency under concurrent inserts** | **Stable** — zero skipped or duplicate rows | **Drifts** — new inserts shift pages, showing duplicate/missing rows |
| **Best fit** | Feeds, activity logs, invoices, public APIs, infinite scroll, large tables | Small low-churn admin tables (< 10k rows) genuinely needing "Jump to Page 7" |

**Mandatory Cursor Pagination Rules**:
- Always include a **unique deterministic tie-breaker column** (`id`) alongside non-unique sort columns (`created_at`), supported by a matching composite index `(tenant_id, created_at DESC, id DESC)` ([Indexing Strategies](../data/indexing.md)).
- Treat cursors as **opaque base64url strings** (optionally HMAC-signed if preventing tampering/enumeration matters)—never expose raw SQL clauses inside cursors.
- Fetch `limit + 1` rows to compute `has_more` accurately **without** running a costly `SELECT COUNT(*)` on millions of rows!
- Clamp `limit` server-side (`default = 25`, `max = 100`) on every list endpoint.

**Worked Example (RFC 9457 error + cursor pagination envelope & SQL):**

```json
{
  "type": "https://api.example.com/problems/validation-error",
  "title": "Validation Failed",
  "status": 422,
  "detail": "Request payload failed schema validation.",
  "instance": "/v1/orders",
  "request_id": "req_01JFX9W4P8",
  "errors": [
    { "pointer": "#/items/0/quantity", "code": "too_small", "message": "Must be at least 1" }
  ]
}
```

```typescript
// Tested — opaque cursor encode/decode + limit clamping.
// Read created_at as text (created_at::text): a JavaScript Date drops PostgreSQL microseconds, and the next page
// then repeats or skips rows created in the same millisecond.
export function encodeCursor(createdAtIso: string, id: string): string {
  return Buffer.from(JSON.stringify({ c: createdAtIso, i: id }), "utf8").toString("base64url");
}
export function decodeCursor(cursor: string): { createdAt: string; id: string } | null {
  try {
    const { c, i } = JSON.parse(Buffer.from(cursor, "base64url").toString("utf8"));
    return typeof c === "string" && typeof i === "string" ? { createdAt: c, id: i } : null;
  } catch {
    return null; // respond 400; a cursor is client input, never trusted for tenant or permission checks
  }
}
export function clampLimit(raw: number | undefined, def = 25, max = 100): number {
  if (!Number.isInteger(raw) || (raw ?? 0) < 1) return def;
  return Math.min(raw!, max);
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (one shared RFC 9457 error serializer + one cursor pagination helper + schema middleware covers the entire API surface consistently).
- **Performance & scalability**: Eliminating `OFFSET` and unnecessary `SELECT COUNT(*)` keeps p99 list latency flat (< 15 ms) whether a table holds 1,000 rows or 100,000,000 rows.
- **Testing strategy**: Test malformed/oversized inputs, extra forbidden fields (mass-assignment rejection -> `400`/`422`), RFC 9457 response headers (`application/problem+json`), deterministic tie-breaking when two rows share the exact same `created_at` timestamp, and `limit > max` clamping.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Paginating on a non-unique `created_at` column without an `id` tie-breaker (silently drops rows sharing the same millisecond!); running `SELECT COUNT(*)` on every paginated request over multi-million-row tables; allowing `?limit=999999`; returning raw stack traces or Zod internal AST dumps directly to external clients; trusting `req.body` properties without stripping/rejecting unexpected keys; encoding raw `OFFSET` inside a base64 string and calling it "cursor pagination".
- **Multi-agent guidance**: Standardize one shared `problemDetails()` helper and `cursorPage()` helper in `src/http/` so every backend agent emits identical error and pagination envelopes across all endpoints.
- **Compatible approaches**: Pair with [REST and OpenAPI 3.2](./rest-and-openapi.md), [Indexing Strategies](../data/indexing.md), and [CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: RFC 9457 error helper + Zod/Pydantic strict boundary schemas (`maxLength`/`maxItems`) + keyset cursor pagination (`limit+1`, clamped to `<= 100`) for all large/growing lists.
- **Migration path**: Basic pagination -> enforce `limit` caps + composite tie-breaker indexes + `limit+1` cursor pagination -> HMAC-signed opaque cursors when hiding internal sort metadata is needed.
- **Validation checklist**:
  - [ ] All `4xx`/`5xx` errors return RFC 9457 `application/problem+json` with `request_id` and zero leaked stack traces.
  - [ ] Every input schema enforces strict unknown-field rejection, string/array length limits, and typed parsing.
  - [ ] Every list endpoint clamps `limit` and uses indexed keyset pagination with a unique tie-breaker (`(created_at, id)`).
  - [ ] `has_more` uses `limit + 1` rather than running expensive full-table `COUNT(*)`.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://datatracker.ietf.org/doc/html/rfc9457 | IETF HTTPAPI Working Group | RFC 9457: Problem Details for HTTP APIs (July 2023) | 2026-12-21 | Canonical application/problem+json error envelope and extension members |
| https://use-the-index-luke.com/no-offset | Markus Winand | We Need Tooling for Keyset Pagination (Use The Index, Luke!) | 2026-12-21 | Performance and consistency proof for keyset/cursor pagination vs. SQL OFFSET |
| https://api-security.owasp.org/editions/2023/en/0x11-t10/ | OWASP Foundation | OWASP API Security Top 10:2023 (API3 BOPLA & API4 Resource Consumption) | 2026-12-21 | Blocking mass assignment and unbounded pagination/payload sizes |
