---
id: workflow.continuation
title: Session Continuity, Checkpoint & Handoff Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.tech-lead
skills:
  - skill.checkpoint
  - skill.handoff
  - skill.resume
depends_on:
  - area.core
  - role.tech-lead
  - command.checkpoint
  - command.handoff
  - command.resume
  - command.status
related:
  - skill.checkpoint
  - skill.handoff
  - skill.resume
  - skill.context-recovery
  - template.checkpoint
  - template.start-here
  - template.task
tags:
  - continuity
  - checkpoint
  - handoff
  - resume
  - context
---

# Session Continuity, Checkpoint & Handoff Workflow

## Trigger & Scope

- **Trigger**: Approaching host context limits, pausing work between sessions, switching machines/harnesses, rotating a stalled worker, or transferring ownership to another specialist or human collaborator.
- **Expected Outcome**: Zero lost decisions, zero repeated interview questions, sanitized portable restart packets, and verified Git/working-tree reconciliation before the next session edits a single file.
- **Key Control**: Always reconcile saved checkpoints against **actual live Git branch, revision, and dirty working tree** before resuming edits.
- **Recorded Skips**: Skip `skill.handoff` when the same operator pauses and resumes solo with only a `/checkpoint` -> `/resume` pair—record why.

## Entry Preconditions

- Active workspace with `.agents/START-HERE.md` and `.agents/state.md` (or active session context ready to persist).
- Remaining context budget sufficient to write a clean checkpoint (stop taking new tasks before context exhaustion per [Context Engineering](../core/context-engineering.md)).
- **Blockers**: Never silently discard uncommitted work or commit unredacted secrets/personal paths to make a checkpoint look clean.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.checkpoint` ([/checkpoint](../commands/checkpoint.md)) | [Tech Lead](../agents/tech-lead.md) | Stop starting new tasks, reach a coherent boundary, inspect actual Git branch, HEAD revision, dirty paths, verified tests, open blockers, active file ownership, and pending approvals, and save a sanitized packet ([Checkpoint Template](../templates/CHECKPOINT.md)) linked from `.agents/START-HERE.md`. |
| 2 | `skill.handoff` ([/handoff](../commands/handoff.md)) | [Tech Lead](../agents/tech-lead.md) | Build a minimal, self-contained recipient packet specifying owned write paths, explicit exclusions, applicable overrides, frozen contract versions, and pending independent reviews (never dumping full transcripts or unrelated projects). |
| 3 | `skill.resume` ([/resume](../commands/resume.md)) | [Tech Lead](../agents/tech-lead.md) (New Session / Recipient) | Read `.agents/START-HERE.md`, overrides, and latest checkpoint/handoff FIRST; run `skill.context-recovery` against live Git branch, commit hash, and dirty files; reconcile any out-of-band drift; confirm the next task before making any edits. |

## Explicit Approval Gates

- **Invalidated Approvals on Drift**: If live Git state diverged materially from the checkpoint (new commits, changed architecture, or edited scope), invalidate ONLY dependent approvals and confirm direction with the user before proceeding.
- **Dirty User Work**: Never `git reset`, overwrite, or silently delete uncommitted local edits discovered during `/resume`.

## File Ownership & Parallelism Rules

- Only the [Tech Lead](../agents/tech-lead.md) (or active session owner) writes `.agents/checkpoints/`, `.agents/handoffs/`, `.agents/state.md`, and `.agents/START-HERE.md`.
- Outgoing worker relinquishes write ownership of transferred paths upon saving the handoff packet; incoming recipient assumes ownership only after reconciling live Git state.

## Fallback Conditions

- **Host Has No Token Meter**: Take conservative checkpoints proactively at every major task or workflow stage boundary (see [Context Engineering](../core/context-engineering.md)).
- **Different Host Harness on Resume**: Rely strictly on portable relative Markdown links and plain-English task descriptions so any harness (including Markdown-only hosts) can execute `/resume`.
- **Missing Checkpoint File**: Reconstruct status via [/status](../commands/status.md) and `skill.context-recovery` from `.agents/state.md`, Git history, and workspace files, clearly marking unverified assumptions.

## Exit Criteria & Evidence

- Sanitized checkpoint/handoff file in `.agents/` containing zero secrets or local absolute user paths.
- Updated `.agents/START-HERE.md` pointing to the latest restart packet without duplicating full task histories.
- On resume: explicit live-vs-checkpoint reconciliation summary and confirmed next task ready to execute without repeating settled questions.

## Rollback & Recovery Path

- If an incoming session encounters conflicting dirty changes or an unexpected branch, pause edits immediately, report exact differing paths and commits to the user, and wait for reconciliation instructions rather than forcing checkout or resetting work.
