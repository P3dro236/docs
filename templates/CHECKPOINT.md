---
id: template.checkpoint
title: Session Checkpoint Template
kind: template
status: active
version: 0.1.0
aliases: [checkpoint-template, handoff-template]
tags: [template, checkpoint, continuity, handoff, recovery]
depends_on: []
related: [core.memory-policy, core.context-engineering, prompt.recovery, template.start-here]
updated: 2026-12-21
---

# Session Checkpoint Template

Write this record at coherent task boundaries, before hitting context limits, or prior to handing off to another session or agent (for example, `.agents/checkpoints/CHK-YYYYMMDD-NN.md`). On resume, always verify actual Git state against this record before editing any file.

---

```markdown
# Checkpoint — <Project Name> (<YYYY-MM-DD>)

- **Project**: <project-name>
- **Active task ID**: <T-NNN | none>
- **Last verified commit**: `<git-sha>`
- **Working branch**: `<branch-name>`
- **Local dirty / untracked paths**: <clean | list of relative paths>

## Active Workers and File Ownership

| Worker / Role | Branch / Worktree | Owned Write Paths | Status |
|---|---|---|---|
| `<role.*>` | `<branch>` | `<paths>` | `active` / `waiting` / `done` |

## Approvals and Decision State

- **Approved plan revision**: <revision-id | none>
- **Affected ADRs / Overrides**: <ADR-NNNN, OVR-NNN | none>
- **Pending approvals**: <none | list exact pending gate>

## Progress and Current Blockers

- **Completed work**: <verified milestones>
- **Current failure or blocker**: <none | exact symptom and scope>
- **Attempted remedies**: <count (`X/3`) and brief outcomes>

## Verification Commands and Outcomes

| Command / Check | Scope | Result | Notes |
|---|---|---|---|
| `<command>` | <files or suite> | `pass` / `fail` / `blocked` / `unverified` | <summary> |

## Next Safe Action

- **Next action / command**: <single concrete step>
- **Intended recipient**: `<role.* | next-session>`
- **Prerequisites**: <checks to confirm before running>

## Context Reload Guidance

- **Reload**: <exact files needed to resume cleanly>
- **Skip**: <archived logs, completed branches, or irrelevant history>
```
