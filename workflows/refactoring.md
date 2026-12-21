---
id: workflow.refactoring
title: Refactoring Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.architect
skills:
  - skill.refactor
  - skill.reuse-review
  - skill.test
  - skill.review
depends_on:
  - area.core
  - role.architect
  - role.code-reviewer
  - role.qa
  - command.refactor
  - command.test
  - command.review
related:
  - skill.refactor
  - skill.reuse-review
  - skill.unslop-code
  - skill.impact-analysis
  - skill.test
  - skill.review
  - template.adr
  - template.task
tags:
  - refactoring
  - clean-code
  - behavior-preservation
  - reuse
---

# Refactoring Workflow

## Trigger & Scope

- **Trigger**: Structural reorganization, complexity reduction, boundary clarification, duplication elimination, or codebase modernization that must preserve existing observable behavior.
- **Expected Outcome**: Cleaner, simpler, more maintainable code on a `refactor/` branch with verified behavioral equivalence and zero unapproved deletions or functional regressions.
- **Key Control**: Protect existing behavior with characterization tests first and obtain explicit user approval before architectural changes or dead-code/unused-dependency removals.

## Entry Preconditions

- Clear structural objective and explicit boundary separating refactoring from feature/behavior changes.
- Baseline build and test status captured on the unmodified revision.
- **Blockers**: Unapproved architectural change, unapproved removal of potentially used code/packages, or missing characterization tests on critical uncovered behavior.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | Characterization & `skill.refactor` ([/refactor](../commands/refactor.md)) | [Architect](../agents/architect.md) | Inventory existing behavior and downstream consumers (`skill.impact-analysis` if broad). Add characterization tests wherever existing coverage is insufficient, prove they pass on baseline, and plan small incremental structural steps. |
| 2 | `skill.reuse-review` | [Code Reviewer](../agents/code-reviewer.md) | Distinguish genuine shared rules (same reason to change) from accidental similarity, and apply `skill.unslop-code` criteria to avoid creating speculative wrappers or premature abstractions. |
| 3 | **Approval Gate** | User & [Architect](../agents/architect.md) | Obtain explicit user approval before major architectural shifts, public contract changes, or deletion of dead code, unused imports, or unused packages. |
| 4 | Incremental Structural Execution | [Architect](../agents/architect.md) & Specialists | Branch `refactor/<slug>` from `staging` and apply small, behavior-preserving edits one coherent step at a time, running baseline tests after each step. |
| 5 | `skill.test` ([/test](../commands/test.md)) | [QA Engineer](../agents/qa.md) | Execute full characterization, unit, contract, integration, lint, and type-check suites proving behavioral equivalence against the pre-refactor baseline. |
| 6 | `skill.review` ([/review](../commands/review.md)) | [Code Reviewer](../agents/code-reviewer.md) | Independently audit the diff to confirm preserved contracts, genuine simplification (net reduction in unnecessary complexity), zero silent behavioral drift, and zero unapproved deletions. |

## Explicit Approval Gates

- **Architectural Restructuring**: Requires explicit user approval and updated ADR (preserving superseded ADRs with links).
- **Cleanup & Deletions**: Removing dead code, unused imports, unused files, or unused dependencies ALWAYS requires explicit user approval (see [Approvals](../core/approvals.md) and [Quality Policy](../core/quality-policy.md)).
- **Behavior Changes**: Never mix functional changes into a refactoring commit; split any desired behavior change into [New Feature](./new-feature.md) or [Bug Fix](./bug-fix.md).

## File Ownership & Parallelism Rules

- Keep refactoring strictly isolated on `refactor/<slug>` with clear single-owner file partitions; pause overlapping feature edits on affected modules until structural boundaries stabilize.

## Fallback Conditions

- **Uncovered Legacy Code**: Write characterization tests capturing current real behavior before moving code; if runtime execution is blocked, record unverified behavior explicitly and defer risky structural edits.
- **Single-Session Host**: Disclose self-review honestly and queue independent code review before merging large structural refactors.

## Exit Criteria & Evidence

- Pre- and post-refactor test/characterization results proving 100% behavioral equivalence.
- Clean atomic Conventional Commits (`refactor(<scope>): ...`) with passing lint and type checks.
- Independent code review verdict (`approved`) and updated ADR/docs if module boundaries changed.

## Rollback & Recovery Path

- Because structural steps are small and atomic, revert the single step that breaks any baseline test immediately rather than patching assertions to hide drift.
- After three stagnant attempts to untangle a coupling without breaking tests, halt the refactor, preserve diagnostics, and escalate options to the [Tech Lead](../agents/tech-lead.md) and user.
