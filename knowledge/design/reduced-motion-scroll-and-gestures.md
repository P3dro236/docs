---
id: knowledge.design.reduced-motion
title: "Reduced Motion, Scroll-Driven Interactions (Baseline 2026), and Accessible Touch Gestures"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [reduced-motion, prefers-reduced-motion, scroll, scroll-driven-animations, scroll-snap, gestures, touch-action, knowledge.design.scroll, knowledge.design.gestures]
covers: [knowledge.design.reduced-motion, knowledge.design.scroll, knowledge.design.gestures]
tags: [design, reduced-motion, scroll, gestures, accessibility, mobile-web]
depends_on: [core.design-policy, knowledge.design.accessibility, knowledge.design.motion]
related: [knowledge.design.responsive, knowledge.design.motion]
sources: ["https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/animation-timeline", "https://www.w3.org/TR/WCAG22/#dragging-movements", "https://www.w3.org/TR/pointerevents3/"]
updated: 2026-12-21
---

# Reduced Motion, Scroll-Driven Interactions (Baseline 2026), and Accessible Touch Gestures

## Problem, Applicability, and Counterexamples

Protects users with vestibular disorders from motion sickness, builds buttery compositor-thread scroll interactions without janky scroll-hijacking, and ensures touch/drag gestures remain accessible to mouse, keyboard, and motor-impaired users alike.

**When to use**: Every web/mobile UI featuring animations, sticky/scrollable containers, carousels, swipe actions, pull-to-refresh, or drag-and-drop interactions.

**When to avoid / Counterexamples**:
- **Never hijack native OS scroll physics** (overriding wheel inertia with synthetic JS smooth-scroll libraries)—scroll hijacking breaks browser find-in-page, keyboard PgUp/PgDn, momentum physics, accessibility tools, and mobile battery life!
- **Never make a swipe, pinch, or drag gesture the ONLY way** to complete a task (violates WCAG `2.5.1 Pointer Gestures` and `2.5.7 Dragging Movements`!).

## Mechanism and Worked Example

### Reduced Motion Engineering (`prefers-reduced-motion`)
Mandatory guardrail under `core/design-policy.md` and WCAG `2.3.3 Animation from Interactions`:
- **"Reduced motion" does NOT mean "zero feedback"**: Users enabling OS Reduced Motion are preventing **vestibular triggers**—large spatial translations, parallax, zooming, spinning, auto-playing background video, and sudden bounce/spring oscillations.
- **Correct adaptation pattern**:
  - Replace spatial slides/zooms/parallax with **instant state switches or subtle opacity cross-fades** (`100–150 ms`).
  - Disable `scroll-behavior: smooth`, auto-advancing carousels, and scroll-linked parallax/zoom effects completely.
  - Keep essential functional feedback (subtle focus rings, color/opacity state changes, static progress bars) intact!
  - Prefer **progressive enhancement** via `@media (prefers-reduced-motion: no-preference) { ... }` when defining decorative motion, so reduced-motion users receive the clean static layout by default!

### Scroll Architecture and CSS Scroll-Driven Animations (Baseline 2026)
- **CSS Scroll-Driven Animations (`animation-timeline`, `scroll()`, `view()`, `scroll-timeline`)**: **Verified Baseline 2026 Newly Available (since October 2026)** across latest Chrome, Edge, Firefox, and Safari! Links CSS `@keyframes` directly to scroll progress on the **compositor thread** with zero JS `window.addEventListener('scroll')` jank!
  - **Syntax invariant**: Declare **`animation-timeline` strictly AFTER the `animation` shorthand** (the shorthand resets `animation-timeline` back to `auto`!), and wrap decorative scroll animations inside `@media (prefers-reduced-motion: no-preference)`.
  - High-value functional uses: reading progress bar (`scroll(root)`), subtle scroll-shadow affordances indicating clipped overflow inside horizontally scrollable tables, and sticky header elevation cues.
- **Scroll Ergonomics**:
  - Use **`overscroll-behavior: contain`** on modal dialogs, drawers, and sidebars so scrolling to the bottom of a drawer never accidentally scrolls the background page ("scroll chaining")!
  - Use **`scroll-snap-type: x proximity`** (prefer `proximity` over rigid `mandatory` so tall items or zoomed text never get trapped unscrollable!) for touch carousels/galleries.
  - Use **`scrollbar-gutter: stable`** on primary scroll containers so opening a modal or toggling content length never causes jarring 15px horizontal layout jumps on Windows/Linux!

### Touch Gestures, Pointer Events, and WCAG 2.2 Single-Pointer Fallbacks
1. **Unify mouse, touch, and pen via W3C Pointer Events** (`pointerdown`, `pointermove`, `pointerup`, `pointercancel`, `setPointerCapture`) rather than duplicating fragile `touch*` + `mouse*` listeners.
2. **Coordinate cleanly with native browser scrolling (`touch-action`)**: Set `touch-action: pan-y` on horizontally swipeable cards/carousels (tells the browser to handle vertical page scroll natively without waiting on JS!) and `touch-action: none` *only* on localized canvas/drawing/slider surfaces.
3. **Mandatory WCAG 2.2 AA fallbacks**:
   - **2.5.1 Pointer Gestures**: Every multi-point gesture (pinch-to-zoom on a map/gallery) MUST have a single-pointer control (`+` / `-` zoom buttons).
   - **2.5.7 Dragging Movements**: Every drag interaction (Kanban cards, list reorder, range slider) MUST offer a single-pointer click/tap alternative (e.g., Up/Down move buttons, "Move to column..." dropdown, or numeric input) AND keyboard operation!
   - **2.5.2 Pointer Cancellation**: Trigger destructive/primary actions on **`click` / `pointerup`** (never `pointerdown`!), letting users slide their finger off a button to abort an accidental tap!

**Worked Example (unexecuted Baseline 2026 CSS scroll-progress bar gated by `prefers-reduced-motion: no-preference` + anti-scroll-chain drawer):**

```css
/* scroll.css (unexecuted example — Baseline 2026 scroll() timeline + safe drawer scroll) */
.drawer-body {
  overflow-y: auto;
  overscroll-behavior: contain; /* Prevents background page scroll chaining */
}

@keyframes grow-x {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}

@media (prefers-reduced-motion: no-preference) {
  .reading-progress {
    transform-origin: 0 50%;
    animation: grow-x linear both;
    animation-timeline: scroll(root block); /* MUST come after `animation` shorthand! */
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (native CSS `animation-timeline`, `overscroll-behavior`, `touch-action`, and `prefers-reduced-motion` delete hundreds of lines of flaky JS scroll/touch libraries!).
- **Performance & scalability**: Native CSS Scroll-Driven Animations run off the main thread at full refresh rate; if JS scroll listeners are ever unavoidable, always attach `{ passive: true }` so the browser never blocks scrolling waiting for `preventDefault()`.
- **Testing strategy**: Test every view with OS/DevTools **`prefers-reduced-motion: reduce`** emulated; test drawers for zero scroll chaining; test every drag/swipe/pinch widget using *only* single taps/clicks and keyboard keys.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Scroll-hijacking wheel inertia with JS smooth-scroll libraries; parallax/zooming animations firing when `prefers-reduced-motion: reduce` is enabled; declaring `animation-timeline` *before* `animation:` shorthand (silently reset to `auto`!); swipe-to-delete list rows with no visible button/menu alternative (fails WCAG `2.5.7` and desktop mouse usability!); firing actions on `mousedown`/`touchstart` instead of `click`/`pointerup` (fails WCAG `2.5.2`!); attaching non-passive `touchstart`/`wheel` listeners (stutters mobile scrolling!).
- **Multi-agent guidance**: Gate all decorative animations behind `@media (prefers-reduced-motion: no-preference)`, forbid JS scroll-hijacking libraries, and require a visible single-pointer + keyboard fallback on every swipe, drag, or pinch interaction.
- **Compatible approaches**: Pair with [Motion, Easing, and Transitions](./motion-easing-and-transitions.md), [Accessibility in Design](./accessibility.md), and [WebGL, 3D, and Galleries](./webgl-3d-and-gallery.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Native browser scrolling + `overscroll-behavior: contain` + `scrollbar-gutter: stable` + `@media (prefers-reduced-motion: no-preference)` CSS Scroll-Driven enhancements + explicit click/keyboard buttons paired alongside any optional touch swipe/drag.
- **Migration path**: Standard click/scroll interactions -> add `overscroll-behavior` & `touch-action` -> progressively layer Baseline 2026 CSS `scroll()`/`view()` cues and optional Pointer-Event gestures keeping button fallbacks permanent.
- **Validation checklist**:
  - [ ] `prefers-reduced-motion: reduce` eliminates spatial movement, parallax, auto-play, and smooth-scroll jumps while keeping essential feedback.
  - [ ] Native scroll physics remain un-hijacked; modals/drawers set `overscroll-behavior: contain`.
  - [ ] CSS Scroll-Driven Animations declare `animation-timeline` after `animation` shorthand and degrade cleanly.
  - [ ] Every swipe, drag, or multi-touch gesture has a verified single-pointer and keyboard alternative.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/animation-timeline | MDN Web Docs | CSS animation-timeline & scroll() — Baseline 2026 Newly Available (Oct 2026) | 2026-12-21 | Compositor-thread scroll-driven animations, Baseline 2026 status, and animation shorthand reset rule |
| https://www.w3.org/TR/WCAG22/#dragging-movements | W3C WAI | WCAG 2.2 — 2.5.1 Pointer Gestures, 2.5.2 Pointer Cancellation, 2.5.7 Dragging Movements & 2.3.3 Animation | 2026-12-21 | Single-pointer alternatives for drag/multi-point gestures and reduced-motion requirements |
| https://www.w3.org/TR/pointerevents3/ | W3C Pointer Events Working Group | Pointer Events Level 3 (Candidate Recommendation) | 2026-12-21 | Unified mouse/touch/pen event model and touch-action browser gesture coordination |
