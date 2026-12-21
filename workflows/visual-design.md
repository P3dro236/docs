---
id: workflow.visual-design
title: Visual Design & UX Review Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.ux-designer
skills:
  - skill.design
  - skill.prototype
  - skill.design-system
  - skill.unslop
  - skill.ux-audit
  - skill.polish
depends_on:
  - area.core
  - role.ux-designer
  - role.visual-reviewer
  - role.frontend
  - command.design
  - command.prototype
  - command.unslop
  - command.polish
related:
  - skill.design
  - skill.prototype
  - skill.design-system
  - skill.unslop
  - skill.ux-audit
  - skill.polish
  - workflow.new-project
  - workflow.new-feature
  - workflow.audit-cycle
  - template.finding
tags:
  - visual-design
  - ux
  - design-system
  - unslop
  - polish
---

# Visual Design & UX Review Workflow

## Trigger & Scope

- **Trigger**: Designing a substantial new user interface, major visual redesign, design-system creation, or end-to-end visual quality audit before shipping UI changes.
- **Expected Outcome**: An approved single production design direction, complete reusable design system targeting WCAG 2.2 AA and dual themes, task-grounded unslop/UX audit corrections, and an independent final visual polish verdict separate from functional QA.
- **Key Control**: Obtain explicit user approval for prototype work and chosen direction, retain only the chosen direction in production, and enforce a separate independent visual verdict.
- **Recorded Skips**: Skip `skill.prototype` only when the user decisively selects one direction directly from `/design` without needing a switchable preview—record the decision. For trivial token edits (e.g., changing a button color), bypass this full workflow per [Grill Me Policy](../core/grill-me-policy.md).

## Entry Preconditions

- Confirmed primary user tasks, audience, target devices/viewports, accessibility requirements, supported languages, and existing brand assets or visual references.
- **Blockers**: Unknown primary user tasks or uninspected brand constraints.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.design` ([/design](../commands/design.md)) | [UX Designer](../agents/ux-designer.md) | Inspect branding and references, map primary journeys and mistake costs, apply Gestalt/Nielsen/Hick/Fitts/Jakob heuristics, and present **three materially distinct directions** with rationale. |
| 2 | **Approval Gate (Prototype / Direction)** | User & [UX Designer](../agents/ux-designer.md) | User selects a single direction directly OR explicitly approves bounded prototype work (`skill.prototype`) to evaluate candidate directions interactively. |
| 3 | `skill.prototype` ([/prototype](../commands/prototype.md)) | [UX Designer](../agents/ux-designer.md) | Build isolated navigable previews with shared realistic scenarios and data (offering a variant switcher if undecided), then lock ONE single chosen direction for production. |
| 4 | `skill.design-system` | [UX Designer](../agents/ux-designer.md) | Define tokens, components, breakpoints (including mobile web), complete interaction/edge states, icons, typography, system + explicit light/dark themes, localization, reduced motion, and optional component gallery before production UI coding. |
| 5 | `skill.unslop` ([/unslop](../commands/unslop.md)) | [Visual Reviewer](../agents/visual-reviewer.md) | Evaluate generic cards, gradients, ornaments, spacing drift, vague copy, and hidden actions strictly by task impact (respecting project constraints and high density in professional tools). |
| 6 | `skill.ux-audit` | [Visual Reviewer](../agents/visual-reviewer.md) | Independently inspect implemented/prototyped journeys against primary user tasks, WCAG 2.2 AA contrast/keyboard/focus/accessible names, narrow screens, low-end devices, and slow networks. |
| 7 | `skill.polish` ([/polish](../commands/polish.md)) | [Visual Reviewer](../agents/visual-reviewer.md) | Execute final alignment, state-completeness, dual-theme, and restrained-motion polish pass, recheck all prior visual findings, and issue the separate visual verdict. |

## Explicit Approval Gates

- **Prototype Authorization**: Prototype construction is a bounded task requiring explicit user approval separate from full implementation (see [Design Policy](../core/design-policy.md)).
- **Direction Lock**: User explicitly chooses one direction before production implementation; unchosen prototype variants are discarded and never shipped.
- **Visual Sign-Off**: Independent [Visual Reviewer](../agents/visual-reviewer.md) can reject functionally working UI against approved visual/ergonomic criteria.

## File Ownership & Parallelism Rules

- [UX Designer](../agents/ux-designer.md) owns `.agents/design/`, design-system specs, and isolated prototypes.
- [Frontend Engineer](../agents/frontend.md) owns production component implementation against locked design tokens.
- [Visual Reviewer](../agents/visual-reviewer.md) remains strictly read-only on UI source code during `skill.unslop`, `skill.ux-audit`, and `skill.polish` reviews.

## Fallback Conditions

- **Live Browser Inspection Unavailable**: Do NOT rely on automated mockup-diff screenshot tooling as a fake substitute; inspect markup, tokens, CSS, and ARIA statically, mark rendered visual checks explicitly as `unverified`, and provide a manual inspection checklist.
- **Single-Session Host**: Execute design, implementation, and visual review sequentially, disclose self-review explicitly, and queue independent visual sign-off.
- **Upstream Unslop vs. Project Constraints**: Project domain requirements and [Design Policy](../core/design-policy.md) always prevail over generic stylistic rules.

## Exit Criteria & Evidence

- Documented chosen direction and complete design-system token/state specification.
- Clean production codebase containing only the chosen direction (zero leftover prototype variants).
- Rechecked unslop, UX-audit, and polish reports yielding an explicit separate visual verdict (`pass` or documented `unverified` surfaces).

## Rollback & Recovery Path

- Because prototypes live in isolated preview paths, discarding unchosen directions requires zero production rollback.
- Blocking visual/UX findings return to [UX Designer](../agents/ux-designer.md) or [Frontend Engineer](../agents/frontend.md) for root-cause token/layout correction and mandatory recheck; escalate after three stagnant polish loops.
