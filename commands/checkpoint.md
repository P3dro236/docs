---
id: command.checkpoint
title: "Command: /checkpoint"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.checkpoint
aliases:
  - "/checkpoint"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.checkpoint
  - skill.resume
  - skill.handoff
  - workflow.continuation
  - template.checkpoint
  - template.start-here
tags:
  - checkpoint
  - continuity
  - context
---

# /checkpoint

## Command & Aliases

- **Canonical Command**: `/checkpoint`
- **Aliases**: None
- **Plain-English Invocation**: "Save a checkpoint now", "Freeze progress at a coherent boundary", or "Prepare a portable restart packet before ending the session."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.checkpoint`

## Preconditions & Scope Filter

- **Preconditions**: Active work in a workspace where progress should be persisted cleanly (especially before approaching context limits, pausing work, or switching sessions/machines).
- **Scope Filter**: Stop taking new tasks when near context limits (see [Context Engineering](../core/context-engineering.md)). Freeze at a coherent boundary rather than mid-edit whenever possible, and redact all secrets, private tokens, and personal paths before writing portable Markdown.

## Execution Steps

1. Announce `skill.checkpoint` and pause any new task dispatches.
2. Inspect actual Git branch, HEAD commit hash, dirty/untracked paths, active file ownership, and last executed test/check commands with results.
3. Capture open decisions, pending approvals, active blockers, completed vs. remaining task IDs, and applicable contract versions/overrides.
4. Write the portable restart packet to `.agents/checkpoints/` using [Checkpoint Template](../templates/CHECKPOINT.md) and update `.agents/START-HERE.md` and `.agents/state.md` to point to the latest checkpoint.
5. Verify no secrets, raw private notes, or local absolute user paths appear in the saved checkpoint.
6. State the exact recommended restart command (typically `/resume`) for the next session.

## Approval Gates

- Invoking `/checkpoint` **never grants host permissions**, forces commits/pushes of unvalidated work, or approves pending gates.

## Exit Evidence

- **Portable Restart Packet**: Saved sanitized checkpoint document containing branch, revision, dirty paths, verified tests, open blockers, active ownership, and exact next command, linked from `.agents/START-HERE.md`.

## Fallback Behavior

- **No Write Permission to `.agents/`**: Print the complete portable checkpoint packet directly in chat so the user can persist it manually.
- **Dirty Half-Finished Files**: Document exact dirty file paths and incomplete invariants honestly in the checkpoint—never discard or `git reset` user work.
