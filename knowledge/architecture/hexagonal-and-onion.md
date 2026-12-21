---
id: knowledge.architecture.hexagonal
title: "Hexagonal (Ports and Adapters) and Onion Architecture"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [hexagonal, ports-and-adapters, onion-architecture, clean-boundaries, knowledge.architecture.hexagonal--dependency-inversion, knowledge.architecture.ports-and-adapters-alias, knowledge.architecture.onion]
covers: [knowledge.architecture.hexagonal, knowledge.architecture.ports-and-adapters-alias, knowledge.architecture.onion]
tags: [architecture, hexagonal, ports-and-adapters, onion, boundaries]
depends_on: [knowledge.architecture.layered, knowledge.engineering.solid]
related: [knowledge.architecture.vertical-slice, knowledge.architecture.ddd, knowledge.data.orm]
sources: ["https://alistair.cockburn.us/hexagonal-architecture/", "https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/", "https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/", "https://github.com/sverweij/dependency-cruiser"]
updated: 2026-12-21
---

# Hexagonal (Ports and Adapters) and Onion Architecture

## Problem, Applicability, and Counterexamples

Protects core business logic from framework lock-in, database/ORM leakage, and third-party vendor churn by inverting dependencies so delivery mechanisms (HTTP, CLI, queues) and infrastructure (PostgreSQL, Stripe, S3) plug into technology-agnostic core contracts.

**When to use**: Long-lived systems with non-trivial business invariants, multiple entry channels (HTTP API + CLI + background workers + automated tests), or external integrations likely to be swapped/mocked (payment gateways, LLM providers, hardware transports).

**When to avoid / Counterexamples**:
- **Do NOT apply strict multi-ring Hexagonal/Onion boilerplate to simple CRUD forms, admin dashboards, or read-only reporting endpoints**—mapping identical fields across `HttpDto -> Command -> DomainEntity -> OrmModel -> SqlRow` multiplies code 4x with zero business value.
- Do not add a 1:1 port interface around a stable internal helper that has only one implementation and zero external I/O.

**Prerequisites**: Clear separation of concerns ([SOLID and Modular Design](../engineering/solid-and-modular-design.md)) and automated dependency-direction linting (`dependency-cruiser`, ArchUnit, NetArchTest, or Go `internal/`).

## Mechanism and Worked Example

### Hexagonal Architecture (Inward Dependency Inversion)
Introduced by Alistair Cockburn (2005), Hexagonal divides a system into an **inside** (application & domain core, zero framework/DB/HTTP imports) and an **outside** (adapters implementing real I/O):
- **Driving (Primary) Adapters** initiate execution by calling **Inbound Ports** (use-case interfaces or application service entrypoints): HTTP controllers, gRPC handlers, CLI commands, queue consumers, and automated test harnesses.
- **Driven (Secondary) Adapters** implement **Outbound Ports** (narrow interfaces owned and defined in the language of the core): SQL repositories, payment gateways, email dispatchers, clocks, and LLM provider adapters (`knowledge.ai.provider-adapters`).
- **Single Composition Root**: Wire concrete adapters into core constructors once at application startup (`src/main.ts` / `cmd/server/main.go`), keeping the core 100% testable in milliseconds using lightweight in-memory Fakes ([Regression and Characterization Testing](../quality/regression-and-characterization-testing.md)).

### Ports and Adapters (Canonical Synonym for Hexagonal)
"Ports and Adapters" is Alistair Cockburn's own descriptive canonical name for Hexagonal Architecture (the hexagon is simply a visual drawing convenience giving room to attach multiple driving and driven ports—never an architectural mandate for six sides). Treat `ports-and-adapters` and `hexagonal` as identical concepts in ADRs, diagrams, and code reviews.

### Onion Architecture (Concentric Domain Rings)
Formalized by Jeffrey Palermo (2008), Onion expresses the same inward-pointing dependency rule as explicit concentric rings:
1. **Domain Model** (innermost core: Entities, Value Objects, pure invariants—zero dependencies).
2. **Domain Services** (cross-entity business policies).
3. **Application Services** (use-case orchestration, transaction boundary interfaces, port definitions).
4. **Outer Ring — Infrastructure, UI, and Tests** (HTTP frameworks, SQL/ORM implementations, external SDKs).
Unlike traditional layered architecture where the database sits at the bottom foundation, Onion places the database on the **outermost** replaceable ring.

### Objective Decision Criteria & File Structure
- Apply Hexagonal/Onion selectively **per module** inside a modular monolith ([Pragmatic Architecture and Boundaries](./pragmatic-architecture-and-boundaries.md))—use it for the 1–3 complex Core Subdomains while keeping simple Supporting CRUD modules as flat [Vertical Slices](./vertical-slice-and-packaging.md).
- **Recommended layout**:
```text
src/modules/billing/
  domain/
    money.ts                  # Pure Value Objects & invariants (zero external imports)
    invoice.ts                # Core entity & legal transitions
    ports.ts                  # Outbound Port interfaces (InvoiceRepo, PaymentGateway, Clock)
  application/
    issue-invoice.ts          # Inbound use case orchestrating domain + ports
  adapters/
    inbound/http-handler.ts   # Driving adapter (parses HTTP -> calls issue-invoice)
    outbound/pg-invoice-repo.ts # Driven adapter (implements InvoiceRepo with SQL)
    outbound/fake-invoice-repo.ts # Fast behavioral Fake for unit tests
```

**Worked Example (unexecuted Hexagonal outbound port + pure use case in TypeScript):**

```typescript
// Unexecuted example — core owns the narrow Port interface; infra adapter implements it
export interface InvoiceRepo {
  save(invoice: Invoice): Promise<void>;
  findById(tenantId: string, id: string): Promise<Invoice | null>;
}
export interface Clock { now(): Date; }

export class IssueInvoiceUseCase {
  constructor(private readonly repo: InvoiceRepo, private readonly clock: Clock) {}
  async execute(input: { tenantId: string; amountCents: number }): Promise<Invoice> {
    if (!Number.isInteger(input.amountCents) || input.amountCents <= 0) {
      throw new Error("Amount must be a positive integer in minor units");
    }
    const invoice: Invoice = {
      id: crypto.randomUUID(),
      tenantId: input.tenantId,
      amountCents: input.amountCents,
      status: "open",
      issuedAt: this.clock.now(),
    };
    await this.repo.save(invoice);
    return invoice;
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium initial authoring cost (explicit port interfaces + boundary DTO mapping); Low long-term maintenance cost when domain rules evolve frequently or external SDKs/ORMs undergo breaking upgrades.
- **Performance & scalability**: Interface dispatch overhead is negligible (nanoseconds); watch out for over-abstraction hiding SQL batching/joins behind chatty repository methods (`findById` called in a loop causes N+1—design coarse, query-specific port methods or bypass domain hydration for read-only CQRS queries!).
- **Testing strategy**: Test 90% of domain/use-case invariants in milliseconds using in-memory Fakes implementing outbound ports, plus contract tests verifying every real SQL/HTTP adapter obeys the exact same port semantics as its Fake.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: "Interface-itis" (wrapping every read query and pure helper in pointless single-impl interfaces); leaking ORM decorators (`@Entity`, `@Column`) or HTTP status codes (`HttpException`) inside `domain/`; building generic `IRepository<T>` with leaky `IQueryable` abstractions (breaks encapsulation and produces awful SQL); skipping automated architecture lint rules so infra imports creep back into `domain/` within months.
- **Multi-agent guidance**: Hexagonal ports are ideal for parallel multi-agent execution—freeze `domain/ports.ts` in Wave 0, then assign `application/` + unit tests to one agent and `adapters/outbound/pg-*.ts` + integration tests to a second agent concurrently with zero file overlap ([Task Graphs and Parallelism](../collaboration/task-graph-and-parallelism.md)).
- **Compatible approaches**: Combines cleanly with [Vertical Slice and Packaging](./vertical-slice-and-packaging.md), [DDD and Bounded Contexts](./ddd-and-bounded-contexts.md), and [CQRS, Event Sourcing, and Outbox](./cqrs-event-sourcing-and-outbox.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Plain feature modules with pure domain functions and direct parameterized SQL queries; introduce explicit Hexagonal Ports only around genuinely volatile external boundaries (payments, AI providers, hardware, core state machines).
- **Migration path**: Feature module -> extract pure domain functions -> introduce outbound Ports around external APIs and core persistence -> enforce inward-only dependencies via `dependency-cruiser` / ArchUnit.
- **Validation checklist**:
  - [ ] `domain/` and `application/` contain zero imports from HTTP frameworks, ORMs, or vendor SDKs.
  - [ ] Outbound Ports are narrow, domain-named, and owned by the core (not mirrors of third-party SDK types).
  - [ ] Read-only listing/reporting queries are allowed to bypass heavy domain-entity hydration (pragmatic CQRS).
  - [ ] Automated CI dependency-direction fitness test passes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://alistair.cockburn.us/hexagonal-architecture/ | Alistair Cockburn | Hexagonal Architecture / Ports and Adapters (2005, enduring reference) | 2026-12-21 | Original definition of driving/driven ports and adapters isolating the application core |
| https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/ | Jeffrey Palermo | The Onion Architecture (2008) | 2026-12-21 | Concentric inward-dependency rings placing infrastructure and persistence outside the core |
| https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/ | Mark Richards & Neal Ford | Fundamentals of Software Architecture (2nd ed., O'Reilly, 2025) | 2026-12-21 | Modularity, fitness functions, and balancing architectural ceremony against domain complexity |
| https://github.com/sverweij/dependency-cruiser | Sander Verweij / dependency-cruiser | dependency-cruiser Documentation (current) | 2026-12-21 | Automated static enforcement of inward-only dependency rules in JS/TS |
