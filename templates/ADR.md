---
id: template.adr
title: Architecture Decision Record Template
kind: template
status: active
version: 0.1.0
aliases: [adr-template, decision-record-template]
tags: [template, architecture, adr, decisions]
depends_on: []
related: [core.memory-policy, core.grill-me-policy, template.plan, template.override]
updated: 2026-12-21
---

# Architecture Decision Record (ADR) Template

Instantiate this file under `.agents/decisions/ADR-NNNN-<slug>.md`. Retain superseded ADRs with explicit links to their replacements rather than deleting history.

---

```markdown
# ADR-NNNN — <Decision Title>

- **ID**: ADR-NNNN
- **Status**: `proposed` | `accepted` | `superseded` | `deprecated`
- **Scope**: <component, subsystem, or whole project>
- **Date**: <YYYY-MM-DD>
- **Supersedes**: <ADR-MMMM | none>
- **Superseded by**: <ADR-PPPP | none>

## Context and Constraints

<Describe the problem, product stage, relevant scale dimension, budget, platform constraints, and existing codebase facts.>

## Options Evaluated

| Option | Fit & Benefits | Drawbacks & Risks | Migration / Reversibility Effort |
|---|---|---|---|
| Option 1: <name> | <benefits> | <drawbacks> | <low / medium / high + notes> |
| Option 2: <name> | <benefits> | <drawbacks> | <low / medium / high + notes> |
| Option 3: <name> | <benefits> | <drawbacks> | <low / medium / high + notes> |

## Chosen Option and Rationale

<State the selected option and the primary evidence-backed reasons for choosing it over alternatives.>

## Affected Contracts and Consequences

- **Public interfaces / schemas affected**: <list or none>
- **Positive consequences**: <list>
- **Trade-offs and follow-up obligations**: <list>

## Approval and Evidence

- **Supporting evidence**: <benchmarks, docs, review notes, prototype links>
- **Approver**: <user or authorized role>
- **Approval date**: <YYYY-MM-DD>

## Revisit Trigger

- **Revisit when**: <concrete condition that invalidates this choice>
- **Replacement link**: <none | relative link to superseding ADR>
```
