---
id: knowledge.security.owasp-top-10
title: "Application Security Audit Vectors: OWASP Top 10, ASVS Alignment, and API Security"
kind: knowledge
domain: security
status: partial
version: 0.1.0
covers:
  - knowledge.security.owasp-top-10
  - knowledge.security.asvs
  - knowledge.security.api-security
aliases:
  - owasp-top-10
  - asvs
  - api-security
  - appsec-vectors
  - knowledge.security.asvs
  - knowledge.security.api-security
tags: [knowledge, security, appsec, owasp, asvs, api-security, authorization, injection, secrets]
depends_on: [core.constitution, core.security-policy, core.quality-policy]
related:
  - area.knowledge
  - knowledge.quality.code-review
  - knowledge.engineering.kiss
  - template.finding
sources: [SRC-013, SRC-033, "https://top10.owasp.org/2025/", "https://asvs.owasp.org/", "https://api-security.owasp.org/editions/2023/en/0x11-t10/", "https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/", "https://csrc.nist.gov/pubs/sp/800/218/a/final"]
provenance: "Normalized from user-owned local security auditor role standard SRC-013 and security pillar checklist SRC-033; harmonized with core.security-policy first-publication blocking rules."
updated: 2026-12-21
---

# Application Security Audit Vectors: OWASP Top 10, ASVS Alignment, and API Security

This canonical reference captures the defensive application security inspection vectors and evidence requirements used during read-only security reviews of web applications, APIs, desktop runtimes, containers, and LLM-integrated systems.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Provides a structured, non-speculative defensive checklist for identifying high-impact vulnerabilities—broken access control, injection, credential leakage, concurrency/integrity defects, and runtime boundary misconfigurations—before external release.
- **When it applies**:
  - Mandatory before first publication of any application to real or external users ([core/security-policy.md](../../core/security-policy.md)).
  - On-demand sensitive reviews touching authentication, authorization, payments, persistence, public APIs, desktop/Electron IPC, container infrastructure, or LLM/tool integrations.
- **Counterexamples (when NOT to run full formal audit ceremony)**:
  - Purely local, single-user offline utilities skip the full formal pre-production audit cycle by default, while still maintaining baseline credential hygiene, input validation, and least-privilege defaults ([core/security-policy.md](../../core/security-policy.md)).
  - Never perform unapproved offensive testing, exploit live third-party infrastructure, or log speculative findings unsupported by directly inspected code or runtime evidence.

## Mechanism and Worked Example

### OWASP Top 10 Inspection Vectors

Inspect directly in code and configuration across five mandatory defensive vectors:

1. **Authentication and Authorization (Broken Access Control, IDOR, Privilege Escalation)**:
   - Verify authentication and explicit authorization checks on every route, endpoint, WebSocket/RPC handler, and resource operation.
   - Inspect session lifecycle, JWT/cookie flags, CORS origins/credentials, and object-level ownership checks to prevent Insecure Direct Object Reference (IDOR) and horizontal or vertical privilege escalation.
2. **Input Validation and Injection Prevention**:
   - Validate all external inputs (HTTP payloads, query/path parameters, CLI arguments, uploaded files, environment variables) for type, format, and bounds at the entry boundary.
   - Verify defenses against SQL Injection (parameterized queries/bindings only), NoSQL Injection, Command Injection, Path Traversal, Server-Side Request Forgery (SSRF), Cross-Site Scripting (XSS via escaping/sanitization), Server-Side Template Injection (SSTI), and unsafe deserialization.
3. **Secrets Management and Cryptography**:
   - Detect hardcoded keys, tokens, passwords, or private keys in source code, versioned config files, logs, error responses, or frontend bundles.
   - Verify secure credential storage and established cryptographic libraries/algorithms rather than custom cryptographic primitives.
4. **Integrity, Concurrency, and Critical Workflows**:
   - Inspect race conditions, replay attacks, idempotency enforcement (especially in financial, billing, or quota-consuming flows), rate limiting, and server-side validation of business invariants (never trusting client-submitted prices, roles, or states).
5. **Dependencies, Infrastructure, and Runtime Boundaries**:
   - Verify container configuration, least-privilege runtime permissions, and HTTP security headers.
   - For Electron/desktop applications, inspect `contextIsolation`, `nodeIntegration`, and IPC boundary validation.
   - For AI/LLM-integrated workflows, inspect prompt-injection exposure and strict validation/authorization of model-invoked tool calls.

### OWASP ASVS Control Alignment

Per [core/security-policy.md](../../core/security-policy.md), defensive reviews tie applicable controls to verifiable evidence on the **exact candidate revision**:

- Inventory components, trust boundaries, data classifications, external integrations, and user roles before auditing.
- Map each confirmed finding to an objective **OWASP / CWE** classification, exact inspected `file:line-or-symbol` evidence, concrete exploitation scenario and impact, and behavior-preserving remediation ([templates/FINDING.md](../../templates/FINDING.md)).
- Record the exact consulted version of [OWASP ASVS](https://asvs.owasp.org/) and applicable control IDs during formal first-publication audits.

### API Security Boundaries

For HTTP, GraphQL, RPC, and webhook APIs, verify every exposed endpoint enforces:

- Explicit schema validation on `body`, `params`, `query`, and headers before touching domain services.
- Object-level and function-level authorization (verifying the authenticated principal owns or is authorized for the requested resource ID).
- Safe error responses that never leak internal stack traces, SQL errors, or secret material.
- Rate limiting and idempotency keys on state-mutating or cost-bearing endpoints.

**Worked Example (Evidence-Backed Security Finding Record):**

```markdown
- **Severity**: High
- **Classification**: OWASP Broken Access Control / CWE-639 (Authorization Bypass Through User-Controlled Key)
- **Evidence**: `src/modules/invoices/invoices.routes.ts:42` (`GET /api/invoices/:id`) fetches the invoice by `req.params.id` without verifying `invoice.accountId === req.user.accountId`.
- **Exploitation Scenario & Impact**: Any authenticated user can enumerate invoice IDs and read another tenant's billing records.
- **Concrete Remediation**: Scope the repository lookup by both `invoiceId` and `req.user.accountId` (or verify ownership explicitly before serializing), returning `404` or `403` consistently without leaking record existence, and add a cross-tenant integration regression test.
```

### Independent Remediation and Blocking Gate

Harmonizing local audit practice with [core/security-policy.md](../../core/security-policy.md):

- The security auditor operates strictly **read-only** and records only directly confirmed findings (never speculative claims).
- Remediation is performed by a different engineer with regression tests, and an independent verifier revalidates each fix and adjacent regressions.
- During **first publication to real users**, **all confirmed findings (`Critical` through `Low`) block release by default** unless the user explicitly records a time-bound residual risk exception ([core/security-policy.md](../../core/security-policy.md#residual-risk-exceptions-and-release-readiness)).
- During routine non-release reviews, `Critical` and `High` findings block approval immediately while `Medium` and `Low` findings are tracked for resolution or explicit disposition. Never downgrade severity merely to clear a gate.

## Implementation Cost and Maintenance

- **Initial setup cost**: Low for baseline checklist inspection during code review; moderate for full pre-production threat inventory, ASVS mapping, and independent remediation-verification cycles.
- **Ongoing maintenance**: Reassess on demand whenever authentication, authorization, exposed network surfaces, payment flows, or sensitive data classes change.

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Approving a security review because functional unit tests pass without inspecting authorization boundaries or edge validation.
  - Logging raw secrets, session tokens, or exploit payloads inside finding reports or `.agents/` artifacts (always redact sensitive values).
  - Allowing the same author to audit and self-sign a pre-production security gate.
  - Relying solely on frontend validation for access control, pricing, or state transitions.
- **Compatible complementary approaches**:
  - Four-pillar independent code review ([../quality/code-review.md](../quality/code-review.md)).
  - Edge validation and parameterized persistence ([../architecture/pragmatic-architecture-and-boundaries.md](../architecture/pragmatic-architecture-and-boundaries.md)).
  - Regression and integration testing ([../quality/regression-and-characterization-testing.md](../quality/regression-and-characterization-testing.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: For early prototypes or local-only tools, enforce baseline secure-coding hygiene (parameterized queries, edge validation, escaped output, zero committed secrets) during normal code reviews.
- **Migration path**: Before onboarding real users or exposing public endpoints, escalate to a full threat inventory, formal OWASP ASVS / NIST SSDF control mapping, and an independent auditor -> remediation -> verifier cycle.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standard `SRC-013` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Five mandatory AppSec inspection vectors and evidence-backed audit finding structure |
| Owned checklist `SRC-033` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Security pillar checks: input validation, secrets, errors, SQLi, XSS, auth/authz |
| [core/security-policy.md](../../core/security-policy.md) | `0.1.0` | 2026-12-21 | First-publication blocking rule (`Critical`–`Low`), residual risk exceptions, OWASP ASVS & NIST SSDF pointers |

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://top10.owasp.org/2025/ | OWASP Foundation | OWASP Top 10:2025 | 2026-12-21 | Current web application security risk categories (A01:2025 Broken Access Control) |
| https://asvs.owasp.org/ | OWASP Foundation | OWASP ASVS 5.0.0 (released May 30, 2025) | 2026-12-21 | Technical web application security verification requirements across L1-L3 |
| https://api-security.owasp.org/editions/2023/en/0x11-t10/ | OWASP Foundation | OWASP API Security Top 10:2023 | 2026-12-21 | BOLA, BOPLA, resource limits, BFLA, and SSRF API risk catalog |
| https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/ | OWASP GenAI Security Project | OWASP Top 10 for LLM Applications 2025 (Nov 17, 2024; 2026 initiative active) | 2026-12-21 | LLM and agentic AI application risk catalog |
| https://csrc.nist.gov/pubs/sp/800/218/a/final | NIST | NIST SP 800-218 v1.1 & SP 800-218A (Final, July 26, 2024) | 2026-12-21 | Secure Software Development Framework and Generative AI Community Profile |

## Extended Guidance

### Versioned Primary Control Catalogs (Verified 2026-12-21)

| Standard | Verified Version / Release | Primary Role in Engineering Audits |
|---|---|---|
| **OWASP Top 10** | **OWASP Top 10:2025** (`top10.owasp.org/2025/`) | Web risk awareness baseline (`A01:2025` Broken Access Control remains #1); always cite explicit versioned IDs |
| **OWASP ASVS** | **ASVS 5.0.0** (released May 30, 2025; supersedes 4.0.3) | Concrete engineering verification standard across **L1** (baseline), **L2** (default for sensitive/multi-tenant production apps), and **L3** (high-assurance/critical systems) |
| **OWASP API Security Top 10** | **2023 Edition** (`api-security.owasp.org/editions/2023/`) | API-specific vectors: `API1:2023` BOLA/IDOR, `API3:2023` BOPLA/mass assignment, `API4:2023` Unrestricted Resource Consumption, `API5:2023` BFLA, `API7:2023` SSRF |
| **OWASP LLM Top 10** | **2025 Edition** (Nov 17, 2024; 2026 revision active) | Prompt injection (`LLM01`), sensitive info disclosure (`LLM02`), supply chain (`LLM03`), improper output handling (`LLM05`), excessive agency (`LLM06`), unbounded consumption (`LLM10`) |
| **NIST SSDF** | **SP 800-218 v1.1** + **SP 800-218A** (Final, July 26, 2024) | SDLC security practices (`PO`, `PS`, `PW`, `RV`) including Generative AI / foundation model profile |

### Practical Implementation: Negative Tests That Check State

A handler can return `403` after it has already changed the record or called an external service. Compare the stored state and the outgoing requests before and after each rejected call.

| Risk (API Top 10:2023) | ASVS 5.0.0 requirement (level) | What the test proves |
|---|---|---|
| API1 Object authorization | 8.2.2 (L1), 8.4.1 (L2) | Another tenant's invoice cannot be read or changed |
| API2 Authentication | 9.1.1 (L1), 9.1.2 (L1), 9.2.1 (L1), 9.2.3 (L2) | Altered signature, `alg: none`, expired token and wrong audience are all refused |
| API3 Property authorization | 8.2.3 (L2), 15.3.3 (L2) | Sending `role` changes nothing, including the allowed fields in the same request |
| API4 Resource consumption | 2.4.1 (L2) | Requests above the quota create no jobs |
| API5 Function authorization | 8.2.1 (L1), 8.3.1 (L1) | A standard user cannot create a refund |
| API7 Server-side request forgery | 1.3.6 (L2), 13.2.4 (L2), 15.3.2 (L2) | Internal addresses, and redirects to them, receive no request |

```typescript
import { expect, test } from "vitest";
// The harness starts the API with synthetic tenants. snapshot() returns all stored records
// plus the number of requests received by a loopback server that stands for an internal host.
import { api, snapshot, tokens, urls, QUOTA } from "./harness";

async function expectRejected(status: number, method: string, path: string, token: string, body?: unknown) {
  const before = await snapshot();
  const res = await api(method, path, token, body);
  expect(res.status).toBe(status);
  expect(await snapshot()).toEqual(before);
}

test("positive control: valid requests succeed and change state", async () => {
  expect((await api("GET", "/invoices/a-1", tokens.tenantA)).status).toBe(200);
  const before = await snapshot();
  expect((await api("PATCH", "/users/me", tokens.tenantA, { displayName: "New" })).status).toBe(200);
  expect(await snapshot()).not.toEqual(before);
});

test.each([
  ["cross-tenant read", 404, "GET", "/invoices/a-1", tokens.tenantB, undefined],
  ["cross-tenant write", 404, "PATCH", "/invoices/a-1", tokens.tenantB, { status: "void" }],
  ["privileged field", 400, "PATCH", "/users/me", tokens.tenantA, { displayName: "X", role: "admin" }],
  ["admin function", 403, "POST", "/admin/refunds", tokens.tenantA, { invoiceId: "a-1" }],
  ["altered signature", 401, "PATCH", "/users/me", tokens.altered, { displayName: "X" }],
  ["alg none", 401, "PATCH", "/users/me", tokens.algNone, { displayName: "X" }],
  ["expired", 401, "PATCH", "/users/me", tokens.expired, { displayName: "X" }],
  ["wrong audience", 401, "PATCH", "/users/me", tokens.wrongAudience, { displayName: "X" }],
  ["internal address", 422, "POST", "/webhooks", tokens.tenantA, { url: urls.internal }],
  ["redirect to internal address", 422, "POST", "/webhooks", tokens.tenantA, { url: urls.redirectToInternal }],
])("rejects %s and leaves state unchanged", async (_name, status, method, path, token, body) => {
  await expectRejected(status, method, path, token, body);
});

test("requests above the quota create no jobs", async () => {
  for (let i = 0; i < QUOTA; i++) expect((await api("POST", "/exports", tokens.tenantA)).status).toBe(202);
  await expectRejected(429, "POST", "/exports", tokens.tenantA);
});
```

This suite was run against a small synthetic API. It passes with the controls in place, and each of eleven deliberate defects makes it fail, including "return 403 but write anyway" and "follow redirects". Repeat that exercise in your service: remove one control at a time and confirm that a test notices.

These tests are regression checks, not an ASVS audit. An audit needs a verdict and evidence for every requirement at the target level, including the ones only a design or configuration review can answer.

### Companion References, Multi-Agent Guidance, and Validation Checklist

- **Companion security articles**: See [Authorization and Access Control](./authorization-and-access-control.md), [Threat Modeling and Secure Design](./threat-modeling-and-secure-design.md), and [Supply Chain, SBOM, and NIST SSDF](./supply-chain-sbom-and-ssdf.md).
- **Multi-agent guidance**: Run `role.security-auditor` independently from the implementing agent; require exact `file:line`, violated ASVS 5.0.0 / API Top 10 control ID, and a reproducible verification scenario for every blocking finding.
- **Validation checklist**:
  - [ ] Target ASVS 5.0.0 verification level (L1/L2/L3) is documented for the service.
  - [ ] Every API endpoint has automated negative tests for BOLA, BFLA, and BOPLA.
  - [ ] Revisit trigger: check OWASP Top 10, ASVS 5.x, API Security, and LLM Top 10 releases annually.

