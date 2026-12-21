---
id: area.core
title: Core Policies Area
kind: area
status: active
version: 0.1.0
aliases: [core, core-policies]
tags: [area, policies, constitution, routing, governance]
depends_on: []
related:
  - core.constitution
  - core.routing
  - core.approvals
  - core.language
  - core.context-engineering
  - core.memory-policy
  - core.git-policy
  - core.quality-policy
  - core.security-policy
  - core.design-policy
  - core.grill-me-policy
  - core.orchestration-policy
updated: 2026-12-21
---

# Core Policies

`core/` holds the canonical operating constitution and cross-cutting policies that govern every workflow, role, skill, and command in `docs`.

These documents are loaded on demand from [AGENTS.md](../AGENTS.md) or referenced by specific skills and workflows. Keep local project exceptions in `.agents/decisions/overrides.md` rather than modifying shared policies for a single project.

## Policy Index

| File | Canonical ID | Scope |
|---|---|---|
| [constitution.md](constitution.md) | `core.constitution` | Eight non-negotiable operating rules for delivery, autonomy, quality, and honesty |
| [routing.md](routing.md) | `core.routing` | Portable intent resolution, skill announcements, precedence, and Markdown-only operation |
| [approvals.md](approvals.md) | `core.approvals` | Explicit approval gates, revision binding, and permission boundaries |
| [language.md](language.md) | `core.language` | Conversation localization vs. English repository, code, commit, and summary rules |
| [context-engineering.md](context-engineering.md) | `core.context-engineering` | Retrieval order, registry metadata contract, context budgeting, and worker packet scoping |
| [memory-policy.md](memory-policy.md) | `core.memory-policy` | Authority resolution order, three-store separation, overrides, and minimal `.agents/` initialization |
| [git-policy.md](git-policy.md) | `core.git-policy` | Local-first Git lifecycle, branching from `staging`, atomic commits, auto-push rules, and `main`/PR gates |
| [quality-policy.md](quality-policy.md) | `core.quality-policy` | Bounded review loop, critical TDD, code review standards, evidence matrix, and escalation |
| [security-policy.md](security-policy.md) | `core.security-policy` | Production readiness audit, OWASP ASVS / NIST SSDF mapping, severity blocking, and risk exceptions |
| [design-policy.md](design-policy.md) | `core.design-policy` | Task-first UX, three directions, accessibility/themes, Unslop integration, and visual review |
| [grill-me-policy.md](grill-me-policy.md) | `core.grill-me-policy` | Adaptive discovery dispatch, question filtering, branch guide, architecture comparison, and approval closing |
| [orchestration-policy.md](orchestration-policy.md) | `core.orchestration-policy` | Multi-agent hierarchy, resource budgets, DAG scheduling, file ownership, arbitration, and single-worker fallback |

## Precedence Reminder

Shared rules in `core/` are defaults, not rigid dogma. A documented, user-approved override in a project's `.agents/decisions/overrides.md` supersedes a shared rule for that project's declared scope (see [memory-policy.md](memory-policy.md#resolution-order)), except that no local override may bypass host permissions or fabricate verification evidence.
