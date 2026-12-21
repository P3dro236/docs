---
id: skill.handoff
title: Cross-Agent and Cross-Tool Ownership Handoff
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-handoff, cross-tool-handoff]
tags: [continuity, handoff, multi-agent, cross-tool, worktrees, ownership]
depends_on: [core.memory-policy, core.orchestration-policy, core.git-policy, role.tech-lead, skill.checkpoint, skill.file-ownership]
related: [command.handoff, workflow.continuation, integration.obsidian, skill.resume, skill.review]
source_ids: [phase-0-spec, SRC-008]
updated: 2026-12-21
---

# Cross-Agent and Cross-Tool Ownership Handoff

## Trigger and Exclusions

- **Trigger**: Explicit `/handoff`, transferring active work between specialist agents, shifting a task across distinct coding harnesses (for example, Antigravity <-> Codex <-> Claude Code <-> OpenCode), or handing a completed implementation branch to an independent cross-model reviewer (`workflow.continuation`).
- **Exclusions**:
  - Never allow two harnesses or agents to edit overlapping files in the same working directory simultaneously; enforce branch/worktree isolation via [skill.file-ownership](../file-ownership/SKILL.md).
  - Never hardcode personal filesystem paths or require external personal vaults inside shared handoff packets; `.agents/` is the canonical portable continuity store (`CNF-04`).
  - Never embed secrets, OAuth tokens, or unredacted remote URL credentials in handoff notes.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [integrations/obsidian.md](../../integrations/obsidian.md) (only if optional Obsidian navigation is enabled for the project)
- Active task card, current Git branch/worktree status, and latest [skill.checkpoint](../checkpoint/SKILL.md)

## Inputs and Permissions

- **Required inputs**: Target recipient role or external harness, current branch/worktree & revision SHA, completed vs. pending scope, exclusive write boundaries, and literal last validation results.
- **Host permissions needed**: `workspace-write` (to persist checkpoint/handoff packet under `.agents/`) and read-only `local-git`.

## Ordered Procedure and Decision Points

1. **Stabilize local state before transfer**:
   - Ensure partial edits are saved cleanly (either cleanly committed on a dedicated feature/fix/refactor branch or explicitly itemized as dirty WIP files—respecting [core/git-policy.md](../../core/git-policy.md) and any local no-push override per `CNF-02`).
   - Run [skill.checkpoint](../checkpoint/SKILL.md) so `.agents/state.md` and `.agents/checkpoints/` hold portable state readable by any harness.
2. **Isolate concurrent cross-tool operation** (generalized from owned `SRC-008`):
   - When two harnesses operate on the same repository concurrently, require separate Git worktrees or dedicated branches with strictly disjoint write ownership from [skill.file-ownership](../file-ownership/SKILL.md).
   - For **cross-model independent review** (implementing in Harness A and reviewing in Harness B), hand Harness B read-only scope: exact branch/commit diff, approved acceptance criteria, and [skill.review](../review/SKILL.md) checklist.
3. **Assemble the recipient handoff packet**:
   - **Repository & Git Coordinates**: Portable workspace reference, exact branch/worktree name, and exact `HEAD` SHA.
   - **Portable Continuity Pointers**: `.agents/START-HERE.md`, `.agents/state.md`, latest checkpoint path, and `.agents/decisions/overrides.md` (plus optional Obsidian MOC pointer ONLY if the user configured one per [integrations/obsidian.md](../../integrations/obsidian.md)).
   - **Transferred Ownership & Exclusions**: Exact files/directories the recipient owns, exact shared files/areas strictly off-limits, and frozen contracts that must not drift.
   - **Verified Baseline & Outstanding Work**: Literal last test/lint/build commands and observed results, remaining ordered tasks, pending user approvals, and known blockers/attempt counts.
4. **Update `.agents/state.md` ownership**: Record the new owner/harness and transfer timestamp so no orphaned parallel ownership remains.

## Fallback When Tools Are Unavailable

- **Recipient harness has zero shared filesystem access**: Output a concise, self-contained copy-ready handoff prompt (using [skill.prompt-engineering](../prompt-engineering/SKILL.md) structure) containing exact diff stats, constraints, exclusions, and validation state.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Saved `.agents/` checkpoint + recipient handoff packet with exact branch/SHA, explicit write-path ownership and exclusions, literal last validation outputs, zero hardcoded personal paths or secrets, and updated owner in `.agents/state.md`.
- **Failure / stagnation behavior**: If two tools already created conflicting edits in the same working tree, halt transfer immediately, inspect `git status`/`git diff`, and reconcile cleanly before handing off.

## Local State Updates

- Updates `.agents/state.md` and writes/links handoff packet under `.agents/checkpoints/`.

## Related Knowledge and Sources

- Policies & Integrations: [core/memory-policy.md](../../core/memory-policy.md), [core/orchestration-policy.md](../../core/orchestration-policy.md), [integrations/obsidian.md](../../integrations/obsidian.md)
- Skills: [skill.checkpoint](../checkpoint/SKILL.md), [skill.resume](../resume/SKILL.md), [skill.file-ownership](../file-ownership/SKILL.md), [skill.review](../review/SKILL.md)
- Provenance: `phase-0-spec` (`MEMORY-POLICY.md`, `MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`) + generalized cross-tool isolation & cross-model review protocol from owned `SRC-008` (`CNF-02`, `CNF-04`).
