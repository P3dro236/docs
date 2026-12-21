---
id: knowledge.design.webgl
title: "GPU Graphics (WebGPU / WebGL2), Interactive 3D Design, and Accessible Media Galleries"
kind: knowledge
domain: design
status: active
version: 0.1.0
aliases: [webgl, webgl2, webgpu, threejs, 3d, gltf, gallery, lightbox, responsive-images, knowledge.design.3d, knowledge.design.gallery]
covers: [knowledge.design.webgl, knowledge.design.3d, knowledge.design.gallery]
tags: [design, webgl, webgpu, 3d, gallery, media, performance]
depends_on: [core.design-policy, knowledge.design.accessibility, knowledge.design.reduced-motion]
related: [knowledge.design.svg, knowledge.design.responsive, knowledge.platforms.games]
sources: ["https://web.dev/blog/webgpu-supported-major-browsers", "https://www.w3.org/TR/webgpu/", "https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html", "https://web.dev/articles/optimize-lcp"]
updated: 2026-12-21
---

# GPU Graphics (WebGPU / WebGL2), Interactive 3D Design, and Accessible Media Galleries

## Problem, Applicability, and Counterexamples

Delivers high-impact GPU visualizations, interactive 3D product/spatial views, and crisp zero-CLS media galleries without melting mobile batteries, shipping 40 MB uncompressed assets, or stranding keyboard/reduced-motion/low-GPU users.

**When to use**:
- **WebGPU / WebGL2 & 3D**: Interactive product configurators (inspecting hardware/furniture/gear from every angle), spatial CAD/GIS/data visualizations, creative audio/shader tools, or WebGPU client-side compute.
- **Media Galleries**: Portfolios, e-commerce product imagery, photography showcases, and asset browsers.

**When to avoid / Counterexamples**:
- **Do NOT drop a heavy 3D spinning hero scene onto a B2B SaaS login page or docs site** when a crisp 40 KB AVIF/WebP image or SVG communicates the same idea in 50 ms at 1/100th the battery cost (`core/design-policy.md`: evaluate by measurable user-task value!).
- Never rely on GPU rendering without a clean static fallback for software-rendered/headless browsers, WebGL context loss, or `prefers-reduced-motion: reduce`.

## Mechanism and Worked Example

### WebGPU (Cross-Browser 2026) and WebGL 2 Progressive Graphics
**Verified browser baseline (Dec 2026)**: **WebGPU** achieved major cross-browser support across Chrome/Edge (`113+` desktop / `121+` Android), Firefox (`141` Windows / `145` macOS ARM64), and Safari (`macOS Tahoe 26 / iOS 26 / iPadOS 26 / visionOS 26`) in late 2025—bringing modern explicit command pipelines, **GPU Render Bundles** (dramatically lower CPU draw-call overhead), and **Compute Shaders** to the web!
- **Progressive fallback rule**: Because older devices, some Linux/Android GPUs, and Intel Macs may still lack WebGPU, target **WebGPU with automatic WebGL 2 fallback** (supported transparently by modern **Three.js `WebGPURenderer`** and **Babylon.js**) plus a static poster `<img>` fallback if GPU context creation fails completely!
- **GPU Lifecycle & Memory Safety**:
  - Listen for **`webglcontextlost`** (or WebGPU `device.lost`) and recover or show the static poster gracefully rather than a frozen black rectangle!
  - Explicitly `.dispose()` geometries, textures, materials, and GPU buffers on component unmount—JS garbage collection does **NOT** reliably free VRAM promptly, causing mobile tab crashes!
  - Cap `pixelRatio <= 2`, render **on-demand** when camera/scene is idle (zero 60 fps spinning when nothing moves!), and pause immediately when offscreen (`IntersectionObserver`) or tab-hidden.

### Task-First 3D UI, glTF Optimization, and Graceful Fallbacks
1. **Asset budget & compression**: Deliver 3D models exclusively in binary **glTF 2.0 (`.glb`)** compressed with **Draco / Meshopt** geometry compression and **KTX2 / Basis Universal** GPU-compressed textures (decodes straight into VRAM without bloating RAM with uncompressed 4K PNGs!). Target initial interactive 3D payloads `< 2–5 MB` loaded lazily *after* core page content (`loading` poster image first!).
2. **Accessible 3D Controls**: Pair orbit/zoom mouse/touch drag with explicit **keyboard + single-pointer buttons** (Rotate Left/Right, Zoom +/-, Reset View — satisfies WCAG `2.5.1` & `2.5.7`!) and pause any automatic turntable rotation under `prefers-reduced-motion: reduce`!

### Responsive Media Galleries, Aspect Stability, and Accessible Lightboxes
1. **Zero-CLS Aspect Ratios & Modern Formats**: Always declare explicit `width` + `height` attributes (or CSS `aspect-ratio: 4 / 3`) on every `<img>`/`<video>` so layout never jumps while loading! Serve **`AVIF` -> `WebP` -> JPEG/PNG** via `<picture>` and responsive **`srcset` + `sizes`** so a 375px phone downloads a 40 KB image instead of a 2.5 MB 4K desktop photo!
2. **Loading priority discipline**: Set **`fetchpriority="high"` + `loading="eager"`** on the single above-the-fold LCP hero image; set **`loading="lazy"` + `decoding="async"`** on all below-the-fold gallery items.
3. **Accessible Gallery & Lightbox UX**:
   - Every thumbnail opens cleanly with keyboard (`<button>` wrapping `<img alt="descriptive text">`), never `<div onClick>`.
   - Lightboxes use native `<dialog>` (modal focus trap + `Escape` close + restores focus to the exact clicked thumbnail!), explicit Previous/Next/Close buttons (`>= 44×44px`), Left/Right arrow keys, swipe support with button fallback, `aria-live="polite"` slide announcement (`"Image 3 of 12"`), and clean captions.
   - Avoid auto-advancing carousels (WCAG `2.2.2 Pause, Stop, Hide`: if autoplay is ever present, provide a prominent Pause control and disable autoplay under `prefers-reduced-motion: reduce`!).

**Worked Example (unexecuted zero-CLS responsive `<picture>` gallery item + WebGPU feature-detect fallback):**

```html
<!-- Unexecuted example — zero-CLS responsive AVIF/WebP gallery thumbnail button -->
<button type="button" class="gallery-thumb" aria-label="Open full photo: Matte charcoal studio console">
  <picture>
    <source type="image/avif" srcset="/img/console-400.avif 400w, /img/console-800.avif 800w" sizes="(max-width: 600px) 100vw, 400px" />
    <source type="image/webp" srcset="/img/console-400.webp 400w, /img/console-800.webp 800w" sizes="(max-width: 600px) 100vw, 400px" />
    <img src="/img/console-800.jpg" width="800" height="600" loading="lazy" decoding="async" alt="Matte charcoal studio console" />
  </picture>
</button>
```

```typescript
// Unexecuted example — progressive WebGPU -> WebGL2 -> static poster detection
export async function detectGraphicsTier(): Promise<"webgpu" | "webgl2" | "static"> {
  if ("gpu" in navigator) {
    try {
      const adapter = await (navigator as any).gpu.requestAdapter();
      if (adapter) return "webgpu";
    } catch { /* fall through to WebGL2 */ }
  }
  const probe = document.createElement("canvas");
  if (probe.getContext("webgl2")) return "webgl2";
  return "static";
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for responsive `<picture>` + `<dialog>` galleries; High for interactive 3D/WebGPU experiences (asset compression pipeline `gltf-transform`, lighting/PBR calibration across light/dark themes, cross-GPU QA, VRAM disposal audits).
- **Performance & scalability**: Lazy-loading 3D chunks dynamically (`import('./viewer-3d')`) keeps core initial page JS tiny; `AVIF`/`WebP` + `srcset` routinely cuts gallery bandwidth by 60%–80%.
- **Testing strategy**: Test WebGL/WebGPU fallback by disabling GPU flags in headless browser (verify static poster renders cleanly!), profile VRAM over 10 mount/unmount cycles (zero leaked buffers), and audit gallery lightbox keyboard navigation + CLS (`0.00`) in Lighthouse.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Shipping 30 MB uncompressed `.obj`/`.fbx` + 4K PNG textures to mobile browsers; running an idle 60 fps 3D `rAF` loop draining battery on a static product card; leaking GPU buffers on SPA route changes (crashes Safari iOS tab!); omitting `width`/`height` on gallery `<img>` (terrible CLS); putting `loading="lazy"` on the above-the-fold LCP hero image (hurts LCP!); auto-rotating carousels with no pause button; trapping keyboard focus or forgetting to return focus on lightbox close.
- **Multi-agent guidance**: Require explicit user-task justification before adding Three.js/WebGL/3D bundles; mandate lazy code-splitting, `.glb`+KTX2/Draco compression, static poster fallback, `prefers-reduced-motion` pause, and accessible keyboard/button camera or lightbox controls.
- **Compatible approaches**: Pair with [SVG and Canvas](./svg-and-canvas.md), [Reduced Motion, Scroll, and Gestures](./reduced-motion-scroll-and-gestures.md), and [Accessibility in Design](./accessibility.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Responsive `<picture>` (`AVIF`/`WebP` + `srcset` + `width`/`height`) + CSS Grid + native `<dialog>` accessible lightbox for galleries; high-res multi-angle photo sequence or lightweight lazy `<model-viewer>` / Three.js `.glb` viewer (with static poster fallback) before building a custom WebGPU/WebGL engine.
- **Migration path**: Optimized responsive photo gallery -> interactive lazy `.glb` viewer with static fallback -> WebGPU (with WebGL2 fallback) for custom shaders, large instanced scenes, or client GPU compute.
- **Validation checklist**:
  - [ ] 3D/GPU usage is justified by a concrete user task, lazy-loaded, and provides a static poster fallback.
  - [ ] WebGPU degrades cleanly to WebGL2 -> static; GPU resources dispose on unmount and pause when idle/offscreen.
  - [ ] 3D viewers and galleries provide keyboard + single-pointer controls and honor `prefers-reduced-motion`.
  - [ ] Gallery media declares explicit dimensions (`CLS = 0`), uses `AVIF`/`WebP` `srcset`, eager LCP hero / lazy below-the-fold, and accessible `<dialog>` lightboxes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://web.dev/blog/webgpu-supported-major-browsers | François Beaufort / web.dev (Google) | WebGPU Is Now Supported in Major Browsers (Nov 25, 2025; active 2026) | 2026-12-21 | Cross-browser WebGPU milestones across Chrome, Edge, Firefox, and Safari plus Render Bundles |
| https://www.w3.org/TR/webgpu/ | W3C GPU for the Web Working Group | WebGPU Specification (Candidate Recommendation) | 2026-12-21 | Modern explicit GPU graphics and compute shader web standard |
| https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html | Khronos Group | glTF 2.0 Specification & KTX2/Draco Ecosystem | 2026-12-21 | Standardized compact binary runtime delivery format (.glb) for 3D web assets |
| https://web.dev/articles/optimize-lcp | web.dev (Google) | Optimize Largest Contentful Paint (LCP) & Responsive Images (current) | 2026-12-21 | fetchpriority='high' on hero media, lazy below-the-fold loading, AVIF/WebP srcset, and zero-CLS dimensions |
