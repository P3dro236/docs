---
id: knowledge.quality.accessibility
title: "Accessibility Quality Engineering: Automated Gates (`axe-core`) and Manual WCAG 2.2 AA Verification"
kind: knowledge
domain: quality
status: active
version: 0.1.0
aliases: [accessibility-testing, a11y-testing, axe-core, wcag-testing, screen-reader-testing, keyboard-testing]
covers: [knowledge.quality.accessibility]
tags: [quality, accessibility, wcag-2-2, testing, playwright]
depends_on: [core.design-policy, core.quality-policy, knowledge.design.accessibility]
related: [knowledge.quality.end-to-end, knowledge.frontend.forms, knowledge.design.reduced-motion]
sources: ["https://www.w3.org/TR/WCAG22/", "https://github.com/dequelabs/axe-core", "https://playwright.dev/docs/accessibility-testing", "https://www.w3.org/WAI/test-evaluate/preliminary/"]
updated: 2026-12-21
---

# Accessibility Quality Engineering: Automated Gates (`axe-core`) and Manual WCAG 2.2 AA Verification

## Problem, Applicability, and Counterexamples

Turns WCAG 2.2 AA accessibility from an aspirational policy into repeatable CI regression gates and lean manual QA checks—preventing inaccessible modals, missing form labels, contrast regressions, and broken keyboard traps from ever reaching users.

**When to use**: Every user-facing web, mobile, and desktop UI repository (`core/design-policy.md`).

**When to avoid / Counterexamples**:
- **Never claim "100% WCAG compliant" solely because `axe-core` or Lighthouse Accessibility scored 100/100**—automated rule engines reliably detect only **~30%–40% of real WCAG issues** (missing alt text, bad ARIA roles, static contrast), and **cannot judge** whether alt text is meaningful, whether keyboard focus order makes sense, whether a modal traps focus cleanly, or whether error copy actually helps a blind user!

## Mechanism and Worked Example

### Layered Accessibility Verification: Static Lint, `axe-core` CI, Keyboard, and Assistive Tech
Combine four fast, complementary layers so regressions are caught early without heavy QA overhead:

#### Layer 1 — Static & Unit Component Checks (Seconds, Every Commit)
- **Linting**: `eslint-plugin-jsx-a11y` (React), `eslint-plugin-vuejs-accessibility`, `svelte-check` built-in a11y warnings, or `@angular-eslint/template/accessibility` catch missing labels, clickable `<div>`s, missing `alt`, and invalid ARIA attributes right in the editor.
- **Role-based component tests**: Query elements via **Testing Library `getByRole` / `getByLabelText`**—if your test cannot find a button by its accessible role and name, neither can a screen reader!
- **Programmatic Token Contrast Check**: Assert every `(text, surface)` and `(border/control, surface)` semantic token pair meets WCAG 2.2 AA (`>= 4.5:1` / `>= 3:1`) across **both Light and Dark modes** in unit tests.

#### Layer 2 — Automated Browser DOM Audits in CI (`@axe-core/playwright`)
- Embed **`@axe-core/playwright`** (configured with `.withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])`) directly inside existing Playwright E2E journeys across **every key UI state**—not just the initial page load! Scan *after* opening modals/drawers, triggering form validation errors, switching to **Dark Mode**, and testing at **`375px` mobile width**!
- Track any known legacy third-party violations with explicit documented exclusions + remediation tickets rather than disabling the entire rule globally.

#### Layer 3 — Mandatory 5-Minute Manual Keyboard & Reflow Gate (Every UI Feature PR)
Before approving any interactive feature PR, verify six concrete behaviors manually (impossible to fully automate):
1. **Tab through the entire screen using keyboard ONLY** (`Tab`, `Shift+Tab`, `Enter`, `Space`, `Esc`, Arrow keys): Is every control reachable? Is `:focus-visible` unmistakable? Does focus ever get trapped or hidden behind a sticky header (`WCAG 2.4.11`)?
2. **Modal/Drawer Focus Lifecycle**: Opening moves focus inside; `Tab` stays trapped inside; `Esc` closes and **restores focus to the exact trigger button**!
3. **`200%` Browser Zoom & `320px` Reflow (`WCAG 1.4.4`, `1.4.10`)**: Zero horizontal page scroll and zero clipped/overlapping text.
4. **Reduced Motion & Forced Colors**: Toggle DevTools `prefers-reduced-motion: reduce` and `forced-colors: active`—verify vestibular animations stop and borders/focus rings remain visible.
5. **Dragging / Gesture Alternatives (`WCAG 2.5.7`)**: Verify every drag, swipe, or slider works cleanly with single clicks/keyboard.
6. **Meaningful Copy & Live Regions**: Verify alt text describes purpose (not `"image123.png"`), and dynamic toasts/errors announce cleanly without stealing focus.

#### Layer 4 — Periodic Assistive Technology & Real-User Verification
On major releases and critical flows (auth, checkout, onboarding, forms), run real screen-reader walkthroughs across canonical OS pairings: **NVDA + Firefox/Chrome (Windows)**, **VoiceOver + Safari (macOS/iOS)**, and **TalkBack + Chrome (Android)**—and involve users with disabilities in usability sessions whenever budget permits.

**Worked Example (unexecuted Playwright + `@axe-core/playwright` WCAG 2.2 AA dual-theme CI test):**

```typescript
// tests/e2e/a11y.spec.ts (unexecuted example — WCAG 2.2 AA automated audit across states & themes)
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const theme of ["light", "dark"] as const) {
  test(`invoices page and modal pass WCAG 2.2 AA in ${theme} theme`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: theme });
    await page.goto("/invoices");
    await page.getByRole("button", { name: "New invoice" }).click();
    await expect(page.getByRole("dialog")).toBeVisible();

    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();

    expect(results.violations).toEqual([]);
  });
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (adding `eslint-plugin-jsx-a11y` + `@axe-core/playwright` takes < 1 hour and runs in seconds inside existing E2E suites); manual 5-minute keyboard walkthroughs prevent expensive post-launch remediation sprints.
- **Performance & scalability**: Zero runtime overhead in production builds; `@axe-core/playwright` adds ~300–600 ms per audited page state in CI.
- **Testing strategy**: Fail CI on any *new* WCAG 2.2 A/AA `axe-core` violation in both Light and Dark themes, pair with Testing Library role-based queries, and attach a concise keyboard + zoom + reduced-motion PR checklist.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Auditing only the initial static landing page while ignoring open modals, dropdowns, error states, and Dark Mode; treating a clean `axe-core` score as complete WCAG 2.2 proof (misses ~60–70% of real barriers!); installing third-party "AI accessibility overlay" JS scripts (ineffective and widely criticized by blind/disabled users); testing accessibility only once a year right before an enterprise sales VPAT audit; using `aria-label` to silence linter errors with meaningless text like `aria-label="button"`.
- **Multi-agent guidance**: Mandate `@axe-core/playwright` (`wcag22aa`) checks across Light + Dark + open-dialog states in every frontend E2E suite, require role-based Testing Library queries, and surface explicit manual keyboard/screen-reader checks in `role.qa` / `role.visual-reviewer` sign-off criteria.
- **Compatible approaches**: Pair with [Accessibility in Design](../design/accessibility.md), [Contract and End-to-End Testing](./contracts-and-end-to-end.md), and [State and Forms](../frontend/state-and-forms.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Editor/CI a11y lint + role-based Testing Library queries + `@axe-core/playwright` (`wcag22aa`, Light & Dark, interactive states) + mandatory 5-minute keyboard/zoom/reduced-motion checklist on every UI PR.
- **Migration path**: Static lint + automated `axe-core` on critical routes -> expand to open dialogs/errors/mobile `375px` -> add periodic NVDA/VoiceOver/TalkBack audits & formal VPAT/ACR documentation for enterprise/public-sector releases.
- **Validation checklist**:
  - [ ] Static a11y lint and `@axe-core/playwright` (`wcag22aa`) run in CI across Light, Dark, and interactive states (modals, errors).
  - [ ] Component and E2E tests query controls by accessible role and label (`getByRole`, `getByLabel`).
  - [ ] Manual keyboard-only walkthrough verifies logical focus order, modal focus trap/restore, and unobscured sticky focus (`2.4.11`).
  - [ ] `200%` zoom, `320px` reflow, `prefers-reduced-motion`, and `forced-colors` verified with zero broken UI.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.w3.org/TR/WCAG22/ | W3C WAI | Web Content Accessibility Guidelines (WCAG) 2.2 Recommendation | 2026-12-21 | Normative A/AA success criteria verified across automated and manual testing layers |
| https://github.com/dequelabs/axe-core | Deque Systems | axe-core Automated Accessibility Testing Engine (current) | 2026-12-21 | Zero-false-positive automated WCAG 2.2 rule checking and empirical automation coverage bounds |
| https://playwright.dev/docs/accessibility-testing | Microsoft / Playwright | Playwright Accessibility Testing (@axe-core/playwright, current) | 2026-12-21 | Running scoped WCAG 2.2 AA scans across interactive states and color schemes in CI |
| https://www.w3.org/WAI/test-evaluate/preliminary/ | W3C WAI | Easy Checks — A First Review of Web Accessibility (current) | 2026-12-21 | Practical manual verification steps for keyboard navigation, headings, contrast, zoom, and media |
