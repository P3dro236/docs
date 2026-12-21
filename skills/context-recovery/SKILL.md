---
id: skill.context-recovery
title: Live Project Context Recovery
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-context-recovery, drift-reconciliation]
tags: [recovery, continuity, git-reconciliation, state, existing-project]
depends_on: [core.memory-policy, core.git-policy, role.tech-lead, prompt.recovery]
related: [workflow.existing-project, skill.resume, skill.status, skill.init, template.checkpoint]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Live Project Context Recovery

## Trigger and Exclusions

- **Trigger**: Entering an existing project after time away, after an unexpected session crash/compaction, or when `.agents/state.md` / checkpoints may be stale compared to actual Git and filesystem state.
- **Exclusions**:
  - Do NOT use for brand-new empty repositories; use [skill.init](../init/SKILL.md).
  - Do NOT edit production code or silently discard uncommitted work during recovery.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- [prompts/RECOVERY.md](../../prompts/RECOVERY.md)
- Project `.agents/START-HERE.md`, `.agents/state.md`, active task card, latest checkpoint, and `.agents/decisions/overrides.md`

## Inputs and Permissions

- **Required inputs**: Target workspace root and any existing `.agents/` continuity records.
- **Host permissions needed**: `read-only` filesystem inspection and `local-git` read commands (`git status`, `git branch`, `git rev-parse HEAD`, `git log -n 10 --oneline`, `git diff --stat`). `workspace-write` only when updating `.agents/state.md` after reconciliation.

## Ordered Procedure and Decision Points

1. **Read saved project state in canonical order**: Load `.agents/START-HERE.md`, `.agents/state.md`, latest checkpoint, active task card, and `.agents/decisions/overrides.md`. Note the recorded branch, commit SHA, and last completed step.
2. **Inspect live repository ground truth**:
   - Check actual current branch, `HEAD` commit hash, uncommitted staged/unstaged changes, untracked files, and recent commits since the saved revision.
   - If optional Obsidian notes are configured for this project per [integrations/obsidian.md](../../integrations/obsidian.md), check only for noted architectural decisions without overriding `.agents/` or live code.
3. **Compute the drift delta**:
   - **Clean match**: Live branch and `HEAD` match saved state with zero unexplained dirty files -> ready to resume.
   - **Commits advanced**: Code moved ahead outside agent state -> inspect changed files/commits and determine which tasks or approvals are affected.
   - **Dirty or conflicted tree**: Uncommitted modifications or merge/rebase state present -> preserve everything untouched and surface exact file list to the user before editing anything.
   - **Missing or corrupted `.agents/` state**: Reconstruct factual state from Git history, manifests, docs, and tests; mark missing decision approvals as `unconfirmed`.
4. **Check approval validity**: If architecture, contracts, or scope changed since the saved plan revision, mark only dependent approvals as `invalidated` rather than re-opening unrelated settled choices.
5. **Present reconciled state and confirm next action**: Update `.agents/state.md` (if authorized and clean) or present the reconciliation report and await user confirmation when drift affects active work.

## Fallback When Tools Are Unavailable

- **Git unavailable**: Compare file timestamps, directory structure, and manifest versions against `.agents/state.md`; explicitly flag `git_reconciliation: unverified` and avoid destructive assumptions.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Reconciliation summary comparing saved revision vs. live `HEAD`/branch/dirty files, list of invalidated vs. intact decisions, and clear safe next step.
- **Failure / stagnation behavior**: Never silently `git reset`, `git checkout --`, or stash/drop unexplained dirty edits. If drift makes safe continuation ambiguous, pause and ask the user how to handle dirty files.

## Local State Updates

- Updates `.agents/state.md` with reconciled revision hash, branch, and drift notes once verified.

## Related Knowledge and Sources

- Policies & Prompts: [core/memory-policy.md](../../core/memory-policy.md), [prompts/RECOVERY.md](../../prompts/RECOVERY.md)
- Skills: [skill.resume](../resume/SKILL.md), [skill.status](../status/SKILL.md), [skill.checkpoint](../checkpoint/SKILL.md)
- Provenance: `phase-0-spec` (`MEMORY-POLICY.md`, `SKILLS-INVENTORY.md`).
