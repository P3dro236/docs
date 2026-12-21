---
id: skill.status
title: Verified Live Project Status Report
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-status, verified-status-report]
tags: [status, continuity, git, blockers, approvals]
depends_on: [core.memory-policy, core.git-policy, role.tech-lead]
related: [command.status, skill.context-recovery, skill.checkpoint, skill.resume, skill.handoff]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Verified Live Project Status Report

## Trigger and Exclusions

- **Trigger**: Explicit `/status` or user request for current progress, active tasks, blockers, pending approvals, or working-tree state.
- **Exclusions**:
  - Strictly read-only: NEVER modify code, run builds that mutate tracked files, or silently fix state drift during `/status`.
  - Never report saved `.agents/state.md` text as live truth without first checking the actual Git working tree and filesystem.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- Project `.agents/START-HERE.md`, `.agents/state.md`, active `.agents/tasks/` cards, `.agents/decisions/index.md`, and `.agents/audits/` summaries

## Inputs and Permissions

- **Required inputs**: Target workspace root.
- **Host permissions needed**: Strictly `read-only` (file reads + read-only `git status`, `git branch --show-current`, `git rev-parse --short HEAD`, `git log -n 5 --oneline`).

## Ordered Procedure and Decision Points

1. **Read recorded state**: Inspect `.agents/state.md`, active task cards, pending approvals, open audit findings, and pinned `docs` version (if present).
2. **Verify live Git and workspace reality**: Check current branch, `HEAD` SHA, staged/unstaged/untracked dirty files, and recent commits. Compare live state against `.agents/state.md` to spot any drift.
3. **Synthesize concise status report**:
   - **Repository & Revision**: Branch, `HEAD` SHA, clean vs. dirty file count, and drift flag (matched vs. diverged from `.agents/state.md`).
   - **Progress & Active Work**: Completed milestones, currently active task(s) with owners, and next ready task(s).
   - **Blockers & Pending Approvals**: Exact approval gates awaiting user response (plan revision, architecture shift, dead-code removal, `main` merge, deploy) and technical blockers with attempt counts.
   - **Open Quality/Security Findings**: Count of open blocking vs. non-blocking findings plus separate Functional/Visual/Security verdict states.
   - **Recommended Next Action**: Single clearest next command or step.

## Fallback When Tools Are Unavailable

- **Git unavailable**: Report recorded `.agents/state.md` and visible filesystem state, explicitly noting `git_working_tree: unverified`.
- **No `.agents/` directory**: Report live Git status and visible project structure, and recommend running [skill.init](../init/SKILL.md).

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Concise, factual status snapshot citing exact live branch/SHA, dirty-file status, drift check, active/next tasks, pending approvals, open findings, and zero unintended mutations.
- **Failure / stagnation behavior**: If `.agents/state.md` contradicts actual Git state, flag the discrepancy prominently and recommend [skill.context-recovery](../context-recovery/SKILL.md) before any edits.

## Local State Updates

- None (strictly read-only).

## Related Knowledge and Sources

- Policies: [core/memory-policy.md](../../core/memory-policy.md), [core/git-policy.md](../../core/git-policy.md)
- Skills: [skill.context-recovery](../context-recovery/SKILL.md), [skill.checkpoint](../checkpoint/SKILL.md), [skill.resume](../resume/SKILL.md)
- Provenance: `phase-0-spec` (`MEMORY-POLICY.md`, `SKILLS-INVENTORY.md`).
