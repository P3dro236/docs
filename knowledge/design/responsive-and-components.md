---
id: knowledge.design.responsive
title: "Responsive Web Design (Container Queries) and Accessible Component Architecture"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [responsive, mobile-first, container-queries, components, design-system, headless-ui, knowledge.design.responsive--composition, knowledge.design.components]
covers: [knowledge.design.responsive, knowledge.design.components]
tags: [design, responsive, components, mobile-web, accessibility]
depends_on: [core.design-policy, knowledge.design.tokens, knowledge.design.spacing]
related: [knowledge.design.accessibility, knowledge.design.reduced-motion]
sources: ["https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries", "https://www.w3.org/WAI/ARIA/apg/patterns/", "https://web.dev/blog/interop-2026"]
updated: 2026-12-21
---

# Responsive Web Design (Container Queries) and Accessible Component Architecture

## Problem, Applicability, and Counterexamples

Ensures every screen and reusable component adapts gracefully from 320px smartphones to ultrawide desktops—handling touch vs. mouse pointers, dynamic mobile browser viewports, and all interactive states without prop-explosion component monoliths.

**When to use**: Every web application (`core/design-policy.md` mandates mobile-web responsiveness by default) and every reusable UI component library.

**When to avoid / Counterexamples**:
- Do not build bespoke custom `<select>`, combobox, dialog, datepicker, or tooltip widgets from scratch using `<div>` + `onClick`—keyboard navigation, focus traps, ARIA live announcements, and screen-reader quirks take months to get right; adopt native HTML (`<dialog>`, Popover API) or audited headless primitives (**Radix UI**, **React Aria**, **Ark UI**, **Melt UI**, **Base UI**) styled with your tokens!

## Mechanism and Worked Example

### Mobile-First Responsive Design, Container Queries, and Pointer Adaptation
1. **Viewport Queries for Page Shell, Container Queries (`@container`) for Components**:
   - Use viewport media queries (`@media (min-width: 48rem)`) strictly for macro page-shell shifts (bottom tab bar / drawer on mobile -> persistent sidebar on desktop).
   - Use **CSS Container Queries (`container-type: inline-size` + `@container (min-width: 28rem)`)** inside reusable components so a `ProductCard` or `MetricTile` adapts cleanly whether dropped into a narrow 300px sidebar, a 2-column grid, or a full-width drawer—zero brittle viewport assumptions!
2. **Dynamic Mobile Viewports & Safe Areas**:
   - Replace `100vh` (which clips behind iOS Safari / Android Chrome dynamic address bars!) with **`100dvh`** (dynamic) or **`100svh`** (small stable viewport—best for hero sections that should not jump when the URL bar retracts!).
   - Respect notched/rounded mobile screens via `env(safe-area-inset-bottom)` / `env(safe-area-inset-top)` on fixed bottom bars and sticky headers.
3. **Input-Modality Adaptation (Never Assume Hover!)**:
   - Mobile/tablet touchscreens have **no hover**! Never hide critical row actions (Edit, Delete) exclusively behind `:hover` without a visible mobile/keyboard alternative.
   - Gate hover-only enhancements with `@media (hover: hover) and (pointer: fine)` and expand touch target comfort (`>= 44×44px`) under `@media (pointer: coarse)`.
4. **Responsive Data Tables**: Avoid squeezing 9 columns into 375px—either wrap in a clearly indicated keyboard-focusable horizontal scroll region (`overflow-x: auto; tabindex="0"`) with sticky first identifier column, or transform rows into stacked key-value cards on narrow containers.

### Component Architecture: Composition, States, and Headless Primitives
Design components as **composable, predictable state machines** rather than rigid monolithic mega-components:
- **Complete 8-state design checklist (mandatory on every interactive component!)**: `Default`, `Hover` (fine pointer), `Focus-Visible` (keyboard ring), `Active / Pressed`, `Disabled`, `Loading / Busy` (`aria-busy` preserving width so buttons never jump!), `Error / Invalid` (`aria-invalid` + linked `aria-describedby`), and `Empty / Zero-data` (helpful next action).
- **Composition over Boolean Prop Explosion**: Instead of `<Modal title="..." subtitle="..." showFooter hideClose icon="warn" primaryBtnText="..." />` with 25 boolean flags, compose small focused slots/subcomponents (`<Dialog><Dialog.Header>...</Dialog.Header><Dialog.Body>...</Dialog.Body></Dialog>`).
- **Native HTML & Headless Primitives first**: Prefer native `<button>`, `<a href>`, `<dialog>`, `<details>`, and HTML `popover` attributes; when richer composite widgets (Combobox, Tabs, Accordion, Menu, Toast, Slider) are needed, style an audited WAI-ARIA APG headless primitive library using your semantic tokens.

**Worked Example (unexecuted Container-Query responsive card + safe mobile viewport shell in CSS):**

```css
/* Unexecuted example — Component adapts to its own container, not the browser window */
.card-host { container-type: inline-size; }

.item-card {
  display: grid;
  gap: var(--space-3);
  grid-template-columns: 1fr;
}

@container (min-width: 26rem) {
  .item-card { grid-template-columns: 7rem minmax(0, 1fr) auto; align-items: center; }
}

.app-shell {
  min-height: 100svh;
  padding-bottom: env(safe-area-inset-bottom);
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low when built on native HTML + audited headless primitives + semantic tokens + Container Queries; Very High if hand-rolling custom ARIA focus traps, keyboard roving tabindex, and portal positioning from scratch.
- **Performance & scalability**: Container queries and native `<dialog>`/`popover` eliminate JS resize listeners and heavy portal/popper runtime bundles.
- **Testing strategy**: Test every component across all 8 states, keyboard navigation (Tab/Shift+Tab/Enter/Space/Escape/Arrows), narrow mobile (`320px`–`375px`) vs. desktop (`1280px`), and `axe-core` semantic accessibility checks—**never rely on automated screenshot-vs-mockup pixel diffing** (`core/design-policy.md`).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using `<div onClick>` instead of `<button>` (breaks keyboard activation, focus, and screen readers); using `height: 100vh` on mobile drawers/modals (clips submit buttons behind Safari bottom bar!); hiding delete/edit actions purely behind `:hover`; building mega-components with 30 boolean props; skipping `Empty`, `Loading`, `Error`, and `Focus-Visible` states during component authoring; using `display: none` to hide responsive desktop tables instead of adapting content cleanly.
- **Multi-agent guidance**: Provide agents a concise component inventory (`docs/design/components.md` listing approved primitives, slots, and forbidden raw `<div onClick>` patterns) and require all 8 states + `320px` reflow verification on every new UI component.
- **Compatible approaches**: Pair with [Accessibility in Design](./accessibility.md), [Spacing, Density, and Grids](./spacing-density-and-grids.md), and [Design Tokens and Themes](./tokens-and-themes.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Native HTML semantics (`<button>`, `<dialog>`, `popover`) + CSS Container Queries + 10–15 composable token-styled core primitives (Button, Input, Select, Dialog, Tabs, Toast, Table, Badge, Card, EmptyState) backed by an audited headless library for complex widgets.
- **Migration path**: Native HTML + tokens -> adopt audited headless primitives for composite widgets -> document component contracts & Storybook/playground interactive state matrix (testing behavior & a11y, not pixel diffs).
- **Validation checklist**:
  - [ ] Mobile web works cleanly from `320px` up using `svh`/`dvh`, `safe-area-inset`, and zero hover-only critical actions.
  - [ ] Reusable components adapt via CSS `@container` queries rather than hardcoded screen breakpoints.
  - [ ] Every interactive component implements all 8 states (including `focus-visible`, `loading`, `error`, and `empty`).
  - [ ] Complex widgets use native HTML (`<dialog>`/`popover`) or WAI-ARIA APG audited headless primitives.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries | MDN Web Docs | CSS Container Queries Documentation (Baseline Widely Available) | 2026-12-21 | Component-level @container inline-size responsiveness decoupled from viewport breakpoints |
| https://www.w3.org/WAI/ARIA/apg/patterns/ | W3C WAI | ARIA Authoring Practices Guide (APG) Patterns (current) | 2026-12-21 | Normative keyboard interaction, focus management, and ARIA state contracts for composite UI components |
| https://web.dev/blog/interop-2026 | web.dev (Google / Interop 2026) | Interop 2026: Anchor Positioning, Container Style Queries, Popover & Dialog (Feb 12, 2026) | 2026-12-21 | Modern interoperable native web UI primitives (popover, dialog, anchor positioning, container queries) |
