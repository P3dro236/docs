---
id: knowledge.architecture.mvc
title: "UI Presentation Architectures Compared: MVC, MVP, MVVM, MVI, and Flux"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [mvc, mvp, mvvm, mvi, flux, udf, unidirectional-data-flow, ui-architecture, knowledge.architecture.mvp, knowledge.architecture.mvvm, knowledge.architecture.mvi, knowledge.architecture.flux]
covers: [knowledge.architecture.mvc, knowledge.architecture.mvp, knowledge.architecture.mvvm, knowledge.architecture.mvi, knowledge.architecture.flux]
tags: [architecture, mvc, mvp, mvvm, mvi, flux, ui, frontend]
depends_on: [knowledge.engineering.solid]
related: [knowledge.architecture.state-machines, knowledge.architecture.hexagonal]
sources: ["https://martinfowler.com/eaaDev/uiArchs.html", "https://developer.android.com/topic/architecture/ui-layer", "https://react.dev/learn/managing-state"]
updated: 2026-12-21
---

# UI Presentation Architectures Compared: MVC, MVP, MVVM, MVI, and Flux

## Problem, Applicability, and Counterexamples

Separates UI rendering, user input handling, presentation state, and domain logic so interactive web, mobile, and desktop applications remain testable, predictable, and free of tangled two-way state cascades.

**When to use**: Server-rendered web apps (MVC), native mobile & desktop apps (MVVM/MVI), and stateful rich web SPAs/desktop tools (Flux/UDF/MVI).

**When to avoid / Counterexamples**:
- Do not wire app-wide Flux/Redux/MVI boilerplate into static content sites, server-rendered forms, or simple local component toggles—local state + URL search params + server-cache queries (`TanStack Query` / `SWR`) handle 80% of web state with a fraction of the code.
- Never put **remote server cache data** and **ephemeral form keystrokes** into the same monolithic global Flux store.

## Mechanism and Worked Example

### Model-View-Controller (MVC)
Separates **Model** (domain data & rules), **View** (rendered representation), and **Controller** (receives input, invokes Model, selects View).
- **Where MVC excels**: Classic server-side request/response web apps (Rails, Django, Laravel, ASP.NET MVC) where each HTTP request naturally resets state and renders HTML cleanly.
- **Client GUI pitfall**: In stateful desktop/iOS UIKit apps, Controllers accumulate layout, networking, animation, and validation ("Massive View Controller") unless presentation logic is extracted.

### Model-View-Presenter (MVP / Passive View)
Decouples the View behind a strict interface (`interface LoginView { showSpinner(); showError(msg); }`). The **Presenter** handles all events, talks to the Model, and imperatively pushes display updates back into the passive View.
- **Strength**: Enables pure unit testing of UI presentation logic with zero GUI runtime.
- **Modern status**: Largely superseded on declarative reactive toolkits (React, SwiftUI, Jetpack Compose, Flutter, Vue, Svelte) by MVVM and MVI/UDF, though still useful when wrapping legacy imperative widget toolkits.

### Model-View-ViewModel (MVVM)
The **ViewModel** exposes observable presentation state streams/properties (`StateFlow`, SwiftUI `@Observable`, Vue/Svelte reactive stores, WPF `INotifyPropertyChanged`) and user command methods; the declarative **View** subscribes to the ViewModel without the ViewModel holding any reference to UI widget classes!
- **Best fit**: Default recommended architecture on **Android (Jetpack Compose + `ViewModel` + `StateFlow`)**, **iOS (SwiftUI + `@Observable`)**, and **Desktop (.NET/WPF/Avalonia)**—cleanly survives configuration changes (like screen rotation) and unit-tests cleanly.

### Model-View-Intent (MVI / Unidirectional Immutable State)
Specializes MVVM + UDF into a strict cyclic loop:
1. User/system produces a typed **`Intent`** (`LoadInvoices`, `FilterChanged("paid")`).
2. A pure **`Reducer(currentState, result) -> nextState`** produces a **single immutable `UiState`** (typically a discriminated union / sealed class making contradictory flag combinations like `isLoading=true && error!=null && items.length>0` **unrepresentable at compile time!**).
3. One-off side effects (navigation, toast alerts, analytics) are modeled explicitly as consumable state events or dedicated side-effect channels—never re-fired accidentally on screen rotation!

### Flux and Unidirectional Data Flow (UDF)
Introduced by Meta (2014) and evolved into modern **Unidirectional Data Flow** across React, Redux Toolkit, Zustand, Elm, and Jetpack Compose: **State flows strictly down** (`Store/State -> View`) and **Events/Actions flow strictly up** (`View -> Action -> Reducer/Store`), eliminating cascading bidirectional data-binding cycles where mutating field A triggers listener B which mutates C which loops back into A.

### Objective Comparison Matrix
| Pattern | Data Flow | View-Logic Coupling | Primary Ecosystem Fit | Main Failure Mode |
|---|---|---|---|---|
| **MVC** | Request -> Controller -> Model -> View | Controller knows View | Server-side HTML web apps | Massive View Controller in stateful GUIs |
| **MVP** | Bidirectional via View interface | Low (testable Passive View) | Legacy imperative GUI toolkits | Verbose imperative View interface boilerplate |
| **MVVM** | Reactive binding (View -> ViewModel) | Zero View ref in ViewModel | Android Compose, iOS SwiftUI, Desktop | Fragmented mutable fields causing inconsistent states |
| **Flux / UDF** | Strictly unidirectional (`Action -> State -> View`) | Decoupled stores | Web SPAs (React/Zustand/Redux Toolkit) | Stuffing server cache & local inputs into global store |
| **MVI** | Strictly unidirectional + single immutable `UiState` | Pure reducer, zero View ref | Complex async mobile/web screens, offline tools | Boilerplate for trivial static screens |

**Worked Example (unexecuted MVI / UDF discriminated `UiState` eliminating impossible states in TypeScript):**

```typescript
// Unexecuted example — MVI/UDF pure reducer making impossible UI states unrepresentable
export type InvoiceListState =
  | { kind: "idle" }
  | { kind: "loading" }
  | { kind: "loaded"; items: readonly InvoiceSummary[]; filter: "all" | "open" | "paid" }
  | { kind: "error"; message: string; retryable: boolean };

export type InvoiceIntent =
  | { type: "LOAD_STARTED" }
  | { type: "LOAD_SUCCEEDED"; items: InvoiceSummary[] }
  | { type: "LOAD_FAILED"; message: string; retryable: boolean }
  | { type: "FILTER_CHANGED"; filter: "all" | "open" | "paid" };

export function invoiceReducer(state: InvoiceListState, intent: InvoiceIntent): InvoiceListState {
  switch (intent.type) {
    case "LOAD_STARTED":
      return { kind: "loading" };
    case "LOAD_SUCCEEDED":
      return { kind: "loaded", items: intent.items, filter: state.kind === "loaded" ? state.filter : "all" };
    case "LOAD_FAILED":
      return { kind: "error", message: intent.message, retryable: intent.retryable };
    case "FILTER_CHANGED":
      return state.kind === "loaded" ? { ...state, filter: intent.filter } : state;
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest for Server MVC and simple MVVM/local state; Medium for strict MVI across an entire app—apply MVI selectively to screens with complex async transitions (checkout, device sync, multi-step editors) and plain local state elsewhere.
- **Performance & scalability**: Immutable single-state objects (`MVI`/`Flux`) require fine-grained selectors or memoized slices so editing one text input does not re-render a 500-row table!
- **Testing strategy**: Unit-test pure `Reducer(state, intent) -> nextState` transitions and ViewModel flows directly without booting a browser/emulator; reserve UI/E2E tests for real DOM/accessibility and critical user journeys.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting remote API cache tables into global Redux/Flux stores instead of using a dedicated server-state cache (`TanStack Query` / `SWR` / Apollo); boolean-flag soup (`isLoading`, `isError`, `isEmpty`, `hasLoaded`) instead of discriminated unions; storing derived totals in state rather than computing them from source state; triggering network side effects inside pure reducers; re-firing one-off navigation/toast events on mobile screen rotation.
- **Multi-agent guidance**: Keep state classification explicit in frontend specs: (1) **URL state** (filters, pagination, active tab), (2) **Server cache state** (dedicated query library), (3) **Local UI state** (`useState`/component state), and (4) **Shared client state** (lean MVVM/UDF/MVI store). Prevent agents from dumping all 4 into one global store.
- **Compatible approaches**: Pair with [State Machines and Data-Oriented Design](./state-machines-and-data-oriented.md) and `knowledge.frontend.state` / `knowledge.frontend.react`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Server-rendered HTML/MVC for content/form apps; for interactive SPAs/mobile, combine URL state + server-cache hooks + local component state + a small MVVM/UDF discriminated reducer only for complex stateful screens.
- **Migration path**: Local component state -> lift shared state into MVVM ViewModel / lightweight UDF store -> upgrade high-complexity async screens to discriminated MVI or formal Statecharts (`XState v5`).
- **Validation checklist**:
  - [ ] Remote server data, URL params, local form state, and shared client state are cleanly separated.
  - [ ] Complex async screens use discriminated union `UiState` (zero contradictory boolean flags).
  - [ ] Reducers and ViewModels contain zero direct DOM/UI-widget references and are unit-tested cleanly.
  - [ ] Fine-grained selectors prevent unrelated components from re-rendering on state updates.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://martinfowler.com/eaaDev/uiArchs.html | Martin Fowler | GUI Architectures (2006, enduring taxonomy) | 2026-12-21 | Canonical lineage and trade-offs across MVC, Passive View (MVP), and Presentation Model (MVVM) |
| https://developer.android.com/topic/architecture/ui-layer | Android Developers (Google) | Guide to App Architecture: UI Layer & Unidirectional Data Flow (current) | 2026-12-21 | MVVM + UDF immutable UiState, one-off UI event handling, and configuration-change survival |
| https://react.dev/learn/managing-state | React Team (Meta) | React Documentation: Managing State & Reducers (current) | 2026-12-21 | Unidirectional data flow, avoiding contradictory state flags, and pure reducer extraction |
