---
id: command.refactor
title: "Command: /refactor"
kind: command
status: active
version: 0.1.0
owner: role.architect
target_skill: skill.refactor
aliases:
  - "/refactor"
depends_on:
  - area.core
  - role.architect
related:
  - skill.refactor
  - skill.reuse-review
  - skill.unslop-code
  - role.code-reviewer
  - role.qa
  - workflow.refactoring
  - template.adr
tags:
  - refactoring
  - architecture
  - behavior-preservation
---

# /refactor

## Command & Aliases

- **Canonical Command**: `/refactor`
- **Aliases**: None
- **Plain-English Invocation**: "Refactor this module safely", "Improve code structure without changing behavior", or "Isolate structural cleanup with characterization tests."

## Primary Owner & Target Skill

- **Primary Owner**: [Architect](../agents/architect.md) (`role.architect`)
- **Target Skill**: `skill.refactor`

## Preconditions & Scope Filter

- **Preconditions**: Clear structural goal (reducing coupling, clarifying boundaries, removing duplication with shared reasons to change, or simplifying needless abstraction) and baseline visibility into existing behavior.
- **Scope Filter**: Strictly separate **structural refactoring** from **behavioral changes**. Never alter external contracts, product behavior, or remove dead code/unused dependencies without explicit approval.

## Execution Steps

1. Announce `skill.refactor` and map affected modules, public contracts, and existing test coverage (`skill.impact-analysis` when consumers are non-trivial).
2. If existing tests do not protect current behavior adequately, add characterization tests FIRST and verify they pass on the unmodified baseline.
3. Run `skill.reuse-review` (with [Code Reviewer](../agents/code-reviewer.md)) to verify extracted abstractions reflect genuine shared domain rules rather than accidental similarity, and `skill.unslop-code` to eliminate needless wrappers.
4. Branch from `staging` on a `refactor/<slug>` purpose branch per [Git Policy](../core/git-policy.md).
5. Apply small, incremental, behavior-preserving transformations, re-running characterization, unit, integration, lint, and type-check suites after each step.
6. Submit the resulting diff to independent [/review](./review.md) and [/test](./test.md) verification proving equivalent observable behavior.

## Approval Gates

- Invoking `/refactor` **never grants host permissions** or bypasses approval gates.
- Explicit user approval is required before executing major architectural restructuring, breaking public contracts, or deleting dead code, unused imports, or unused packages (see [Approvals](../core/approvals.md) and [Quality Policy](../core/quality-policy.md)).

## Exit Evidence

- **Equivalent Behavior with Verification**: Baseline and post-refactor characterization/regression test results proving behavioral equivalence, clean incremental diff, ADR update (if boundaries changed), and independent code review verdict.

## Fallback Behavior

- **Test Fails During Structural Move**: Immediately halt further structural edits, isolate whether a hidden coupling or behavior change occurred, and revert the single breaking step rather than weakening tests.
- **Unapproved Cleanup Discovered**: Log dead code or unused dependencies as a separate proposal for explicit user approval rather than deleting them silently.
