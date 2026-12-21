---
id: command.test
title: "Command: /test"
kind: command
status: active
version: 0.1.0
owner: role.qa
target_skill: skill.test
aliases:
  - "/test"
depends_on:
  - area.core
  - role.qa
related:
  - skill.test
  - skill.debug
  - role.frontend
  - role.backend
  - role.platform
  - workflow.new-feature
  - workflow.bug-fix
  - workflow.refactoring
  - workflow.migration
  - workflow.parallel-delivery
tags:
  - testing
  - verification
  - qa
  - coverage
---

# /test

## Command & Aliases

- **Canonical Command**: `/test`
- **Aliases**: None
- **Plain-English Invocation**: "Run risk-selected tests", "Verify acceptance criteria and edge states", or "Report test results and coverage gaps."

## Primary Owner & Target Skill

- **Primary Owner**: [QA Engineer](../agents/qa.md) (`role.qa`)
- **Target Skill**: `skill.test`

## Preconditions & Scope Filter

- **Preconditions**: A target revision/change set and defined acceptance criteria or risk scope.
- **Scope Filter**: Select test types (`unit`, `contract`, `integration`, `end-to-end`, `accessibility`, `regression`, `manual`) proportionate to actual change risk per [Quality Policy](../core/quality-policy.md). Never rely on a coverage percentage alone as proof of readiness.

## Execution Steps

1. Announce `skill.test` and map each affected acceptance criterion and relevant edge state (`loading`, `empty`, `partial`, `denied`, `error`, `retry`, `concurrent`, `offline`) to concrete checks.
2. Verify TDD expectations for critical business rules (failing example -> minimal behavior -> passing refactor) and ensure tests cover requested requirement updates without weakening unrelated assertions.
3. Execute the selected automated test suites, linters, and type/build checks directly against the current revision.
4. Record exact commands executed, exit codes, pass/fail counts, and failure diagnostics without summarizing away failures.
5. Classify every check explicitly as `pass`, `fail`, `blocked`, `unverified`, or `inapplicable` (with reason), and highlight missing coverage against project targets.
6. Route any unexpected failures to [/debug](./debug.md) and [/fix](./fix.md).

## Approval Gates

- Invoking `/test` **never grants host permissions** or authorizes skipping failing checks, waiving coverage gaps on critical paths, or releasing code.
- Never claim an unexecuted test passed (see [Constitution](../core/constitution.md)).

## Exit Evidence

- **Results & Missing Coverage**: Executed command log, acceptance-to-check traceability matrix, pass/fail/blocked/unverified breakdown, and explicit list of remaining coverage gaps.

## Fallback Behavior

- **Missing Test Runner or External Environment**: Mark unrunnable suites `blocked` or `unverified` with the exact missing tool/service, run all locally runnable checks, and report exact manual verification steps.
- **Flaky Test Observed**: Report the flakiness explicitly with reproduction count rather than retrying blindly until green and hiding the defect.
