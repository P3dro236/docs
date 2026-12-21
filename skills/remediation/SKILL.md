---
id: skill.remediation
title: Traceable Audit Finding Remediation
kind: skill
status: active
version: 0.1.0
owner: role.remediation
aliases: [skill-remediation, finding-remediation]
tags: [remediation, audit-loop, regression, security-fix, quality]
depends_on: [core.quality-policy, core.security-policy, core.git-policy, role.remediation, skill.finding-triage]
related: [workflow.audit-cycle, skill.fix, skill.independent-recheck, skill.test, skill.audit]
source_ids: [phase-0-spec, SRC-010]
updated: 2026-12-21
---

# Traceable Audit Finding Remediation

## Trigger and Exclusions

- **Trigger**: Fixing confirmed, triaged findings produced by [skill.audit](../audit/SKILL.md), [skill.review](../review/SKILL.md), [skill.security](../security/SKILL.md), or [skill.ux-audit](../ux-audit/SKILL.md) inside `workflow.audit-cycle`.
- **Exclusions**:
  - The Remediation Engineer MUST NOT close or mark their own finding `verified-closed`; closure requires independent verification via [skill.independent-recheck](../independent-recheck/SKILL.md).
  - Do NOT lower severity, weaken/skip tests, or apply cosmetic workarounds that leave the root cause exploitable or broken.
  - Do NOT alter approved architecture or remove pre-existing dead code/unused packages without explicit user approval.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/security-policy.md](../../core/security-policy.md)
- Triaged finding records in `.agents/audits/` (with exact IDs, locations, expected behavior, and closure criteria)

## Inputs and Permissions

- **Required inputs**: Assigned finding ID(s) prioritized `Critical -> High -> Medium -> Low`, exact affected revision, reproduction/evidence trace, and write-path boundaries.
- **Host permissions needed**: `workspace-write`, local test/build execution, and `local-git`.

## Ordered Procedure and Decision Points

1. **Confirm finding scope and root cause**: Inspect every cited file/line AND adjacent siblings sharing the same pattern so the fix addresses the full root cause rather than one isolated symptom.
2. **Check approval boundaries before editing**: If clean remediation requires breaking a public contract, changing approved architecture, migrating live data, or adding a paid/non-trivial dependency, pause and escalate for explicit user approval first.
3. **Add failing regression protection first**: Create or extend automated unit, contract, security, or integration test(s) reproducing the finding's failure condition so the defect cannot silently re-enter later.
4. **Apply bounded root-cause correction**: Implement the minimal clean fix per finding (keeping commits/diffs traceable to finding IDs, e.g., `fix(security): enforce ownership check for FND-004`).
5. **Run local post-edit validation**: Execute the new regression test, existing related test suites, linter, type-check, and build after the final edit. Record exact literal commands and outputs.
6. **Submit for independent recheck**: Transition finding status strictly to `ready-for-recheck` (never `verified-closed`), attaching commit SHA, changed files, regression test locations, and literal test results for `role.verifier`.

## Fallback When Tools Are Unavailable

- **Environment cannot execute runtime check**: Supply exact static diff, newly authored regression test code, and explicit `runtime_check: unverified` disclosure for the independent verifier and user.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Per-finding remediation packet containing finding ID, root-cause fix diff/revision, added regression test proof, literal post-edit test/lint/build results, and `ready-for-recheck` handoff to `role.verifier`.
- **Failure / stagnation behavior**: After 3 consecutive failed attempts on the same finding root cause, halt patching, preserve diagnostics, and escalate cleanly without closing or downgrading the finding.

## Local State Updates

- Updates finding entries in `.agents/audits/` to `ready-for-recheck` with revision hash and remediation notes.

## Related Knowledge and Sources

- Policies & Workflow: [core/quality-policy.md](../../core/quality-policy.md), [workflows/audit-cycle.md](../../workflows/audit-cycle.md)
- Skills: [skill.finding-triage](../finding-triage/SKILL.md), [skill.independent-recheck](../independent-recheck/SKILL.md), [skill.fix](../fix/SKILL.md), [skill.test](../test/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SECURITY-POLICY.md`, `SKILLS-INVENTORY.md`) + owned `SRC-010`.
