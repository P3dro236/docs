---
id: knowledge.design.motion
title: "Purposeful UI Motion, Easing Curves, and Transitions (View Transitions API)"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [motion, animation, easing, cubic-bezier, springs, transitions, view-transitions, knowledge.design.easing, knowledge.design.transitions]
covers: [knowledge.design.motion, knowledge.design.easing, knowledge.design.transitions]
tags: [design, motion, easing, transitions, performance, ux]
depends_on: [core.design-policy, knowledge.design.tokens]
related: [knowledge.design.reduced-motion, knowledge.design.accessibility, knowledge.design.responsive]
sources: ["https://web.dev/baseline/2025", "https://web.dev/blog/interop-2026", "https://developer.mozilla.org/en-US/docs/Web/CSS/easing-function/linear", "https://web.dev/articles/animations-guide"]
updated: 2026-12-21
---

# Purposeful UI Motion, Easing Curves, and Transitions (View Transitions API)

## Problem, Applicability, and Counterexamples

Uses motion intentionally to preserve spatial continuity, confirm user actions, and direct attention smoothly at 60–120 fps—without delaying high-frequency tasks, causing main-thread layout thrashing, or triggering vestibular discomfort.

**When to use**: Communicating spatial state changes (drawer slide-in, accordion expand, tab indicator glide, route continuity, button press feedback, skeleton/loading reassurance) where motion measurably clarifies *what just changed and where it went*.

**When to avoid / Counterexamples**:
- Never block or delay repetitive power-user workflows (opening a command palette, switching dense dashboard tabs, typing search filters) with slow 500 ms theatrical entrance animations—per `core/design-policy.md`, motion serves the task, never vanity!
- Never animate non-composited layout properties (`top`, `left`, `width`, `height`, `margin`, `padding`) on continuous frame loops when `transform` and `opacity` achieve the exact effect at zero layout cost.

## Mechanism and Worked Example

### Purposeful UI Motion, Duration Budgets, and Compositor-Only Properties
- **Duration budgets (snappy, interruptible defaults)**:
  - *Micro-interactions* (hover, focus ring, toggle switch, button press): **`100–150 ms`**.
  - *Standard component transitions* (dropdowns, tooltips, tab indicators, toast enter): **`150–250 ms`**.
  - *Macro layout / route transitions* (modals, drawers, page view transitions): **`250–350 ms`** (exits should be ~20–30% faster than entrances—get out of the user's way immediately!). Never exceed `~450–500 ms` for routine functional UI transitions.
- **Compositor-only 60/120 fps rule**: Animate exclusively GPU-composited properties—**`transform`** (`translate`, `scale`, `rotate`), **`opacity`**, and selectively `clip-path` / `filter`—so animations stay off the main JS/Layout thread cleanly. Reserve `will-change: transform` sparingly right before active motion (putting `will-change` permanently on 500 elements wastes massive GPU texture RAM!).
- **Interruptibility**: Always prefer CSS transitions, Web Animations API, or physics springs over rigid uninterruptible timeline scripts so if a user hovers/clicks/closes mid-animation, motion reverses smoothly from the current visual position without jumping!

### Easing Curves, Springs, and CSS `linear()` Physics
Linear constant-speed motion feels mechanical and jarring (except continuous spinners or opacity fades):
- **Ease-Out (Deceleration — default for entrances & UI responses)**: Starts fast (feels instantaneously responsive!) and settles softly (`cubic-bezier(0.16, 1, 0.3, 1)` or `ease-out`).
- **Ease-In (Acceleration — for exits off-screen)**: Leaves cleanly (`cubic-bezier(0.4, 0, 1, 1)`).
- **Ease-In-Out (Asymmetric or symmetric — for on-screen repositioning/morphs)**: Smooth departure and arrival (`cubic-bezier(0.4, 0, 0.2, 1)`).
- **Springs & CSS `linear()`**: Physics-based springs (damping + stiffness) preserve velocity across interrupted gestures (ideal for drag sheets and mobile drawers); in pure CSS, the **`linear()` easing function** (Baseline Widely Available) lets you encode precomputed damped spring curves directly in design tokens with zero JS runtime!

### State Transitions and the View Transitions API
- **Discrete UI transitions (`@starting-style` & `transition-behavior: allow-discrete`)**: Modern CSS smoothly transitions elements entering/exiting `display: none` (`<dialog>`, Popover API) without JS setTimeout hacks!
- **View Transitions API (verified 2026 Baseline)**:
  - **Same-Document View Transitions (`document.startViewTransition(...)`)**: **Baseline 2025 Newly Available** across modern browsers—captures lightweight before/after snapshots to smoothly cross-fade or morph shared `view-transition-name` elements (e.g., list thumbnail -> detail hero) with progressive enhancement fallback (`if (!document.startViewTransition) { updateDom(); return; }`).
  - **Cross-Document MPA View Transitions (`@view-transition { navigation: auto; }`)**: Active Interop 2026 focus area enabling smooth transitions across standard multi-page HTML navigations without converting an MPA into a heavy SPA! Always pair with `@media (prefers-reduced-motion: reduce)` turning morphs into instant or minimal opacity fades ([Reduced Motion, Scroll, and Gestures](./reduced-motion-scroll-and-gestures.md)).

**Worked Example (unexecuted motion tokens + progressive View Transition helper in CSS/TS):**

```css
/* motion.css (unexecuted example — semantic duration & easing tokens) */
:root {
  --dur-fast: 120ms;
  --dur-base: 200ms;
  --dur-slow: 300ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
}

.drawer {
  transition: transform var(--dur-base) var(--ease-out), opacity var(--dur-base) var(--ease-out);
}

@media (prefers-reduced-motion: reduce) {
  :root { --dur-fast: 1ms; --dur-base: 1ms; --dur-slow: 1ms; }
}
```

```typescript
// Unexecuted example — progressive enhancement wrapper for Same-Document View Transitions
export function transitionView(updateDom: () => void): void {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced || !("startViewTransition" in document)) {
    updateDom();
    return;
  }
  document.startViewTransition(updateDom);
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for semantic CSS duration/easing tokens and progressive View Transitions; Medium if introducing heavy third-party JS physics animation libraries (audit bundle weight carefully—often CSS transitions + WAAPI replace 40 KB animation bundles completely!).
- **Performance & scalability**: Compositor-only `transform`/`opacity` animations stay locked at 60–120 fps even on budget Android phones; animating `box-shadow` or `width`/`height` triggers per-frame Paint/Layout repaints and drains battery.
- **Testing strategy**: Inspect Chrome/Firefox DevTools Performance panel verifying zero Layout/Paint thrashing during transitions, verify `prefers-reduced-motion: reduce` suppresses spatial translation cleanly, and ensure interrupted open/close clicks never leave stuck invisible overlays.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Slow 600–1,000 ms entrance animations delaying user input on high-frequency tools; animating `width`/`height`/`top`/`left` instead of `transform`; applying `transition: all 300ms` (accidentally animates layout shifts, theme switches, and borders unpredictably—always list exact properties!); omitting `prefers-reduced-motion` handling; putting permanent `will-change: transform` on hundreds of list items (GPU OOM on mobile!).
- **Multi-agent guidance**: Restrict motion to tokenized `--dur-*` and `--ease-*` variables, ban `transition: all`, require compositor-only properties, and mandate `prefers-reduced-motion` parity on every animated component.
- **Compatible approaches**: Pair with [Reduced Motion, Scroll, and Gestures](./reduced-motion-scroll-and-gestures.md), [Design Tokens and Themes](./tokens-and-themes.md), and [Accessibility in Design](./accessibility.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: 3 duration tokens (`120ms`, `200ms`, `300ms`) + 2 easing tokens (`--ease-out`, `--ease-in-out`) + compositor-only CSS transitions + progressive `document.startViewTransition()` + mandatory `prefers-reduced-motion` downgrade.
- **Migration path**: Snappy CSS transitions -> `@starting-style` native `<dialog>`/`popover` transitions -> progressive View Transitions for shared element continuity -> physics springs only where direct-manipulation gestures demand velocity continuity.
- **Validation checklist**:
  - [ ] Every motion element serves a clear spatial/feedback user purpose and stays `<= 350ms` for routine UI.
  - [ ] Animations target compositor-only properties (`transform`, `opacity`) with explicit property lists (zero `transition: all`).
  - [ ] View Transitions degrade gracefully on older browsers and honor `prefers-reduced-motion`.
  - [ ] Rapid mid-animation open/close interactions stay interruptible with zero stuck UI states.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://web.dev/baseline/2025 | web.dev (Google) | Baseline 2025 — Same-Document View Transitions (current) | 2026-12-21 | Same-document View Transitions API browser availability and progressive enhancement |
| https://web.dev/blog/interop-2026 | web.dev (Google / Interop 2026) | Interop 2026: View Transitions & Cross-Document Navigation (Feb 12, 2026) | 2026-12-21 | Cross-document view transitions, active-view-transition-type, and interoperability roadmap |
| https://developer.mozilla.org/en-US/docs/Web/CSS/easing-function/linear | MDN Web Docs | CSS Easing Functions: cubic-bezier() and linear() (current) | 2026-12-21 | Standardized CSS easing curves and spring approximations via linear() |
| https://web.dev/articles/animations-guide | web.dev (Google) | High-Performance CSS Animations (Compositor-Only Rendering) | 2026-12-21 | Avoiding layout/paint thrashing by restricting animations to transform and opacity |
