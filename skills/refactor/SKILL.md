---
id: skill.refactor
title: Safe On-Demand Behavior-Preserving Refactoring
kind: skill
status: active
version: 0.1.0
owner: role.architect
aliases: [skill-refactor, safe-refactoring-procedure, refactoring-engineering]
tags: [refactoring, clean-code, solid, characterization-tests, behavior-preservation]
depends_on: [core.constitution, core.approvals, core.quality-policy, core.git-policy, role.architect, skill.impact-analysis, skill.reuse-review]
related: [command.refactor, workflow.refactoring, skill.test, skill.review, skill.unslop-code, skill.independent-recheck, template.plan]
source_ids: [phase-0-spec, SRC-004, SRC-005, SRC-014, SRC-015, SRC-016, SRC-017, SRC-018, SRC-020, SRC-021, SRC-022, SRC-023, SRC-024, SRC-025, SRC-026, SRC-037, SRC-038]
updated: 2026-12-21
---

# Safe On-Demand Behavior-Preserving Refactoring

> **Inviolable Preservation Rule**: Improve internal structure without losing existing observable behavior. No feature, business rule, screen, component, field, endpoint, validation, integration, user-facing text, public contract, or persisted-data compatibility may be silently removed or altered without explicit user approval.

## Trigger and Exclusions

- **Trigger (Strictly On-Demand)**: Explicit `/refactor` or explicit user request to refactor a project/module, restructure existing code, modernize architecture/patterns, eliminate technical debt, or apply Clean Code systematically across existing modules.
- **Exclusions (NEVER auto-activate)**:
  - Do NOT auto-activate on isolated new features ([skill.feature](../feature/SKILL.md)), targeted single bug fixes ([skill.fix](../fix/SKILL.md)), technical Q&A/explanations, or trivial cosmetic edits.
  - Do NOT mix functional/behavioral changes into refactoring commits; split desired behavior changes into separate approved feature or fix tasks.
  - Do NOT delete pre-existing dead code, unused exports/files, or unused dependencies without explicit user approval per [core/approvals.md](../../core/approvals.md) (resolving `CNF-07`).

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [core/quality-policy.md](../../core/quality-policy.md)
- [workflows/refactoring.md](../../workflows/refactoring.md)
- Target repository modules, existing test suite, build/lint/type-check scripts, and `.agents/decisions/`

## Inputs and Permissions

- **Required inputs**: Target refactor scope (files, modules, or subsystem), structural goals, and baseline Git state.
- **Host permissions needed**: `read-only` for Phases 1, 2, 4, and 7 (Architect and Independent Auditor/Reviewer); `workspace-write` + test execution + `local-git` (`refactor/<slug>` branch from `staging`) for Phases 3, 5, and 6 (Developer/Remediation).

## Ordered Procedure and Decision Points (8-Phase Safe Flow)

Reconciles owned local refactoring standards (`CNF-01`) with `docs` role separation (`role.architect`, specialist/remediation implementers, `role.code-reviewer`, and `role.verifier`) and harness-agnostic Markdown execution:

### Phase 1 — Functional Inventory (`role.architect`, Read-Only)
- Map 100% of in-scope observable behavior BEFORE editing any production file: HTTP/RPC/CLI/event entry points, UI screens/routes/forms/fields/labels/messages, business rules/calculations/state machines/permissions, input validations & error codes, external integrations, and persisted data contracts/schemas.
- Trace direct and dynamic references via [skill.impact-analysis](../impact-analysis/SKILL.md). Log apparently unused code in a dedicated **"Candidate Unused / Ambiguous Items — Approval Required"** list; NEVER delete autonomously.
- **Exit gate**: Zero production files modified; complete baseline functional inventory recorded.

### Phase 2 — Architectural Diagnosis (`role.architect`, Read-Only)
- Diagnose real structural defects with exact `file:symbol` evidence: cross-layer coupling (domain rules tied to HTTP/UI/SQL), circular dependencies, god classes/functions mixing abstraction levels, genuine business-rule duplication (validated via [skill.reuse-review](../reuse-review/SKILL.md)), high cyclomatic complexity suited for data-driven tables, fragile typing/silenced errors, and boundary security gaps.
- Apply **Pragmatism Filter**: Discard any proposed pattern (Clean Architecture, DDD, speculative wrappers) that adds indirection without demonstrably improving clarity, testability, or safety for this project's actual size.

### Phase 3 — Characterization Tests (`role.architect` gaps -> Implementer, Before Structural Edits)
- Cross-check every inventoried flow against existing automated tests (`covered`, `partial`, `uncovered`).
- For every `partial` or `uncovered` behavior in scope, write **characterization tests** capturing exact current observable behavior (valid inputs, invalid inputs, edge cases, exact error shapes/messages) using the repository's existing test runner.
- Run characterization tests on the **unmodified original code** and confirm 100% pass.
- **Hard Gate**: Do NOT structurally edit uncovered critical modules until passing baseline characterization tests exist.

### Phase 4 — Incremental Refactoring Plan (`role.architect` -> Approval Gate)
- Break work into small, compilable, independently testable batches ordered safely:
  1. Stabilize boundaries and characterization tests.
  2. Non-destructive internal clarity (naming, constants, guard clauses) preserving public signatures.
  3. Extract pure domain logic and data-driven mappings away from I/O.
  4. Modular reorganization using temporary re-exports/adapters until all callers migrate cleanly.
  5. Harden input validation and error handling while preserving contractual error responses.
- **Mandatory Approval Gate**: Stop and request explicit user approval before Phase 5 if the plan requires ANY of:
  - Major architectural shift or breaking public contract change.
  - Removal of any pre-existing feature, screen, route, file, dead code, unused import, or unused package.
  - Business-rule/behavioral modification or data-impacting schema migration.
  - Adding non-trivial external dependencies.

### Phase 5 — Incremental Implementation (Implementer on `refactor/<slug>`)
- Execute one approved batch at a time on `refactor/<slug>`.
- Keep every batch green against characterization and existing tests; apply [skill.unslop-code](../unslop-code/SKILL.md) to prevent needless abstraction churn.
- **Divergence Protocol**: If any behavioral difference appears, STOP immediately and compare against Phase 1 Inventory. Fix unintended regressions at once; if original behavior appears to be a pre-existing bug, document it and request explicit user confirmation before changing expected behavior.
- Never replace real behavior with `TODO`, stubs, skipped tests (`.skip`), or weakened assertions.

### Phase 6 — Regression and Static Quality Validation (Implementer + `role.qa`)
- After the final edit, run characterization tests, existing unit/integration/contract suites, linter, formatter, type-checker, and build via [skill.test](../test/SKILL.md).
- Verify a regression checklist item by item against the Phase 1 Functional Inventory (HTTP/JSON field shapes & status codes, UI labels/states, rounding/timezone/null edge cases, legacy DB record compatibility, side-effect ordering).

### Phase 7 — Independent Read-Only Audit (`role.code-reviewer` + `role.verifier`, Blocking Gate)
- Delegate review to a distinct read-only reviewer (never self-approve an extensive refactor) supplying the Phase 1 Inventory, Phase 4 Plan, exact `git diff`, and literal Phase 6 validation logs.
- Execute [skill.review](../review/SKILL.md) 4-pillar checklist AND audit 100% functional preservation plus test integrity (zero skipped/weakened assertions).
- **Blocking Gate**: Any `Critical` or `High` defect (or any severity during first-publication audit), unauthorized removal, or missing characterization test returns to Phase 5/6 for remediation and a full re-audit.

### Phase 8 — Compliance Report (Tech Lead / Coordinator)
- Deliver an observed-facts-only report listing preserved functional inventory, structural improvements, exact files changed, literal post-edit test/lint/build results, independent audit verdict, any approved functional changes, and remaining low/medium notes. Follow [core/git-policy.md](../../core/git-policy.md) and any local no-push override.

## Fallback When Tools Are Unavailable

- **No test runner or legacy runtime blocked**: Ask user before introducing a new test framework; if runtime execution is impossible, record unverified behavior explicitly and limit edits to strictly provable, minimal low-risk refactors (or pause pending runtime access).
- **Single-session host**: Execute Architect, Implementer, and Auditor passes sequentially with clean boundary checkpoints, disclose `self-review (independent audit pending)` honestly, and never claim independent sign-off.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Functional Inventory, Architectural Diagnosis, passing pre- and post-refactor characterization/regression test logs, static quality checks green, Regression Checklist verified, Independent Audit verdict (`approved`), and final factual Compliance Report.
- **Failure / stagnation behavior**: Revert any single incremental batch that breaks baseline equivalence rather than patching assertions to hide drift. After 3 stagnant attempts on one coupling obstacle, halt, preserve diagnostics, and escalate options to Tech Lead and user.

## Local State Updates

- Records refactoring inventory, plan, regression checklist, and compliance report under `.agents/plans/` (or `.agents/tasks/refactor-<slug>/`) and updates `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Workflow: [core/approvals.md](../../core/approvals.md), [core/quality-policy.md](../../core/quality-policy.md), [workflows/refactoring.md](../../workflows/refactoring.md)
- Skills: [skill.impact-analysis](../impact-analysis/SKILL.md), [skill.reuse-review](../reuse-review/SKILL.md), [skill.unslop-code](../unslop-code/SKILL.md), [skill.test](../test/SKILL.md), [skill.review](../review/SKILL.md)
- Provenance: Consolidated and normalized in English from `phase-0-spec` (`SKILLS-INVENTORY.md`, `QUALITY-POLICY.md`) + owned sources `SRC-004`, `SRC-005`, `SRC-014`–`SRC-018`, `SRC-020`–`SRC-026`, `SRC-037`, `SRC-038` (resolving `CNF-01` and `CNF-07`).
