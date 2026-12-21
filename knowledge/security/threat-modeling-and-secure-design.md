---
id: knowledge.security.threat-modeling
title: "Threat Modeling, Secure Design, Trust Boundaries, Safe Defaults, and Risk Management"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [threat-modeling, stride, secure-design, trust-boundaries, fail-closed, risk-management, knowledge.security.secure-design, knowledge.security.trust-boundaries, knowledge.security.defaults, knowledge.security.risk]
covers: [knowledge.security.threat-modeling, knowledge.security.secure-design, knowledge.security.trust-boundaries, knowledge.security.defaults, knowledge.security.risk]
tags: [security, threat-modeling, secure-design, trust-boundaries, defaults, risk]
depends_on: [core.security-policy]
related: [knowledge.security.owasp-top-10, knowledge.security.supply-chain]
sources: ["https://owasp.org/www-community/Threat_Modeling_Process", "https://shostack.org/books/threat-modeling-book", "https://www.cisa.gov/securebydesign", "https://csrc.nist.gov/pubs/sp/800/30/r1/final"]
updated: 2026-12-21
---

# Threat Modeling, Secure Design, Trust Boundaries, Safe Defaults, and Risk Management

## Problem, Applicability, and Counterexamples

Eliminates architectural security flaws (broken trust assumptions, unsafe defaults, missing isolation, excessive agency) during design—before code is written—when fixes cost a fraction of post-incident remediation.

**When to use**: Every new architecture, auth/billing/multi-tenant feature, external webhook/API integration, AI tool surface, or major infrastructure change.

**When to avoid / Counterexamples**:
- Do not hold a formal multi-hour threat-modeling ceremony for cosmetic UI copy edits or internal refactors introducing zero new trust boundaries or data flows.

## Mechanism and Worked Example

### Threat Modeling (Four Questions & STRIDE)
Use Adam Shostack's four questions: (1) What are we working on? (2) What can go wrong? (3) What are we going to do about it? (4) Did we do a good job? Inspect every boundary crossing systematically with **STRIDE**: **S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**enial of Service, **E**levation of Privilege.

### Secure-by-Design Structural Controls
Aligned with CISA *Secure by Design*, eliminate entire vulnerability classes structurally rather than relying on individual vigilance: adopt memory-safe runtimes, parameterized queries, type-safe auto-escaping templates, centralized policy gates, and narrow least-privilege scopes. Minimize attack surface by disabling unused routes, admin consoles, and debug endpoints.

### Trust Boundaries and Data-Flow Diagrams
Sketch a concise Data-Flow Diagram (DFD) marking external entities, processes, stores, flows, and **trust boundaries** (Internet -> Edge Proxy, Browser -> API, Tenant A -> Tenant B, App -> External Webhook, Untrusted LLM Context -> Tool Executor). Every arrow crossing a trust boundary requires authentication, authorization, schema validation, rate limiting, and audit logging.

### Secure Defaults and Fail-Closed Behavior
Ship the safest configuration out of the box (TLS on, deny-by-default authz, exact CORS, redacted production errors, minimal token scopes). When any security check encounters an unexpected error (policy store timeout, malformed signature, unreachable KMS), **fail closed** (deny the request) rather than failing open.

### Security Risk Assessment and Treatment
Per **NIST SP 800-30 Rev. 1**, prioritize risks by contextual **impact × likelihood** (internet exposure, asset sensitivity, blast radius, compensating controls) rather than raw CVSS score alone. Record one explicit treatment per material risk in an ADR/risk register: **Mitigate**, **Avoid** (remove risky capability), **Transfer**, or **Accept** (time-boxed with named owner and revisit date).

**Worked Example (unexecuted lightweight STRIDE threat table for an RFC):**

```markdown
<!-- Unexecuted threat-model table for an AI-assisted billing/webhook service -->
| Trust Boundary | STRIDE | Concrete Threat | Structural Control | Verification |
|---|---|---|---|---|
| Public Internet -> `/webhooks/billing` | Spoofing / Tampering | Forged payment event | Constant-time HMAC-SHA256 + 5m timestamp guard | Reject bad/stale sig in integration test |
| Webhook Worker -> Ledger DB | DoS / Replay | Duplicate delivery double-credits | `UNIQUE(provider, event_id)` idempotency constraint | Concurrent duplicate POST test |
| Retrieved Doc -> AI Tool Executor | Elevation of Privilege | Indirect prompt injection triggers refund | Tool allowlist + mandatory human approval gate | Red-team injection eval case |
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (30–60 min structured design review stored in Git alongside the RFC/ADR).
- **Maintenance impact**: Revisit the DFD and threat table whenever adding a new external dependency, data store, authentication mechanism, or privileged tool.
- **Testing strategy**: Convert every "Mitigate" row into a concrete automated security test or CI scanner gate.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Producing a static compliance PDF nobody updates; cataloging exotic zero-days while missing broken tenant checks; failing open when Redis/auth-service times out; accepting high risks informally in chat without an owner or expiry date.
- **Multi-agent guidance**: Invoke `role.security-architect` during planning (`command.architect` / `command.plan`) to emit a compact trust-boundary table *before* implementation agents start writing code.
- **Compatible approaches**: Embed directly in `knowledge.product.adr` / `knowledge.product.rfc` and verify against [AppSec Audit Vectors](./appsec-audit-vectors.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: A 10-line "Trust Boundaries, Top 5 Abuse Cases, and Fail-Closed Behavior" block inside every design plan or RFC.
- **Migration path**: RFC abuse-case checklist -> lightweight STRIDE DFDs on P1 features -> continuous threat-model updates linked to CI security tests.
- **Validation checklist**:
  - [ ] Every trust boundary is documented with explicit authn/authz/validation/rate-limit controls.
  - [ ] Security controls fail closed on dependency timeout or parse error.
  - [ ] Every material risk has a documented treatment and automated verification.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://owasp.org/www-community/Threat_Modeling_Process | OWASP Foundation | OWASP Threat Modeling Process (marked Historical by OWASP) | 2026-12-21 | DFD decomposition, trust boundaries, and STRIDE threat identification |
| https://shostack.org/books/threat-modeling-book | Adam Shostack | Threat Modeling: Designing for Security (Wiley, 2014) | 2026-12-21 | Four-question framework and pragmatic STRIDE methodology |
| https://www.cisa.gov/securebydesign | CISA & International Partners | Secure by Design Principles (2023–2025) | 2026-12-21 | Secure defaults and eliminating vulnerability classes structurally |
| https://csrc.nist.gov/pubs/sp/800/30/r1/final | NIST | NIST SP 800-30 Rev. 1: Guide for Conducting Risk Assessments | 2026-12-21 | Contextual likelihood/impact risk scoring and treatment model |
