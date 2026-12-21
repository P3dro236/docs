---
id: knowledge.design.svg
title: "Vector Graphics (SVG) and 2D Immediate-Mode Rendering (HTML Canvas)"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [svg, vector-graphics, svgo, icon-sprites, canvas, 2d-canvas, offscreencanvas, hidpi, knowledge.design.canvas]
covers: [knowledge.design.svg, knowledge.design.canvas]
tags: [design, svg, canvas, graphics, performance, security]
depends_on: [core.design-policy, core.security-policy, knowledge.design.accessibility]
related: [knowledge.design.webgl, knowledge.security.cors, knowledge.design.color]
sources: ["https://www.w3.org/TR/SVG2/", "https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial/Optimizing_canvas", "https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html"]
updated: 2026-12-21
---

# Vector Graphics (SVG) and 2D Immediate-Mode Rendering (HTML Canvas)

## Problem, Applicability, and Counterexamples

Chooses cleanly between resolution-independent retained-mode **SVG** and high-object-count immediate-mode **HTML5 2D Canvas**—while preventing SVG stored-XSS vulnerabilities, blurry HiDPI Canvas text, DOM bloat from 10,000-node vector charts, and inaccessible black-box graphics.

**When to use**:
- **SVG**: UI icons, brand logos, crisp diagrams, interactive UI chrome, and small-to-medium data visualizations (`< ~500–1,000` DOM nodes) needing CSS theming (`currentColor`) and native DOM accessibility.
- **2D Canvas**: High-density data plots (`> 1,000–50,000` points), real-time audio waveforms/oscilloscopes/spectrum analyzers, image editors, node-graph editors, and 2D interactive simulations.

**When to avoid / Counterexamples**:
- Never render a 20,000-point scatter plot or 60 fps audio oscilloscope as 20,000 live SVG `<circle>`/`<path>` DOM nodes (destroys browser DOM/layout performance—use **Canvas** or **WebGL/WebGPU**!).
- Never replace crisp text, buttons, or standard forms with a giant `<canvas>` element (destroys text selection, zoom clarity, browser autofill, and screen readers!).

## Mechanism and Worked Example

### SVG Engineering: Icons, Charts, Optimization, and XSS Security
1. **Theming & Crispness**: Author icons on a uniform `viewBox="0 0 24 24"`, use `stroke="currentColor"` or `fill="currentColor"` so icons automatically follow light/dark semantic text tokens, and optimize all SVGs in CI via **SVGO** (preserving `viewBox`—disable `removeViewBox`!).
2. **Delivery trade-off**: Use an **external/inline SVG `<symbol>` sprite** or tree-shaken component imports for UI icons rather than 40 separate `<img>` requests or giant multi-MB icon fonts (which break when custom user fonts override font-family!).
3. **Accessibility semantics**:
   - *Decorative icons* paired with visible button text: **`aria-hidden="true" focusable="false"`**.
   - *Standalone meaningful SVG diagrams*: Add `role="img"` + `<title id="...">` referenced by `aria-labelledby="..."` (or a concise adjacent text summary/data table for charts).
4. **CRITICAL Security Rule (SVG is Executable Code!)**: Because SVG files can embed `<script>`, `onload="..."` event handlers, and `<foreignObject>`, **NEVER render user-uploaded SVGs inline (`dangerouslySetInnerHTML`) on your application's primary origin**—sanitize strictly (DOMPurify with SVG profile), rasterize to WebP/PNG, or serve as `Content-Disposition: attachment` from an isolated sandbox domain ([CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md))!

### HTML5 2D Canvas: HiDPI Scaling, Dirty Rects, and Accessibility Fallbacks
HTML `<canvas>` draws pixels immediately with zero retained DOM overhead, requiring four mandatory engineering habits:
1. **Crisp HiDPI / Retina scaling (`devicePixelRatio`)**: A naive `<canvas width="400" height="200">` looks blurry on 2x/3x screens! Multiply the backing pixel buffer by `dpr = Math.min(window.devicePixelRatio || 1, 2)` (`canvas.width = Math.round(cssW * dpr)`), set CSS display dimensions explicitly (`style.width = cssW + 'px'`), and call `ctx.setTransform(dpr, 0, 0, dpr, 0, 0)` before drawing! (Capping `dpr` at `2` prevents 9x pixel fill-rate blowups on 3x mobile GPUs.)
2. **On-demand rendering vs. 60 fps `requestAnimationFrame`**: Do **not** run a 60 fps `requestAnimationFrame` loop redrawing a static chart or diagram! Redraw only when data, theme, or `ResizeObserver` dimensions change; reserve `rAF` strictly for active real-time animations/waveforms, and pause automatically when `document.hidden` is true or offscreen (`IntersectionObserver`).
3. **OffscreenCanvas Worker Offload**: Move heavy 2D waveform/tile rendering off the main UI thread using `canvas.transferControlToOffscreen()` inside a Web Worker when frame computation exceeds ~4–6 ms.
4. **Accessibility Fallback Content**: Because screen readers cannot inspect raw Canvas pixels, place meaningful **fallback DOM content or a toggleable data table** inside `<canvas role="img" aria-label="...">...</canvas>` (or maintain a parallel accessible HTML control layer for interactive node graphs/sliders!).

**Worked Example (unexecuted crisp HiDPI Canvas resize + theme-aware token read in TypeScript):**

```typescript
// Unexecuted example — crisp DPR-scaled 2D Canvas respecting active CSS theme tokens
export function resizeCanvasHiDPI(canvas: HTMLCanvasElement, cssW: number, cssH: number) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(cssW * dpr);
  canvas.height = Math.round(cssH * dpr);
  canvas.style.width = `${cssW}px`;
  canvas.style.height = `${cssH}px`;
  const ctx = canvas.getContext("2d");
  if (ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return ctx;
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for SVG icon sets & SVGO; Medium for custom interactive 2D Canvas tools (hit-testing, zoom/pan transforms, accessible keyboard/screen-reader mirror).
- **Performance & scalability**: SVG stays effortless up to ~500 elements; 2D Canvas comfortably draws ~5,000–30,000 primitives at 60 fps; move to [WebGL / WebGPU](./webgl-3d-and-gallery.md) once crossing tens of thousands of dynamic primitives or shader effects.
- **Testing strategy**: Lint SVGs via SVGO + XSS sanitization tests on any user SVG flow; test Canvas ResizeObserver DPR scaling, hidden-tab `rAF` pause, and presence of accessible fallback summaries/keyboard controls.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Inlining untrusted user SVGs (instant stored XSS!); running `svgo` with `removeViewBox: true` (breaks responsive SVG scaling!); leaving a 60 fps `rAF` Canvas loop spinning in background tabs (destroys laptop/phone battery!); forgetting `devicePixelRatio` scaling (blurry Canvas graphs!); hardcoding black/white stroke colors inside SVG/Canvas instead of reading semantic theme tokens (invisible lines in dark mode!); offering zero text/table alternative for data charts.
- **Multi-agent guidance**: Standardize UI icons on SVG (`viewBox="0 0 24 24"`, `currentColor`, `aria-hidden="true"` when decorative), ban inline rendering of untrusted SVGs, and mandate DPR scaling + on-demand redraw + accessible fallback on every `<canvas>`.
- **Compatible approaches**: Pair with [WebGL, 3D, and Galleries](./webgl-3d-and-gallery.md), [Design Tokens and Themes](./tokens-and-themes.md), and [Accessibility in Design](./accessibility.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Optimized SVG (`currentColor`) for all icons/logos/small diagrams; DPR-scaled on-demand 2D Canvas for dense waveforms/charts/node editors with an accessible HTML data table fallback.
- **Migration path**: SVG -> 2D Canvas (when node count > ~1,000 or 60 fps streaming waveforms) -> OffscreenCanvas Worker -> WebGPU/WebGL2 when GPU instancing/shaders are required.
- **Validation checklist**:
  - [ ] UI SVGs preserve `viewBox`, use `currentColor` for light/dark themes, and set `aria-hidden` or `<title>` appropriately.
  - [ ] Zero untrusted/user SVGs are injected inline on the primary application origin.
  - [ ] Every `<canvas>` applies capped `devicePixelRatio` scaling, reads active theme tokens, pauses when hidden, and provides accessible fallback content.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.w3.org/TR/SVG2/ | W3C SVG Working Group | Scalable Vector Graphics (SVG) 2 (Candidate Recommendation) | 2026-12-21 | SVG viewBox coordinate scaling, currentColor styling, and accessible title/desc semantics |
| https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial/Optimizing_canvas | MDN Web Docs | Optimizing HTML5 Canvas & OffscreenCanvas (current) | 2026-12-21 | HiDPI devicePixelRatio scaling, dirty-region redraws, and Web Worker OffscreenCanvas offloading |
| https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html | OWASP Foundation | OWASP File Upload & SVG XSS Guidance (current) | 2026-12-21 | Treating user-uploaded SVGs as active scriptable content requiring isolation or sanitization |
