---
id: template.task
title: Task Card Template
kind: template
status: active
version: 0.1.0
aliases: [task-template, task-card-template]
tags: [template, orchestration, task, ownership, evidence]
depends_on: []
related: [core.orchestration-policy, core.quality-policy, template.plan, template.checkpoint]
updated: 2026-12-21
---

# Task Card Template

Instantiate one card per delegated or tracked unit of work (for example, `.agents/tasks/T-NNN-<slug>.md`). A task is `ready` only when all predecessors have passed and its permitted write paths do not overlap any active owner.

---

```markdown
# Task T-NNN — <Task Title>

- **Task ID**: T-NNN
- **Parent task / plan revision**: <parent ID or plan rev>
- **Owner role**: `<role.*>`
- **Assigned model / profile**: <model name or consumption profile>
- **Status**: `pending` | `ready` | `in-progress` | `blocked` | `review` | `done`

## Approved Outcome and Exclusions

- **Outcome**: <verifiable deliverable>
- **Explicit exclusions**: <what this task must NOT modify or expand into>

## Inputs, Dependencies, and Contracts

- **Predecessor task IDs**: <none | T-XXX, T-YYY>
- **Selected skills**: `<skill.*>`
- **Contract versions**: <schema/interface name + version>
- **Applicable overrides**: <OVR-NNN | none>

## Branch and Write Ownership

- **Branch / worktree**: `<branch-name>` (`<worktree-id | main-workspace>`)
- **Permitted write paths**: <explicit exclusive paths>
- **Shared resource owner**: <integration owner if shared manifests/schemas exist>

## Execution Trace

- **Files consulted**: <relative paths>
- **Files changed**: <relative paths>
- **Key decisions**: <concise bullets>
- **Attempts on current blocker**: `0 / 3` (escalate after 3 stagnant attempts)
- **Failure evidence (redacted)**: <none | concise diagnostic output>

## Acceptance Checks and Results

| Criterion | Verification Method | Result | Notes |
|---|---|---|---|
| <criterion 1> | <command or inspection> | `pass` / `fail` / `blocked` / `unverified` / `inapplicable` | <evidence> |

## Handoff

- **Remaining work**: <none | exact pending items>
- **Next responsible role**: `<role.*>`
```
