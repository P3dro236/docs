---
id: skill.audit
title: Risk-Based Multi-Domain Quality Audit
kind: skill
status: active
version: 0.1.0
owner: role.qa
aliases: [skill-audit, multi-domain-audit]
tags: [audit, qa, quality-gate, risk, verification]
depends_on: [core.quality-policy, core.security-policy, core.design-policy, role.qa, skill.finding-triage]
related: [command.audit, workflow.audit-cycle, workflow.new-project, workflow.first-release, skill.review, skill.security, skill.ux-audit, skill.remediation, skill.independent-recheck]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Risk-Based Multi-Domain Quality Audit

## Trigger and Exclusions

- **Trigger**: Explicit `/audit`, pre-release readiness verification (`workflow.first-release`, `workflow.new-project`), or structured cross-domain inspection (`workflow.audit-cycle`) across code, architecture, UX, accessibility, performance, databases, docs, requirements, or security.
- **Exclusions**:
  - Do NOT blindly run irrelevant domains (for example, database migration audits on a static stateless CLI); select applicable domains by actual project risk and document skips with brief reasons.
  - Do NOT allow the same actor to audit, fix, and independently verify the final release gate when multi-agent roles are available.
  - Do NOT treat a green audit verdict as deployment authorization.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/security-policy.md](../../core/security-policy.md)
- [core/design-policy.md](../../core/design-policy.md)
- [workflows/audit-cycle.md](../../workflows/audit-cycle.md)
- Approved requirements/acceptance criteria, exact target Git revision, and `.agents/state.md`

## Inputs and Permissions

- **Required inputs**: Target repository revision, project exposure profile (local-only, connected personal, public/production), and requested or risk-selected audit domains.
- **Host permissions needed**: Strictly `read-only` for audit inspection and evidence collection (plus read-only test/validator execution).

## Ordered Procedure and Decision Points

1. **Select applicable domains by risk**: Evaluate applicability across all ten quality domains (`architecture`, `performance`, `frontend`, `accessibility`, `UX`, `databases`, `code`, `documentation`, `functional requirements`, and `security`). Mark inapplicable domains explicitly as `inapplicable` with rationale.
2. **Establish separate functional and visual verdict tracks**:
   - Dispatch/run specialist reviewers per applicable domain (`role.code-reviewer` via [skill.review](../review/SKILL.md), `role.security-auditor` via [skill.security](../security/SKILL.md), `role.visual-reviewer` via [skill.ux-audit](../ux-audit/SKILL.md)/[skill.polish](../polish/SKILL.md), `role.qa` via [skill.test](../test/SKILL.md), `role.data` for database checks, `role.maintainer` for [skill.docs](../docs/SKILL.md)).
   - Maintain independent **Functional Verdict** and **Visual Verdict** per [core/quality-policy.md](../../core/quality-policy.md).
3. **Map every acceptance criterion to concrete evidence**: Check happy paths plus `loading`, `empty`, `partial`, `denied`, `error`, `retry`, `concurrent`, and `offline` states where relevant. Tag every check `pass`, `fail`, `blocked`, `unverified`, or `inapplicable` with exact observed evidence.
4. **Triage, remediate, and independently recheck**:
   - Consolidate findings using [skill.finding-triage](../finding-triage/SKILL.md) with stable IDs and exact revision tags.
   - Route confirmed findings to `role.remediation` ([skill.remediation](../remediation/SKILL.md))—distinct from the auditor.
   - Route every fix to `role.verifier` ([skill.independent-recheck](../independent-recheck/SKILL.md))—distinct from the fixer—and loop until zero unexcepted blocking findings remain (or explicitly escalate after 3 stagnant attempts).
5. **Preserve audit trail and issue verdict**: Store dated audit reports under `.agents/audits/` without overwriting prior revision histories.

## Fallback When Tools Are Unavailable

- **Single-session host**: Execute domain checklists sequentially with explicit self-review disclosure and queue independent verification for a separate session or human reviewer.
- **Unavailable runtime/browser/load harness**: Mark dynamic checks explicitly as `unverified` with rationale rather than inferring pass from static code reading.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Domain applicability table, acceptance-criterion evidence matrix (`pass`/`fail`/`blocked`/`unverified`/`inapplicable`), consolidated triaged findings register, independent recheck records, and separate Functional and Visual verdicts tied to exact Git revision.
- **Failure / stagnation behavior**: Missing required coverage stays `pending` (never passes by default). Never lower severity to pass. Escalate after 3 stagnant audit-remediation cycles on the same root cause.

## Local State Updates

- Saves timestamped/revision-tagged audit artifacts under `.agents/audits/` and updates `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Workflow: [core/quality-policy.md](../../core/quality-policy.md), [workflows/audit-cycle.md](../../workflows/audit-cycle.md)
- Skills: [skill.finding-triage](../finding-triage/SKILL.md), [skill.remediation](../remediation/SKILL.md), [skill.independent-recheck](../independent-recheck/SKILL.md), [skill.security](../security/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `WORKFLOWS-INVENTORY.md`, `SKILLS-INVENTORY.md`).
