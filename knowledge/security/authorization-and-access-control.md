---
id: knowledge.security.authorization
title: "Authorization, RBAC, ABAC, Least Privilege, and Business-Rule Security"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [authz, access-control, rbac, abac, rebac, bola, idor, least-privilege, business-rules, knowledge.security.rbac, knowledge.security.abac, knowledge.security.least-privilege, knowledge.security.business-rules]
covers: [knowledge.security.authorization, knowledge.security.rbac, knowledge.security.abac, knowledge.security.least-privilege, knowledge.security.business-rules]
tags: [security, authorization, rbac, abac, least-privilege, business-rules]
depends_on: [core.security-policy, knowledge.security.authentication]
related: [knowledge.security.owasp-top-10, knowledge.security.sessions]
sources: ["https://top10.owasp.org/2025/", "https://api-security.owasp.org/editions/2023/en/0x11-t10/", "https://csrc.nist.gov/pubs/sp/800/162/upd2/final", "https://asvs.owasp.org/"]
updated: 2026-12-21
---

# Authorization, RBAC, ABAC, Least Privilege, and Business-Rule Security

## Problem, Applicability, and Counterexamples

Prevents authenticated or anonymous callers from accessing other tenants' objects, invoking unauthorized actions, tampering with restricted fields, or exploiting business-logic flaws (OWASP `A01:2025`, `API1:2023` BOLA, `API3:2023` BOPLA, `API5:2023` BFLA, `API6:2023`).

**When to use**: Every multi-user, multi-tenant, or privileged HTTP handler, GraphQL resolver, WebSocket channel, background worker, and database repository.

**When to avoid / Counterexamples**:
- Do not introduce an external policy engine (OPA, Cedar, Zanzibar/SpiceDB) for a single-service app with 3–5 roles where a centralized in-process policy module expresses every check cleanly.
- Never treat frontend UI button/route hiding as authorization—client UI is untrusted.

## Mechanism and Worked Example

### Centralized Authorization Architecture (PDP / PEP)
Route every privileged entry point through a Policy Enforcement Point (PEP) delegating to a centralized, unit-testable Policy Decision Point (PDP) that enforces three distinct boundaries:
1. **Function-level (`BFLA`)**: Does `actor` hold permission for `billing:refund`?
2. **Object-level (`BOLA/IDOR`)**: Does `actor` have access to *this exact record* (`invoice.tenantId === actor.tenantId`)?
3. **Property-level (`BOPLA`)**: Explicit per-role allowlists for readable response fields and writable input fields (blocks mass assignment of `role`, `tenantId`, `planTier`, `isVerified`).

### Role-Based Access Control (RBAC)
Map `User -> Role -> Atomic Permissions` (`invoice:read`, `invoice:void`). Check *permissions* in application code—never hardcode role names (`if (user.role === 'admin')`)—so custom roles never require rewriting handler branches.

### Attribute-Based Access Control (ABAC) and ReBAC
Add **ABAC** (NIST SP 800-162) when authorization depends on subject, resource, or environment attributes (`resource.tenantId === actor.tenantId`, `resource.status === 'draft'`, region, ownership). Adopt **ReBAC** (relationship graph evaluation) only when deeply nested sharing trees (folders/orgs/teams) outgrow relational joins. Layer **PostgreSQL Row-Level Security (RLS)** on multi-tenant tables as defense in depth.

### Principle of Least Privilege and Default Deny
Every authorization policy starts from **deny-by-default**. Grant API tokens, CI OIDC roles, cloud IAM policies, and database users (separate app runtime user from DDL migration user) the narrowest scope and shortest lifetime required.

### Domain Business-Rule Invariants and Anti-Abuse
Valid permissions cannot stop workflow abuse: negative order quantities, coupon replay, skipping payment steps, or concurrent double-withdrawals. Enforce legal transitions via explicit state machines (`knowledge.architecture.state-machines`), server-side price computation, database `CHECK` constraints (`CHECK (balance_cents >= 0)`), and transactional locks / idempotency keys (`knowledge.data.transactions`, `knowledge.data.idempotency`).

### Objective Decision Criteria & Worked Example
- **RBAC only**: Coarse global roles with zero per-record ownership variations.
- **RBAC + ABAC predicates (default for most SaaS)**: Atomic permissions + tenant/owner/state predicates in one `src/policies/` module + mandatory `tenant_id` repository scoping.
- **OPA / Cedar / ReBAC**: Polyglot multi-service platforms needing unified auditable policies or nested sharing graphs.

```typescript
// Tested: centralized default-deny RBAC + ABAC + business-rule policy
export type Action = "invoice:read" | "invoice:void";
export interface Actor { id: string; tenantId: string; permissions: ReadonlySet<string>; }
export interface Invoice { id: string; tenantId: string; ownerId: string; status: "open" | "paid" | "void"; }

export function authorizeInvoice(actor: Actor, action: Action, inv: Invoice): boolean {
  if (actor.tenantId !== inv.tenantId) return false; // Tenant isolation invariant
  if (!actor.permissions.has(action)) return false;  // Permission-based RBAC
  if (action === "invoice:void" && inv.status !== "open") return false; // Business invariant: only open invoices
  return true;
}
```

The policy reads a copy of the record, so a payment can land between the check and the write. Repeat the condition in the statement that changes the row:

```sql
UPDATE invoices SET status = 'void'
WHERE id = $1 AND tenant_id = $2 AND status = 'open'
RETURNING id; -- no row: respond 404 if the caller cannot see it, 409 if its state changed
```

Return `404` for another tenant's record so that its existence does not leak, `403` when the caller can see it but lacks the permission, and `409` when only the state forbids the action. A single boolean cannot express that difference; return a reason when the API needs it, and log every denial.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for centralized in-process policy modules + tenant-scoped repositories; Medium–High for external policy engines and ReBAC graph synchronization.
- **Performance & scalability**: In-process RBAC+ABAC checks execute in nanoseconds; always include `WHERE tenant_id = $1` in indexed SQL predicates so queries scale cleanly and cannot leak cross-tenant existence or counts.
- **Testing strategy**: Maintain an automated negative authorization test matrix verifying unauthenticated rejection, wrong-role rejection, cross-tenant IDOR rejection, illegal workflow transitions, and rejected mass-assignment fields on every endpoint.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Checking authentication without object ownership; trusting `tenantId` from request query/body instead of verified server session claims; role explosion (creating dozens of bespoke roles instead of ABAC predicates); omitting authz checks on GraphQL nested resolvers, WebSocket subscriptions, or background export jobs.
- **Multi-agent guidance**: Require every agent adding an endpoint/resolver to register its policy predicate in `src/policies/` and add at least one cross-tenant negative test; `role.security-auditor` blocks any route without an explicit policy check.
- **Compatible approaches**: Pair with [Sessions and OAuth 2.0](./sessions-and-oauth.md) and [AppSec Audit Vectors](./appsec-audit-vectors.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Centralized permission-based RBAC + mandatory `tenant_id` parameter in every repository query + strict DTO allowlists.
- **Migration path**: Centralized RBAC -> add ABAC object predicates -> add PostgreSQL RLS defense-in-depth -> externalize to OPA/Cedar or ReBAC only when multi-service policy consistency justifies it.
- **Validation checklist**:
  - [ ] Every endpoint/resolver invokes centralized default-deny authorization.
  - [ ] Tenant and actor identity come exclusively from verified server session/token state.
  - [ ] Write DTOs allowlist permitted fields explicitly (zero raw request body spreading).
  - [ ] Automated negative BOLA/BFLA/BOPLA tests pass in CI.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://top10.owasp.org/2025/ | OWASP Foundation | OWASP Top 10:2025 (A01 Broken Access Control) | 2026-12-21 | Broken Access Control as primary web security risk and default-deny requirement |
| https://api-security.owasp.org/editions/2023/en/0x11-t10/ | OWASP Foundation | OWASP API Security Top 10:2023 (API1, API3, API5, API6) | 2026-12-21 | BOLA, BOPLA, BFLA, and sensitive business-flow abuse |
| https://csrc.nist.gov/pubs/sp/800/162/upd2/final | NIST | NIST SP 800-162: Guide to Attribute Based Access Control (ABAC) | 2026-12-21 | Formal ABAC model and PDP/PEP architectural separation |
| https://asvs.owasp.org/ | OWASP Foundation | OWASP ASVS 5.0.0 (May 30, 2025) | 2026-12-21 | Access control verification standards across function, object, and property layers |
