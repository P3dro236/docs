---
id: knowledge.frontend.performance
title: "Frontend Performance (Core Web Vitals: LCP, INP, CLS) and Modern Bundling (Vite 8 / Rolldown)"
kind: knowledge
domain: frontend
status: active
version: 0.1.0
aliases: [frontend-performance, core-web-vitals, lcp, inp, cls, bundling, vite, vite-8, rolldown, code-splitting, knowledge.frontend.bundling]
covers: [knowledge.frontend.performance, knowledge.frontend.bundling]
tags: [frontend, performance, bundling, core-web-vitals, vite, rolldown]
depends_on: [core.quality-policy, knowledge.frontend.html]
related: [knowledge.frontend.rendering, knowledge.design.typography, knowledge.design.webgl]
sources: ["https://web.dev/articles/vitals", "https://vite.dev/blog/announcing-vite8", "https://vite.dev/blog/announcing-vite8-1", "https://web.dev/articles/optimize-long-tasks"]
updated: 2026-12-21
---

# Frontend Performance (Core Web Vitals: LCP, INP, CLS) and Modern Bundling (Vite 8 / Rolldown)

## Problem, Applicability, and Counterexamples

Delivers fast initial loads, instant click/typing responsiveness, and rock-steady layouts on real mid-range mobile phones over cellular networks—while keeping build pipelines fast and preventing third-party dependency bloat from silently crippling production UX.

**When to use**: Every production web application—especially public conversion/e-commerce/content sites and complex interactive SPAs.

**When to avoid / Counterexamples**:
- **Never optimize blindly from a single desktop Lighthouse run on gigabit Wi-Fi**—synthetic lab scores miss real-user CPU throttling, slow third-party scripts, and mid-session **INP** delays; pair CI Lighthouse budgets with real-user **RUM (`web-vitals`)** p75 field data!
- Never micro-optimize 50-byte code readability trade-offs while shipping an uncompressed 2 MB hero PNG or a 300 KB moment.js/icon barrel import!

## Mechanism and Worked Example

### Core Web Vitals (LCP, INP, CLS), RUM Telemetry, and Main-Thread Hygiene
Track all three Google **Core Web Vitals** at the **75th percentile (p75)** of real mobile and desktop sessions:
| Metric | Good Threshold (p75) | What It Measures | Highest-Leverage Engineering Fixes |
|---|---|---|---|
| **LCP** (Largest Contentful Paint) | **`<= 2.5 s`** | Loading speed of primary above-the-fold hero text/image | Discover LCP image in initial HTML (never behind JS fetch!), set `fetchpriority="high"` + `loading="eager"`, serve AVIF/WebP `srcset`, fast TTFB (`<= 0.8s`), eliminate render-blocking CSS/JS |
| **INP** (Interaction to Next Paint) | **`<= 200 ms`** | End-to-end visual responsiveness across *every* click/tap/keypress | Break up Long Tasks (`> 50 ms`) with `scheduler.yield()` / `setTimeout(0)`, keep DOM size lean (`< ~1,500` nodes; virtualize long lists!), cut heavy JS hydration, avoid forced reflows, debounce expensive filter recalculations |
| **CLS** (Cumulative Layout Shift) | **`<= 0.1`** | Visual stability (unexpected layout jumps) | Always set `width`/`height` or `aspect-ratio` on media/embeds/ads, use metric-matched WOFF2 fonts, reserve space for async banners, animate only `transform`/`opacity` |

- **Real User Monitoring (RUM)**: Collect field `LCP`, `INP`, `CLS`, and `TTFB` via the lightweight `web-vitals` library (including LoAF — Long Animation Frames attribution to pinpoint exact slow scripts!) exported to your observability pipeline ([Monitoring and Health Checks](../operations/monitoring-and-health-checks.md)).
- **Third-Party Script Containment**: Analytics, chat widgets, and tag managers are the #1 silent killer of INP and LCP—audit every third-party tag quarterly, load non-critical scripts lazily (`defer` / post-idle / consent-gated), and self-host fonts & critical assets!

### Modern Bundling (Vite 8 / Rolldown, Turbopack), Code Splitting, and Bundle Budgets
**Verified toolchain baseline (Dec 2026)**:
- **Vite 8.0 / 8.1** (`8.0` released March 12, 2026; `8.1` June 23, 2026): Replaced the legacy split esbuild-dev / Rollup-prod architecture with **Rolldown**—a single unified **Rust-based bundler** maintaining Rollup plugin compatibility while cutting production build times **10x–30x**! Adds integrated Vite Devtools, `resolve.tsconfigPaths`, native **Wasm ESM imports** (`import { add } from './add.wasm'`), `server.forwardConsole` (surfaces browser runtime errors directly in CLI/AI agent terminals!), optional **Lightning CSS** transformer, and experimental Bundled Dev Mode + Chunk Import Maps (prevents cache-busting cascades when 1 deep utility hash changes!).
- **Next.js Turbopack**: Default Rust incremental bundler inside Next.js 16.x with persistent build caching, SRI support, and dynamic-import tree shaking.

#### Four Non-Negotiable Bundling & Delivery Rules
1. **Route-level & heavy-widget code splitting**: Dynamically `import()` every non-initial route and heavy specialist widget (charting, rich-text editor, PDF viewer, 3D/WebGL viewer, date-picker locale tables) so initial JS stays lean!
2. **Tree-shaking & Barrel-File Hygiene**: Ship ESM (`"sideEffects": false`), avoid giant barrel re-export files (`src/components/index.ts` exporting 120 components!) that defeat dead-code elimination and slow dev servers, and inspect bundle treemaps (`rollup-plugin-visualizer` / Vite Devtools / `next-bundle-analyzer`) whenever initial gzipped JS grows > 10% (`budget`: aim for **<= 100–170 KB gzipped** initial JS for public sites!).
3. **Immutable Content-Hashed Caching**: Serve hashed assets (`app.[hash].js`) with `Cache-Control: public, max-age=31536000, immutable` and HTML documents with `Cache-Control: no-cache` (or short `stale-while-revalidate`), compressed via **Brotli (`br`)** / **Zstandard (`zstd`)** over HTTP/2 or HTTP/3.
4. **Retain prior hashed chunks on deploys**: Keep previous build's static assets reachable for >= 24–72h on CDN/object storage so users with open tabs during a deploy never crash with `ChunkLoadError`!

**Worked Example (unexecuted `scheduler.yield()` INP long-task breakup + Vite 8 manual chunking config):**

```typescript
// Unexecuted example — Yielding to main thread cleanly to keep INP <= 200ms during batch work
export async function processItemsWithoutBlocking<T>(items: T[], fn: (item: T) => void) {
  let lastYield = performance.now();
  for (const item of items) {
    fn(item);
    if (performance.now() - lastYield > 40) {
      if ("scheduler" in globalThis && "yield" in (globalThis as any).scheduler) {
        await (globalThis as any).scheduler.yield();
      } else {
        await new Promise((r) => setTimeout(r, 0));
      }
      lastYield = performance.now();
    }
  }
}
```

```typescript
// vite.config.ts (unexecuted example — Vite 8 / Rolldown + Lightning CSS + agent console forwarding)
import { defineConfig } from "vite";
export default defineConfig({
  css: { transformer: "lightningcss" },
  server: { forwardConsole: true },
  build: { sourcemap: "hidden" }, // Upload source maps to error tracker; never serve publicly!
});
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (Vite 8 + CI bundle-size gate + `web-vitals` RUM takes < 1 day and prevents gradual performance rot across years of feature additions).
- **Performance & scalability**: Enforcing a CI bundle-size regression check (`size-limit` / bundle analyzer diff) stops a single careless `import _ from "lodash"` or un-split 500 KB chart library from ever landing on `main`.
- **Testing strategy**: Run Lighthouse CI budgets on staging builds (mobile CPU 4x throttle), enforce gzipped JS/CSS size ceilings in CI, and monitor real-user p75 LCP/INP/CLS dashboards in production.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting `loading="lazy"` on the above-the-fold LCP hero image (delays LCP dramatically!); importing entire icon/utility barrels (`import { ... } from "huge-barrel"`); publishing public `.js.map` source maps into production web roots (exposes original source code—use `sourcemap: "hidden"` and upload privately to Sentry/error tracker!); rendering 5,000 DOM table rows without virtualization (destroys INP!); wiping old hashed JS chunks immediately on deploy (breaks active SPA users!).
- **Multi-agent guidance**: Enforce strict CI bundle-size ceilings, forbid giant barrel re-export files, require dynamic `import()` for heavy specialist libraries, and enable Vite 8 `server.forwardConsole` so coding agents observe client runtime errors directly.
- **Compatible approaches**: Pair with [Rendering and Routing](./rendering-and-routing.md), [HTML, CSS, and Browser Platform](./html-css-and-browser-platform.md), and [WebGL, 3D, and Galleries](../design/webgl-3d-and-gallery.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Vite 8 (Rolldown)** + route-level dynamic `import()` + `AVIF`/`WebP` LCP `fetchpriority="high"` + list virtualization for > 200 rows + `size-limit` CI gate + `web-vitals` RUM telemetry.
- **Migration path**: Baseline Vite 8 build -> add `size-limit` & Lighthouse CI gates -> add `web-vitals` field RUM -> break up p75 INP long tasks with `scheduler.yield()` / Web Workers / React Compiler / Signals.
- **Validation checklist**:
  - [ ] Field p75 Core Web Vitals meet targets (`LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`).
  - [ ] LCP media is eagerly loaded (`fetchpriority="high"`) in initial HTML with explicit dimensions.
  - [ ] Heavy routes and specialist widgets are dynamically code-split; CI enforces gzipped JS/CSS budgets.
  - [ ] Static hashed assets serve with `immutable` caching, Brotli/Zstd compression, and hidden private source maps.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://web.dev/articles/vitals | web.dev (Google) | Core Web Vitals Thresholds: LCP (2.5s), INP (200ms), CLS (0.1) (current) | 2026-12-21 | Normative p75 field thresholds and RUM measurement methodology |
| https://vite.dev/blog/announcing-vite8 | VoidZero / Vite Team | Vite 8.0 Release Announcement — Unified Rolldown Rust Bundler (March 12, 2026) | 2026-12-21 | Rolldown replacing esbuild+Rollup (10-30x faster builds), Vite Devtools, Wasm SSR, and server.forwardConsole |
| https://vite.dev/blog/announcing-vite8-1 | VoidZero / Vite Team | Vite 8.1 Release Announcement (June 23, 2026) | 2026-12-21 | Wasm ESM integration, Lightning CSS transformer progress, Bundled Dev Mode, and Chunk Import Maps |
| https://web.dev/articles/optimize-long-tasks | web.dev (Google) | Optimize Long Tasks & scheduler.yield() (current) | 2026-12-21 | Breaking main-thread work exceeding 50ms to maintain INP <= 200ms |
