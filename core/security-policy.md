---
id: core.security-policy
title: Security and Production Readiness Policy
kind: policy
status: active
version: 0.1.0
aliases: [security-policy, production-readiness, release-gate, risk-exceptions]
tags: [core, security, asvs, ssdf, privacy, release, audit]
depends_on: [core.constitution, core.approvals, core.quality-policy]
related: [template.finding, core.git-policy, integration.ci-cd]
updated: 2026-12-21
---

# Security and Production Readiness Policy

This policy defines when defensive security reviews run, which standards guide control selection, how findings block releases, and how residual risk exceptions are recorded.

## Audit Triggers and Scope Proportionality

- **First publication to real users**: Trigger a full defensive security review before first public or external user release.
- **Subsequent reviews**: Offer reassessment on demand or after major changes to exposure, data classes, authentication, or infrastructure.
- **Connected personal applications**: Assess proportionally to actual network exposure, credentials held, and external data flows.
- **Purely local applications**: Skip the full formal audit cycle by default while maintaining routine privacy, least-privilege permissions, and credential hygiene throughout development.
- Do not perform separate standalone agent-infrastructure audits unless explicitly scoped.

## Threat Inventory and Standards Mapping

1. Inventory all system components, trust boundaries, data classifications, external integrations, and user roles.
2. Map applicable controls to verifiable evidence tied to the **exact candidate revision**.
3. Consult recognized primary baselines and record the exact consulted version plus applicable control IDs:
   - Web application verification: [OWASP ASVS](https://asvs.owasp.org/)
   - Secure development lifecycle practices: [NIST SSDF](https://csrc.nist.gov/projects/ssdf)
4. Assess privacy and data-protection obligations by relevant jurisdiction (including LGPD and GDPR where applicable). Explicitly flag legal interpretations that require qualified legal counsel.

## Core Review Domains

Inspect and gather sanitized evidence across all applicable domains in controlled, authorized environments:

- Access boundaries, authorization checks, and session management.
- Input validation, output encoding, and safe error handling.
- Secret handling, credential lifecycle, and dependency provenance.
- Build pipeline integrity, network exposure, and storage protection.
- Backup restoration verification, recovery objectives (RPO/RTO), incident response readiness, structured logging (without leaking secrets), and rollback capability.

## Severity Classification and Blocking Rule

Classify confirmed findings by likelihood, impact, and affected population:

| Severity | Definition | Release Effect |
|---|---|---|
| `Critical` | Severe, broad compromise or systemic exploitation | Blocks release by default |
| `High` | Substantial harm to confidentiality, integrity, or availability | Blocks release by default |
| `Medium` | Bounded, meaningful security or privacy harm | Blocks release by default |
| `Low` | Limited residual exposure or defense-in-depth weakness | Blocks release by default |
| `Informational` | Non-blocking observation or hygiene note | Tracked separately; does not block |

Prioritize remediation strictly from `Critical` down to `Low`. **All confirmed findings (`Critical` through `Low`) block release by default** unless explicitly excepted by the user.

## Independent Remediation and Verification

1. The security auditor records findings with stable IDs and retains prior reports and sanitized evidence under `.agents/audits/security/`.
2. A different engineer (remediation owner) implements the fix and regression tests.
3. A verifier independent from the fixer tests each correction and inspects adjacent regressions.
4. Repeat until every finding is resolved. After three stagnant attempts on one cause, escalate without closing the finding.
5. Never downgrade severity merely to pass a release gate.

## Residual Risk Exceptions and Release Readiness

- Only the user may explicitly accept an unavoidable residual risk.
- Document every exception using [templates/FINDING.md](../templates/FINDING.md) with: owner, rationale, compensating mitigation, exact revision, expiry date or review trigger, and recorded user approval.
- Report open accepted risks separately from resolved findings.
- A candidate is release-ready only with **zero unexcepted findings** and complete required evidence; missing coverage remains `pending`.
- **Release readiness grants no deployment permission**: merging to `main` and deploying still require separate explicit approvals ([approvals.md](approvals.md)).
