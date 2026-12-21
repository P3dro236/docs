---
id: knowledge.backend.rest
title: "RESTful HTTP Semantics (RFC 9110), OpenAPI 3.2 Contracts, and API Versioning"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [rest, http-api, rfc-9110, openapi, openapi-3-2, api-versioning, rfc-9745, sunset, knowledge.backend.openapi, knowledge.backend.api-versioning]
covers: [knowledge.backend.rest, knowledge.backend.openapi, knowledge.backend.api-versioning]
tags: [backend, rest, openapi, api-versioning, http, contracts]
depends_on: [core.security-policy, knowledge.security.cors, knowledge.security.authorization]
related: [knowledge.backend.pagination, knowledge.backend.rpc, knowledge.data.concurrency]
sources: ["https://datatracker.ietf.org/doc/html/rfc9110", "https://swagger.io/specification/v3.2/", "https://www.rfc-editor.org/info/rfc9745/", "https://datatracker.ietf.org/doc/html/rfc8594"]
updated: 2026-12-21
---

# RESTful HTTP Semantics (RFC 9110), OpenAPI 3.2 Contracts, and API Versioning

## Problem, Applicability, and Counterexamples

Designs predictable, cache-friendly, evolvable HTTP APIs with machine-verifiable schemas so web, mobile, and third-party integrators never suffer silent breaking changes, ambiguous status codes, or hand-written documentation drift.

**When to use**: Public partner APIs, browser/mobile backends, B2B SaaS platforms, and inter-team HTTP boundaries requiring universal tooling, HTTP caching, and long-term backward compatibility.

**When to avoid / Counterexamples**:
- Do not invent a separate remote REST microservice when a single full-stack monolith can call an internal module function or typed server action directly ([Service Topologies and BaaS](./service-topologies-and-baas.md)).
- For high-throughput internal binary service-to-service streaming or tight polyglot RPC, prefer [gRPC / ConnectRPC](./rpc-grpc-and-ipc.md).
- Do not force unnatural REST nouns onto complex atomic commands (`POST /v1/invoices/{id}:void` is cleaner and more honest than contorting a `PATCH /v1/voided-invoice-requests` resource).

## Mechanism and Worked Example

### RESTful HTTP Semantics (RFC 9110)
Honor standard HTTP method safety, idempotency, and status semantics so proxies, browsers, and retry libraries behave predictably:
| Method | Safe? | Idempotent? | Standard Use & Status Codes |
|---|---|---|---|
| `GET` / `HEAD` | Yes | Yes | Side-effect-free retrieval; supports `Cache-Control`, `ETag`, `If-None-Match` (`304 Not Modified`) |
| `POST` | No | No *(unless paired with `Idempotency-Key`)* | Create resource (`201 Created` + `Location`) or invoke non-CRUD action (`200`/`202 Accepted`) |
| `PUT` | No | Yes | Full replacement of target resource (`200`/`204`); pair with `If-Match` for optimistic concurrency (`412 Precondition Failed`) |
| `PATCH` | No | Conditional | Partial update (`application/merge-patch+json` RFC 7396 or explicit patch DTO) |
| `DELETE` | No | Yes | Remove resource (`204 No Content` or `200`); subsequent deletes return `404` or `204` consistently |

Use accurate client/server status ranges (`400`/`422` validation, `401` unauthenticated, `403` unauthorized, `404` missing or cross-tenant hidden, `409` state conflict, `429` + `Retry-After`, `503` transient overload)—never return `200 OK` wrapping `{ "error": true }`!

### OpenAPI 3.2 Specification and Contract-First Governance
**Verified baseline (Dec 2026)**: **OpenAPI Specification 3.2.0** (released September 19, 2025; schema iteration `2026-11-12`; fully backward-compatible with `3.1.x` and JSON Schema 2020-12). Notable 3.2 additions useful in modern backends:
- **Native streaming media types**: Built-in support for `text/event-stream` (SSE), `application/jsonl`, `application/json-seq`, and `multipart/mixed` using `itemSchema` to type every streamed chunk cleanly!
- **HTTP `QUERY` method & `additionalOperations`**: Models safe body-bearing search queries without abusing `POST` or overflowing URL query-string limits.
- **Hierarchical tags** (`parent`, `summary`, `kind`), **`queryString`** whole-query schema location, **`defaultMapping`** on discriminators, and updated OAuth 2.0 flows (`deviceAuthorization`, `oauth2MetadataUrl`, deprecated security schemes).

**Contract governance workflow**: Treat `openapi/v1.yaml` as a versioned CI artifact (either design-first or deterministically generated from strict Zod/Pydantic/Go route schemas and checked into Git). In CI, run **linting (`Redocly` / `Spectral`)**, **automated breaking-change diffing (`oasdiff breaking`)**, and **generated typed client/server validation** so undocumented fields or breaking removals fail before merge.

### Additive API Evolution, Versioning, and RFC 9745 Deprecation
1. **Minimize breaking versions via additive evolution**: Adding optional response fields, optional request parameters, or new endpoints is backward-compatible. Never remove, rename, change the JSON type of, or tighten validation on an existing live field in place!
2. **Coarse-grained versioning when breaking changes are unavoidable**: Default to explicit major URI prefixing (`/v1/...`, `/v2/...`)—visible in logs, caches, and browser URLs—or dated header versioning (`API-Version: 2026-12-01`) for mature Stripe-style partner platforms. Maintain at most **N and N-1** major versions simultaneously to cap maintenance overhead.
3. **Standardized lifecycle signaling**: Emit **`Deprecation`** per **RFC 9745** (Proposed Standard, March 2025; Structured Field HTTP date timestamp `@1798761600`) paired with **`Sunset`** per **RFC 8594** and a `Link: <...>; rel="deprecation"` migration-guide header so SDKs and monitoring warn integrators automatically months before retirement.

**Worked Example (unexecuted OpenAPI 3.2 snippet with streaming `itemSchema` + RFC 9745 deprecation headers):**

```yaml
# openapi/v1.yaml (unexecuted example — OpenAPI 3.2.0 with SSE itemSchema & Problem Details)
openapi: 3.2.0
info:
  title: Billing API
  version: 1.4.0
paths:
  /v1/invoices/events:
    get:
      operationId: streamInvoiceEvents
      responses:
        "200":
          description: Live invoice lifecycle events
          content:
            text/event-stream:
              itemSchema: # describes one SSE event; the payload is a JSON string inside `data`
                type: object
                required: [id, event, data]
                properties:
                  id: { type: string }
                  event: { const: invoice.updated }
                  data:
                    type: string
                    contentMediaType: application/json
                    contentSchema:
                      type: object
                      additionalProperties: false
                      required: [invoiceId, status]
                      properties:
                        invoiceId: { type: string, format: uuid }
                        status: { type: string, enum: [open, paid, void] }
        "401":
          description: Authentication required
          content:
            application/problem+json:
              schema: { $ref: "#/components/schemas/ProblemDetails" }
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (OpenAPI linting + `oasdiff` takes < 30 minutes to wire into CI and prevents entire classes of frontend/mobile breakage).
- **Performance & scalability**: Proper `ETag` + `Cache-Control` semantics allow CDNs and browsers to absorb huge read volume at near-zero origin cost.
- **Testing strategy**: Validate live HTTP responses in integration tests against the OpenAPI 3.2 schema, run `oasdiff breaking` against `origin/main` on every PR, and verify `ETag`/`If-Match` optimistic concurrency paths.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Returning `200 OK` on errors; mutating server state on `GET` requests (prefetchers/crawlers trigger unintended writes!); hand-editing OpenAPI docs divorced from code without CI conformance tests (guaranteed drift); breaking clients by turning a nullable response field into a different type or adding new required request fields on `/v1/`; creating `/v2`, `/v3`, `/v4` for minor additive changes instead of evolving `/v1` compatibly.
- **Multi-agent guidance**: Freeze `openapi/v1.yaml` in Wave 0 of a task graph ([Task Graphs and Parallelism](../collaboration/task-graph-and-parallelism.md)) so backend, frontend, and QA agents work concurrently against one verified contract.
- **Compatible approaches**: Pair with [Error Contracts, Validation, and Pagination](./error-contracts-validation-and-pagination.md), [CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md), and `knowledge.quality.contracts`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Pragmatic JSON-over-HTTP (`/v1/...`) honoring RFC 9110 status codes + auto-generated OpenAPI 3.2 spec + `oasdiff` breaking-change CI gate + additive evolution.
- **Migration path**: Code-validated HTTP routes -> checked-in OpenAPI 3.2 artifact + typed client generation -> CI breaking-change checks -> RFC 9745 `Deprecation` + RFC 8594 `Sunset` lifecycle headers when retiring v1 endpoints.
- **Validation checklist**:
  - [ ] HTTP methods respect safety/idempotency and return accurate RFC 9110 status codes (zero `200 OK` errors).
  - [ ] OpenAPI 3.1/3.2 spec is linted and diffed (`oasdiff`) against baseline on every PR.
  - [ ] Breaking changes use a new major version with RFC 9745 `Deprecation` and RFC 8594 `Sunset` headers.
  - [ ] Clients ignore unknown additive response fields cleanly (tolerant reader).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://datatracker.ietf.org/doc/html/rfc9110 | IETF HTTP Working Group | RFC 9110: HTTP Semantics (June 2022) | 2026-12-21 | Normative HTTP method safety/idempotency, status codes, conditional ETag/If-Match, and caching semantics |
| https://swagger.io/specification/v3.2/ | OpenAPI Initiative | OpenAPI Specification 3.2.0 (Sept 19, 2025; schema 2026-11-12) | 2026-12-21 | OpenAPI 3.2 streaming media types with itemSchema, QUERY method, hierarchical tags, and JSON Schema 2020-12 |
| https://www.rfc-editor.org/info/rfc9745/ | IETF HTTPAPI Working Group | RFC 9745: The Deprecation HTTP Response Header Field (March 2025) | 2026-12-21 | Standardized runtime Deprecation header using HTTP Structured Field Values (RFC 9651) |
| https://datatracker.ietf.org/doc/html/rfc8594 | IETF | RFC 8594: The Sunset HTTP Header Field | 2026-12-21 | Communicating planned endpoint retirement dates alongside Deprecation headers |
