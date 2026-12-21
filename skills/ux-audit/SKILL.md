---
id: skill.ux-audit
title: Task-First UX and Accessibility Audit
kind: skill
status: active
version: 0.1.0
owner: role.visual-reviewer
aliases: [skill-ux-audit, usability-and-a11y-audit]
tags: [ux, audit, accessibility, wcag, heuristics, visual-review]
depends_on: [core.design-policy, core.quality-policy, role.visual-reviewer, template.finding]
related: [workflow.visual-design, workflow.audit-cycle, skill.unslop, skill.polish, skill.finding-triage]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Task-First UX and Accessibility Audit

## Trigger and Exclusions

- **Trigger**: Evaluating an implemented UI or interactive prototype against real user tasks, heuristics, and WCAG 2.2 AA accessibility (`workflow.visual-design`, `workflow.audit-cycle`), or before first release of a user-facing product.
- **Exclusions**:
  - Do NOT modify UI code directly during the audit; `role.visual-reviewer` operates read-only and routes findings to `role.ux-designer` or `role.frontend`.
  - Do NOT automate screenshot capture or pixel-diff comparison against mockups; use live inspection when available and mark unobserved visuals honestly as `unverified` per [core/design-policy.md](../../core/design-policy.md).
  - Do NOT conflate functional test passes with UX sign-off; visual/UX verdicts are independent from functional verdicts.

## Read Only These Prerequisites

- [core/design-policy.md](../../core/design-policy.md)
- [core/quality-policy.md](../../core/quality-policy.md)
- [templates/FINDING.md](../../templates/FINDING.md)
- Approved user journeys, design-system tokens/states, and target UI source files or live local preview URL

## Inputs and Permissions

- **Required inputs**: Target UI routes/components, approved primary user tasks and mistake-cost profile, design-system spec, and access to live preview (when available) or source code.
- **Host permissions needed**: Strictly `read-only` (code inspection + optional live interactive browser inspection when host provides it).

## Ordered Procedure and Decision Points

1. **Walk primary and high-risk user journeys**:
   - Trace each core task end to end across novice and expert paths.
   - Check whether high-frequency controls are immediately discoverable and whether destructive or costly actions have clear confirmation/undo affordances.
   - Verify dense professional interfaces are evaluated by workflow speed—never penalize legitimate operational density.
2. **Evaluate usability heuristics against real tasks**: Inspect Gestalt grouping, visual hierarchy, navigation familiarity (Jakob), decision load (Hick), target sizing/proximity (Fitts), error prevention, clear recovery microcopy, and status visibility (Nielsen).
3. **Audit WCAG 2.2 AA accessibility and resilience**:
   - Keyboard-only traversal, logical tab order, no keyboard traps, and clearly visible focus indicators.
   - Accessible names, semantic landmarks/headings, form labels/error associations, and ARIA accuracy.
   - Contrast across system, light, and dark themes; behavior under narrow/mobile screens, text zoom/reflow, localized text length, reduced motion, slow networks, and low-end devices.
4. **Verify edge-state completeness**: Confirm real handling for `loading`, `empty`, `partial`, `denied`, `error`, `retry`, `concurrent`, and `offline` UI states wherever relevant to the journey.
5. **Emit structured UX findings and separate visual verdict**:
   - Record each issue using [templates/FINDING.md](../../templates/FINDING.md) with stable ID, severity, exact component/route location, user-task impact, concrete remediation target, and observation status (`observed-live`, `static-code`, or `unverified`).
   - Issue an explicit UX/visual verdict (`pass`, `changes-requested`, or `blocked`) strictly separated from functional QA pass/fail status.

## Fallback When Tools Are Unavailable

- **Live browser inspection unavailable**: Audit markup semantics, ARIA attributes, CSS tokens, breakpoints, state handlers, and copy statically; mark rendered layout, focus-ring visibility, and live motion explicitly as `unverified` and supply a concise manual verification checklist.
- **Single-session host**: Disclose `self-review (independent visual reviewer pending)` honestly.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Journey-by-journey UX and WCAG 2.2 AA audit matrix marking every check `pass`, `fail`, `blocked`, `unverified`, or `inapplicable` with rationale, structured findings list, and separate visual verdict.
- **Failure / stagnation behavior**: Reopen any finding that fails recheck; escalate after 3 stagnant fix-review cycles without lowering severity to force passage.

## Local State Updates

- Saves audit findings under `.agents/audits/ux/` and links open items in `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Templates: [core/design-policy.md](../../core/design-policy.md), [core/quality-policy.md](../../core/quality-policy.md), [templates/FINDING.md](../../templates/FINDING.md)
- Skills: [skill.unslop](../unslop/SKILL.md), [skill.polish](../polish/SKILL.md), [skill.finding-triage](../finding-triage/SKILL.md)
- Knowledge to load on demand: Usability and accessibility criteria: [heuristics-usability-and-error-prevention](../../knowledge/ux/heuristics-usability-and-error-prevention.md), [cognitive-load-and-progressive-disclosure](../../knowledge/ux/cognitive-load-and-progressive-disclosure.md), [accessibility](../../knowledge/design/accessibility.md), [accessibility-testing](../../knowledge/quality/accessibility-testing.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`DESIGN-POLICY.md`, `QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`).
