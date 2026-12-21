---
id: skill.fix
title: Root-Cause Defect Correction
kind: skill
status: active
version: 0.1.0
owner: role.remediation
aliases: [skill-fix, bug-correction]
tags: [bugfix, remediation, root-cause, regression, tdd]
depends_on: [core.quality-policy, core.git-policy, role.remediation]
related: [command.fix, workflow.bug-fix, skill.debug, skill.remediation, skill.test, skill.review]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Root-Cause Defect Correction

## Trigger and Exclusions

- **Trigger**: Explicit `/fix` or applying a targeted code correction for a confirmed defect (`workflow.bug-fix`) once expected vs. actual behavior is established.
- **Exclusions**:
  - Do NOT guess or patch symptoms before root cause is isolated; if cause is unclear, run [skill.debug](../debug/SKILL.md) first.
  - Do NOT bundle unrelated refactors, feature additions, or dead-code deletions into a bug-fix commit.
  - Do NOT weaken or skip existing tests to make the suite pass.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/git-policy.md](../../core/git-policy.md)
- Defect reproduction report or [skill.debug](../debug/SKILL.md) root-cause evidence, plus affected source and test files

## Inputs and Permissions

- **Required inputs**: Confirmed expected behavior, minimal reproduction steps or failing test, and isolated root-cause hypothesis/evidence.
- **Host permissions needed**: `workspace-write`, local test/build execution, and `local-git` (`fix/<slug>` branch from `staging`).

## Ordered Procedure and Decision Points

1. **Confirm expected behavior and blast radius**: Verify the documented/contractual expected behavior (check tests, specs, or ask the user if ambiguous) so a fix does not break intentional behavior elsewhere.
2. **Capture the bug in a failing regression test first**:
   - Write the smallest automated test (unit, integration, or contract) that reproduces the exact failure reliably BEFORE modifying production code.
   - Run it and observe it fail for the expected root-cause reason.
3. **Implement the minimal root-cause fix**:
   - Edit only the files necessary to eliminate the underlying cause on a `fix/<slug>` branch.
   - Inspect adjacent call sites for the exact same defect class without widening into unrelated refactoring; log broader debt separately.
4. **Verify fix and surrounding regressions**:
   - Re-run the new regression test (must pass) plus affected module suites, linter, type-check, and build via [skill.test](../test/SKILL.md).
   - Confirm zero unrelated assertions were weakened or disabled.
5. **Submit for independent verification**: Hand off the minimal diff and literal test results to [skill.review](../review/SKILL.md) (and [skill.independent-recheck](../independent-recheck/SKILL.md) if part of an audit finding).

## Fallback When Tools Are Unavailable

- **Environment blocks automated reproduction** (for example, external hardware or missing runtime): Document exact static root-cause trace, write the regression test ready for execution, mark runtime verification explicitly as `unverified`, and provide step-by-step manual verification instructions.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Observed failing reproduction before the fix, minimal root-cause diff, passing regression test + relevant checks after the final edit, and clean atomic `fix(<scope>): ...` commit.
- **Failure / stagnation behavior**: After 3 consecutive attempts without fixing the root cause cleanly, stop patching, preserve full failure logs and attempted hypotheses, rotate context or consult a specialist, and escalate without closing the bug.

## Local State Updates

- Updates active bug task card and `.agents/state.md` with fix revision and verification status.

## Related Knowledge and Sources

- Policies & Workflow: [core/quality-policy.md](../../core/quality-policy.md), [workflows/bug-fix.md](../../workflows/bug-fix.md)
- Skills: [skill.debug](../debug/SKILL.md), [skill.remediation](../remediation/SKILL.md), [skill.test](../test/SKILL.md), [skill.review](../review/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`, `WORKFLOWS-INVENTORY.md`).
