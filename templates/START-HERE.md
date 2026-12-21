---
id: template.start-here
title: Start Here Template
kind: template
status: active
version: 0.1.0
aliases: [start-here-template]
tags: [template, project-state, continuity, bootstrap]
depends_on: []
related: [core.memory-policy, core.context-engineering, template.checkpoint, template.override]
updated: 2026-12-21
---

# Start Here Template

Instantiate this file at `.agents/START-HERE.md` inside a target project. Keep it concise—point to active artifacts instead of duplicating full task histories.

---

```markdown
# Start Here — <Project Name>

- **Project**: <project-name>
- **Product stage**: <prototype | experiment | MVP | personal | production | enterprise>
- **Supported languages (product UI / docs)**: <e.g., en-US, pt-BR>
- **Conversation language**: <user language>
- **Library version / pin**: <e.g., docs 0.1.0 (pinned | floating)>
- **Portable library locator**: <relative or logical clone reference; no personal local paths>

## Current Outcome and Approved Boundaries

- **Approved outcome**: <concise goal statement>
- **Explicit exclusions**: <out-of-scope items>
- **Active plan revision**: <revision ID and approval date, or "pending">

## Read First (Strict Startup Order)

1. Local state: `.agents/state.md`
2. Local constitution: `.agents/constitution.md` (if established)
3. Local overrides: `.agents/decisions/overrides.md`
4. Active ADRs: `.agents/decisions/index.md`
5. Active task card and contracts: `<path-to-active-task-or-contract>`

## Current Repository Snapshot

- **Last verified revision**: `<git-commit-sha>`
- **Working branch**: `<branch-name>`
- **Last completed milestone**: <summary>
- **Next safe action**: <exact next command or task>
- **Open blockers**: <none | list>

## Approvals Still Needed

- <none | list exact decision, revision, or gate awaiting user sign-off>

## Load Only Relevant References

- <canonical ID or relative doc link needed for current task>
```
