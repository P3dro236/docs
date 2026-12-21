---
id: skill.checkpoint
title: Coherent Session Checkpoint Creation
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-checkpoint, session-checkpoint]
tags: [continuity, checkpoint, context-budget, state, recovery]
depends_on: [core.memory-policy, core.context-engineering, core.git-policy, role.tech-lead, template.checkpoint]
related: [command.checkpoint, workflow.continuation, skill.resume, skill.handoff, skill.context-recovery, skill.status]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Coherent Session Checkpoint Creation

## Trigger and Exclusions

- **Trigger**: Explicit `/checkpoint`, pausing work at a coherent boundary, approaching host context-window limits ([core/context-engineering.md](../../core/context-engineering.md)), or preparing for session switch/handoff (`workflow.continuation`).
- **Exclusions**:
  - Do NOT checkpoint in the middle of a half-broken edit if a clean boundary or explicit WIP/dirty-file inventory can be captured first.
  - Do NOT store secrets, API keys, credentials, or personal machine-specific data inside `.agents/` checkpoint files.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- [core/context-engineering.md](../../core/context-engineering.md)
- [templates/CHECKPOINT.md](../../templates/CHECKPOINT.md)
- Current Git status/diff, active `.agents/tasks/` cards, and `.agents/state.md`

## Inputs and Permissions

- **Required inputs**: Current task progress, exact Git branch/HEAD/dirty files, last executed validation results, open decisions/approvals, and exact next action.
- **Host permissions needed**: `workspace-write` (to write checkpoint and update `.agents/state.md`) and read-only `local-git`.

## Ordered Procedure and Decision Points

1. **Reach a coherent boundary**: Finish the current atomic step (or cleanly note exact half-finished file boundaries if stopping due to context limit or blocker). Never abandon partial edits silently.
2. **Capture live Git ground truth**: Record exact branch name, `HEAD` commit SHA, list of staged/unstaged/untracked files, and whether a local WIP commit was made.
3. **Write the portable restart packet** using [templates/CHECKPOINT.md](../../templates/CHECKPOINT.md):
   - Objective & active plan revision ID
   - Completed steps with concrete evidence (exact tests/validators run and observed results)
   - Remaining ordered tasks and exact immediate next step
   - Active assumptions, pending approvals, blockers, and explicit exclusions (files/scope NOT to touch)
   - Exact read list for the next session (minimal files needed to cold-start cleanly)
4. **Update `.agents/state.md`**: Point `.agents/state.md` to the new checkpoint path, live branch/SHA, and `paused-at-checkpoint` status so [skill.resume](../resume/SKILL.md) loads it deterministically.
5. **Confirm portability**: Verify zero secrets or hardcoded personal paths leaked into the checkpoint file.

## Fallback When Tools Are Unavailable

- **Read-only workspace**: Emit the complete Markdown checkpoint packet inline so the user can copy it into `.agents/checkpoints/` or paste it into the next session.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Saved `.agents/checkpoints/checkpoint-<timestamp-or-slug>.md`, updated `.agents/state.md`, verified live Git branch/SHA + dirty-file snapshot, and minimal cold-start read list for seamless continuation.
- **Failure / stagnation behavior**: If uncommitted changes leave tests failing, record the exact failing test command and error line prominently in the checkpoint so the next session never assumes a green baseline.

## Local State Updates

- Creates `.agents/checkpoints/<name>.md` and updates `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Templates: [core/memory-policy.md](../../core/memory-policy.md), [core/context-engineering.md](../../core/context-engineering.md), [templates/CHECKPOINT.md](../../templates/CHECKPOINT.md)
- Workflow & Skills: [workflows/continuation.md](../../workflows/continuation.md), [skill.resume](../resume/SKILL.md), [skill.handoff](../handoff/SKILL.md)
- Provenance: `phase-0-spec` (`MEMORY-POLICY.md`, `CONTEXT-ENGINEERING.md`, `SKILLS-INVENTORY.md`).
