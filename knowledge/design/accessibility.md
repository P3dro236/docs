---
id: knowledge.design.accessibility
title: "Accessible Visual & Interaction Design (W3C WCAG 2.2 AA & EN 301 549)"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [accessibility, a11y, wcag, wcag-2-2, wcag-aa, focus-visible, target-size, aria]
covers: [knowledge.design.accessibility]
tags: [design, accessibility, wcag-2-2, inclusive-design, compliance]
depends_on: [core.design-policy, knowledge.design.tokens]
related: [knowledge.design.color, knowledge.design.reduced-motion, knowledge.design.responsive]
sources: ["https://www.w3.org/TR/WCAG22/", "https://www.w3.org/WAI/standards-guidelines/wcag/changelog/", "https://www.w3.org/WAI/ARIA/apg/"]
updated: 2026-12-21
---

# Accessible Visual & Interaction Design (W3C WCAG 2.2 AA & EN 301 549)

## Problem, Applicability, and Counterexamples

Ensures software interfaces are perceivable, operable, understandable, and robust for people using keyboards, screen readers, screen magnifiers, switch controls, voice control, and high-contrast modes—while satisfying baseline accessibility standards (`WCAG 2.2 AA`, `EN 301 549` 2026 edition).

> **Regulatory Notice**: Technical guidance in this article aligns engineering and design with W3C WCAG 2.2 AA; legal compliance determinations under regional accessibility laws (such as the European Accessibility Act / EN 301 549, ADA, or Brazilian LBI) require qualified legal/accessibility counsel.

**When to use**: Mandatory baseline across **every** user-facing web, mobile, and desktop interface (`core/design-policy.md`).

**When to avoid / Counterexamples**:
- Never treat accessibility as a post-launch "overlay widget" plugin—third-party JS accessibility overlays fail to fix underlying DOM semantics, keyboard traps, or contrast defects and routinely worsen screen-reader usability.
- Never replace real semantic testing with automated pixel-screenshot comparison (`core/design-policy.md`).

## Mechanism and Worked Example

### WCAG 2.2 AA Design Requirements, Focus Visibility, Target Sizes, and Auditing
**Verified standard baseline (Dec 2026)**: **W3C WCAG 2.2 Recommendation** (adopted in the **2026 version of EN 301 549** per W3C WAI September 17, 2026 update; supersedes 2.1 while removing obsolete `4.1.1 Parsing`).

#### Core WCAG 2.2 AA Numeric & Structural Controls
| Criterion | Level | Concrete Design & Engineering Rule |
|---|---|---|
| **1.4.3 Contrast (Minimum)** | AA | Normal text `>= 4.5:1`; Large text (`>= 18pt` / `24px`, or `>= 14pt` / `18.66px` bold) `>= 3:1` |
| **1.4.11 Non-text Contrast** | AA | Interactive borders, input outlines, toggle states, icons, and chart bars `>= 3:1` against adjacent colors |
| **1.4.4 / 1.4.10 / 1.4.12** | AA | Survives `200%` text zoom, `320 CSS px` reflow with zero 2D scrolling, and custom text-spacing overrides |
| **2.4.7 & 2.4.11 Focus Visible / Not Obscured** | AA | High-contrast `:focus-visible` ring (`>= 2px`, `>= 3:1` contrast); focused element is **never** completely hidden behind sticky headers/footers/cookie banners (set `scroll-padding-top` / `scroll-margin-top`!) |
| **2.5.7 Dragging Movements** | AA | Every drag-and-drop or slider control provides a **single-pointer alternative** (e.g., Up/Down move buttons, "Move to..." menu, or numeric input) |
| **2.5.8 Target Size (Minimum)** | AA | Every interactive pointer target is at least **`24×24 CSS px`** (aim for **`44×44px`** AAA on primary mobile touch controls) unless spaced cleanly or inline text |
| **3.2.6 Consistent Help & 3.3.7 Redundant Entry** | A / AA | Keep help/support links in consistent relative placement; auto-populate or offer reuse of already-entered information within a multi-step flow |
| **3.3.8 Accessible Authentication (Minimum)** | AA | Never block password managers or paste (`onPaste` preventDefault is banned!); avoid cognitive-puzzle CAPTCHAs without an accessible alternative (prefer Passkeys/WebAuthn or magic links) |

#### Semantic HTML & ARIA First Rule
*"No ARIA is better than bad ARIA."* Use native elements (`<button>`, `<a href>`, `<input>`, `<label for>`, `<nav>`, `<main>`, `<dialog>`) before adding `role=` attributes. Ensure every icon-only button has an explicit accessible name (`aria-label` or visually hidden `.sr-only` text), every decorative icon sets `aria-hidden="true"`, every modal traps keyboard focus and restores focus to its trigger on close, and dynamic status banners use polite `aria-live="polite"` regions (never steal focus unexpectedly!).

**Worked Example (unexecuted WCAG 2.2 AA focus-not-obscured, target size, and skip-link CSS):**

```css
/* a11y.css (unexecuted example — WCAG 2.2 AA 2.4.11, 2.4.7, 2.5.8 baseline) */
html {
  scroll-padding-top: 5rem; /* Prevents sticky header from hiding focused elements (2.4.11) */
}

:focus-visible {
  outline: 2px solid var(--accent-primary);
  outline-offset: 2px;
}

.icon-button {
  min-width: 2.75rem;  /* 44px touch comfort (exceeds 24px AA minimum 2.5.8) */
  min-height: 2.75rem;
  display: inline-grid;
  place-items: center;
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low when designed into tokens, component primitives, and linting from day one; Very High to retrofit into a 100-screen app built from clickable `<div>`s and low-contrast palettes.
- **Performance & scalability**: Semantic HTML and native browser focus/landmark APIs actually *shrink* JS bundle sizes compared to reimplementing controls in JS.
- **Testing strategy**: Automated linters (`axe-core`, Playwright `@axe-core/playwright`, `eslint-plugin-jsx-a11y`) catch only ~30–40% of real barriers! Always combine CI `axe-core` gates with a 5-minute manual **keyboard-only walkthrough** (`Tab` / `Shift+Tab` / `Enter` / `Space` / `Esc`, checking sticky-header focus obstruction), `200%` zoom test, and periodic screen-reader spot checks (NVDA/VoiceOver/TalkBack).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Writing `*:focus { outline: none; }` without a `:focus-visible` replacement (catastrophic for keyboard users!); blocking paste inside password/OTP fields (fails WCAG `3.3.8`!); using sticky headers without `scroll-padding-top` (hides focused links on `Shift+Tab`, fails `2.4.11`); drag-only Kanban/list reordering without keyboard/button controls (fails `2.5.7`); low-contrast `placeholder` text used as the sole form label (disappears as soon as typing begins!); relying solely on automated `axe-core` scores to claim full WCAG 2.2 conformance.
- **Multi-agent guidance**: Gate every frontend PR on `eslint-plugin-jsx-a11y` + `@axe-core/playwright` integration assertions AND require a concise keyboard-navigation + contrast verification checklist in PR acceptance evidence.
- **Compatible approaches**: Pair with [Design Tokens and Themes](./tokens-and-themes.md), [Reduced Motion, Scroll, and Gestures](./reduced-motion-scroll-and-gestures.md), and `knowledge.quality.accessibility`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Native HTML semantics + `:focus-visible` + `scroll-padding-top` + `>= 24×24px` (`44×44px` primary) targets + AA contrast token checks + automated `axe-core` in CI + keyboard-only PR smoke check.
- **Migration path**: Fix contrast, focus rings, labels, and keyboard traps first -> add automated `axe-core` CI regression gate -> upgrade composite widgets to WAI-ARIA APG headless primitives -> schedule manual assistive-tech audits for critical user flows.
- **Validation checklist**:
  - [ ] Text (`>= 4.5:1`), large text (`>= 3:1`), and non-text UI boundaries (`>= 3:1`) pass in light and dark themes.
  - [ ] Full keyboard navigation works with visible `:focus-visible` rings unobscured by sticky chrome (`2.4.11`).
  - [ ] Pointer targets meet `>= 24×24 CSS px` (`2.5.8`); all drag interactions have single-pointer alternatives (`2.5.7`).
  - [ ] Authentication allows password managers/pasting (`3.3.8`); CI runs `axe-core` + manual keyboard check.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.w3.org/TR/WCAG22/ | W3C WAI | Web Content Accessibility Guidelines (WCAG) 2.2 Recommendation (updated Dec 12, 2024) | 2026-12-21 | Normative A/AA/AAA accessibility success criteria including 2.4.11, 2.5.7, 2.5.8, 3.2.6, 3.3.7, and 3.3.8 |
| https://www.w3.org/WAI/standards-guidelines/wcag/changelog/ | W3C WAI | WCAG 2 Overview Changelog (Sept 17, 2026) | 2026-12-21 | Adoption of WCAG 2.2 in the 2026 edition of EN 301 549 |
| https://www.w3.org/WAI/ARIA/apg/ | W3C WAI | ARIA Authoring Practices Guide (APG) (current) | 2026-12-21 | First rule of ARIA and canonical keyboard/focus contracts for web widgets |
