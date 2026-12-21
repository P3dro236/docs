---
id: workflow.existing-project
title: Existing Project Onboarding Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.tech-lead
skills:
  - skill.init
  - skill.context-recovery
  - skill.scope-filter
  - skill.plan
depends_on:
  - area.core
  - role.tech-lead
  - role.product-manager
  - command.init
  - command.plan
related:
  - skill.init
  - skill.context-recovery
  - skill.scope-filter
  - skill.plan
  - workflow.new-feature
  - workflow.bug-fix
  - workflow.refactoring
  - template.start-here
  - template.override
  - template.plan
tags:
  - existing-project
  - brownfield
  - context-recovery
  - overrides
---

# Existing Project Onboarding Workflow

## Trigger & Scope

- **Trigger**: Adopting `docs` inside an existing repository or returning to an established codebase with prior architecture, Git history, conventions, or `.agents/` records.
- **Expected Outcome**: Reconciled local `.agents/` entry state preserving existing architecture, manual instructions, and local overrides, followed by a delta-scoped plan without repeating settled discovery questions.
- **Key Control**: Preserve local overrides, Git history, and existing architecture; ask only about the actual delta.

## Entry Preconditions

- Existing project directory with readable source code, documentation, and/or Git history.
- **Blockers**: Unresolved destructive conflicts in existing agent instruction files or ambiguous user goal for the current change.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.init` ([/init](../commands/init.md)) | [Tech Lead](../agents/tech-lead.md) | Inspect workspace roots, existing Git history/remotes, local instruction files, and `.agents/`. Create only missing minimal `.agents/` files without overwriting manual edits or resetting user work. |
| 2 | `skill.context-recovery` | [Tech Lead](../agents/tech-lead.md) | Compare live codebase, build/test tooling, conventions, active branches, and dirty working tree against any prior saved `.agents/` state or decisions. Document local architectural realities and record any necessary local overrides in `.agents/decisions/overrides.md`. |
| 3 | `skill.scope-filter` | [Product Manager](../agents/product-manager.md) | Inspect the requested change against existing behavior; omit all settled and trivial questions; uncover only the delta (behaviors to preserve, compatibility constraints, migrations, and changes since the last decision). |
| 4 | `skill.plan` ([/plan](../commands/plan.md)) | [Tech Lead](../agents/tech-lead.md) | Draft a surgical, delta-scoped plan respecting existing conventions and contracts, route through critique if non-trivial, and route execution into [New Feature](./new-feature.md), [Bug Fix](./bug-fix.md), [Refactoring](./refactoring.md), or [Migration](./migration.md). |

## Explicit Approval Gates

- **Existing Overrides & Architecture**: Never silently replace an existing project's stack, conventions, or local overrides with shared `docs` defaults—local decisions outrank shared procedures per [Memory Policy](../core/memory-policy.md).
- **Non-Trivial Plan Approval**: Obtain explicit user approval before executing major changes, breaking compatibility for active users, or removing existing dead code/unused dependencies (see [Approvals](../core/approvals.md)).
- **Bounded Trivial Edits**: Known, low-risk, bounded edits (e.g., changing a verified theme color token) bypass heavy planning and move directly to scoped implementation and testing.

## File Ownership & Parallelism Rules

- Read-only discovery phase during Stages 2–3; writes during Stage 1 are strictly additive to missing `.agents/` files.
- Preserve existing branch topology and remote configuration; branch purpose work (`feature/`, `fix/`, `refactor/`, `docs/`, `chore/`) from `staging` (or the repository's documented integration branch recorded as a local override).

## Fallback Conditions

- **No Prior Tests or Documentation**: Record missing automated test baselines honestly and mandate characterization tests before any structural refactoring.
- **Dirty Working Tree Detected**: Never reset, stash destructively, or discard uncommitted user edits; report dirty paths explicitly and coordinate with the user before branching or editing overlapping files.
- **Unclear Existing Conventions**: Prefer observed repository patterns over generic shared preferences and log the observed pattern in `.agents/decisions/index.md`.

## Exit Criteria & Evidence

- Idempotent `.agents/START-HERE.md`, `.agents/state.md`, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md` reflecting actual repository truth.
- Context-recovery summary citing detected stack, test/lint commands, compatibility invariants, and preserved local overrides.
- Delta-scoped plan or confirmed next workflow ready for execution.

## Rollback & Recovery Path

- Because Stage 1 writes only additive `.agents/` files and never alters existing Git history or code, recovery simply removes newly added untracked `.agents/` files if the user cancels onboarding.
- If context recovery uncovers a discrepancy between saved docs and live code, trust live code as factual reality and log the drift for [/docs](../commands/docs.md) reconciliation.
