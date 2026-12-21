---
id: knowledge.design.spacing
title: "Spatial Systems, Task-Matched Density, and Modern CSS Grids / Subgrid"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [spacing, 4pt-grid, 8pt-grid, whitespace, density, grids, css-grid, subgrid, knowledge.design.density, knowledge.design.grids]
covers: [knowledge.design.spacing, knowledge.design.density, knowledge.design.grids]
tags: [design, spacing, density, grids, layout]
depends_on: [core.design-policy, knowledge.design.tokens]
related: [knowledge.design.responsive, knowledge.design.typography, knowledge.design.accessibility]
sources: ["https://www.w3.org/TR/css-grid-2/", "https://www.w3.org/TR/WCAG22/#reflow", "https://every-layout.dev/"]
updated: 2026-12-21
---

# Spatial Systems, Task-Matched Density, and Modern CSS Grids / Subgrid

## Problem, Applicability, and Counterexamples

Creates calm, structurally aligned layouts where related elements group visually without heavy box clutter—matching information density to the actual user task across both mobile screens and wide desktop monitors.

**When to use**: Every layout, page shell, card grid, form, dashboard, and component library.

**When to avoid / Counterexamples**:
- Do not wrap every group of 3 items inside nested bordered cards ("card-inside-card-inside-card soup") when clean whitespace and alignment express grouping far more clearly.
- Do not force huge airy marketing padding onto an expert financial table, IDE, or DAW mixer—nor cram dense 11px tables onto a casual mobile checkout flow (`core/design-policy.md`: density must serve the user task!).

## Mechanism and Worked Example

### Spacing Scales, Optical Rhythm, and Proximity Grouping
- **Base-4 / Base-8 geometric scale**: Anchor spacing tokens to `4px` (`0.25rem`) increments (`4, 8, 12, 16, 20, 24, 32, 48, 64, 96`) so padding, gaps, and icon sizes align cleanly on standard and HiDPI screens without random `13px` / `19px` / `27px` drift.
- **Law of Proximity spacing ratio**: Space **between** distinct groups MUST be visibly larger (at least `1.5x–2x`) than space **within** a group (e.g., `4px–8px` between a form label and its input, `16px–20px` between sibling fields, `32px–48px` between distinct form sections).
- **Prefer parent `gap` over child `margin` hacks**: Define inter-item rhythm on Flex/Grid containers via `gap` (`row-gap`, `column-gap`) rather than brittle `:last-child { margin-bottom: 0 }` overrides! Use CSS Logical Properties (`padding-inline`, `margin-block`) for clean RTL/localization readiness.

### Task-Matched Information Density (Compact vs. Comfortable)
Select density deliberately by user expertise and task frequency (never one-size-fits-all):
| Density Mode | Row Height / Vertical Padding | Ideal Product Archetype | Accessibility Floor |
|---|---|---|---|
| **Spacious / Editorial** | Generous section gaps (`48–96px`), airy cards | Landing pages, onboarding, reading/docs, consumer checkout | High readability, `>= 44px` primary touch targets |
| **Comfortable (Default)** | `40–48px` controls, `16–24px` container padding | Everyday SaaS apps, settings, mobile-first workflows | Meets WCAG `2.5.8` (`>= 24×24px`) & touch comfort easily |
| **Compact / High-Density** | `28–36px` table rows, `8–12px` gaps, crisp `1px` dividers | Power-user dashboards, observability consoles, IDEs, audio/DAW racks, finance tables | **Must still preserve `>= 24×24 CSS px` interactive target size** (or spacing exception) and `>= 4.5:1` contrast! |

For power-user web apps, expose an optional **Density token switch** (`comfortable` vs. `compact`) driven by a single root spacing multiplier token—never shrink font sizes below legible limits just to fake density!

### Layout Grids, Intrinsic Sizing, and CSS Subgrid
Move beyond rigid 12-column Bootstrap breakpoint scaffolding to **Intrinsic Web Design** (CSS Grid + Flexbox + `minmax()` + **Subgrid**):
- **Auto-fitting fluid grids (zero media queries!)**: `grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));` automatically adapts from 1 column on narrow phones (never overflowing horizontally thanks to `min(100%, ...)`) to 2, 3, or 4 columns on wider viewports!
- **CSS Subgrid (`grid-template-rows: subgrid`)**: Solves the classic misaligned card-grid problem—sibling cards with varying headline lengths automatically align their titles, descriptions, and bottom action footers across the exact same horizontal tracks!
- **Asymmetric app-shell grids**: Use named template areas (`sidebar main inspector`) with explicit bounded tracks (`minmax(220px, 260px) minmax(0, 1fr)`)—remember **`minmax(0, 1fr)`** (not bare `1fr`, which defaults to `minmax(auto, 1fr)` and lets wide code blocks or tables blow out horizontal page scroll!).

**Worked Example (unexecuted intrinsic auto-fit grid + CSS Subgrid aligned cards + density token):**

```css
/* layout.css (unexecuted example — zero-overflow intrinsic grid + Subgrid card alignment) */
:root {
  --space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem;
  --space-4: 1rem;    --space-6: 1.5rem; --space-8: 2rem;
  --density-pad: var(--space-4);
}
:root[data-density="compact"] { --density-pad: var(--space-2); }

.card-grid {
  display: grid;
  gap: var(--space-4);
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 17rem), 1fr));
}
.card {
  display: grid;
  grid-row: span 3;              /* Header, body, footer tracks align across siblings */
  grid-template-rows: subgrid;
  padding: var(--density-pad);
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (pure CSS Grid/Flex/tokens—zero grid-library JS or CSS bloat).
- **Performance & scalability**: Native CSS Grid & Subgrid compute layout cleanly in browser C++/Rust engines without JS resize observers.
- **Testing strategy**: Inspect layouts at `320px` (WCAG `1.4.10 Reflow` — zero horizontal scroll!), `375px` mobile, `768px` tablet, `1280px` laptop, and `1920px` ultrawide with both short and long localized labels.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using `1fr` instead of `minmax(0, 1fr)` in app shells (wide `<pre>`/tables cause horizontal overflow!); uniform equal spacing everywhere (destroys visual grouping—labels float equidistant between two inputs!); putting 12-column grids inside every tiny widget when Flexbox `gap` is simpler; sacrificing WCAG `2.5.8` `24×24px` target sizes in compact desktop tables; cramming 4 columns onto a `375px` mobile screen.
- **Multi-agent guidance**: Restrict UI agents to the project's spacing token scale (`--space-*`), enforce `gap` over child margin overrides, require `minmax(0, 1fr)` on flexible grid tracks, and match density explicitly to the target product archetype.
- **Compatible approaches**: Pair with [Responsive Design and Components](./responsive-and-components.md), [Typography and Hierarchy](./typography-and-hierarchy.md), and `knowledge.ux.gestalt`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Base-4/8 spacing tokens (`--space-1`..`--space-12`) + Flexbox `gap` + intrinsic `auto-fit` CSS Grid + `Subgrid` for aligned card rows.
- **Migration path**: Fixed spacing tokens -> intrinsic fluid Grid + Subgrid -> optional `comfortable`/`compact` density switch for data-heavy power-user views.
- **Validation checklist**:
  - [ ] All paddings and gaps come from the base-4/8 token scale (zero random pixel literals).
  - [ ] Inter-group spacing clearly exceeds intra-group spacing (`>= 1.5x–2x` proximity ratio).
  - [ ] Flexible grid tracks use `minmax(0, 1fr)` and pass `320px` reflow with zero unintended horizontal scroll.
  - [ ] Compact density modes preserve `>= 24×24px` interactive targets and AA contrast.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.w3.org/TR/css-grid-2/ | W3C CSS Working Group | CSS Grid Layout Module Level 2 (Subgrid — Candidate Recommendation) | 2026-12-21 | Intrinsic grid tracks, minmax(), and cross-sibling Subgrid track alignment |
| https://www.w3.org/TR/WCAG22/#reflow | W3C WAI | WCAG 2.2 — 1.4.10 Reflow (320 CSS px) & 2.5.8 Target Size (Minimum) | 2026-12-21 | Zero horizontal scroll at 320px width and 24x24px minimum interactive target sizes |
| https://every-layout.dev/ | Heydon Pickering & Andy Bell | Every Layout: Algorithmic Intrinsic CSS Layout | 2026-12-21 | Composing resilient Stack, Cluster, Sidebar, and Switcher layouts with gap and intrinsic sizing |
