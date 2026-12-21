---
id: skill.polish
title: Final Visual Polish and Independent Sign-Off
kind: skill
status: active
version: 0.1.0
owner: role.visual-reviewer
aliases: [skill-polish, final-visual-signoff]
tags: [ux, polish, visual-review, sign-off, states, motion]
depends_on: [core.design-policy, core.quality-policy, role.visual-reviewer, template.finding]
related: [command.polish, workflow.visual-design, skill.unslop, skill.ux-audit, skill.independent-recheck]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Final Visual Polish and Independent Sign-Off

## Trigger and Exclusions

- **Trigger**: Explicit `/polish` or the final stage of [workflows/visual-design.md](../../workflows/visual-design.md) once core UI functionality, design-system tokens, [skill.unslop](../unslop/SKILL.md), and [skill.ux-audit](../ux-audit/SKILL.md) corrections are complete.
- **Exclusions**:
  - Do NOT use `/polish` to compensate for broken information architecture, missing core user journeys, or unresolved functional bugs; route structural UX problems to [skill.design](../design/SKILL.md) or [skill.ux-audit](../ux-audit/SKILL.md).
  - Do NOT automate screenshot comparison against mockups per [core/design-policy.md](../../core/design-policy.md).
  - Do NOT merge functional and visual sign-off into a single vague "looks good"; emit an explicit separate visual verdict.

## Read Only These Prerequisites

- [core/design-policy.md](../../core/design-policy.md)
- [core/quality-policy.md](../../core/quality-policy.md)
- Prior findings from [skill.unslop](../unslop/SKILL.md) and [skill.ux-audit](../ux-audit/SKILL.md), design-system tokens, and target UI code / live preview

## Inputs and Permissions

- **Required inputs**: Implemented UI revision, list of resolved/open visual findings from prior passes, and design-system token definitions.
- **Host permissions needed**: Strictly `read-only` for independent sign-off (optional live browser inspection when available). Any polish fixes are executed by `role.frontend` / `role.ux-designer` and rechecked independently.

## Ordered Procedure and Decision Points

1. **Recheck every prior visual/UX finding first**: Verify each previously raised unslop and UX-audit item against the latest revision. Reopen any incomplete fix immediately.
2. **Execute the micro-detail polish checklist**:
   - **Alignment & spacing consistency**: Baseline alignment of labels/inputs/buttons, consistent icon-to-text optical alignment, grid/padding uniformity, and clean container edges.
   - **Interaction & edge states**: Confirm polished `hover`, `active`, `focus-visible`, `disabled`, `loading`, `empty`, `error`, and `retry` visuals with zero layout shift (CLS) or unstyled browser defaults.
   - **Dual-theme & contrast parity**: Check light, dark, and system-default themes for inverted borders, muddy shadows, illegible placeholders, or low-contrast focus rings.
   - **Responsive & overflow resilience**: Check narrow mobile viewports, long localized strings, truncation tooltips, and sticky header/footer overlaps.
   - **Restrained functional motion**: Confirm transitions feel crisp, serve spatial orientation, and degrade cleanly under `prefers-reduced-motion`.
3. **Classify remaining issues**: Distinguish blocking visual defects (broken layout, contrast failure, inaccessible focus, unreadable truncation) from minor optional polish refinements.
4. **Issue the independent visual verdict**: Record explicit `visual_verdict: approved | changes-requested | blocked` alongside exact revision hash, observed live checks vs. `unverified` checks, and zero unaddressed blocking items.

## Fallback When Tools Are Unavailable

- **Live rendering unavailable**: Inspect tokens, CSS, markup, and state logic statically; mark rendered pixel alignment, font rendering, and animation smoothness explicitly as `unverified` and provide a targeted manual inspection checklist.
- **Single-session host**: Explicitly label verdict `self-review (independent visual sign-off pending)`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Recheck closure of prior visual findings, completed alignment/states/theme/motion polish matrix, explicit `observed-live` vs. `unverified` markers, and final separate visual verdict tied to the exact revision.
- **Failure / stagnation behavior**: Reject functional work that fails approved visual/ergonomic criteria. Escalate to Tech Lead and user after 3 stagnant polish rounds.

## Local State Updates

- Updates `.agents/audits/ux/polish-<slug>.md` and records separate visual verdict in `.agents/state.md`.

## Related Knowledge and Sources

- Policy & Workflow: [core/design-policy.md](../../core/design-policy.md), [workflows/visual-design.md](../../workflows/visual-design.md)
- Skills: [skill.unslop](../unslop/SKILL.md), [skill.ux-audit](../ux-audit/SKILL.md), [skill.independent-recheck](../independent-recheck/SKILL.md)
- Provenance: `phase-0-spec` (`DESIGN-POLICY.md`, `SKILLS-INVENTORY.md`).
