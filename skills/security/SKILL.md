---
id: skill.security
title: Defensive Security and Production-Readiness Audit
kind: skill
status: active
version: 0.1.0
owner: role.security-auditor
aliases: [skill-security, appsec-audit, security-readiness]
tags: [security, owasp, asvs, ssdf, privacy, audit, release-gate]
depends_on: [core.security-policy, core.approvals, role.security-auditor, template.finding]
related: [command.security, workflow.first-release, workflow.audit-cycle, skill.audit, skill.finding-triage, skill.backup-check, skill.rollback-plan, skill.release]
source_ids: [phase-0-spec, SRC-013]
updated: 2026-12-21
---

# Defensive Security and Production-Readiness Audit

## Trigger and Exclusions

- **Trigger**: Explicit `/security`, mandatory before first publication to real users (`workflow.first-release`), on-demand reassessment, or sensitive changes touching auth/authorization, payments, databases, public APIs, desktop/Electron IPC, containers/infra, or AI/LLM tool boundaries.
- **Exclusions**:
  - Purely local offline applications skip the full formal release cycle by default (retaining routine privacy, permission, and credential hygiene throughout); connected personal projects are assessed proportionally to exposure.
  - Strictly defensive and read-only: NEVER run unauthorized offensive attacks against external systems, NEVER modify production code during the audit, and NEVER embed real secrets or raw user PII in audit evidence.
  - Release readiness verdict NEVER grants deployment or `main`-merge permission.

## Read Only These Prerequisites

- [core/security-policy.md](../../core/security-policy.md)
- [core/approvals.md](../../core/approvals.md)
- [templates/FINDING.md](../../templates/FINDING.md)
- System architecture/data model, exact target Git revision, dependency manifests/lockfiles, build/infra configs, and `.agents/audits/security/` history

## Inputs and Permissions

- **Required inputs**: Target exact revision, component & trust-boundary inventory, data sensitivity classes, deployment exposure model, and jurisdiction context (e.g., LGPD/GDPR applicability).
- **Host permissions needed**: Strictly `read-only` (code, config, dependency, and authorized controlled-environment inspection; sanitized evidence only).

## Ordered Procedure and Decision Points

1. **Map attack surface and standards baseline**:
   - Inventory components, trust boundaries, user roles, external integrations, and data classes.
   - For web applications, map applicable controls to **OWASP ASVS** (`https://asvs.owasp.org/`) and lifecycle controls to **NIST SSDF** (`https://csrc.nist.gov/projects/ssdf`), recording the exact consulted standard version and applicable control IDs.
   - Identify privacy obligations by jurisdiction (LGPD, GDPR, etc.) and explicitly flag legal/regulatory interpretations requiring qualified legal counsel.
2. **Inspect five core defensive vectors** (combining [core/security-policy.md](../../core/security-policy.md) + normalized owned `SRC-013`):
   - **Authentication & Authorization**: Access boundaries on every route/endpoint/RPC/socket, Broken Access Control / IDOR / privilege escalation checks, session/JWT/cookie security, MFA/recovery hygiene, and CORS/CSRF policies.
   - **Input Validation & Injection**: SQLi/NoSQLi (verify parameterized queries), Command Injection, Path Traversal/symlink escapes, SSRF, XSS/SSTI, and unsafe deserialization.
   - **Secrets, Cryptography & Data Protection**: Zero hardcoded keys/tokens/passwords, zero secret exposure in logs/errors/client bundles, secure credential storage, safe crypto primitives, data retention/deletion hygiene, and encrypted transport/storage boundaries.
   - **Integrity, Concurrency & Critical Flows**: Race conditions, replay/idempotency protections (especially billing/state transitions), rate limiting, strict server-side validation, and fail-closed error handling.
   - **Dependencies, Build, Runtime & Operations**: Dependency provenance/known CVEs, build/CI hardening, least-privilege container/host permissions, security headers, desktop/Electron isolation (`contextIsolation`, `nodeIntegration`, IPC validation) where applicable, AI prompt-injection/tool-call validation where applicable, plus logging, incident response, backup restore ([skill.backup-check](../backup-check/SKILL.md)), and rollback ([skill.rollback-plan](../rollback-plan/SKILL.md)).
3. **Classify confirmed findings strictly on evidence**:
   - Record ONLY confirmed defects grounded in directly inspected `file:line`, config, or controlled-environment proof—never speculative guesses.
   - Assign stable IDs (`SEC-001`, ...), OWASP/ASVS/CWE reference, exploitation scenario & impact, concrete behavior-preserving remediation, and severity (`Critical`, `High`, `Medium`, `Low`, plus non-blocking `Informational`) by likelihood, impact, and affected population.
   - **All confirmed severities (`Critical` through `Low`) block release by default** per [core/security-policy.md](../../core/security-policy.md). Never downgrade severity to pass.
4. **Enforce triad remediation and risk-exception discipline**:
   - Hand findings to a distinct engineer (`role.remediation`) and require retesting by an independent verifier (`role.verifier` via [skill.independent-recheck](../independent-recheck/SKILL.md)).
   - If the user explicitly accepts an unavoidable residual risk, record owner, rationale, compensating mitigation, exact revision, expiry/review trigger, and user approval—always reporting open accepted risks separately from fixed findings.
5. **Retain history and issue release verdict**: Save sanitized report under `.agents/audits/security/` preserving prior reports. Release requires zero unexcepted findings and complete required evidence (missing checks stay `pending`).

## Fallback When Tools Are Unavailable

- **No dynamic scanner / staging environment**: Complete static code, config, and dependency audit; mark dynamic runtime checks (headers, live auth bypass tests, restore drills) explicitly as `unverified` (`pending` before public release).
- **Single-session host**: Disclose `self-audit (independent auditor & verifier sign-off pending)` explicitly.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Saved `.agents/audits/security/` report for the exact revision containing component/trust-boundary inventory, consulted OWASP ASVS / NIST SSDF versions and control IDs, sanitized findings with stable IDs, separate accepted residual-risk register (if any), and explicit release verdict (`ready` vs. `blocked` vs. `pending`).
- **Failure / stagnation behavior**: After 3 stagnant remediation attempts on one finding, preserve diagnostics and escalate without closing or downgrading the finding.

## Local State Updates

- Creates revision-tagged audit report in `.agents/audits/security/` (preserving prior reports) and updates `.agents/state.md`.

## Related Knowledge and Sources

- Policy & Workflow: [core/security-policy.md](../../core/security-policy.md), [workflows/first-release.md](../../workflows/first-release.md)
- Skills: [skill.audit](../audit/SKILL.md), [skill.finding-triage](../finding-triage/SKILL.md), [skill.backup-check](../backup-check/SKILL.md), [skill.rollback-plan](../rollback-plan/SKILL.md)
- Knowledge to load on demand: Control catalogs and threat modeling: [appsec-audit-vectors](../../knowledge/security/appsec-audit-vectors.md), [threat-modeling-and-secure-design](../../knowledge/security/threat-modeling-and-secure-design.md), [authorization-and-access-control](../../knowledge/security/authorization-and-access-control.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`SECURITY-POLICY.md`, `SKILLS-INVENTORY.md`) + normalized owned `SRC-013` (five AppSec inspection vectors, stripped of local paths).
