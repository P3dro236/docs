---
id: skill.implement
title: Approved Plan Execution and Specialist Dispatch
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-implement, plan-execution]
tags: [execution, delivery, implementation, orchestration, git]
depends_on: [core.constitution, core.approvals, core.git-policy, core.orchestration-policy, role.tech-lead, skill.task-split, skill.file-ownership]
related: [command.implement, workflow.new-project, workflow.new-feature, workflow.parallel-delivery, skill.integration, skill.model-routing, skill.test, skill.review]
source_ids: [phase-0-spec, SRC-010]
updated: 2026-12-21
---

# Approved Plan Execution and Specialist Dispatch

## Trigger and Exclusions

- **Trigger**: Explicit `/implement` or executing an approved plan revision across one or more specialists (`workflow.new-project`, `workflow.new-feature`, `workflow.parallel-delivery`).
- **Exclusions**:
  - Do NOT begin initial project implementation without explicit user approval tied to the exact reviewed plan revision in `.agents/` per [core/approvals.md](../../core/approvals.md).
  - Do NOT launch competing duplicate implementations of the same task.
  - Do NOT silently broaden scope, swap approved architecture, or delete pre-existing dead code/unused packages without explicit approval.

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [core/git-policy.md](../../core/git-policy.md)
- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- Approved plan revision in `.agents/plans/`, active task cards, `.agents/state.md`, and `.agents/decisions/overrides.md`

## Inputs and Permissions

- **Required inputs**: Approved plan revision ID, frozen contracts (for multi-module work), target branch (`staging` base), and resource budget mode (`Economy`, `Balanced`, `Quality`, `Maximum`, or `Adaptive` when relevant).
- **Host permissions needed**: `workspace-write`, `local-git` (branch creation, atomic English Conventional Commits, validated pushes respecting deploy guards and session overrides), and local test/build execution.

## Ordered Procedure and Decision Points

1. **Verify approval and Git baseline**: Confirm the exact plan revision is explicitly approved, reconcile live Git status via [skill.context-recovery](../context-recovery/SKILL.md) if stale, and verify branch hygiene from `staging`.
2. **Partition work and write boundaries**:
   - Run [skill.task-split](../task-split/SKILL.md) to verify the acyclic task DAG with foundations ordered first.
   - Run [skill.file-ownership](../file-ownership/SKILL.md) so no two concurrent workers share write paths and every shared manifest/lockfile/schema has a single owner.
   - Apply [skill.model-routing](../model-routing/SKILL.md) to match ready subtasks to capable specialists within the active budget.
3. **Dispatch ready tasks cleanly**:
   - Isolate concurrent branches in separate Git worktrees whenever parallel edits run simultaneously.
   - Give each worker a minimal, scoped packet: objective, frozen contract fixtures, exclusive write paths, explicit exclusions, and required verification checks.
   - Suppress routine progress chatter during large executions; surface blockers, approval gates, or contract changes promptly.
4. **Enforce real implementation integrity**:
   - Require critical behavior and business rules to follow TDD where specified by [core/quality-policy.md](../../core/quality-policy.md).
   - Reject simulated production features, abandoned placeholders, skipped tests, or weakened assertions.
5. **Integrate, verify, and review**:
   - Hand completed branches to [skill.integration](../integration/SKILL.md) in dependency order.
   - Execute [skill.test](../test/SKILL.md) and independent [skill.review](../review/SKILL.md) (plus [skill.ux-audit](../ux-audit/SKILL.md)/[skill.polish](../polish/SKILL.md) for UI changes).
6. **Commit and update state**: Create clean atomic English Conventional Commits (`feat(<scope>): ...`) after checks pass; pause any push that would trigger an unapproved deploy or violates a local no-push override.

## Fallback When Tools Are Unavailable

- **Single-session / single-worker host**: Execute specialist tasks sequentially following the DAG order, commit per coherent unit, disclose self-review explicitly, and queue required independent review/sign-off.
- **No Git worktrees supported**: Run tasks sequentially on isolated branches or strictly disjoint directories—never concurrently on overlapping files.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Executed task cards updated to `done`, Mermaid delivery map updated, atomic commits with passing test/lint/typecheck/build logs, integration confirmation, and independent review verdict (or honest pending-sign-off note).
- **Failure / stagnation behavior**: After 3 consecutive attempts without progress on one root cause, stop looping, preserve diagnostics, rotate to fresh context/specialist/stronger model, and escalate exact blockers without closing the task.

## Local State Updates

- Updates `.agents/state.md`, task cards under `.agents/tasks/`, and plan Mermaid status diagram.

## Related Knowledge and Sources

- Policies: [core/orchestration-policy.md](../../core/orchestration-policy.md), [core/git-policy.md](../../core/git-policy.md), [core/quality-policy.md](../../core/quality-policy.md)
- Skills: [skill.task-split](../task-split/SKILL.md), [skill.file-ownership](../file-ownership/SKILL.md), [skill.integration](../integration/SKILL.md), [skill.model-routing](../model-routing/SKILL.md)
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `GIT-POLICY.md`, `SKILLS-INVENTORY.md`) + normalized owned `SRC-010`.
