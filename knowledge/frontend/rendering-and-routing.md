---
id: knowledge.frontend.rendering
title: "Web Rendering Architectures (SSG, SSR, Streaming, Islands, SPA) and Client/Server Routing"
kind: knowledge
domain: frontend
status: active
version: 0.1.0
aliases: [rendering, ssr, ssg, isr, spa, islands, hydration, knowledge.frontend.rendering--routing, navigation-api, knowledge.frontend.routing]
covers: [knowledge.frontend.rendering, knowledge.frontend.routing]
tags: [frontend, rendering, routing, ssr, spa, performance]
depends_on: [core.design-policy, knowledge.frontend.html, knowledge.ux.information-architecture]
related: [knowledge.frontend.performance, knowledge.frontend.nextjs, knowledge.frontend.react]
sources: ["https://web.dev/articles/rendering-on-the-web", "https://developer.mozilla.org/en-US/docs/Web/API/Navigation_API", "https://tanstack.com/router/latest/docs/framework/react/overview"]
updated: 2026-12-21
---

# Web Rendering Architectures (SSG, SSR, Streaming, Islands, SPA) and Client/Server Routing

## Problem, Applicability, and Counterexamples

Matches the rendering and routing architecture directly to content freshness, SEO requirements, personalization, and interactivity—avoiding both bloated blank-screen SPAs for public content sites and unnecessary SSR server infrastructure for private interactive desktop-class web tools.

**When to use**: Every web application architecture decision (initial stack selection, route design, data-loading waterfall elimination, and SPA/MPA navigation transitions).

**When to avoid / Counterexamples**:
- **Do NOT ship a pure client-rendered SPA (blank `<div id="root">`)** for public SEO-critical landing pages, docs, blogs, or e-commerce catalogs (hurts LCP, social OpenGraph previews, and crawler indexing).
- **Do NOT add a complex Node.js SSR + React Server Components server** for an authenticated single-user/internal admin workbench or local-first Tauri desktop UI where a fast static **Vite SPA** backed by clean REST/RPC APIs is vastly simpler, cheaper, and immune to hydration mismatches!

## Mechanism and Worked Example

### Rendering Modes: Choosing Between MPA/SSG, ISR, Streaming SSR, Islands, and SPA
| Rendering Mode | HTML Generated When? | Client JS Shipped | Best Fit | Dominant Pitfall |
|---|---|---|---|---|
| **Static Site Generation (SSG) / MPA** | Build time (CDN edge) | Near zero (`0–15 KB`) | Docs, blogs, portfolios, marketing sites | Long build times on 100k+ pages |
| **Islands Architecture** (Astro, Fresh) | Build or request time; hydrate *only* interactive widgets | Minimal (isolated widgets only) | Content-heavy sites with selective interactive embeds (checkout, calculators, audio player) | Shared cross-island state requires explicit nano-stores |
| **Incremental Static / Cache Components (ISR)** | Cached at edge + revalidated by TTL or on-demand tag | Framework-dependent | E-commerce catalogs, public directories, CMS pages | Stale cache invalidation bugs if tags aren't keyed per tenant/currency |
| **Streaming SSR + Selective Hydration** (Next.js App Router, Remix/RR7, SvelteKit, Nuxt) | Per request (streamed HTML shell + deferred `<Suspense>` chunks) | Moderate (interactive client boundaries) | Personalized public/hybrid apps needing fast TTFB + SEO | Hydration mismatches, server waterfalls, accidental secret leaks across server/client boundary |
| **Client-Side SPA** (Vite + React/Vue/Svelte) | Static HTML shell + client data fetch | Full app bundle (code-split per route!) | Authenticated SaaS workbenches, local-first apps, desktop WebViews (Tauri/Electron) | Slow LCP if un-split or waterfall-fetching auth -> layout -> data sequentially |

**Critical Hydration & Waterfall Rules**:
1. **Eliminate sequential fetch waterfalls**: Start independent route queries in parallel inside route loaders / Server Components (`Promise.all`)—never fetch `user` -> render -> mount child -> fetch `projects` -> render -> fetch `invoices`!
2. **Prevent Hydration Mismatches**: Never branch initial SSR HTML on browser-only values (`window.innerWidth`, `localStorage`, `Math.random()`, unpinned `new Date().toLocaleTimeString()` without explicit timezone!). Use CSS media queries / `light-dark()` / inline pre-paint scripts instead of JS render branches.
3. **Never cache personalized HTML publicly**: Any SSR route reading user cookies/sessions MUST emit `Cache-Control: private, no-store` (or explicit `Vary` + cache-key isolation) so CDNs never serve User A's HTML to User B!

### Routing Architecture: URL-as-State, Nested Layouts, Navigation API, and Focus Restoration
1. **URL is the primary navigation state**: Encode current entity ID, active tab, sort order, search filter, and pagination cursor in the URL (`/workspaces/acme/invoices?status=open&sort=issued_desc`) so refresh, browser Back/Forward, deep-linking, and sharing work identically!
2. **Nested Layouts & Co-located Error/Loading Boundaries**: Persist shared chrome (sidebar, header, audio transport bar) across child route transitions without unmounting state, and attach per-route `error` + `loading` + `404` boundaries so one broken widget never white-screens the whole app!
3. **Type-Safe Routing & Prefetching**: Prefer typed route params/search schemas (**TanStack Router**, **SvelteKit**, **Next.js Typed Routes**, **Angular Router v22**) and prefetch code chunks + data strictly on **intent** (link hover/focus or viewport intersection—never eagerly prefetch 40 heavy routes on mobile Data Saver!).
4. **Platform Navigation API (2026) & Accessibility on Route Change**:
   - The native browser **Navigation API** (`window.navigation`, adopted by Angular v22 Router and emerging cross-browser standard) modernizes legacy `History.pushState` with clean interception, abort signals, and scroll/focus hooks.
   - **Mandatory SPA Accessibility Rule**: Native MPA page loads announce the new `<title>` and reset focus to the top automatically—**SPAs do NOT!** On every client-side route transition, update `document.title`, move keyboard focus cleanly to the new route's `<h1>` (or `<main tabindex="-1">`) or announce the route change via an `aria-live="polite"` region, and restore scroll position on Back/Forward navigation!

**Worked Example (unexecuted parallel route loader + accessible SPA route-change focus/title hook in TypeScript):**

```typescript
// Unexecuted example — Parallel route data loader (avoids sequential waterfall)
export async function loadInvoiceRoute(tenantId: string, invoiceId: string, signal: AbortSignal) {
  const [invoice, events] = await Promise.all([
    api.getInvoice(tenantId, invoiceId, { signal }),
    api.listInvoiceEvents(tenantId, invoiceId, { signal }),
  ]);
  return { invoice, events };
}

// Unexecuted example — SPA route change a11y update (title + focus reset)
export function onRouteNavigated(pageTitle: string, mainHeadingEl: HTMLElement | null) {
  document.title = `${pageTitle} — AppName`;
  if (mainHeadingEl) {
    mainHeadingEl.setAttribute("tabindex", "-1");
    mainHeadingEl.focus({ preventScroll: false });
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest for SSG/Islands (static CDN, $0–$20/mo) and authenticated Vite SPAs; Medium–High for full Streaming SSR / ISR (server runtime scaling, CDN cache-key security, hydration debugging).
- **Performance & scalability**: Eliminating request waterfalls + code-splitting routes + intent-based prefetching routinely cuts navigation latency from 800 ms to < 100 ms.
- **Testing strategy**: Test SSR HTML output directly (verify HTTP status codes `200`/`404`/`301`—never return `200 OK` on missing routes!), test Back/Forward scroll & filter persistence from URL params, test keyboard focus management on SPA navigation, and verify zero hydration console warnings in CI E2E runs.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Caching authenticated SSR HTML in a shared CDN (catastrophic cross-user data leak!); returning HTTP `200 OK` with a client-rendered "404 Not Found" page (soft-404 SEO poison!); storing active filters/tabs only in `useState` instead of URL search params (breaks Back button and link sharing!); cascading `useEffect` fetch waterfalls across nested components; ignoring keyboard focus & `document.title` updates on SPA transitions; hydrating a massive 400 KB JS bundle on a static marketing blog.
- **Multi-agent guidance**: Always pick the simplest rendering mode justified by SEO & interactivity (`SSG/Islands` for public content, `Vite SPA` for private apps, `SSR/Streaming` only for personalized public/hybrid apps), enforce URL-driven filter state, and require `Promise.all` parallel loading + SPA focus/title updates.
- **Compatible approaches**: Pair with [Next.js](./nextjs.md), [Performance and Bundling](./performance-and-bundling.md), and [Information Architecture](../ux/information-architecture.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Astro / SSG + Islands** for public content/marketing/docs; **Vite SPA + TanStack Router** for authenticated internal/SaaS tools; **Next.js / SvelteKit / Nuxt** when unified full-stack Streaming SSR + SEO + rich interactivity are all required in one app.
- **Migration path**: Static HTML / Vite SPA -> add URL-driven search params + route-level lazy code splitting -> introduce SSR/Islands strictly on public SEO-sensitive routes (often keeping `/app/*` as a clean SPA behind the same domain!).
- **Validation checklist**:
  - [ ] Rendering mode matches SEO, personalization, and ops budget (no SSR tax on private tools; no blank SPA on SEO pages).
  - [ ] Route data loads in parallel (zero nested `useEffect` waterfalls) and aborts cleanly on rapid navigation (`AbortSignal`).
  - [ ] Filters, tabs, and pagination cursors live in URL params; missing routes return real HTTP `404`.
  - [ ] SPA route transitions update `document.title`, manage keyboard focus, and never publicly cache authenticated SSR responses.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://web.dev/articles/rendering-on-the-web | Jason Miller & Addy Osmani / web.dev | Rendering on the Web (enduring architecture taxonomy) | 2026-12-21 | Comparative trade-offs across SSG, SSR, Streaming SSR, Hydration, and CSR/SPA |
| https://developer.mozilla.org/en-US/docs/Web/API/Navigation_API | MDN Web Docs | Navigation API Documentation (2026) | 2026-12-21 | Modern browser SPA/MPA navigation interception, signals, and history state |
| https://tanstack.com/router/latest/docs/framework/react/overview | TanStack | TanStack Router Documentation (current) | 2026-12-21 | Type-safe URL search-param state, parallel route loaders, and intent prefetching |
