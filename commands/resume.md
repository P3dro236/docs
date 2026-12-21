---
id: command.resume
title: "Command: /resume"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.resume
aliases:
  - "/resume"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.resume
  - skill.checkpoint
  - skill.context-recovery
  - workflow.continuation
  - template.checkpoint
  - template.start-here
tags:
  - resume
  - continuity
  - recovery
---

# /resume

## Command & Aliases

- **Canonical Command**: `/resume`
- **Aliases**: None
- **Plain-English Invocation**: "Resume from the last checkpoint", "Reconcile saved state with the current Git revision", or "Continue where the previous session stopped."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.resume`

## Preconditions & Scope Filter

- **Preconditions**: Existing `.agents/START-HERE.md`, `.agents/state.md`, checkpoint, or handoff packet in the workspace.
- **Scope Filter**: Always verify actual Git branch, revision, and working tree BEFORE editing any file or executing tasks (see [Memory Policy](../core/memory-policy.md)). Never repeat already-answered interview questions or silently overwrite out-of-band edits made between sessions.

## Execution Steps

1. Announce `skill.resume` and read `.agents/START-HERE.md`, `.agents/state.md`, `.agents/decisions/overrides.md`, and the latest checkpoint or handoff packet.
2. Run `skill.context-recovery`: inspect live Git branch, HEAD commit, uncommitted changes, and file tree, comparing them against the checkpoint snapshot.
3. Reconcile any drift explicitly: if commits landed, branches changed, or files were edited externally since the checkpoint, summarize the delta and identify whether any dependent plans or approvals are affected.
4. Confirm active task ownership, unresolved blockers, pending approvals, and the exact next task to execute.
5. Resume execution cleanly on the confirmed next task (or ask the user to resolve a detected branch/conflict discrepancy first).

## Approval Gates

- Invoking `/resume` **never grants host permissions**, resets dirty user work, or re-authorizes invalidated approvals.
- If live state conflicts with a prior approved plan or introduces unapproved changes, pause dependent tasks and confirm direction with the user.

## Exit Evidence

- **Confirmed Next Task**: Live-vs-checkpoint reconciliation summary (branch, revision, dirty paths, drift findings), verified active overrides/approvals, and explicit confirmed next task ready to run.

## Fallback Behavior

- **Missing Checkpoint**: Fall back to `skill.context-recovery` using `.agents/state.md`, Git log, and existing repository files to reconstruct state honestly, or run [/init](./init.md) if `.agents/` is absent.
- **Branch or Dirty-Work Conflict**: Preserve all local edits untouched, report exact conflicting paths, and ask the user how to reconcile before making changes.
