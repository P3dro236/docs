---
id: command.polish
title: "Command: /polish"
kind: command
status: active
version: 0.1.0
owner: role.visual-reviewer
target_skill: skill.polish
aliases:
  - "/polish"
depends_on:
  - area.core
  - role.visual-reviewer
related:
  - skill.polish
  - skill.unslop
  - skill.ux-audit
  - role.frontend
  - role.ux-designer
  - workflow.visual-design
  - template.finding
tags:
  - polish
  - visual-review
  - accessibility
  - motion
---

# /polish

## Command & Aliases

- **Canonical Command**: `/polish`
- **Aliases**: None
- **Plain-English Invocation**: "Run final visual polish check", "Verify UI alignment, states, contrast, and motion", or "Render final visual verdict."

## Primary Owner & Target Skill

- **Primary Owner**: [Visual Reviewer](../agents/visual-reviewer.md) (`role.visual-reviewer`)
- **Target Skill**: `skill.polish`

## Preconditions & Scope Filter

- **Preconditions**: Functionally complete UI matching an approved design direction and design system, with prior `/unslop` and `skill.ux-audit` items addressed.
- **Scope Filter**: Focus on final micro-detail craft, alignment, spacing consistency, state completeness, dual-theme parity, WCAG 2.2 AA accessibility, and restrained motion—not major structural redesigns.

## Execution Steps

1. Announce `skill.polish` and verify reviewer independence from the frontend/UX author (disclosing single-session self-review if applicable).
2. Inspect alignment, typography hierarchy, spacing rhythm, icon sizing, and responsive reflow across desktop and narrow mobile viewports.
3. Verify all interaction and edge states: default, hover, focus-visible, active, disabled, loading, empty, partial, denied, error, retry, and offline where relevant.
4. Check system-default theme plus explicit light and dark modes for contrast compliance (WCAG 2.2 AA), keyboard traversal order, accessible names, and `prefers-reduced-motion` behavior.
5. Inspect transitions and motion for functional restraint without sluggishness or distraction on low-end devices.
6. Recheck all previously raised visual issues and issue a final visual verdict strictly separate from functional QA.

## Approval Gates

- Invoking `/polish` **never grants host permissions** or authorizes merges to `main` or production deployment.
- A failing visual verdict blocks visual sign-off even when all functional tests pass (see [Design Policy](../core/design-policy.md)).

## Exit Evidence

- **Final Visual Verdict**: Explicit visual sign-off (`pass`, `fail`, `blocked`, or `unverified` with exact unobserved surfaces), state/theme/accessibility checklist, and recheck confirmation for all prior visual issues.

## Fallback Behavior

- **Live Browser Inspection Unavailable**: Do not fabricate automated mockup-diff screenshots as proof; perform static CSS/token/DOM/ARIA checks, explicitly record rendered visual behavior as `unverified`, and provide a concise manual verification checklist for the user.
- **Major Structural Defect Found**: Halt micro-polish and route back to [/unslop](./unslop.md) or [/design](./design.md).
