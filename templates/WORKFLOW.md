---
id: template.workflow
title: Workflow Authoring Template
kind: template
status: active
version: 0.1.0
aliases: [workflow-template]
tags: [template, authoring, workflow, gates]
depends_on: []
related: [core.orchestration-policy, core.approvals, area.workflows, template.skill]
updated: 2026-12-21
---

# Workflow Authoring Template

Use this template when creating an ordered execution workflow under `workflows/<name>.md`. Workflows coordinate skills, role owners, explicit approval transitions, and honest fallbacks.

---

```markdown
---
id: workflow.<name>
title: <Workflow Title>
kind: workflow
domain: <domain>
status: draft
version: 0.1.0
aliases: [<aliases>]
tags: [workflow, <domain>]
owner: <role.*>
depends_on: [<acyclic-prerequisite-ids>]
related: [<related-skill-role-policy-ids>]
updated: <YYYY-MM-DD>
---

# <Workflow Title>

## Trigger and Expected Outcome

- **Trigger**: <when this workflow runs>
- **Expected outcome**: <verifiable end state>

## Entry Criteria and Blockers

- **Preconditions**: <required local state, approvals, or inputs>
- **Immediate blockers**: <conditions that prevent starting>

## Ordered Stages, Owners, and Skills

| Stage | Owner Role | Skill | Purpose | Skip Condition |
|---|---|---|---|---|
| 1 | `<role.*>` | `<skill.*>` | <what this stage achieves> | <recorded skip rule or "never"> |

## Approval Transitions

- <explicit approval gate(s) required between stages, bound to exact revision or artifact>

## Fallback Conditions

- <single-session honest disclosure, missing integration fallback, or offline handling>

## Recovery Path and Stop Conditions

- **Failure routing**: <which remediation loop handles failures>
- **Stop / escalation condition**: <3 stagnant attempts, unresolved blocker, or withheld approval>

## Completion Evidence and Handoff

- **Exit evidence**: <required checks, artifacts, and separate functional/visual verdicts where applicable>
- **Handoff target**: <next workflow, role, or checkpoint artifact>
```
