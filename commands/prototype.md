---
id: command.prototype
title: "Command: /prototype"
kind: command
status: active
version: 0.1.0
owner: role.ux-designer
target_skill: skill.prototype
aliases:
  - "/prototype"
depends_on:
  - area.core
  - role.ux-designer
related:
  - skill.prototype
  - skill.design
  - skill.design-system
  - workflow.visual-design
tags:
  - prototype
  - preview
  - ux
---

# /prototype

## Command & Aliases

- **Canonical Command**: `/prototype`
- **Aliases**: None
- **Plain-English Invocation**: "Build an interactive prototype of the approved directions", or "Create a switchable UI preview with shared scenarios."

## Primary Owner & Target Skill

- **Primary Owner**: [UX Designer](../agents/ux-designer.md) (`role.ux-designer`)
- **Target Skill**: `skill.prototype`

## Preconditions & Scope Filter

- **Preconditions**: Completed design directions from [/design](./design.md) and explicit user approval to spend effort building a bounded prototype (per [Design Policy](../core/design-policy.md) and [Grill Me Policy](../core/grill-me-policy.md)).
- **Scope Filter**: Prototype work is a bounded, disposable evaluation task strictly separate from full production implementation. Build only the approved candidate direction(s).

## Execution Steps

1. Announce `skill.prototype` and verify explicit user approval for the prototype scope and candidate direction(s).
2. Define shared realistic task scenarios, sample data (zero real user secrets or private material), and key edge states (`loading`, `empty`, `error`, narrow viewport, light/dark themes, reduced motion).
3. Build isolated navigable HTML/CSS or component previews for the approved direction(s). If the user is undecided between multiple directions, implement a clean variant switcher backed by the exact same shared data and tasks.
4. Keep prototype code strictly isolated from production modules so unchosen variants are trivially discarded once a direction is selected.
5. Verify interactive keyboard navigation, focus visibility, contrast, and responsive layout within host capabilities, marking any unobserved rendered checks `unverified`.
6. Present the prototype to the user and the [Visual Reviewer](../agents/visual-reviewer.md) to finalize a single chosen direction before full implementation.

## Approval Gates

- Invoking `/prototype` **never grants host permissions** and **never authorizes full production implementation**.
- Explicit approval is required before starting prototype construction, and a separate approval is required to lock the chosen direction for production (retaining only the chosen variant).

## Exit Evidence

- **Switchable Preview (If Undecided)**: Runnable isolated prototype covering shared scenarios and states, clear instructions to switch/evaluate variants, and explicit decision prompt to lock the single production direction.

## Fallback Behavior

- **No Local Preview Server or Browser Available**: Output self-contained static HTML/CSS files in an isolated preview directory with clear instructions for the user to open locally, and mark rendered inspection `unverified`.
- **Unapproved Prototype Request**: Pause and obtain explicit confirmation of prototype scope before writing prototype files.
