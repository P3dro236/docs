---
id: template.override
title: Local Override Template
kind: template
status: active
version: 0.1.0
aliases: [override-template, exception-template]
tags: [template, override, precedence, governance]
depends_on: []
related: [core.memory-policy, core.routing, core.approvals]
updated: 2026-12-21
---

# Local Override Template

Append entries using this structure to `.agents/decisions/overrides.md` whenever a project intentionally departs from a shared `docs` rule. Local overrides survive library updates and take precedence over shared rules within their declared scope ([core/memory-policy.md](../core/memory-policy.md#recording-local-overrides-and-superseded-decisions)).

---

```markdown
## OVR-NNN — <Short Override Title>

- **Global rule ID**: `<canonical.id>` (e.g., `core.git-policy` or `knowledge.data.postgres`)
- **Library version at creation**: `<x.y.z>`
- **Status**: `active` | `expired` | `superseded`
- **Affected scope**: <files, modules, environments, or whole project>

### Replacement Rule

<Exact rule that applies locally instead of the shared default.>

### Why the Shared Default Failed Locally

<Concrete project evidence, constraint, or trade-off justifying the departure.>

### Authorization

- **User decision**: `approved`
- **Approver**: <user>
- **Date**: <YYYY-MM-DD>

### Lifecycle

- **Expiry or revisit trigger**: <date or measurable condition requiring re-evaluation>
- **Superseded record**: <none | OVR-MMM or ADR link>
```
