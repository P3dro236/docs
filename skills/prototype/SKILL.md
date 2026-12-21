---
id: skill.prototype
title: Approved Interactive Prototype Exploration
kind: skill
status: active
version: 0.1.0
owner: role.ux-designer
aliases: [skill-prototype, switchable-prototype]
tags: [ux, prototype, exploration, preview, approval-gate]
depends_on: [core.design-policy, core.approvals, role.ux-designer, skill.design]
related: [command.prototype, workflow.visual-design, skill.design-system, skill.ux-audit]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Approved Interactive Prototype Exploration

## Trigger and Exclusions

- **Trigger**: Explicit `/prototype` or after [skill.design](../design/SKILL.md) when the user explicitly authorizes bounded prototype work to evaluate one or more design directions interactively.
- **Exclusions**:
  - Do NOT build prototypes without explicit user approval; prototyping is a bounded task separate from full implementation per [core/design-policy.md](../../core/design-policy.md) and [core/approvals.md](../../core/approvals.md).
  - Do NOT ship prototype variant switchers, mock stubs, or unchosen directions into production code.
  - Do NOT treat prototype approval as approval to start full production implementation.

## Read Only These Prerequisites

- [core/design-policy.md](../../core/design-policy.md)
- [core/approvals.md](../../core/approvals.md)
- Approved direction proposals from [skill.design](../design/SKILL.md) in `.agents/design/`

## Inputs and Permissions

- **Required inputs**: Explicit user authorization for prototype scope, candidate direction(s) to compare, realistic shared sample data, and target primary scenarios (including mobile/narrow viewport and key edge states).
- **Host permissions needed**: `workspace-write` inside an isolated prototype path (for example, `.agents/prototypes/` or an isolated preview branch/directory clearly separated from production source).

## Ordered Procedure and Decision Points

1. **Verify explicit prototype authorization**: Confirm the user approved bounded prototype work and which directions/scenarios are in scope. If unapproved, stop and request explicit confirmation.
2. **Isolate prototype artifacts**: Place navigable HTML/CSS/JS or isolated preview components strictly outside production routes so unchosen variants can be discarded cleanly with zero production drift.
3. **Use identical shared realistic scenarios and data**:
   - Feed every candidate direction the exact same realistic domain data (no "Lorem ipsum" hiding layout overflow or truncation failures).
   - Exercise the primary journey plus key edge states (empty, loading, validation error, long localized labels, narrow mobile screen, light/dark theme).
4. **Offer a switchable preview when undecided**: If the user is comparing two or three directions, provide a clean, unobtrusive variant switcher backed by the shared dataset so differences in task ergonomics, density, and hierarchy can be evaluated side by side.
5. **Present live inspection instructions**: Explain how to inspect the preview locally (never rely on automated screenshot diffing per [core/design-policy.md](../../core/design-policy.md)), highlight observed trade-offs, and ask the user to lock ONE direction.
6. **Lock the chosen direction and clean up**: Record the locked direction in `.agents/decisions/index.md` and confirm unchosen variants will NOT enter production code. Hand off to [skill.design-system](../design-system/SKILL.md).

## Fallback When Tools Are Unavailable

- **No interactive dev server / browser runtime**: Deliver self-contained static HTML/CSS preview files that open cleanly in any local browser, or static annotated layouts with an explicit `live_rendering: unverified` disclosure if HTML output is impossible.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Isolated navigable preview(s) sharing realistic domain data across primary + edge scenarios, explicit comparison guide, and recorded single-direction selection (or pending decision).
- **Failure / stagnation behavior**: If prototype exploration reveals that none of the directions support core user tasks cleanly, halt prototyping and return to [skill.design](../design/SKILL.md) with concrete ergonomic findings.

## Local State Updates

- Records prototype path, tested scenarios, and locked direction approval in `.agents/design/` and `.agents/decisions/index.md`.

## Related Knowledge and Sources

- Policy & Workflow: [core/design-policy.md](../../core/design-policy.md), [workflows/visual-design.md](../../workflows/visual-design.md)
- Skills: [skill.design](../design/SKILL.md), [skill.design-system](../design-system/SKILL.md)
- Provenance: `phase-0-spec` (`DESIGN-POLICY.md`, `GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`).
