---
id: command.status
title: "Command: /status"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.status
aliases:
  - "/status"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.status
  - skill.context-recovery
  - workflow.continuation
  - template.start-here
tags:
  - status
  - tracking
  - visibility
---

# /status

## Command & Aliases

- **Canonical Command**: `/status`
- **Aliases**: None
- **Plain-English Invocation**: "Show current project status", "Check progress, branch state, and blockers", or "Reconcile saved state against the working tree."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.status`

## Preconditions & Scope Filter

- **Preconditions**: Read access to the workspace repository and `.agents/` state files (if initialized).
- **Scope Filter**: Strictly read-only inspection. Never modify files, reset Git state, or assume saved Markdown state is fresh without checking the real working tree.

## Execution Steps

1. Announce `skill.status` and read `.agents/START-HERE.md`, `.agents/state.md`, active task cards, recent checkpoints, and open findings/approvals.
2. Inspect actual Git state: active branch, HEAD revision, staged/unstaged/untracked dirty paths, and divergence from upstream (if configured and accessible).
3. Compare documented state against actual repository state, explicitly flagging any drift (e.g., uncommitted edits, switched branches, or outdated task statuses).
4. Summarize completed milestones, active work & file owners, pending user approvals, open findings/blockers, and the recommended next command.

## Approval Gates

- Invoking `/status` **never grants host permissions**, modifies repository files, or approves pending gates.

## Exit Evidence

- **Current Progress & Blockers**: Concise factual status snapshot citing live branch/revision, dirty paths, drift against `.agents/state.md`, open approvals/blockers, and exact next action.

## Fallback Behavior

- **Uninitialized `.agents/` Directory**: Report live Git/workspace status honestly and recommend running [/init](./init.md).
- **No Git Repository**: Report filesystem state and `.agents/` records, noting that Git verification is unavailable.
