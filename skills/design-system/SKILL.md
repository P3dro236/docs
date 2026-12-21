---
id: skill.design-system
title: Design System Tokens and Component Specification
kind: skill
status: active
version: 0.1.0
owner: role.ux-designer
aliases: [skill-design-system, tokens-and-states]
tags: [design-system, tokens, components, themes, accessibility, responsive]
depends_on: [core.design-policy, core.quality-policy, role.ux-designer]
related: [workflow.visual-design, skill.design, skill.prototype, skill.unslop, skill.polish]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Design System Tokens and Component Specification

## Trigger and Exclusions

- **Trigger**: After a single design direction is approved and BEFORE production UI implementation begins (`workflow.visual-design`), or when formalizing inconsistent UI styling into shared tokens and component states.
- **Exclusions**:
  - Do NOT build a sprawling multi-theme component library for a tiny single-page utility; keep tokens and gallery proportional to real product reuse.
  - Do NOT lock tokens before brand assets and chosen visual direction are confirmed.

## Read Only These Prerequisites

- [core/design-policy.md](../../core/design-policy.md)
- Approved single visual direction from [skill.design](../design/SKILL.md) / [skill.prototype](../prototype/SKILL.md)
- Existing CSS/Tailwind/theme configuration and component files (if modifying an existing app)

## Inputs and Permissions

- **Required inputs**: Locked visual direction, brand palette/typography assets, target platforms/breakpoints, supported languages/scripts (including text expansion and RTL if applicable), and accessibility target (WCAG 2.2 AA for web).
- **Host permissions needed**: `read-only` to inspect existing tokens; `workspace-write` to publish token definitions and component specifications.

## Ordered Procedure and Decision Points

1. **Define semantic token layers**:
   - Separate primitive values from semantic tokens (`surface`, `text`, `border`, `accent`, `status/semantic`, `focus-ring`, `spacing`, `radius`, `elevation`, `z-index`, `typography`, `motion-duration/easing`).
   - Guarantee system-default theme support PLUS explicit light and dark themes with verified contrast pairs meeting WCAG 2.2 AA (4.5:1 normal text, 3:1 large text and non-text UI components/focus indicators).
2. **Specify responsive breakpoints and layout rules**:
   - Cover mobile web / narrow viewports, tablet, desktop, and high-density professional layouts where applicable.
   - Define target touch/pointer sizes, spacing rhythm, overflow/truncation behavior, and safe-area handling.
3. **Mandate complete component interaction and edge states**:
   - For every core component, specify `default`, `hover`, `active/pressed`, `focus-visible`, `disabled`, `loading`, `empty`, `partial`, `error`, and `read-only` states as applicable.
   - Specify accessible names, roles, keyboard traversal order, and visible focus rings.
4. **Define typography, iconography, localization, and motion rules**:
   - Specify font stack with crisp fallback metrics, readable line-height/measure, and numeric alignment (`tabular-nums` where metrics align).
   - Define consistent icon sizing, stroke/optical weight, and accessible labeling rules.
   - Account for localized label expansion and formatting rules.
   - Specify restrained functional transitions AND explicit reduced-motion behavior (`prefers-reduced-motion` + user setting support where relevant).
5. **Include a component gallery only when justified**: For multi-screen apps or shared frontend codebases, define a lightweight live showcase/gallery validating every state across light/dark themes and narrow screens; skip for small scoped projects with a brief note.

## Fallback When Tools Are Unavailable

- **No automated contrast or Storybook tooling**: Compute or document exact hex/oklch token pairings, provide CSS custom-property specifications, and mark live browser contrast/focus verification as `pending-live-check`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Token specification covering dual themes + system default, responsive breakpoints, typography/icon/motion/reduced-motion rules, complete interaction & edge-state matrix for core components, and WCAG 2.2 AA contrast checklist.
- **Failure / stagnation behavior**: Reject any token combination that fails WCAG 2.2 AA contrast or omits visible keyboard focus states; revise tokens before handing off to frontend implementation.

## Local State Updates

- Writes design-system specification under `.agents/design/design-system.md` (or updates the repository's canonical token files when implementation is authorized).

## Related Knowledge and Sources

- Policy & Workflow: [core/design-policy.md](../../core/design-policy.md), [workflows/visual-design.md](../../workflows/visual-design.md)
- Skills: [skill.design](../design/SKILL.md), [skill.unslop](../unslop/SKILL.md), [skill.polish](../polish/SKILL.md)
- Knowledge to load on demand: Tokens, components and accessible states: [tokens-and-themes](../../knowledge/design/tokens-and-themes.md), [responsive-and-components](../../knowledge/design/responsive-and-components.md), [accessibility](../../knowledge/design/accessibility.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`DESIGN-POLICY.md`, `SKILLS-INVENTORY.md`).
