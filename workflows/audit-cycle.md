---
id: workflow.audit-cycle
title: Bounded Audit, Remediation & Independent Recheck Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.qa
skills:
  - skill.audit
  - skill.finding-triage
  - skill.remediation
  - skill.independent-recheck
depends_on:
  - area.core
  - role.qa
  - role.remediation
  - role.verifier
  - command.audit
  - command.fix
related:
  - skill.audit
  - skill.finding-triage
  - skill.remediation
  - skill.independent-recheck
  - role.security-auditor
  - role.visual-reviewer
  - role.code-reviewer
  - role.arbiter
  - workflow.new-project
  - workflow.first-release
  - template.finding
tags:
  - audit
  - triage
  - remediation
  - verification
  - independence
---

# Bounded Audit, Remediation & Independent Recheck Workflow

## Trigger & Scope

- **Trigger**: Pre-release verification, completion of a major milestone, security audit, UX/visual audit, or cross-domain quality review across any of the ten canonical audit domains (`architecture`, `performance`, `frontend`, `accessibility`, `UX`, `databases`, `code`, `documentation`, `functional`, `security`).
- **Expected Outcome**: Every confirmed finding is triaged with stable IDs and evidence, corrected by a distinct remediation owner, and independently revalidated until verified closed, explicitly excepted by the user, or escalated as blocked.
- **Key Control**: Repeat the bounded loop until all confirmed findings are verified resolved or explicitly blocked/excepted; enforce strict role separation (`auditor != remediator`, `verifier != fixer`) and escalate after three stagnant attempts.

## Entry Preconditions

- Exact target Git revision under review and defined audit scope/domains.
- Access to prior audit logs (e.g., `.agents/audits/security/`) so historical evidence is retained rather than overwritten.
- **Blockers**: Missing target revision or inability to inspect required artifacts without disclosing `unverified` status.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.audit` ([/audit](../commands/audit.md)) | [QA Engineer](../agents/qa.md) & Domain Auditors | Select applicable review domains by risk; run specialist inspections ([Security Auditor](../agents/security-auditor.md), [Visual Reviewer](../agents/visual-reviewer.md), [Code Reviewer](../agents/code-reviewer.md), [Architect](../agents/architect.md), [Data Engineer](../agents/data.md), [QA](../agents/qa.md)) against the exact revision, retaining prior audit records. |
| 2 | `skill.finding-triage` | [QA Engineer](../agents/qa.md) | Record every confirmed finding ([Finding Template](../templates/FINDING.md)) with stable ID, severity (`Critical`, `High`, `Medium`, `Low`; `Informational` separate), affected revision, expected behavior, and reproducible evidence. Assign distinct remediation and verification owners. |
| 3 | `skill.remediation` ([/fix](../commands/fix.md)) | [Remediation Engineer](../agents/remediation.md) | Implement minimal root-cause fixes with failing-before / passing-after reproduction tests and regression checks on focused purpose branches; mark findings `ready-for-recheck` (never self-close). |
| 4 | `skill.independent-recheck` | [Independent Verifier](../agents/verifier.md) | Independently retest the exact fixed revision, verify the original issue is resolved, probe adjacent code for regressions or new findings, and transition findings to `verified-closed`, `reopened`, or `blocked`. |
| 5 | Loop or Exit Gate | [QA Engineer](../agents/qa.md) & [Tech Lead](../agents/tech-lead.md) | Repeat Stages 3–4 for reopened items. Keep functional, visual, and security verdicts separate. Stop on zero unexcepted open findings OR escalate any finding hitting three stagnant attempts. |

## Explicit Approval Gates

- **No Silent Severity Downgrades**: Confirmed finding severities may NEVER be lowered simply to make an audit pass (see [Security Policy](../core/security-policy.md)).
- **Residual-Risk Exception**: Only the user may explicitly accept an unavoidable residual risk, recording owner, rationale, mitigation, exact revision, expiry/review trigger, and explicit approval.
- **No Unapproved Scope Cleanup**: Fixes remain tightly scoped to confirmed findings; unrelated dead-code deletions still require explicit approval.

## File Ownership & Parallelism Rules

- Auditors ([QA](../agents/qa.md), [Security Auditor](../agents/security-auditor.md), [Visual Reviewer](../agents/visual-reviewer.md), [Code Reviewer](../agents/code-reviewer.md)) and the [Independent Verifier](../agents/verifier.md) are strictly read-only on production code and own only `.agents/audits/` records.
- [Remediation Engineer](../agents/remediation.md) owns only the scoped files assigned per finding; parallel remediation tasks must obey disjoint file ownership.
- **Independence Invariant**: `auditor != remediator` (for security) and `verifier != fixer` (for all rechecks) whenever multi-agent execution is available.

## Fallback Conditions

- **Single-Session Host**: Execute audit, remediation, and recheck sequentially, explicitly disclose self-verification in the audit report, and mark independent sign-off as pending a separate session or human reviewer.
- **Missing Verification Environment**: Record uncheckable controls/defects as `unverified` or `blocked` with missing prerequisites; never promote to `verified-closed`.
- **Severity or Validity Dispute**: Route competing evidence to the [Arbiter](../agents/arbiter.md) (`skill.dispute-resolution`).

## Exit Criteria & Evidence

- Complete `.agents/audits/` trail preserving prior reports and recording exact revisions tested.
- Every finding mapped to `verified-closed`, explicitly approved `excepted` (listed separately from fixed items), or `escalated-blocked`.
- Separate functional, visual, and security verdicts ready for [First Release](./first-release.md) or milestone completion.

## Rollback & Recovery Path

- **Reopened Finding**: Return immediately to Stage 3 with the verifier's exact counterexample rather than repeating the prior patch.
- **Three Stagnant Attempts**: After three consecutive cycles without progress on one root cause, halt looping, preserve all diagnostics, rotate context/specialist/model via [Tech Lead](../agents/tech-lead.md), and escalate to the user WITHOUT closing the finding.
