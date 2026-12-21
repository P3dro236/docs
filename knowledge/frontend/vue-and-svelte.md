---
id: knowledge.frontend.vue
title: "Compiler-Driven Reactivity: Vue (3.5 / 3.6 Vapor Trajectory) and Svelte (5 Runes / SvelteKit)"
kind: knowledge
domain: frontend
status: active
version: 0.1.0
aliases: [vue, vue-3, vapor-mode, pinia, nuxt, svelte, svelte-5, runes, sveltekit, knowledge.frontend.svelte]
covers: [knowledge.frontend.vue, knowledge.frontend.svelte]
tags: [frontend, vue, svelte, sveltekit, reactivity, performance]
depends_on: [core.quality-policy, knowledge.languages.typescript, knowledge.frontend.forms]
related: [knowledge.frontend.performance, knowledge.frontend.rendering, knowledge.frontend.forms]
sources: ["https://vuejs.org/guide/introduction.html", "https://github.com/vuejs/core/releases", "https://svelte.dev/docs/svelte/overview", "https://svelte.dev/blog/whats-new-in-svelte-august-2026"]
updated: 2026-12-21
---

# Compiler-Driven Reactivity: Vue (3.5 / 3.6 Vapor Trajectory) and Svelte (5 Runes / SvelteKit)

## Problem, Applicability, and Counterexamples

Delivers ergonomic single-file component architecture, fine-grained reactive updates, and compact production bundles—offering strong alternatives to React when teams prefer standard HTML-like templates, lower runtime overhead, and cohesive first-party routing/state/meta-frameworks.

**When to use**:
- **Vue 3**: Teams wanting a progressive, approachable HTML-template framework with cohesive official tooling (Vue Router, Pinia, Nuxt, Vite) and clean gradual adoption inside existing web apps.
- **Svelte 5 / SvelteKit**: Performance-first apps, embedded widgets, creative/interactive UIs, and lean teams wanting minimal shipped JS (~1.6 KB runtime floor vs. ~45 KB VDOM frameworks), explicit signal-based Runes, and built-in progressive-enhanced SSR + Form Actions.

**When to avoid / Counterexamples**:
- Large organizations whose hiring pipeline, shared mobile team (React Native), and internal design system are already deeply standardized on React or Angular—switching UI frameworks without a strong business/performance driver fragments internal mobility.

## Mechanism and Worked Example

### Vue 3.5+ Composition API, Pinia, Nuxt, and Vue 3.6 Vapor Mode Trajectory
**Verified ecosystem state (Dec 2026)**: **Vue 3.5.x** is the proven production stable baseline, while **Vue 3.6** introduces opt-in **Vapor Mode** (progressing through `3.6.0-rc.*` release candidates in late 2026—verify exact GA minor release on `github.com/vuejs/core/releases` before enabling Vapor in production!).
- **Modern Vue 3 idioms (avoid legacy Options API / Vuex on new code!)**:
  1. Author components with **`<script setup lang="ts">`** + **Composition API** (`ref`, `computed`, `watchEffect`, `defineProps<T>()`, `defineModel()`), extracting reusable logic into clean composables (`useInvoiceFilters.ts`).
  2. Keep reactivity intact: **never destructure a `reactive()` object directly** without `toRefs()` (silently loses reactivity!); prefer `ref()` / `shallowRef()` for explicit `.value` clarity and large immutable datasets.
  3. **State & Meta-framework**: Use **Pinia** (official lightweight typed store—replaces legacy Vuex) strictly for shared client state alongside **TanStack Query (Vue Query)** for server cache; use **Nuxt** when SSR/SEO/hybrid routes are needed.
  4. **Vapor Mode (Vue 3.6 trajectory)**: Compiles opted-in `<script setup vapor>` components directly to fine-grained imperative DOM operations with **zero Virtual DOM diffing**—adopt incrementally on hot leaf/list components once 3.6 GA lands while preserving standard Vue interoperability.

### Svelte 5 Runes (`$state`, `$derived`, `$effect`), Snippets, and SvelteKit
**Verified baseline (Dec 2026)**: **Svelte 5** (mature 5.x line with universal Runes reactivity) paired with **SvelteKit 2.x** (`2.70+`, with **SvelteKit 3 preview** introducing unified `goto` shallow routing, `$app/manifest`, and automatic deployment version detection in late 2026).
- **Svelte 5 Runes (replacing legacy Svelte 4 implicit `$:` magic!)**:
  - **`$state(val)`**: Explicit fine-grained reactive signal (works identically in `.svelte` components AND shared `.svelte.ts` TypeScript modules!). Use **`$state.raw(largeList)`** for large immutable API arrays/records to skip deep Proxy wrapping overhead!
  - **`$derived(expr)` / `$derived.by(() => ...)`**: Pure memoized computed values—**always prefer `$derived` over `$effect`** for computing values from state!
  - **`$effect(() => { ... return cleanup; })`**: Strictly for external side effects (DOM/Canvas/subscriptions), never for syncing derived state.
  - **`$props()`**, **`$bindable()`**, and **Snippets (`{#snippet row(item)}...{/snippet}` + `{@render row(x)}`)** replacing legacy named `<slot>` syntax cleanly.
- **SvelteKit Full-Stack Ergonomics**: File-based routing (`+page.svelte`, `+page.server.ts`, `+layout.svelte`), auto-inferred `PageData` types, **deployment adapters** (`adapter-node`, `adapter-static`, `adapter-vercel`, `adapter-cloudflare`), and **Form Actions + `use:enhance`** (forms work natively without JS via standard HTTP POST and progressively upgrade to smooth SPA fetch updates when JS loads!).

**Worked Example (unexecuted Vue 3 `<script setup>` & Svelte 5 Runes side-by-side derived state):**

```vue
<!-- Unexecuted example — Vue 3.5+ <script setup lang="ts"> with shallowRef & computed -->
<script setup lang="ts">
import { shallowRef, computed } from "vue";
const query = shallowRef("");
const items = shallowRef<readonly { id: string; title: string }[]>([]);
const filtered = computed(() =>
  items.value.filter((i) => i.title.toLowerCase().includes(query.value.toLowerCase()))
);
</script>
```

```svelte
<!-- Unexecuted example — Svelte 5 Runes ($state, $state.raw, $derived) -->
<script lang="ts">
  let query = $state("");
  let items = $state.raw<readonly { id: string; title: string }[]>([]);
  const filtered = $derived(
    items.filter((i) => i.title.toLowerCase().includes(query.toLowerCase()))
  );
</script>
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (both ship cohesive first-party Vite 8 integrations, clean single-file components with scoped `<style>`, and minimal boilerplate); note Svelte's third-party UI widget ecosystem is smaller than React's (offset by Svelte's easy direct wrapping of vanilla JS libraries and headless kits like Bits UI / Melt UI).
- **Performance & scalability**: Svelte 5 compiles directly to tiny targeted DOM mutations (~1.6 KB runtime floor) and Vue 3.5/3.6 Vapor eliminates coarse tree diffing—both excel on low-end mobile INP budgets!
- **Testing strategy**: Run **`vue-tsc --noEmit`** (Vue) or **`svelte-check`** (Svelte) strictly in CI, unit-test composables/`.svelte.ts` modules with Vitest, test components with Testing Library, and verify SSR/Form Actions via Playwright.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**:
  - *Vue*: Destructuring `reactive()` without `toRefs()` (silent dead UI!); mixing Options API and Composition API randomly in one repo; using `v-html` on unsanitized user strings (stored XSS!); mutating props directly.
  - *Svelte*: Abusing `$effect` to synchronize state that belongs in `$derived` (causes infinite reactive loops!); wrapping 10,000 read-only rows in deep `$state()` Proxy instead of `$state.raw()`; mixing legacy Svelte 4 `$:` syntax and Svelte 5 Runes inside the same file; using `{@html ...}` on untrusted input without DOMPurify.
- **Multi-agent guidance**: Lock new Vue repos to `<script setup lang="ts">` + Pinia + `vue-tsc` and new Svelte repos to Svelte 5 Runes (`runes: true` compiler option) + `svelte-check`; ban `v-html` / `{@html}` on untrusted data.
- **Compatible approaches**: Pair with [Performance and Bundling](./performance-and-bundling.md) (`Vite 8`), [State and Forms](./state-and-forms.md), and [HTML, CSS, and Browser Platform](./html-css-and-browser-platform.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Vue 3.5+ (`<script setup>`, Vite 8, Pinia, Vue Query)** or **Svelte 5 + SvelteKit (Runes, `use:enhance`, Vite 8)** depending on team preference and ecosystem library requirements.
- **Migration path**: Legacy Vue 2/Options -> Vue 3.5 `<script setup>` -> opt-in Vapor Mode per leaf component once Vue 3.6 GA is verified; Legacy Svelte 4 -> run official `npx sv migrate svelte-5` incrementally and enable `runes: true`.
- **Validation checklist**:
  - [ ] Vue uses `<script setup lang="ts">`, `vue-tsc`, and Pinia/Vue Query (zero Options API/Vuex on new code).
  - [ ] Svelte uses Svelte 5 Runes (`$state`, `$state.raw`, `$derived`, Snippets) and passes `svelte-check`.
  - [ ] Zero unsanitized `v-html` or `{@html}` sinks; SSR routes and form actions validate inputs server-side.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://vuejs.org/guide/introduction.html | Vue.js Core Team | Vue 3 Official Documentation (3.5+ Composition API & <script setup>) | 2026-12-21 | Canonical Composition API, ref/shallowRef reactivity rules, and Pinia/Nuxt ecosystem |
| https://github.com/vuejs/core/releases | Vue.js Core Team | vuejs/core Releases (Vue 3.5 stable & 3.6 Vapor Mode RC trajectory, 2026) | 2026-12-21 | Authoritative release status for Vue 3.5 and Vue 3.6 Vapor Mode |
| https://svelte.dev/docs/svelte/overview | Svelte Core Team | Svelte 5 Runes & Snippets Documentation (current) | 2026-12-21 | Explicit $state, $state.raw, $derived, $effect, $props, and Snippet primitives |
| https://svelte.dev/blog/whats-new-in-svelte-august-2026 | Svelte Core Team | What's New in Svelte & SvelteKit 3 Preview (Aug 2026) | 2026-12-21 | SvelteKit 2.70+ form actions, SvelteKit 3 preview, shallow routing, and deployment detection |
