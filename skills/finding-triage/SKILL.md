---
id: skill.finding-triage
title: Audit Finding Triage and Severity Classification
kind: skill
status: active
version: 0.1.0
owner: role.qa
aliases: [skill-finding-triage, defect-triage]
tags: [qa, triage, findings, severity, audit-loop]
depends_on: [core.quality-policy, core.security-policy, role.qa, template.finding]
related: [workflow.audit-cycle, skill.audit, skill.review, skill.security, skill.remediation, skill.independent-recheck]
source_ids: [phase-0-spec, SRC-033, SRC-034]
updated: 2026-12-21
---

# Audit Finding Triage and Severity Classification

## Trigger and Exclusions

- **Trigger**: After any code review, UX audit, security review, or multi-domain audit surfaces raw observations that must be normalized into traceable, deduplicated, evidence-backed findings (`workflow.audit-cycle`).
- **Exclusions**:
  - Do NOT downgrade a confirmed finding's severity solely to make a release or review gate pass.
  - Do NOT elevate personal style preferences into blocking defects.
  - Do NOT silently drop or merge distinct root causes without recording traceability.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/security-policy.md](../../core/security-policy.md)
- [templates/FINDING.md](../../templates/FINDING.md)
- Raw review/audit notes and exact affected Git revision

## Inputs and Permissions

- **Required inputs**: Raw findings from one or more reviewers (`code-reviewer`, `security-auditor`, `visual-reviewer`, `qa`) and the target revision hash.
- **Host permissions needed**: `read-only` to verify cited locations; `workspace-write` to record triaged findings under `.agents/audits/`.

## Ordered Procedure and Decision Points

1. **Validate evidence and eliminate speculation**: Confirm every candidate finding cites a real inspected file/line, symbol, runtime log, or contract clause. Reject or return speculative claims lacking proof.
2. **Deduplicate by root cause**: Group multiple symptoms caused by the same underlying flaw under ONE canonical finding ID while listing all affected locations so remediation fixes the cause completely.
3. **Assign stable canonical IDs and schema**: Record every confirmed item using [templates/FINDING.md](../../templates/FINDING.md) with stable ID (e.g., `FND-001`, `SEC-001`, `UX-001`), domain, affected revision, observed vs. expected behavior, sanitized evidence, and concrete acceptance criteria for closure.
4. **Classify severity consistently**:
   - **`Critical`**: Broad severe compromise, data loss/corruption, or critical production outage.
   - **`High`**: Substantial functional/security harm, broken contract/boundary, or major UX/a11y task blocker.
   - **`Medium`**: Bounded meaningful quality, maintainability, edge-state, or security risk.
   - **`Low`**: Limited risk or bounded minor objective defect.
   - **`Informational`**: Non-blocking observation, unrelated debt note, or stylistic suggestion.
   - Tag blocking status per active gate (first-publication/security audits block on all confirmed `Critical`–`Low` unless explicitly risk-accepted; routine iteration blocks on `Critical`/`High`).
5. **Assign non-conflicting owners**: Route each actionable finding to a `role.remediation` or specialist fixer distinct from the auditor, and designate an independent `role.verifier` distinct from the fixer. Prioritize execution strictly `Critical -> High -> Medium -> Low`.

## Fallback When Tools Are Unavailable

- **No issue tracker integration**: Maintain the canonical findings ledger in Markdown under `.agents/audits/` with explicit status transitions (`open -> in-remediation -> ready-for-recheck -> verified-closed | reopened | risk-accepted | blocked`).

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Deduplicated, stable-ID findings register tied to exact revision with verified locations, justified severities, separate informational list, and assigned fixer/verifier ownership.
- **Failure / stagnation behavior**: If two reviewers dispute a finding's validity or severity, invoke [skill.dispute-resolution](../dispute-resolution/SKILL.md) (`role.arbiter`) rather than letting triage stall.

## Local State Updates

- Writes/updates canonical findings ledger under `.agents/audits/` and summary counts in `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Templates: [core/quality-policy.md](../../core/quality-policy.md), [core/security-policy.md](../../core/security-policy.md), [templates/FINDING.md](../../templates/FINDING.md)
- Skills: [skill.audit](../audit/SKILL.md), [skill.remediation](../remediation/SKILL.md), [skill.independent-recheck](../independent-recheck/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SECURITY-POLICY.md`, `SKILLS-INVENTORY.md`) + owned `SRC-033`, `SRC-034` severity separation criteria.
