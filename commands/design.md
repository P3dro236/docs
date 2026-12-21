---
id: command.design
title: "Command: /design"
kind: command
status: active
version: 0.1.0
owner: role.ux-designer
target_skill: skill.design
aliases:
  - "/design"
depends_on:
  - area.core
  - role.ux-designer
related:
  - skill.design
  - skill.design-system
  - role.visual-reviewer
  - workflow.visual-design
  - workflow.new-project
tags:
  - ux
  - design
  - visual-directions
  - brand
---

# /design

## Command & Aliases

- **Canonical Command**: `/design`
- **Aliases**: None
- **Plain-English Invocation**: "Design the user experience and visual directions", "Map users and brand to journeys", or "Propose three distinct UI directions."

## Primary Owner & Target Skill

- **Primary Owner**: [UX Designer](../agents/ux-designer.md) (`role.ux-designer`)
- **Target Skill**: `skill.design`

## Preconditions & Scope Filter

- **Preconditions**: Confirmed primary user tasks, audience, target devices/viewports, accessibility targets, supported languages, and any existing brand assets or user-supplied visual references.
- **Scope Filter**: Bypass full three-direction exploration for small, bounded visual fixes (e.g., adjusting a single theme token). Run full direction design for substantial new user interfaces or major redesigns per [Design Policy](../core/design-policy.md).

## Execution Steps

1. Announce `skill.design` and inspect existing brand assets, tokens, UI code, and any supplied visual references before proposing any palette or layout.
2. Map primary user journeys by task frequency and mistake cost across novice, expert, mobile, assistive-technology, and limited-connectivity scenarios.
3. Decompose supplied visual references into hierarchy, grid, spacing, typography, contrast, density, and motion while preserving high density for professional tools when hiding controls would slow work.
4. Apply Gestalt grouping, Hick, Fitts, Jakob, and Nielsen heuristics directly against the real tasks.
5. Produce **three materially distinct design directions** (covering hierarchy, layout, color/dual themes, typography, density, and restrained motion) with trade-offs, rationale, and mockups or navigable specs as host capabilities permit.
6. Specify baseline accessibility (WCAG 2.2 AA), system-default + explicit light/dark themes, and `prefers-reduced-motion` support across all directions.

## Approval Gates

- Invoking `/design` **never grants host permissions** or authorizes prototype or production UI implementation.
- Selecting a direction—or approving a switchable multi-variant prototype via [/prototype](./prototype.md)—requires explicit user confirmation.

## Exit Evidence

- **Three Distinct Directions**: Documented user journeys, brand/reference decomposition, three materially different directions with rationale and trade-offs, and explicit prompt for user direction selection or prototype approval.

## Fallback Behavior

- **No Brand Assets or Visual References Supplied**: Derive three contrasting task-appropriate aesthetic directions transparently without defaulting to generic template cards/gradients.
- **Non-Visual Host (Text-Only)**: Deliver structured layout wireframes, token tables, and standalone HTML/CSS preview specs clearly noting that live browser rendering was not observed.
