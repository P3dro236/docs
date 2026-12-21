---
id: control.core-routing
title: Core Routing Control Record
kind: control
status: active
version: 0.1.0
aliases: [routing-control]
tags: [control, routing, portability, precedence, skills]
depends_on: [core.routing, core.context-engineering, core.memory-policy]
related: [root.agents, area.commands, area.adapters, area.registry]
updated: 2026-12-21
---

# Control: Core Routing (`control.core-routing`)

Verifies that any Markdown-capable harness—with or without slash commands, hooks, or Python—can discover, route, prioritize, and execute `docs` procedures consistently while keeping startup context minimal.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Thin always-loaded bootstrap | [AGENTS.md](../AGENTS.md) | `Session Start Order`, `Authority Precedence`, `Portable Routing` |
| Intent resolution, plain-English fallback, and skill loading | [core/routing.md](../core/routing.md) | `Bootstrap Read Order`, `Intent Resolution Order`, `Portable Invocation Without Slash Commands`, `Skill Activation and Dependency Loading` |
| Context budgeting and registry contract | [core/context-engineering.md](../core/context-engineering.md) | `Startup Retrieval Order`, `Registry Metadata Contract` |
| Authority resolution order and local overrides | [core/memory-policy.md](../core/memory-policy.md) | `Resolution Order` |
| User-facing command and alias registry | [commands/README.md](../commands/README.md) | Exact command table, `/init-project` & `/initi-project` aliases, plain-English equivalents |
| Host adapter discovery & capability matrix | [adapters/README.md](../adapters/README.md) | Eight-host matrix and managed-block entry contract |

## Verification Criteria

1. **Thin bootstrap**: [AGENTS.md](../AGENTS.md) contains zero code examples and zero full registry dumps (verifiable with `scripts/budget.py`).
2. **Exact-first resolution**: Explicit commands and aliases (`/init-project`, `/initi-project`, `/grill-me`, `/doctor`, `/help`) resolve before contextual suggestions; plain-English equivalents work on hosts without slash commands.
3. **Visited-set loading and announcements**: Activated skills announce their name and concrete purpose briefly and load `depends_on` prerequisites once without cycles (`scripts/validate.py`).
4. **Precedence preservation**: Local overrides in `.agents/decisions/overrides.md` supersede personal defaults and shared library rules within their declared scope without altering host permissions.
5. **Catalog integrity**: `scripts/index.py` and `scripts/validate.py` confirm zero duplicate IDs, zero dangling relative links, and zero `depends_on` cycles.
