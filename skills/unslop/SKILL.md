---
id: skill.unslop
title: Task-First UI Unslop Review Wrapper
kind: skill
status: active
version: 0.1.0
owner: role.visual-reviewer
aliases: [skill-unslop, unslop-wrapper, ui-slop-review]
tags: [ux, visual-review, unslop, design-policy, redline, wrapper]
depends_on: [core.design-policy, core.quality-policy, role.visual-reviewer, template.finding]
related: [command.unslop, workflow.visual-design, skill.design, skill.ux-audit, skill.polish, skill.unslop-code, area.vendor]
source_ids: [phase-0-spec, SRC-019]
updated: 2026-12-21
---

# Task-First UI Unslop Review Wrapper

## Attribution and Wrapper Boundary

This skill is the local `docs` integration wrapper for the **unslop** methodology created by **Damir Sokolovsky (`@heydamir`)** (`https://github.com/heydamir/unslop`), licensed under **Creative Commons Attribution 4.0 International (`CC-BY-4.0`, `https://creativecommons.org/licenses/by/4.0/`)**.

- Provenance and attribution record: [vendor/unslop/SOURCE.md](../../vendor/unslop/SOURCE.md) and [vendor/unslop/ATTRIBUTION.md](../../vendor/unslop/ATTRIBUTION.md).
- **Local policy adaptations (explicitly documented per CC BY 4.0)**:
  1. Replaces blanket aesthetic prohibitions with **task-impact evaluation** per [core/design-policy.md](../../core/design-policy.md).
  2. Enforces project constraints, brand identity, accessibility (WCAG 2.2 AA), and professional workflow density above generic stylistic preferences.
  3. Explicitly disables upstream automated Playwright screenshot capture and mockup-comparison tooling per [core/design-policy.md](../../core/design-policy.md).
  4. Applies proportionally to substantial UI work rather than forcing ceremony on trivial token edits.

## Trigger and Exclusions

- **Trigger**: Explicit `/unslop`, reviewing substantial new or redesigned UI surfaces for generic AI/template clutter, or running stage 5 of [workflows/visual-design.md](../../workflows/visual-design.md) before [skill.polish](../polish/SKILL.md).
- **Exclusions**:
  - Do NOT trigger for trivial, scoped visual edits (for example, changing a single token color or fixing a typo) unless explicitly requested.
  - Do NOT use for backend or pure code abstraction cleanup; use [skill.unslop-code](../unslop-code/SKILL.md).
  - Do NOT impose blanket bans on gradients, shadows, glassmorphism, color accents, expressive motion, icons, or high-density toolbars when they serve the approved brand direction or user task.
  - Do NOT automate screenshots or pixel comparison against mockups.

## Read Only These Prerequisites

- [core/design-policy.md](../../core/design-policy.md)
- [vendor/unslop/SOURCE.md](../../vendor/unslop/SOURCE.md)
- Approved design direction / design-system tokens in `.agents/design/` and the target UI screens/components

## Inputs and Permissions

- **Required inputs**: Target UI components/pages, primary user tasks and frequency/mistake-cost context, approved brand/design-system constraints, and optional live preview access.
- **Host permissions needed**: Strictly `read-only` when acting as independent `role.visual-reviewer`; corrections are routed to `role.ux-designer` or `role.frontend`.

## Ordered Procedure and Decision Points

### Phase 1 — Task-First Slop Audit

Inspect the target UI (via live inspection when available, or static markup/CSS/token analysis) and flag ONLY defects that demonstrably harm task comprehension, speed, hierarchy, accessibility, or brand coherence:

- Redundant nested card containers ("card inside card inside card") that waste viewport space and obscure grouping.
- Decorative gradients, glows, shadows, or ornaments that reduce contrast, distract from primary actions, or clash with the approved brand direction.
- Generic filler copy, vague button labels ("Submit", "Click here", "Manage"), or noisy marketing fluff inside operational workflows.
- Inconsistent spacing rhythm, weak primary vs. secondary action hierarchy, buried critical controls, or broken narrow-screen density.
- Missing or generic interaction/edge states (`loading`, `empty`, `error`, `focus-visible`, `disabled`).

**Task-Impact Gate**: Before keeping any finding, verify: *"Does this concretely impair the user's primary task, readability, accessibility, or approved brand direction?"* Discard purely stylistic nitpicks. Preserve high-density controls in professional tools whenever removing or hiding them would slow expert workflows.

### Phase 2 — Compact Grounded Direction Brief (5 Lines)

Before recommending edits, anchor the review in the project's approved direction (from [skill.design](../design/SKILL.md) / `.agents/design/`) using a concise 5-line brief—never inventing a conflicting aesthetic:

1. **Product & Core Task**: What the user is accomplishing and what error is costly.
2. **Tone & Character**: Brand personality and operational posture (e.g., dense workbench, calm consumer flow, editorial guide).
3. **Visual Grounding**: Approved brand palette, typography, and domain conventions.
4. **Surface & Hierarchy Rule**: How surfaces, borders, elevation, or accents separate primary actions from secondary chrome.
5. **Layout Anchor**: The dominant structural landmark users orient around across desktop and mobile viewports.

### Phase 3 — Nine Ordered Redline Passes (Scoped Strictly to Confirmed Defects)

Execute ONLY the passes that have confirmed findings from Phase 1 (skip clean passes with a brief note rather than forcing churn):

1. **Spacing**: Align vertical/horizontal rhythm, grouping proximity (Gestalt), and breathing room or deliberate professional density to design-system tokens.
2. **Color**: Verify semantic color meaning, contrast ratios (WCAG 2.2 AA), and dual-theme (`light`, `dark`, `system`) coherence without unmotivated accents.
3. **Icons**: Check consistent optical sizing, clear affordance, pairing with labels where ambiguity exists, and accessible names.
4. **Copy**: Replace vague, generic, or verbose microcopy with direct, domain-accurate labels, helper text, and actionable error messages.
5. **Typography**: Verify type scale hierarchy, line length, weight restraint, numeric alignment (`tabular-nums` for metrics), and truncation safety.
6. **Layout**: Eliminate redundant wrapper containers, improve primary-action discoverability, and verify narrow/mobile reflow without horizontal scroll traps.
7. **Details**: Verify borders, radii, alignment seams, focus rings, and complete interaction/edge states (`hover`, `active`, `focus-visible`, `disabled`, `loading`, `empty`, `error`).
8. **Visuals**: Ensure media, charts, illustrations, gradients, or surface effects support comprehension and meet contrast/readability standards under light and dark themes.
9. **Motion**: Verify transitions remain restrained and functional, provide clear state continuity, and honor `prefers-reduced-motion` (and any in-app reduced-motion setting).

### Phase 4 — Hand-Off and Recheck

- Emit concrete, component- and token-level correction items using [templates/FINDING.md](../../templates/FINDING.md).
- Route fixes to `role.ux-designer` or `role.frontend`.
- Require independent recheck of every resolved item before proceeding to [skill.polish](../polish/SKILL.md).

## Fallback When Tools Are Unavailable

- **Live browser inspection unavailable**: Inspect component markup, CSS tokens, responsive rules, and copy statically; mark visual appearance, rendered contrast, and live animation checks explicitly as `unverified` (never substitute automated screenshot diffing).
- **Upstream files pending fetch**: Proceed cleanly using this wrapper's documented task-first procedure and record `vendor/unslop/upstream/` as `pending-upstream-fetch` per [vendor/unslop/SOURCE.md](../../vendor/unslop/SOURCE.md).
- **Single-session host**: Disclose `self-review (independent visual reviewer pending)` honestly.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Completed Phase 1 task-impact audit, 5-line grounded direction brief, prioritized component/token corrections mapped across applicable passes, explicit `observed-live` vs. `unverified` markers, and recheck tracking.
- **Failure / stagnation behavior**: If recommended corrections would alter the user's approved brand identity or locked direction, stop and escalate for explicit user approval. Escalate after 3 stagnant review-fix rounds.

## Local State Updates

- Saves unslop findings under `.agents/audits/ux/unslop-<slug>.md` and links open items in `.agents/state.md`.

## Related Knowledge and Sources

- Policy & Attribution: [core/design-policy.md](../../core/design-policy.md), [vendor/unslop/SOURCE.md](../../vendor/unslop/SOURCE.md), [vendor/unslop/ATTRIBUTION.md](../../vendor/unslop/ATTRIBUTION.md)
- Workflows & Skills: [workflows/visual-design.md](../../workflows/visual-design.md), [skill.ux-audit](../ux-audit/SKILL.md), [skill.polish](../polish/SKILL.md), [skill.unslop-code](../unslop-code/SKILL.md)
- Provenance: `phase-0-spec` (`DESIGN-POLICY.md`, `SKILLS-INVENTORY.md`) + CC BY 4.0 attribution to `heydamir/unslop` (Damir Sokolovsky `@heydamir`), resolving `CNF-03` against sanitized local `SRC-019`.
