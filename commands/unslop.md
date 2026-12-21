---
id: command.unslop
title: "Command: /unslop"
kind: command
status: active
version: 0.1.0
owner: role.visual-reviewer
target_skill: skill.unslop
aliases:
  - "/unslop"
depends_on:
  - area.core
  - role.visual-reviewer
related:
  - skill.unslop
  - skill.unslop-code
  - skill.ux-audit
  - skill.polish
  - role.ux-designer
  - role.frontend
  - workflow.visual-design
  - template.finding
tags:
  - unslop
  - design-review
  - ux
---

# /unslop

## Command & Aliases

- **Canonical Command**: `/unslop`
- **Aliases**: None
- **Plain-English Invocation**: "Audit the UI for generic design slop", "Remove visual clutter hurting user tasks", or "Evaluate generic choices against core tasks."

## Primary Owner & Target Skill

- **Primary Owner**: [Visual Reviewer](../agents/visual-reviewer.md) (`role.visual-reviewer`)
- **Target Skill**: `skill.unslop`

## Preconditions & Scope Filter

- **Preconditions**: Existing UI design, prototype, or frontend implementation, plus approved primary user tasks, brand constraints, and density requirements.
- **Scope Filter**: Evaluate generic patterns strictly by their **impact on primary user tasks** per [Design Policy](../core/design-policy.md). Project constraints and approved domain density prevail over any blanket stylistic ban (never strip dense visible controls from professional tools when doing so slows work). For pure backend/code simplification rather than UI, use `skill.unslop-code` via [/review](./review.md) or [/refactor](./refactor.md).

## Execution Steps

1. Announce `skill.unslop` and inspect the approved design direction, brand tokens, target user tasks, and current UI surfaces.
2. Audit layout and components for task-harming generic defaults: redundant nested cards, gratuitous gradients/ornaments, inconsistent spacing/typography rhythm, vague microcopy, buried primary actions, low contrast, weak hierarchy, or missing edge states.
3. Cross-check every critique against actual user tasks, domain conventions, and WCAG 2.2 AA accessibility—discard any purely stylistic nitpick that lacks task or readability impact.
4. Produce focused, actionable design corrections mapped to concrete components, tokens, or copy updates.
5. Hand corrections to the [UX Designer](../agents/ux-designer.md) or [Frontend Engineer](../agents/frontend.md) and recheck resolved items before proceeding to [/polish](./polish.md).

## Approval Gates

- Invoking `/unslop` **never grants host permissions** or authorizes abandoning an approved brand identity or design direction.
- Any correction that alters the user's chosen visual direction or product scope requires explicit user approval.

## Exit Evidence

- **Focused Design Corrections**: Prioritized task-grounded findings list with exact component/token targets, rationale tied to task friction or readability, and follow-up recheck checklist.

## Fallback Behavior

- **Live Rendering Unavailable**: Inspect component markup, CSS/tokens, layout geometry, and copy statically; clearly mark visual appearance checks as `unverified` pending live browser inspection.
- **Upstream Wrapper Conflict**: Local project constraints and [Design Policy](../core/design-policy.md) always prevail over generic upstream heuristics.
