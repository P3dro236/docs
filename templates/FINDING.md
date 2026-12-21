---
id: template.finding
title: Audit and Review Finding Template
kind: template
status: active
version: 0.1.0
aliases: [finding-template, audit-finding-template, defect-template]
tags: [template, finding, quality, security, audit, verification]
depends_on: []
related: [core.quality-policy, core.security-policy, core.design-policy, core.approvals]
updated: 2026-12-21
---

# Finding Template

Use this template for traceable code review, quality, UX/visual, architecture, and security findings (for example, under `.agents/audits/<domain>/`). Never downgrade severity merely to pass a release gate.

---

```markdown
# Finding <DOMAIN-NNN> — <Short Title>

- **Stable ID**: <e.g., SEC-001, QA-004, VIS-002>
- **Domain**: `security` | `quality` | `architecture` | `performance` | `frontend` | `accessibility` | `ux` | `database` | `docs` | `functional`
- **Severity**: `Critical` | `High` | `Medium` | `Low` | `Informational`
- **Affected revision**: `<git-sha>`
- **Status**: `open` | `in-remediation` | `awaiting-verification` | `reopened` | `resolved` | `accepted-exception` | `escalated`

## Expected Control or Behavior

- **Requirement / standard reference**: <acceptance criterion, OWASP ASVS / NIST SSDF control + version, WCAG criterion, or ADR>
- **Expected behavior**: <clear statement>

## Observed Evidence (Redacted)

- **Location**: `<relative-path>` (lines or component)
- **Reproduction / observation**: <sanitized steps and output; never include secrets>
- **Likelihood**: `high` | `medium` | `low`
- **Impact & affected population**: <who/what is affected and how severely>

## Remediation Record

- **Fix owner (distinct from auditor/verifier)**: `<role.remediation | engineer>`
- **Change summary**: <what changed>
- **Fix revision**: `<git-sha>`
- **Regression test / check**: <test path and outcome>

## Independent Verification

- **Independent verifier (distinct from fix owner)**: `<role.verifier | role.visual-reviewer>`
- **Verification method**: <command or live check>
- **Original issue recheck**: `pass` | `fail` | `unverified`
- **Adjacent regression check**: `pass` | `fail` | `unverified`
- **New findings opened**: <none | finding IDs>
- **Single-session disclosure (if applicable)**: <N/A | "Self-reviewed only; independent verification still required">

## Stagnation Tracking

- **Attempts without progress**: `0 / 3`
- **Escalation note**: <N/A | fresh-context / specialist / user escalation details>

## Residual Risk Exception (Only If Explicitly Accepted by User)

- **Exception owner**: <name/role>
- **Rationale**: <why finding is currently unavoidable>
- **Compensating mitigation**: <control reducing residual risk>
- **Bound revision**: `<git-sha>`
- **Expiry or review trigger**: <YYYY-MM-DD or condition>
- **User approval**: <approver + date>
```
