---
id: skill.test
title: Risk-Based Testing, Critical TDD, and Characterization Checks
kind: skill
status: active
version: 0.1.0
owner: role.qa
aliases: [skill-test, risk-based-testing]
tags: [testing, qa, tdd, characterization, regression, coverage]
depends_on: [core.quality-policy, role.qa]
related: [command.test, workflow.new-feature, workflow.bug-fix, workflow.refactoring, workflow.parallel-delivery, workflow.migration, skill.review, skill.audit]
source_ids: [phase-0-spec, SRC-022]
updated: 2026-12-21
---

# Risk-Based Testing, Critical TDD, and Characterization Checks

## Trigger and Exclusions

- **Trigger**: Explicit `/test`, selecting and executing verification suites after implementation/bug-fix/refactoring/migration, establishing characterization tests before refactoring, or mapping acceptance criteria to test evidence.
- **Exclusions**:
  - Do NOT treat a raw code-coverage percentage alone as proof of production readiness.
  - Do NOT disable/skip failing tests (`.skip`, `@Disabled`) or weaken unrelated assertions to make a suite appear green.
  - Do NOT claim tests passed unless executed AFTER the final file edit on the current revision.
  - Do NOT install a brand-new test framework without user confirmation when the repository already uses one (or lacks one).

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- Repository test runner configuration (`package.json`, `pyproject.toml`, `pom.xml`, `*.csproj`, etc.), active acceptance criteria, and modified files/diff

## Inputs and Permissions

- **Required inputs**: Target revision/change scope, acceptance criteria + edge states, and project risk profile.
- **Host permissions needed**: `workspace-write` (when authoring/updating tests) and local command execution (running test runners, linters, type-checkers, and builds).

## Ordered Procedure and Decision Points

1. **Select test layers by actual risk** (not dogma):
   - **Critical TDD** (mandatory for critical behavior, money/auth/security invariants, and core business rules): write a failing example first, implement the smallest correct behavior, then refactor while green.
   - **Characterization tests** (before modifying uncovered legacy code, normalized from owned `SRC-022`): capture exact current observable behavior (valid inputs, invalid inputs, boundary conditions, exact error shapes) using the project's existing runner and verify green on baseline BEFORE structural edits.
   - **Layered risk selection**: Combine `unit` (pure domain logic), `contract` (public schemas/APIs/CLI/events), `integration` (DB/persistence/boundaries), `end-to-end` (critical user journeys), and `manual` checks (visual/hardware/device behaviors) proportional to change risk.
2. **Cover required edge and failure states**: Explicitly verify `loading`, `empty`, `partial`, `denied`, `error`, `retry`, `concurrent`, and `offline` states wherever relevant to the changed feature. Avoid hollow mocks that merely test internal implementation details instead of observable behavior.
3. **Update tests honestly on intentional requirement changes**: When an approved requirement supersedes prior behavior, update the directly affected expectations while explicitly linking old vs. new expectations in the summary; never weaken unrelated assertions.
4. **Execute full applicable verification AFTER the final edit**: Run selected test suites plus project linter, formatter check, type-check, and build. Record exact commands, exit codes, pass/fail/skip counts, and exact revision.
5. **Report coverage and honest gaps**: Map every acceptance criterion to `pass`, `fail`, `blocked`, `unverified`, or `inapplicable` with rationale. Call out missing coverage explicitly rather than hiding gaps behind a single pass message.

## Fallback When Tools Are Unavailable

- **Test runner or runtime unavailable in sandbox/host**: Author clean, ready-to-run test cases, inspect assertions statically, mark runtime execution explicitly as `unverified`, and provide the exact command for the user or CI environment to execute.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Acceptance-to-test matrix, literal post-edit command invocations and pass/fail outputs for tests/lint/type-check/build, explicit coverage gaps/unverified items, and confirmation of zero skipped or weakened assertions.
- **Failure / stagnation behavior**: On test failure, route to [skill.debug](../debug/SKILL.md) and [skill.fix](../fix/SKILL.md) without masking the failure; escalate after 3 stagnant fix-test cycles.

## Local State Updates

- Records test evidence summary and missing coverage notes in active task card or `.agents/state.md`.

## Related Knowledge and Sources

- Policies: [core/quality-policy.md](../../core/quality-policy.md)
- Skills: [skill.debug](../debug/SKILL.md), [skill.fix](../fix/SKILL.md), [skill.refactor](../refactor/SKILL.md), [skill.review](../review/SKILL.md)
- Knowledge to load on demand: Test levels and tools: [regression-and-characterization-testing](../../knowledge/quality/regression-and-characterization-testing.md), [contracts-and-end-to-end](../../knowledge/quality/contracts-and-end-to-end.md), [coverage-and-mutation](../../knowledge/quality/coverage-and-mutation.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`) + normalized owned `SRC-022` (`testing-strategy.md` characterization and anti-pattern rules).
