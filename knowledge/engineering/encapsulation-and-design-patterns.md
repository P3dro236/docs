---
id: knowledge.engineering.design-patterns
title: "Information Hiding (Encapsulation) and Pragmatic Modern Design Patterns"
kind: knowledge
domain: engineering
status: active
version: 0.1.0
aliases: [encapsulation, information-hiding, tell-dont-ask, law-of-demeter, design-patterns, gof, strategy, adapter, factory, knowledge.engineering.encapsulation]
covers: [knowledge.engineering.encapsulation, knowledge.engineering.design-patterns]
tags: [engineering, encapsulation, design-patterns, modularity, oop, clean-code]
depends_on: [core.quality-policy, knowledge.engineering.solid, knowledge.engineering.kiss]
related: [knowledge.engineering.aha, knowledge.engineering.functional, knowledge.architecture.hexagonal]
sources: ["https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610", "https://www.industriallogic.com/xp/refactoring/", "https://martinfowler.com/bliki/TellDontAsk.html", "https://dl.acm.org/doi/10.1145/361598.361623"]
updated: 2026-12-21
---

# Information Hiding (Encapsulation) and Pragmatic Modern Design Patterns

## Problem, Applicability, and Counterexamples

Protects module invariants from silent external corruption via strict information hiding—and applies classic Design Patterns strictly as lightweight shared vocabulary when concrete change pressures arise, rather than forcing 1994 C++/Java boilerplate into modern languages that solve those problems natively.

**When to use**: Designing clean module APIs, hiding volatile data structures/SDKs behind stable facades, and choosing proven structural/behavioral patterns for genuinely varying extension points.

**When to avoid / Counterexamples**:
- **Never treat the GoF catalog as a checklist to prove architectural sophistication** ("Patternitis": wrapping a 10-line `if` statement in an `AbstractStrategyFactoryVisitorBuilder`)—many classic 1994 GoF patterns exist solely to work around missing first-class functions, closures, algebraic unions, or module systems in C++98/Java 1.1!

## Mechanism and Worked Example

### Encapsulation and Information Hiding (Invariants, Tell-Don't-Ask, Visibility)
Grounded in David Parnas (1972): **Encapsulation is NOT merely marking fields `private` and auto-generating public `getX()`/`setX()` for every field!** Real encapsulation hides *representation decisions likely to change* behind an **invariant-preserving behavioral boundary**:
1. **Protect invariants at the boundary**: Return immutable copies or `ReadonlyArray`/`ReadonlyMap` views (never expose an internal mutable array via `getItems()` so callers can `.push()` invalid rows bypassing validation!).
2. **Tell, Don't Ask (Law of Demeter)**: Instead of reaching through three layers (`order.getCustomer().getWallet().setBalance(bal - cost)`), tell the owning boundary what business action to perform (`wallet.debit(cost)`)—eliminates train-wreck coupling across internal structures!
3. **Strict Module Visibility**: Default every symbol to **private / module-internal** (`internal/` in Go, `pub(crate)` in Rust, non-exported in TS/ESM, `internal` in C#, package-private in Java); export only the minimal documented public contract!

### Pragmatic Design Patterns: High-Value GoF Patterns vs. Language-Obsolete Ceremony
Evaluate classic Gang of Four (Gamma, Helm, Johnson, Vlissides, 1994) patterns through a **modern 2026 multi-paradigm lens**:

| Pattern | Modern Relevance | Idiomatic 2026 Implementation | When to Avoid |
|---|---|---|---|
| **Adapter** | **Essential** | Thin wrapper isolating vendor SDKs (`LlmPort`, Stripe, S3) behind domain interface | Wrapping stable stdlib types needlessly |
| **Facade** | **Essential** | Clean module public `index.ts` / service entrypoint hiding multi-step internals | Pass-through facade adding zero simplification |
| **Strategy** | **High** (simpler!) | **Pass a first-class function / closure** (`type Pricer = (items) => Money`) or tiny interface! | Creating 5 boilerplate `class *Strategy` wrappers when 1 function map works |
| **Decorator / Middleware** | **High** | Composable HTTP/handler wrappers (logging, auth, rate-limit, retry, circuit breaker) | Deeply nested opaque 12-layer decorator stacks hiding call flow |
| **Observer / Pub-Sub** | **High** | Typed EventEmitter, Signals, RxJS, or async Outbox/CloudEvents | Unmanaged listeners leaking memory (always return `unsubscribe()`!) |
| **Factory Function** | **Medium** | Plain static constructor (`Money.of(cents, currency)`) validating invariants | Speculative `AbstractFactory` hierarchies for 1 implementation |
| **Builder** | **Selective** | Only for complex multi-optional configs (SQL query builders, test fixture factories) | Plain JS/TS/Python/Kotlin code where **named options objects** work natively! |
| **State** | **High** | Explicit table-driven [Finite State Machine](../architecture/state-machines-and-data-oriented.md) or sealed union | Over-engineered class-per-state hierarchies for 3 simple states |
| **Singleton** | **Rarely / Avoid!** | **Inject a single instance from Composition Root** instead of global `Foo.getInstance()`! | Global mutable Singletons destroy unit-test isolation and hide dependencies! |
| **Visitor** | **Mostly Obsolete** | **Exhaustive pattern matching** over `sealed` unions / Rust `enum` / C# 15 `union` / TS discriminated unions! | Double-dispatch Visitor boilerplate in languages with pattern matching |

**Worked Example (unexecuted modern Encapsulation + Function-based Strategy replacing verbose GoF classes in TypeScript):**

```typescript
// Unexecuted example — Real encapsulation (private mutable state, immutable snapshot, invariant method)
// paired with lightweight first-class function Strategy (zero boilerplate Strategy subclasses!)
export type ShippingFeeStrategy = (weightGrams: number, subtotalCents: number) => number;

export const SHIPPING_STRATEGIES: Record<"standard" | "express", ShippingFeeStrategy> = {
  standard: (g, sub) => (sub >= 10_000 ? 0 : 790 + Math.ceil(g / 500) * 150),
  express:  (g)      => 1_990 + Math.ceil(g / 500) * 350,
};

export class Cart {
  readonly #items: { sku: string; qty: number; unitCents: number }[] = []; // True JS private field

  addItem(sku: string, qty: number, unitCents: number): void {
    if (!Number.isInteger(qty) || qty <= 0 || unitCents < 0) throw new Error("Invalid cart item");
    this.#items.push({ sku, qty, unitCents });
  }
  getItems(): readonly Readonly<{ sku: string; qty: number; unitCents: number }>[] {
    return this.#items.map((i) => Object.freeze({ ...i })); // Defensive immutable copy
  }
  subtotalCents(): number {
    return this.#items.reduce((sum, i) => sum + i.qty * i.unitCents, 0);
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest when patterns emerge *during refactoring* to relieve observed friction (Fowler's *Refactoring to Patterns*); High maintenance tax when patterns are bolted on speculatively upfront before real variation exists!
- **Performance & scalability**: Modern function-map Strategies, Facades, and exhaustive union matching compile to minimal allocations and branch cleanly without deep virtual-dispatch chains.
- **Testing strategy**: Encapsulated modules with injected dependencies (no global Singletons!) let tests exercise every public invariant cleanly without reaching into private fields via reflection or test-only backdoors.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: **"Patternitis"** (naming classes `AbstractOrderProcessingStrategyFactory` for 1 implementation); **Pseudo-encapsulation** (private fields paired with public setters and leaked mutable references `return this.items`); **Global Mutable Singletons** (`Database.getInstance()`) causing flaky order-dependent parallel tests; implementing double-dispatch **Visitor** or **Builder** classes in modern TypeScript/Python/Rust/Kotlin where exhaustive unions and named options already exist natively; leaking `unsubscribe`-less Observer callbacks (memory leaks!).
- **Multi-agent guidance**: Instruct coding agents to prefer native language features (first-class functions, discriminated unions, options objects, module visibility) over classic GoF class ceremony, ban global mutable Singletons in favor of constructor injection, and treat patterns strictly as refactoring targets justified by concrete variation.
- **Compatible approaches**: Pair with [SOLID and Modular Design](./solid-and-modular-design.md), [Programming Paradigms](./programming-paradigms.md), and [Abstraction Heuristics (WET, AHA, Rule of Three)](./abstraction-heuristics-wet-aha-rule-of-three.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Strict module visibility (`export` minimal public API) + defensive immutability + plain functions/maps for Strategy + narrow Adapter/Facade boundaries + constructor-injected single instances at the composition root.
- **Migration path**: Clean concrete code -> refactor to a narrow Strategy function / Adapter / FSM / Middleware Decorator *only* when real variation #2 or #3 arrives -> never introduce speculative GoF class hierarchies upfront.
- **Validation checklist**:
  - [ ] Internal mutable state is truly private (zero leaked mutable collection references or unguarded setters).
  - [ ] Every applied design pattern solves an active, observed variation axis using idiomatic modern language features.
  - [ ] Zero global mutable Singletons (shared instances are wired explicitly at the composition root).
  - [ ] Observer/event subscriptions expose deterministic cleanup/unsubscribe handles.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610 | Erich Gamma, Richard Helm, Ralph Johnson & John Vlissides (GoF) | Design Patterns: Elements of Reusable Object-Oriented Software (Addison-Wesley, 1994) | 2026-12-21 | Canonical pattern vocabulary (Adapter, Facade, Strategy, Decorator, Observer, Factory, State) and composition over inheritance |
| https://www.industriallogic.com/xp/refactoring/ | Joshua Kerievsky | Refactoring to Patterns (Addison-Wesley, 2004) | 2026-12-21 | Introducing patterns incrementally through refactoring rather than speculative upfront over-engineering |
| https://martinfowler.com/bliki/TellDontAsk.html | Martin Fowler | Tell-Don't-Ask (2013, enduring reference) | 2026-12-21 | Co-locating data and invariant-enforcing behavior inside encapsulated boundaries |
| https://dl.acm.org/doi/10.1145/361598.361623 | David L. Parnas | On the Criteria To Be Used in Decomposing Systems into Modules, CACM (1972) | 2026-12-21 | Information hiding around volatile design decisions as the essence of encapsulation |
