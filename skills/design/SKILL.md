---
id: skill.design
title: Task-First UX and Brand Direction Design
kind: skill
status: active
version: 0.1.0
owner: role.ux-designer
aliases: [skill-design, ux-direction-design]
tags: [ux, design, branding, user-journeys, accessibility, heuristics]
depends_on: [core.design-policy, core.approvals, role.ux-designer]
related: [command.design, workflow.visual-design, skill.prototype, skill.design-system, skill.unslop, skill.ux-audit]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Task-First UX and Brand Direction Design

## Trigger and Exclusions

- **Trigger**: Explicit `/design`, designing a substantial new user interface, major visual redesign, or defining user journeys and visual direction for a product (`workflow.visual-design`).
- **Exclusions**:
  - Do NOT trigger heavy three-direction design ceremony for trivial, bounded visual edits (for example, adjusting a single button color or padding token); inspect existing tokens and verify contrast directly.
  - Do NOT build interactive prototypes without explicit user approval via [skill.prototype](../prototype/SKILL.md).
  - Do NOT impose blanket aesthetic bans; project constraints, brand identity, and task efficiency prevail per [core/design-policy.md](../../core/design-policy.md).

## Read Only These Prerequisites

- [core/design-policy.md](../../core/design-policy.md)
- [core/approvals.md](../../core/approvals.md)
- Settled user audience, primary journeys, supported languages, existing brand assets, and any user-supplied visual references in `.agents/decisions/`

## Inputs and Permissions

- **Required inputs**: Target users/roles, primary high-frequency tasks, cost of user mistakes, target platforms/viewports, existing brand assets or visual references, and density requirements.
- **Host permissions needed**: `read-only` to inspect existing UI/brand files; `workspace-write` to record design directions under `.agents/design/`.

## Ordered Procedure and Decision Points

1. **Map task reality before styling**:
   - Define the primary user journey, task frequency, and cost of mistakes.
   - Explicitly account for novice, expert, mobile/narrow-screen, limited-connectivity, low-end device, and assistive-technology scenarios.
   - Preserve dense visible controls in professional/operational tools whenever hiding them behind wizards or menus would slow core workflows.
2. **Inspect branding and decompose supplied references**:
   - Inspect existing logos, brand palettes, tone of voice, and product conventions BEFORE proposing colors or typography.
   - When the user provides visual references, decompose them into structural signals: hierarchy, grid, spacing rhythm, typography scale, contrast ratios, and motion restraint—never copy brand trademarks.
3. **Evaluate information architecture and ergonomics**:
   - Apply familiar navigation conventions and reduce unnecessary steps where helpful.
   - Check core flows against Gestalt grouping, Hick's Law, Fitts's Law, Jakob's Law, and Nielsen's usability heuristics grounded in actual user tasks.
4. **Produce three materially distinct directions** (for substantial new designs):
   - Present three genuinely different spatial, typographic, and interaction approaches—not merely three color swaps of the same layout.
   - For each direction, document task fit, hierarchy/grid rationale, accessibility and dual-theme readiness (system + light + dark), strengths, and trade-offs.
5. **Seek explicit direction lock or prototype approval**:
   - Ask the user to select ONE direction directly, OR explicitly approve bounded interactive prototyping under [skill.prototype](../prototype/SKILL.md) if undecided.
   - Never carry multiple competing visual directions into production code.

## Fallback When Tools Are Unavailable

- **No visual mockup renderer**: Deliver structured spatial wireframes, ASCII/Mermaid layout diagrams, concrete token tables, and component hierarchy breakdowns—explicitly marking live visual rendering as `unverified` until prototyped or inspected in a browser.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Task & scenario map, brand/reference decomposition, three materially distinct directions with task-grounded rationale (or scoped single-direction rationale for minor evolutions), and explicit approval prompt for direction lock or prototype authorization.
- **Failure / stagnation behavior**: If primary user tasks or existing brand constraints remain unknown, pause visual exploration and route targeted questions to [skill.grill-me](../grill-me/SKILL.md).

## Local State Updates

- Saves design brief and direction options under `.agents/design/directions-<slug>.md` and records approval status in `.agents/decisions/index.md`.

## Related Knowledge and Sources

- Policy & Workflow: [core/design-policy.md](../../core/design-policy.md), [workflows/visual-design.md](../../workflows/visual-design.md)
- Skills: [skill.prototype](../prototype/SKILL.md), [skill.design-system](../design-system/SKILL.md), [skill.unslop](../unslop/SKILL.md)
- Knowledge to load on demand: Interaction, visual and style choices; pick the one that matches the brief: [information-architecture](../../knowledge/ux/information-architecture.md), [interaction-laws-fitts-hick-jakob](../../knowledge/ux/interaction-laws-fitts-hick-jakob.md), [typography-and-hierarchy](../../knowledge/design/typography-and-hierarchy.md), [color-and-branding](../../knowledge/design/color-and-branding.md), and the directions listed under Styles in [the knowledge index](../../knowledge/README.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`DESIGN-POLICY.md`, `SKILLS-INVENTORY.md`).
