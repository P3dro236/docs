---
id: command.implement
title: "Command: /implement"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.implement
aliases:
  - "/implement"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.implement
  - skill.task-split
  - skill.file-ownership
  - skill.integration
  - workflow.new-project
  - workflow.new-feature
  - workflow.parallel-delivery
  - template.task
tags:
  - implementation
  - execution
  - integration
---

# /implement

## Command & Aliases

- **Canonical Command**: `/implement`
- **Aliases**: None
- **Plain-English Invocation**: "Implement the approved plan", "Execute approved tasks and integrate results", or "Dispatch specialists for approved scope."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.implement`

## Preconditions & Scope Filter

- **Preconditions**: Explicitly approved implementation plan revision (for initial builds or major changes) or bounded approved scope delta, frozen interface contracts for parallel tasks, and clean/understood Git working state.
- **Scope Filter**: Verify that requested work matches approved scope and exclusions. Small, bounded, non-ambiguous edits may proceed directly without full planning overhead per [Grill Me Policy](../core/grill-me-policy.md).

## Execution Steps

1. Announce `skill.implement` and verify the exact approved plan revision, local overrides, and active Git branch (branching from `staging` on a dedicated purpose branch per [Git Policy](../core/git-policy.md)).
2. Establish or verify frozen technical foundations (interfaces, schemas, failure semantics, fixtures) before splitting downstream tasks.
3. Decompose remaining work into a non-overlapping task DAG (`skill.task-split`, `skill.file-ownership`) with persisted task cards ([Task Template](../templates/TASK.md)), assigning one owner per shared file or manifest.
4. Dispatch ready tasks to appropriate specialists ([Frontend](../agents/frontend.md), [Backend](../agents/backend.md), [Data](../agents/data.md), [Platform](../agents/platform.md), [AI Engineer](../agents/ai-engineer.md), [Operations](../agents/operations.md)) using isolated worktrees where supported, passing only scoped task packets.
5. Apply TDD for critical business rules and run risk-selected automated tests, linters, and type checks on every completed slice.
6. Integrate validated slices in dependency order (`skill.integration`), revalidate contracts and combined checks on `staging`, and create atomic English Conventional Commits.
7. Suppress routine progress chatter on large changes; report integrated results, executed verification evidence, and any blockers or required decisions.

## Approval Gates

- Invoking `/implement` **never grants host permissions** and **never bypasses plan, architecture, spending, merge-to-main, or deploy approvals** (see [Approvals](../core/approvals.md)).
- Before pushing any commit, verify CI will not trigger an unapproved automatic deploy; pause if it would.
- Pause and ask before removing dead code or unused dependencies discovered during implementation.

## Exit Evidence

- **Integrated Tasks & Evidence**: Completed task cards, clean commit history on purpose branch/staging, executed build/lint/type/test results mapped to acceptance criteria, and readiness handoff to [/review](./review.md) and [/audit](./audit.md).

## Fallback Behavior

- **Unapproved Initial Plan**: Refuse to start full implementation; route back to [/plan](./plan.md) to obtain explicit revision approval.
- **Single-Session Host (No Parallel Workers)**: Execute DAG tasks sequentially in dependency order, maintain task state cleanly, and create a [/checkpoint](./checkpoint.md) before approaching context limits.
- **Three Stagnant Attempts on One Cause**: Preserve diagnostics, rotate context/specialist/model, or report exact blocker without faking completion.
