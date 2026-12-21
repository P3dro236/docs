---
id: workflow.bug-fix
title: Bug Fix Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.qa
skills:
  - skill.debug
  - skill.fix
  - skill.test
  - skill.review
depends_on:
  - area.core
  - role.qa
  - role.remediation
  - role.code-reviewer
  - command.debug
  - command.fix
  - command.test
  - command.review
related:
  - skill.debug
  - skill.fix
  - skill.test
  - skill.review
  - role.verifier
  - workflow.audit-cycle
  - template.finding
tags:
  - bug-fix
  - debugging
  - regression
  - remediation
---

# Bug Fix Workflow

## Trigger & Scope

- **Trigger**: A reported defect, failing automated test, crash, contract mismatch, or regression in existing behavior.
- **Expected Outcome**: Reproducible root-cause diagnosis, minimal focused fix on a `fix/` purpose branch, passing reproduction and regression tests, and independent diff review.
- **Key Control**: Verify the original failure before fixing and prove both resolution and absence of regressions afterward.
- **Recorded Skips**: Skip `skill.debug` ONLY when a deterministic failing test and verified root cause already exist—record the existing proof.

## Entry Preconditions

- Observed symptom or failing check and confirmed expected behavior (verified against specs, tests, or user confirmation).
- **Blockers**: Ambiguous expected behavior (must clarify before changing logic) or completely unreproducible symptom lacking logs/inputs.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.debug` ([/debug](../commands/debug.md)) | [QA Engineer](../agents/qa.md) | Isolate the symptom deterministically, eliminate competing hypotheses via discriminating checks, and produce a minimal failing reproduction test and evidence-backed root cause. |
| 2 | `skill.fix` ([/fix](../commands/fix.md)) | [Remediation Engineer](../agents/remediation.md) | Confirm expected behavior, branch `fix/<slug>` from `staging`, and apply the smallest clean root-cause correction without weakening unrelated assertions or bundling unrelated refactors. |
| 3 | `skill.test` ([/test](../commands/test.md)) | [QA Engineer](../agents/qa.md) | Verify the reproduction test now passes, run adjacent regression suites, linters, and type/build checks, and record exact executed results. |
| 4 | `skill.review` ([/review](../commands/review.md)) | [Code Reviewer](../agents/code-reviewer.md) | Independently inspect the `fix/` diff to confirm root-cause accuracy, absence of side effects, clean error handling, and intact assertions. (For formal audit/security defects, add [Independent Verifier](../agents/verifier.md) revalidation.) |

## Explicit Approval Gates

- **Routine Scoped Bug Fix**: Executes autonomously through `staging` integration once expected behavior is confirmed and review passes.
- **Escalated Fix Scope**: Pause and obtain explicit user approval if fixing the defect requires an architectural change, breaking public API contract, real-data migration, paid service, or removal of unrelated dead code/dependencies (see [Approvals](../core/approvals.md)).
- **Production Release**: Merging `staging -> main` and deploying remain separately gated.

## File Ownership & Parallelism Rules

- Keep `fix/<slug>` tightly bounded to the defective module and its tests; never modify shared schemas or unowned files without [Tech Lead](../agents/tech-lead.md) coordination.
- Keep diagnosis (`role.qa`), fixing (`role.remediation`), and review (`role.code-reviewer`) separated whenever multi-agent execution is available.

## Fallback Conditions

- **Unreproducible Bug**: Do not apply speculative patches; return the sharpest discriminating diagnostic check or instrumentation request to the user and mark the bug `blocked (unreproducible)`.
- **Single-Session Host**: Execute stages sequentially, clearly disclose self-review, and queue independent review for high-risk or security-sensitive fixes.
- **Environment-Only Failure**: Separate local/external tooling failures (`blocked`) from product bugs (`fail`).

## Exit Criteria & Evidence

- Failing-before and passing-after reproduction test proving the exact original failure is resolved.
- Passing regression suite, linter, and type/build check output on `fix/<slug>`.
- Independent code review approval (or explicit single-session self-review disclosure) and atomic Conventional Commit (`fix(<scope>): ...`).

## Rollback & Recovery Path

- Revert or abandon an unsuccessful fix commit cleanly on the `fix/` branch without touching `staging`.
- **Three Stagnant Attempts**: After three unsuccessful attempts on the same root cause, stop patching, preserve all logs, hypotheses, and diffs, rotate context or consult a domain specialist/stronger model via [Tech Lead](../agents/tech-lead.md), and report exact blockers without closing the defect.
