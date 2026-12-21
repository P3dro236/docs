---
id: template.skill
title: Skill Authoring Template
kind: template
status: active
version: 0.1.0
aliases: [skill-template]
tags: [template, authoring, skill, procedure]
depends_on: []
related: [core.routing, core.context-engineering, area.skills, template.knowledge]
updated: 2026-12-21
---

# Skill Authoring Template

Use this template when creating a new skill at `skills/<skill-name>/SKILL.md`. Replace every placeholder, assign a unique canonical ID (`skill.<name>`), keep `depends_on` strictly acyclic, and ensure all links use relative Markdown paths.

---

```markdown
---
id: skill.<name>
title: <Skill Title>
kind: skill
domain: <domain>
status: draft
version: 0.1.0
aliases: [<optional-aliases>]
tags: [<domain>, <topic>]
depends_on: [<acyclic-prerequisite-ids>]
related: [<related-knowledge-or-skill-ids>]
sources: [<optional-source-ids>]
updated: <YYYY-MM-DD>
---

# <Skill Title>

## Trigger and Exclusions

- **Trigger**: <exact user intents, commands, or workflow stages that activate this skill>
- **Exclusions**: <situations where this skill must NOT be used, and which narrower skill applies instead>

## Read Only These Prerequisites

- <minimal list of files or `.agents/` records to inspect before acting>

## Inputs and Permissions

- **Required inputs**: <artifacts, parameters, or project state>
- **Host permissions needed**: <read-only | workspace-write | local-git | network | none; note that Markdown never grants access>

## Ordered Procedure and Decision Points

1. <Step 1 — inspect before acting>
2. <Step 2 — decision point or approval gate if applicable>
3. <Step 3 — bounded execution>
4. <Step 4 — verification>

## Fallback When Tools Are Unavailable

- <honest degraded path when optional MCPs, Python, browser tools, or remotes are absent>

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: <concrete check, diff, test result, or artifact produced>
- **Failure / stagnation behavior**: <how to report failures honestly; escalate after 3 stagnant attempts>

## Local State Updates

- <which `.agents/` records to create or update, if any>

## Related Knowledge and Sources

- <relative links to canonical `knowledge/` or `core/` documents>
```
