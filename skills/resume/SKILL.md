---
id: skill.resume
title: Checkpoint Reconciliation and Safe Session Resume
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-resume, session-resume]
tags: [continuity, resume, checkpoint, git-reconciliation, state]
depends_on: [core.memory-policy, core.git-policy, role.tech-lead, skill.context-recovery]
related: [command.resume, workflow.continuation, skill.checkpoint, skill.handoff, skill.status]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Checkpoint Reconciliation and Safe Session Resume

## Trigger and Exclusions

- **Trigger**: Explicit `/resume` or continuing work in a fresh session/harness from a saved `.agents/` checkpoint (`workflow.continuation`).
- **Exclusions**:
  - Do NOT edit any repository file before reconciling the latest checkpoint against live Git branch, `HEAD` SHA, and working-tree status.
  - Do NOT resume automatically from a stale checkpoint if human edits, new commits, or unexpected dirty files diverged since the checkpoint—surface the delta first.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- Project `.agents/START-HERE.md`, `.agents/state.md`, latest `.agents/checkpoints/` file, active task card, and `.agents/decisions/overrides.md`

## Inputs and Permissions

- **Required inputs**: Target workspace root and latest checkpoint/state records in `.agents/`.
- **Host permissions needed**: `read-only` + `local-git` inspection during reconciliation; `workspace-write` only after confirming the safe next task.

## Ordered Procedure and Decision Points

1. **Load continuity records in strict order**: Read `.agents/START-HERE.md` -> `.agents/state.md` -> referenced checkpoint -> active task card -> matching `.agents/decisions/overrides.md`.
2. **Run live reconciliation**: Invoke [skill.context-recovery](../context-recovery/SKILL.md) to compare recorded branch, `HEAD` SHA, and expected dirty files against actual `git status`, `git branch`, and recent `git log`.
3. **Evaluate continuation readiness**:
   - **Exact match (zero unexplained drift)**: Confirm active approvals are still valid, verify write-path boundaries, announce the confirmed next task, and proceed cleanly.
   - **Expected drift / newer commits**: Inspect the diff since checkpoint, verify whether active plan revision or contract approvals remain valid, update `.agents/state.md`, and summarize adjustments before editing.
   - **Unexplained dirty files / branch mismatch / conflicted state**: Halt edits, report exact divergence to the user, and ask whether to preserve, commit, or switch branches before resuming.
4. **Verify baseline health if checkpoint noted failures**: If the checkpoint recorded failing tests or partial edits, inspect those exact files/failures first rather than moving to new tasks.
5. **Confirm active next step**: State the exact resumed task ID, owner, branch, exclusive write scope, and verification target concisely.

## Fallback When Tools Are Unavailable

- **No checkpoint file exists**: Fall back to [skill.context-recovery](../context-recovery/SKILL.md) using Git history and `.agents/state.md`, disclosing that no formal restart packet existed.
- **Git unavailable**: Reconcile visible files against the checkpoint file list and explicitly flag `git_revision: unverified`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Live-vs-checkpoint reconciliation summary (branch, SHA, dirty status, approval validity) plus confirmed exact next task and safe execution boundary.
- **Failure / stagnation behavior**: Never overwrite or reset unexplained dirty work; pause immediately and ask the user how to resolve working-tree conflicts.

## Local State Updates

- Updates `.agents/state.md` status from `paused-at-checkpoint` to `active` once reconciliation succeeds.

## Related Knowledge and Sources

- Policies & Workflow: [core/memory-policy.md](../../core/memory-policy.md), [workflows/continuation.md](../../workflows/continuation.md)
- Skills: [skill.context-recovery](../context-recovery/SKILL.md), [skill.checkpoint](../checkpoint/SKILL.md), [skill.handoff](../handoff/SKILL.md)
- Provenance: `phase-0-spec` (`MEMORY-POLICY.md`, `WORKFLOWS-INVENTORY.md`, `SKILLS-INVENTORY.md`).
