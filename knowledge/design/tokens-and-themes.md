---
id: knowledge.design.tokens
title: "Design Tokens (DTCG 2025.10) and Multi-Mode Theming (Light, Dark, System, High-Contrast)"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [design-tokens, dtcg, style-dictionary, themes, dark-mode, light-dark, color-scheme, knowledge.design.themes]
covers: [knowledge.design.tokens, knowledge.design.themes]
tags: [design, tokens, themes, design-system, accessibility]
depends_on: [core.design-policy]
related: [knowledge.design.color, knowledge.design.accessibility, knowledge.design.responsive]
sources: ["https://www.designtokens.org/tr/2025.10/format/", "https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark", "https://www.w3.org/TR/WCAG22/"]
updated: 2026-12-21
---

# Design Tokens (DTCG 2025.10) and Multi-Mode Theming (Light, Dark, System, High-Contrast)

## Problem, Applicability, and Counterexamples

Eliminates hardcoded hex codes, magic spacing pixels, and fragile dark-mode overrides by storing visual decisions once as platform-agnostic semantic variables—allowing light, dark, system, high-contrast, and multi-brand themes to switch cleanly without rewriting components.

**When to use**: Every web, mobile, or desktop UI expected to support light/dark/system themes (`core/design-policy.md`), multiple surfaces, or iterative UI maintenance by humans and coding agents.

**When to avoid / Counterexamples**:
- Do not build a 400-token Style Dictionary multi-platform CI pipeline for a single-page disposable prototype; a single 30-line CSS custom-property token sheet (`tokens.css`) gives 90% of the benefit immediately.
- Never name semantic tokens by raw appearance (`--color-white`, `--color-gray-900`)—when dark mode inverts surfaces, `--color-white` resolving to `#121316` destroys developer comprehension!

**Prerequisites**: WCAG 2.2 AA contrast targets ([Accessibility in Design](./accessibility.md)) and perceptual color scale ([Color and Branding](./color-and-branding.md)).

## Mechanism and Worked Example

### Design Token Architecture and DTCG 2025.10 Format
**Verified specification baseline (Dec 2026)**: **Design Tokens Format Module `2025.10`** & **Resolver Module `2025.10`** (published October 28, 2025 by the W3C Design Tokens Community Group under W3C Community FSA — note: a stable industry community spec supported by Figma, Style Dictionary, Tokens Studio, and Penpot, *not* a W3C Standards Track Recommendation).
- **Three-tier token hierarchy** (use Tiers 1 + 2 by default; add Tier 3 only for large multi-team design systems):
  1. **Primitive / Reference Tokens** (`color.neutral.950`, `space.4`, `radius.md`): Raw scale values; **never consumed directly inside UI components**!
  2. **Semantic / Alias Tokens** (`color.surface.canvas`, `color.surface.elevated`, `color.text.primary`, `color.text.muted`, `color.border.subtle`, `color.action.primary`, `color.status.danger`): Named strictly by **UI intent**, pointing via aliases (`{color.neutral.950}`) to primitives. Components reference *only* semantic tokens!
  3. **Component Tokens** (`button.primary.bg`, `input.focus.ring`): Optional narrow overrides when a component needs an explicit contract beyond semantic defaults.
- **DTCG `2025.10` JSON syntax invariants**: All spec keys are `$`-prefixed (`$value`, `$type`, `$description`, `$extends`, `$root`); an object cannot contain both `$value` and child tokens; color values support structured wide-gamut objects (`{ "colorSpace": "oklch", "components": [...], "hex": "..." }`); recommended filenames are `*.tokens.json`.

### Light, Dark, System, and High-Contrast Theme Engineering
Per `core/design-policy.md`, every production UI must support **System default + explicit Light + explicit Dark overrides** cleanly:
1. **No Flash of Unstyled/Wrong Theme (FOUC/FOWT)**: On SSR/HTML pages, run a tiny synchronous inline `<script>` in `<head>` reading the persisted user preference (`"system" | "light" | "dark"`) and setting `data-theme="light|dark"` on `<html>` *before* first paint—while honoring `@media (prefers-color-scheme: dark)` automatically when set to `"system"`.
2. **Native OS Chrome Parity (`color-scheme`)**: Declare `color-scheme: light dark;` on `:root` (and `color-scheme: light;` or `dark;` on explicit overrides) so native scrollbars, form controls, `<select>` menus, and date pickers match the active theme automatically! Modern CSS `light-dark(lightVal, darkVal)` further simplifies dual-mode semantic token definitions.
3. **Dark Mode Is Not Color Inversion**:
   - Avoid pure `#000000` canvas with `#FFFFFF` body text (causes halation for astigmatic readers); prefer deep neutral charcoal surfaces (e.g., OKLCH `L=0.14–0.18`) with off-white text (`L=0.92–0.96`).
   - **Elevation via surface lightness, not dark drop shadows**: Dark shadows disappear on dark surfaces—signal elevated cards/popovers/modals in dark mode with subtly lighter surface steps (`surface.base` -> `surface.raised` -> `surface.overlay`) plus crisp subtle `1px` borders!
   - **Desaturate bright brand accents** slightly in dark mode so saturated blues/reds do not vibrate against dark backgrounds while still meeting WCAG 2.2 AA contrast (`>= 4.5:1` text, `>= 3:1` UI components).
4. **Forced Colors / High Contrast (`@media (forced-colors: active)`)**: Never strip native borders or focus outlines without using transparent borders (`border: 1px solid transparent`) or `outline` that Windows High Contrast / Forced Colors mode renders visibly!

**Worked Example (unexecuted DTCG 2025.10 token source + zero-flash dual-theme CSS variables):**

```json
{
  "color": {
    "$type": "color",
    "neutral": {
      "50":  { "$value": { "colorSpace": "srgb", "components": [0.98, 0.98, 0.985], "hex": "#fafafa" } },
      "950": { "$value": { "colorSpace": "srgb", "components": [0.08, 0.085, 0.095], "hex": "#141618" } }
    },
    "surface": {
      "canvas": { "$value": "{color.neutral.50}", "$description": "Primary page background (light mode)" }
    }
  }
}
```

```css
/* tokens.css (contrast calculated — system + explicit user light/dark + forced-colors safe) */
:root {
  color-scheme: light dark;
  --surface-canvas: light-dark(oklch(0.985 0.002 250), oklch(0.16 0.006 250));
  --surface-raised: light-dark(oklch(1 0 0), oklch(0.20 0.007 250));
  --text-primary:   light-dark(oklch(0.18 0.01 250), oklch(0.94 0.005 250));
  --text-muted:     light-dark(oklch(0.46 0.01 250), oklch(0.72 0.008 250));
  --border-subtle:  light-dark(oklch(0.88 0.005 250), oklch(0.30 0.008 250)); /* decorative only */
  --border-control: light-dark(oklch(0.60 0.01 250), oklch(0.58 0.01 250));
  --focus-ring:     light-dark(oklch(0.50 0.15 255), oklch(0.75 0.12 250));
  --text-disabled:  light-dark(oklch(0.62 0.008 250), oklch(0.55 0.008 250));
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }
:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; } /* outlines survive forced-colors */
```

**Focus and disabled states need their own tokens.** Contrast calculated against `--surface-canvas` and `--surface-raised`:

| Token | Light | Dark | Requirement |
|---|---|---|---|
| `--text-primary` | 18.0 / 18.8 | 16.3 / 15.2 | 4.5 for text |
| `--text-muted` | 6.8 / 7.1 | 7.8 / 7.3 | 4.5 for text |
| `--focus-ring` | 5.8 / 6.1 | 8.8 / 8.2 | 3 for the focus indicator |
| `--border-control` | 3.8 / 3.9 | 4.5 / 4.2 | 3 when the border identifies the control |
| `--border-subtle` | 1.4 / 1.4 | 1.4 / 1.3 | None: decorative only |
| `--text-disabled` | 3.5 / 3.6 | 4.0 / 3.7 | WCAG exempts disabled controls; stay readable anyway |

`--border-subtle` fails as the only boundary of an input, so do not use it there. Do not make a disabled state with `opacity`: it changes the contrast in a way no token test sees, and it fades the focus ring if the control stays focusable. State the reason for the disabled control in text, not only by color.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for CSS custom properties + DTCG JSON source; Medium when wiring automated Style Dictionary compilation to Web + iOS (Swift) + Android (Compose XML/Kt).
- **Performance & scalability**: CSS custom properties switch themes in a single root attribute flip with zero React/DOM tree re-rendering and zero extra JS bundle weight.
- **Testing strategy**: Programmatically verify WCAG 2.2 AA contrast ratios for *every* semantic `(text, surface)` and `(border/control, surface)` token pair across **both Light and Dark modes** in unit tests (never rely on brittle screenshot-vs-mockup pixel diffing—per `core/design-policy.md`!).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Hardcoding raw hex colors or `dark:bg-gray-900` scattered across 200 components instead of semantic tokens; forgetting `color-scheme: light dark` (blinding white scrollbars in dark mode!); flashing light mode for 300 ms before JS hydrates dark mode; using dark shadows as the only card boundary in dark mode (cards blend invisibly into the canvas!); stripping borders in ways that collapse under `forced-colors: active`.
- **Multi-agent guidance**: Give UI agents a short machine-readable `tokens.json` / `tokens.css` inventory and lint-ban raw hex/rgb literals inside component files (`stylelint` / ESLint) so agents stay 100% consistent across light and dark themes automatically.
- **Compatible approaches**: Pair with [Color and Branding](./color-and-branding.md), [Accessibility in Design](./accessibility.md), and [Responsive Design and Components](./responsive-and-components.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Two-tier semantic CSS custom properties (`tokens.css` using `light-dark()` + `data-theme` override) + automated contrast test script over token pairs.
- **Migration path**: Semantic `tokens.css` -> export/author canonical **DTCG `2025.10` `.tokens.json`** -> add Style Dictionary pipeline once Web + Mobile (iOS/Android) or multi-brand themes share one design system.
- **Validation checklist**:
  - [ ] Components reference semantic intent tokens only (zero hardcoded hex/rgb literals).
  - [ ] Supports `system` (`prefers-color-scheme`), explicit `light`, and explicit `dark` modes without FOWT.
  - [ ] `color-scheme` matches active mode and dark mode uses lightness steps + crisp borders for elevation.
  - [ ] Every `(text, surface)` and `(control, surface)` pair passes WCAG 2.2 AA contrast in both themes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.designtokens.org/tr/2025.10/format/ | W3C Design Tokens Community Group (DTCG) | Design Tokens Format Module 2025.10 (Oct 28, 2025 — Community Group Spec) | 2026-12-21 | Platform-agnostic JSON token format ($value, $type, $extends, $root, colorSpace) and Resolver theming |
| https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark | MDN Web Docs | CSS light-dark() & color-scheme Documentation (current) | 2026-12-21 | Dual-mode CSS color resolution honoring light/dark color-scheme and system preferences |
| https://www.w3.org/TR/WCAG22/ | W3C WAI | Web Content Accessibility Guidelines (WCAG) 2.2 Recommendation | 2026-12-21 | Mandatory text and non-text UI contrast ratios across all supported themes |
