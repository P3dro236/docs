---
id: knowledge.engineering.solid
title: "Pragmatic SOLID, Cohesion, Coupling, Composition, and Dependency Inversion"
kind: knowledge
domain: engineering
status: partial
version: 0.1.0
covers:
  - knowledge.engineering.solid
  - knowledge.engineering.soc
  - knowledge.engineering.cohesion
  - knowledge.engineering.coupling
  - knowledge.engineering.composition
  - knowledge.engineering.dependency-inversion
aliases:
  - solid
  - soc
  - separation-of-concerns
  - cohesion
  - coupling
  - composition
  - dependency-inversion
  - knowledge.engineering.soc
  - knowledge.engineering.cohesion
  - knowledge.engineering.coupling
  - knowledge.engineering.composition
  - knowledge.engineering.dependency-inversion
tags: [knowledge, engineering, solid, soc, cohesion, coupling, composition, dependency-inversion, modular-design]
depends_on: [core.constitution, core.quality-policy]
related:
  - area.knowledge
  - knowledge.engineering.kiss
  - knowledge.engineering.refactoring
  - knowledge.architecture.layered
  - knowledge.quality.code-review
sources: [SRC-002, SRC-006, SRC-021]
provenance: "Normalized from user-owned local engineering standards SRC-002, SRC-006, and diagnostic guide SRC-021."
updated: 2026-12-21
---

# Pragmatic SOLID, Cohesion, Coupling, Composition, and Dependency Inversion

This article defines the pragmatic application of SOLID and modular design fundamentals across full-stack ecosystems (JavaScript, TypeScript, React, Node.js, Express, Java, SQL, and C#). Its golden rule is: **apply SOLID when it reduces coupling and improves testability or maintenance; never create single-implementation interfaces or artificial hierarchies merely to satisfy an acronym**.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Controls change propagation, prevents god classes and tangled controllers, and isolates volatile infrastructure details from core domain logic so modules can be tested and evolved safely.
- **When it applies**: Medium-to-large services, frontend applications with shared state and business rules, multi-module backends, and any module undergoing structural refactoring.
- **Counterexamples (when NOT to over-apply)**:
  - Do not wrap framework repositories (such as Spring `JpaRepository` or Entity Framework `DbContext`) in empty pass-through interfaces when no custom domain logic or query boundary exists.
  - Do not build deep inheritance trees or multi-class `StrategyFactory` hierarchies when a declarative handler map or small pure function solves the problem directly.
  - Do not fragment a cohesive 40-line script into five files purely to satisfy an abstract layer template.

## Mechanism and Worked Example

### SOLID Principles (Pragmatic Application)

1. **Single Responsibility Principle (SRP)**: A module, class, React component, or HTTP endpoint should have one clear reason to change.
   - *Violation signals*: An Express or Spring controller mixing HTTP validation, business rules, and raw SQL; a React component combining data fetching, heavy transformation, global state, and large presentation markup; a multi-thousand-line `Service` or `Manager` handling unrelated domains.
   - *Remediation*: Extract cohesive units—input validation at the edge, pure domain logic, dedicated persistence/repository modules, and focused hooks or presentational components.
2. **Open/Closed Principle (OCP)**: Adding a new variant should not require rewriting sprawling conditional blocks.
   - *Preferred application*: Start with declarative handler registries, decision tables, or configuration maps (JavaScript/TypeScript objects or `Map`, Java `Map`, C# `Dictionary`). Reach for class polymorphism only when variants carry genuinely rich, distinct behavior.
3. **Liskov Substitution Principle (LSP)**: Every subtype or interface implementation must honor the preconditions, postconditions, and failure contracts of its base contract.
   - *Violation signals*: Methods throwing `NotImplementedException` or `UnsupportedOperationException`, returning unexpected `null` values, or forcing callers to branch on `instanceof`.
4. **Interface Segregation Principle (ISP)**: Consumers must not depend on methods or properties they do not use.
   - *TypeScript*: Define narrow use-case types (for example, using `Pick` or focused interfaces) instead of "god DTOs".
   - *Java / C#*: Split oversized interfaces (such as monolithic `IRepository` contracts) into focused read/write or aggregate-specific interfaces when callers only consume a subset.
   - *React*: Pass only the props a component actually needs rather than forwarding entire parent state objects indiscriminately.
5. **Dependency Inversion Principle (DIP)**: High-level business rules must not depend directly on volatile infrastructure details (external SDKs, specific database drivers, system clocks, or local filesystems).

### Separation of Concerns (SoC)

Keep transport/presentation concerns (HTTP parsing, CLI flags, UI rendering), domain rules (deterministic business calculations and invariants), and I/O integrations (database queries, third-party APIs, storage) in distinct boundaries so a change in transport or storage format does not force edits to business logic.

### Cohesion

Elements grouped inside the same file, class, or module must belong to the same domain concept and change together. High cohesion keeps related invariants localized and avoids scattering a single business rule across unrelated utility files.

### Coupling

Minimize knowledge of internal implementation details across module boundaries. Eliminate circular dependencies by extracting shared contracts or inverting the dependency direction. Watch for hidden coupling to global mutable state, wall-clock calls (`Date.now()`), filesystem paths, or network clients that block fast isolated unit tests.

### Composition Over Inheritance

When sharing behavior or supporting multiple variants, prefer **composition** and small, focused contracts over deep class inheritance hierarchies. Composition avoids fragile base classes and eliminates LSP violations caused by partial overrides.

### Dependency Inversion

Apply dependency inversion selectively at **seams that must be tested in isolation or swapped**:

- **Node.js / TypeScript**: Inject volatile dependencies (repositories, payment gateways, email clients, clocks) through function parameters or constructor arguments at domain boundaries.
- **Java (Spring) / C# (.NET)**: Use constructor injection through the project's existing DI container without adding redundant wrappers over abstractions the framework already provides; avoid field injection (`@Autowired` on fields) and mutable static singletons.

**Worked Example (Pragmatic Dependency Inversion & ISP in TypeScript):**

```typescript
// Focused port (ISP): domain logic depends only on what it actually needs
export interface Clock {
  now(): Date;
}

export interface InvoiceStore {
  findById(invoiceId: string): Promise<{ id: string; dueAt: Date; paid: boolean } | null>;
}

// Pure domain use case using constructor/parameter injection (DIP + Composition)
export async function isInvoiceOverdue(
  invoiceId: string,
  deps: { store: InvoiceStore; clock: Clock },
): Promise<boolean> {
  const invoice = await deps.store.findById(invoiceId);
  if (!invoice || invoice.paid) {
    return false;
  }
  return deps.clock.now().getTime() > invoice.dueAt.getTime();
}
```

## Implementation Cost and Maintenance

- **Initial setup cost**: Low to moderate—introducing narrow function-parameter dependencies or constructor injection requires minimal boilerplate when restricted to real volatility seams.
- **Ongoing maintenance**: High cohesion and selective DIP substantially lower regression risk and speed up unit testing because domain rules execute deterministically without live infrastructure. Over-abstraction, conversely, increases indirection and onboarding cost. *(Formal coupling/cohesion metrics are deferred to Phase 2.)*

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Creating a 1-to-1 `IFooService` / `FooServiceImpl` pair for every class without multiple implementations or testing boundaries.
  - Passing god context objects or entire ORM entities directly into UI components or pure domain calculators.
  - Using inheritance to reuse helper methods across unrelated domain entities, leading to `UnsupportedOperationException` overrides.
- **Compatible complementary approaches**:
  - KISS/YAGNI/data-driven discipline ([clean-code-principles.md](clean-code-principles.md)).
  - Proportional architectural boundaries ([../architecture/pragmatic-architecture-and-boundaries.md](../architecture/pragmatic-architecture-and-boundaries.md)).
  - Architecture-pillar code review ([../quality/code-review.md](../quality/code-review.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: Start with plain modules and direct imports for stable internal helpers; pass volatile dependencies (clock, HTTP client, repository) as explicit parameters only when testability or swappability requires a seam.
- **Migration path**:
  1. Identify god modules, controllers mixing SQL with business logic, or tight coupling to clocks/I/O.
  2. Extract deterministic pure functions from mixed controllers or components.
  3. Introduce narrow, consumer-defined ports (ISP) only at external I/O boundaries.
  4. Replace deep inheritance with composed helper collaborators as classes evolve.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standard `SRC-002` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Pragmatic SOLID guidance across JS/TS/React/Node/Java/C# |
| Owned local standard `SRC-006` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Global engineering rules: cohesion, coupling, composition |
| Owned diagnostic guide `SRC-021` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Architectural diagnosis dimensions for coupling, SRP, and testability |

## Phase 2 Research Gaps

- Primary foundational citations (Robert C. Martin's SOLID papers, Barbara Liskov's behavioral subtyping definition, Parnas on modular decomposition, and Stevens/Myers/Constantine on cohesion and coupling) require formal verification in Phase 2.
- Quantitative static metrics (afferent/efferent coupling, instability, LCOM) and language-specific DI container edge cases remain to be added in Phase 2.
