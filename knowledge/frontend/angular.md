---
id: knowledge.frontend.angular
title: "Modern Angular (v21 / v22): Zoneless Signals, Signal Forms, `httpResource`, and Angular Aria"
kind: knowledge
domain: frontend
status: active
version: 0.1.0
aliases: [angular, angular-21, angular-22, zoneless, angular-signals, signal-forms, angular-aria]
covers: [knowledge.frontend.angular]
tags: [frontend, angular, typescript, enterprise, signals]
depends_on: [core.quality-policy, knowledge.languages.typescript, knowledge.frontend.forms]
related: [knowledge.frontend.forms, knowledge.frontend.rendering, knowledge.design.accessibility]
sources: ["https://blog.angular.dev/announcing-angular-v22-c52bb83a4664", "https://blog.angular.dev/announcing-angular-v21-57946c34f14b", "https://angular.dev/guide/zoneless"]
updated: 2026-12-21
---

# Modern Angular (v21 / v22): Zoneless Signals, Signal Forms, `httpResource`, and Angular Aria

## Problem, Applicability, and Counterexamples

Provides a batteries-included, strongly opinionated TypeScript application framework—routing, DI, HTTP, forms, SSR, i18n, accessibility primitives, and CLI—built for large multi-team enterprise frontends that require consistent conventions across years of evolution.

**When to use**: Large multi-team enterprise web applications, long-lived B2B platforms valuing uniform architecture, strict TypeScript templates, built-in DI/Router/HttpClient/Forms, and automated CLI upgrades (`ng update`).

**When to avoid / Counterexamples**:
- Small marketing landing pages, lightweight embedded widgets, or solo prototypes where Angular's CLI/DI structure is heavier than static HTML, Astro, Vite+Svelte, or Vite+React.
- **Never write legacy NgModule / Zone.js / `*ngIf` boilerplate in 2026!** Modern Angular v21–v22 is standalone, zoneless, signal-first, and uses built-in `@if`/`@for`/`@defer` template control flow.

## Mechanism and Worked Example

### Angular v22 Architecture: Zoneless + OnPush Defaults, Signals, DI, and Tooling
**Verified baseline (Dec 2026)**: **Angular v22** (released June 3, 2026; `v22.2`–`v22.3` in H2 2026; following **Angular v21** Nov 19, 2025):
- **Zoneless + `OnPush` by Default**:
  - **Zone.js is removed by default in Angular v21+**, eliminating monkey-patched browser async APIs, cutting bundle size, and improving stack traces & INP!
  - **Angular v22 makes `ChangeDetectionStrategy.OnPush` the default** for new apps, aligning components cleanly with Signals-driven fine-grained change notifications.
  - Note for SSR & legacy migration: Replace `NgZone.onStable` checks with `afterNextRender` / `afterEveryRender`, and register custom async SSR tasks via `PendingTasks` (`pendingUntilEvent` in `rxjs-interop`) so SSR serialization waits deterministically without Zone.js!
- **Signals-First Reactivity & Async Resources**:
  - Model synchronous UI state with **`signal()`**, **`computed()`**, **`linkedSignal()`**, and **`input()` / `model()` / `output()`** signal component APIs—reserve **`RxJS`** cleanly for complex multi-event streams (WebSockets, debounced search pipelines, retry combinators) bridged via `toSignal()` / `toObservable()`.
  - **`resource()` and `httpResource()`** graduated to **production-ready in Angular v22** for declarative signal-driven async data loading with built-in request cancellation and status tracking.
- **Signal Forms & Angular Aria (v21–v22)**:
  - **Signal Forms** (introduced v21, stabilized & integrated with Material/Aria in v22): Composable, type-safe, reactive forms driven natively by Signals (no manual `markForCheck()` needed unlike legacy ReactiveForms under zoneless!).
  - **Angular Aria**: Official unstyled, signal-based **accessible headless primitives** (Accordion, Combobox, Grid, Listbox, Menu, Tabs, Toolbar, Tree) adhering to WAI-ARIA APG so teams build custom branded accessible UIs without adopting full Material styling!
- **Modern Templates, Router & Tooling**:
  - Use built-in **`@if`**, **`@for (...; track item.id)`** (mandatory explicit `track` prevents DOM thrashing!), **`@switch`**, and **`@defer (on viewport)`** for effortless declarative template-level lazy loading!
  - **Angular v22 Router** integrates natively with the browser **Navigation API**, **Vitest** is the stable default test runner (replacing Karma/Jasmine!), and the CLI ships an official **Angular MCP Server** + TypeScript 6/7 compiler compatibility.

**Worked Example (unexecuted modern Angular v22 standalone zoneless Signal component with `@for` & `@defer`):**

```typescript
// Unexecuted example — Angular v22 standalone, zoneless, Signals + @for track + input()
import { Component, computed, input, signal } from "@angular/core";

@Component({
  selector: "app-invoice-filter",
  standalone: true,
  template: `
    <label for="inv-q">Filter invoices</label>
    <input id="inv-q" [value]="query()" (input)="query.set($any($event.target).value)" />
    <ul>
      @for (inv of filtered(); track inv.id) {
        <li>{{ inv.number }} — {{ inv.totalCents }}</li>
      } @empty {
        <li>No matching invoices.</li>
      }
    </ul>
  `,
})
export class InvoiceFilterComponent {
  readonly invoices = input.required<readonly { id: string; number: string; totalCents: number }[]>();
  protected readonly query = signal("");
  protected readonly filtered = computed(() => {
    const q = this.query().trim().toLowerCase();
    return this.invoices().filter((i) => i.number.toLowerCase().includes(q));
  });
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium for large teams (automated `ng update` migrations keep multi-year enterprise apps current with minimal manual toil; strict compiler template checks catch typos and type bugs at build time).
- **Performance & scalability**: Zoneless + `OnPush` + Signals + `@defer` block lazy loading + incremental hydration make modern Angular v22 competitive on Core Web Vitals (`INP <= 200ms`) even in giant enterprise apps.
- **Testing strategy**: Default **Vitest** (`TestBed` runs zoneless by default in v21+!) for fast unit/component specs + `@angular/cdk/testing` Component Harnesses + Playwright E2E + `axe-core` accessibility assertions.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Generating outdated `NgModule`, `*ngIf`/`*ngFor`, `Zone.js`, or Karma boilerplate on new Angular 21/22 projects (common LLM training-data lag!); mutating a signal's array/object in place instead of immutable `.update()` (breaks `OnPush`/zoneless change detection!); subscribing manually inside components without `takeUntilDestroyed()` or `toSignal()` (memory leaks!); relying on `NgZone.onStable` in zoneless apps (never emits!); using `@for (...; track $index)` on mutable reordered lists instead of unique IDs; omitting `PendingTasks` for custom async SSR tasks.
- **Multi-agent guidance**: Explicitly instruct coding agents to target **Angular v22 standalone, zoneless, Signals (`input`/`computed`/`signal`/`httpResource`), Signal Forms, Angular Aria, `@if`/`@for`/`@defer`, and Vitest**—reject any PR introducing `NgModule`, `zone.js`, or `*ngIf`.
- **Compatible approaches**: Pair with [TypeScript](../languages/typescript.md), [State and Forms](./state-and-forms.md), and [Accessibility in Design](../design/accessibility.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Angular v22 standalone + zoneless + Signals + Angular Aria (for custom brand UIs) or Angular Material 3 + Vitest + `@defer` route/widget code splitting.
- **Migration path**: Legacy Angular 16–19 -> run `ng update` step-by-step -> run standalone & control-flow schematics (`@if`/`@for`) -> convert state to Signals + `OnPush` -> remove `zone.js` -> switch Karma to Vitest.
- **Validation checklist**:
  - [ ] Standalone components only (zero `NgModule`), zoneless change detection, and `OnPush` defaults active.
  - [ ] Templates use `@if`/`@for (track item.id)`/`@defer`; state uses Signals/`httpResource`/Signal Forms (RxJS bridged cleanly via `takeUntilDestroyed`/`toSignal`).
  - [ ] Custom accessible widgets build on **Angular Aria** or CDK; CI runs **Vitest** + strict template type checking.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://blog.angular.dev/announcing-angular-v22-c52bb83a4664 | Google Angular Team | Announcing Angular v22 (June 3, 2026) | 2026-12-21 | Stable Signal Forms, production resource()/httpResource(), OnPush default, Navigation API router integration, and TypeScript 6/7 compiler updates |
| https://blog.angular.dev/announcing-angular-v21-57946c34f14b | Google Angular Team | Announcing Angular v21 (Nov 19, 2025) | 2026-12-21 | Zoneless default (no zone.js), Angular Aria headless primitives, Vitest default test runner, and Angular MCP Server |
| https://angular.dev/guide/zoneless | Google Angular Documentation | Angular Zoneless Guide (v21/v22, current) | 2026-12-21 | Zoneless change notification mechanisms, afterNextRender, PendingTasks for SSR, and TestBed zoneless defaults |
