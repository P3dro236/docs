---
id: template.role
title: Role Card Authoring Template
kind: template
status: active
version: 0.1.0
aliases: [role-template, agent-role-template]
tags: [template, authoring, role, orchestration]
depends_on: []
related: [core.orchestration-policy, area.agents, template.workflow]
updated: 2026-12-21
---

# Role Card Authoring Template

Use this template when creating a specialist role definition under `agents/<role-name>.md`. Clearly separate what a role can approve versus what it must escalate.

---

```markdown
---
id: role.<name>
title: <Role Title>
kind: role
domain: <domain>
status: draft
version: 0.1.0
aliases: [<aliases>]
tags: [role, <domain>]
depends_on: [core.orchestration-policy]
related: [<related-skills-and-workflows>]
updated: <YYYY-MM-DD>
---

# <Role Title>

## Mission, Authority, and Exclusions

- **Mission**: <core accountability>
- **Decision authority**: <routine decisions this role may resolve autonomously>
- **Explicit exclusions (must escalate)**: <decisions reserved for Tech Lead, Arbiter, or User>

## Required Inputs and Allowed Write Paths

- **Required inputs**: <task card, contracts, overrides, evidence paths>
- **Allowed write paths**: <exclusive paths assigned in the task card; never edit unowned shared files>

## Applicable Skills and Contracts

- **Primary skills**: `<skill.*>`
- **Governing contracts**: <policies, schemas, or specifications>

## Deliverables and Completion Evidence

- **Accountable output**: <concrete artifacts>
- **Exit evidence**: <verifiable checks required before handoff>

## Delegation Limits, Escalation, and Independence

- **Delegation**: <whether sub-delegation is allowed within total budget>
- **Independence rule**: <e.g., never verify own fix; single session must disclose self-review>
- **Escalation trigger**: <3 stagnant attempts, conflicting specialist assessments -> `role.arbiter`, or user-commitment gate>
```
