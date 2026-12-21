---
id: command.security
title: "Command: /security"
kind: command
status: active
version: 0.1.0
owner: role.security-auditor
target_skill: skill.security
aliases:
  - "/security"
depends_on:
  - area.core
  - role.security-auditor
related:
  - skill.security
  - skill.remediation
  - skill.independent-recheck
  - role.security-architect
  - role.remediation
  - role.verifier
  - workflow.first-release
  - workflow.audit-cycle
  - template.finding
tags:
  - security
  - audit
  - owasp
  - release-gate
---

# /security

## Command & Aliases

- **Canonical Command**: `/security`
- **Aliases**: None
- **Plain-English Invocation**: "Run a defensive security audit", "Map security controls to revision evidence", or "Evaluate security release readiness."

## Primary Owner & Target Skill

- **Primary Owner**: [Security Auditor](../agents/security-auditor.md) (`role.security-auditor`)
- **Target Skill**: `skill.security`

## Preconditions & Scope Filter

- **Preconditions**: Target revision, component and exposure inventory, data classifications, and authorized controlled test environment.
- **Scope Filter**: Mandatory before first publication to real users and available on demand thereafter (see [Security Policy](../core/security-policy.md)). Assess connected personal projects by exposure. Skip the full publication cycle by default for purely local non-connected tools (unless explicitly requested), while maintaining baseline privacy, permission, and credential hygiene.

## Execution Steps

1. Announce `skill.security` and inventory components, trust boundaries, data classes, users, and external exposure for the exact revision.
2. Select applicable defensive controls—consulting OWASP ASVS (for web), NIST SSDF (for lifecycle), MASVS (for mobile), and applicable privacy frameworks (LGPD/GDPR where relevant)—and record exact consulted versions and control IDs.
3. Map every applicable control to concrete evidence across access boundaries, sessions, input/output validation, error handling, secret/key handling, data retention/deletion, dependency provenance/SBOM, build configuration, network/TLS exposure, storage, backup restoration, incident response, sanitized logging, and rollback.
4. Classify confirmed findings by likelihood, impact, and affected population (`Critical`, `High`, `Medium`, `Low`, plus separate `Informational`), recording stable IDs under `.agents/audits/security/` while retaining prior reports.
5. Enforce strict separation: route fixes to a distinct [Remediation Engineer](../agents/remediation.md) and retesting to a distinct [Independent Verifier](../agents/verifier.md). Never lower severity to pass.
6. Issue a release-readiness verdict: zero unexcepted confirmed findings and complete required control evidence (missing coverage remains `pending`; accepted residual risks reported separately with owner, rationale, mitigation, revision, expiry/trigger, and explicit user approval).

## Approval Gates

- Invoking `/security` **never grants host permissions**, authorizes offensive/external testing, or grants deployment permission (even a passing security verdict grants readiness only, never deploy authorization; see [Approvals](../core/approvals.md)).
- Legal/privacy questions requiring qualified judgment must be flagged explicitly to the user.
- Explicit residual-risk exceptions require documented user approval.

## Exit Evidence

- **Release Verdict & Outstanding Risk**: Sanitized audit report saved in `.agents/audits/security/` containing exact revision, consulted standard versions/control IDs, control evidence matrix, stable finding IDs, separate list of open accepted residual risks, and explicit release-readiness verdict.

## Fallback Behavior

- **Missing Control Evidence or Controlled Environment**: Mark affected controls `pending` or `unverified` and keep release readiness blocked.
- **Three Stagnant Remediation Cycles**: Escalate persistent security findings to the [Tech Lead](../agents/tech-lead.md) and user without closing or downgrading severity.
- **Single-Session Host**: Disclose clearly that auditor/fixer/verifier independence could not be enforced in one session and mark independent sign-off pending.
