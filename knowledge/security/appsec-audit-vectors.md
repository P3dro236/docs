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
sources: [SRC-013, SRC-033]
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
- **Ongoing maintenance**: Reassess on demand whenever authentication, authorization, exposed network surfaces, payment flows, or sensitive data classes change. *(Detailed ASVS L1/L2/L3 verification effort estimates are deferred to Phase 2.)*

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

## Phase 2 Research Gaps

- Exact versioned control catalogs for **OWASP Top 10 (2021/latest)**, **OWASP ASVS (4.0.3 / 5.0 levels L1–L3)**, **OWASP API Security Top 10 (2023)**, **OWASP LLM Top 10**, and **NIST SSDF** require primary-source verification and concrete per-control code examples in Phase 2.
- Dedicated standalone articles for `threat-modeling` (STRIDE), `authentication`, `authorization`, `sessions`, `password-storage`, `cors`, `secrets`, `supply-chain`, and privacy regulations (`lgpd`, `gdpr`) remain uncreated in Phase 1 and queued for Phase 2 research.
