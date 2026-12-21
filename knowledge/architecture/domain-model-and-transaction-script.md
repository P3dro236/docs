---
id: knowledge.architecture.domain-model
title: "Tactical Business Logic Patterns: Rich Domain Model vs. Transaction Script"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [domain-model, aggregates, value-objects, anemic-domain-model, transaction-script, knowledge.architecture.transaction-script]
covers: [knowledge.architecture.domain-model, knowledge.architecture.transaction-script]
tags: [architecture, domain-model, transaction-script, ddd, tactical-design]
depends_on: [knowledge.architecture.ddd, knowledge.data.transactions]
related: [knowledge.architecture.state-machines, knowledge.architecture.cqrs, knowledge.engineering.kiss]
sources: ["https://martinfowler.com/eaaCatalog/transactionScript.html", "https://martinfowler.com/bliki/AnemicDomainModel.html", "https://www.dddcommunity.org/library/vernon_2011/", "https://www.oreilly.com/library/view/learning-domain-driven-design/9781098100124/"]
updated: 2026-12-21
---

# Tactical Business Logic Patterns: Rich Domain Model vs. Transaction Script

## Problem, Applicability, and Counterexamples

Chooses the exact level of object/functional modeling rigor per subdomain—avoiding both **under-engineering** (scattered fragile procedural scripts duplicating complex business invariants) and **over-engineering** (ceremonial Aggregate classes for trivial CRUD endpoints).

**When to use**: Every time you design the write-side business logic layer of a module or vertical slice.

**When to avoid / Counterexamples**:
- Never force a Rich Domain Model onto simple CRUD, settings forms, or linear ETL scripts (**Transaction Script** is faster to write, easier to read, and has lower maintenance cost).
- Never keep complex multi-invariant state lifecycles (billing ledgers, double-entry accounting, multi-rule booking engines, pricing/discount combinatorics) in copy-pasted procedural scripts where one missed `if` statement corrupts data.

## Mechanism and Worked Example

### Rich Domain Model: Entities, Value Objects, and Aggregates
Encapsulates data **together with the behavior and invariants that protect it** so invalid domain states cannot be constructed:
- **Value Objects**: Immutable, equality-by-value types replacing raw primitives (`Money(cents, currency)`, `DateRange(start, end)`, `EmailAddress`, `Percentage`)—validates invariants once at construction, eliminating repetitive validation across call sites.
- **Entities**: Domain objects with durable identity (`id`) and explicit state-transition methods (`invoice.markPaid(paymentRef, paidAt)`) rather than public `invoice.setStatus("paid")` setters that bypass business rules!
- **Aggregates (Transactional Consistency Boundaries)**: A tight cluster of entities/value objects guarded by one **Aggregate Root**. Follow Vaughn Vernon's four rules of effective aggregate design:
  1. Model true invariants in consistency boundaries (keep aggregates **small**—often just 1 root entity + value objects).
  2. Reference other aggregates **by ID only** (never load giant nested object graphs across aggregates!).
  3. Modify **at most one aggregate per ACID transaction** (coordinate cross-aggregate effects asynchronously via Outbox/Domain Events).
  4. Enforce optimistic concurrency (`version` column, see [Concurrency Control and Locks](../data/concurrency-locks-and-idempotency.md)) on the aggregate root.

### Transaction Script: Direct Procedural Business Logic
Defined by Martin Fowler (*PoEAA*, 2002): each incoming request or use case maps to a straightforward sequential procedure that validates input, reads required database rows, applies simple checks/calculations, writes updates within one ACID transaction, and returns a result.
- **Why Transaction Script wins for Supporting/CRUD domains**: Zero impedance mismatch with SQL, near-zero abstraction overhead, immediately readable top-to-bottom by any engineer or AI agent, and pairs seamlessly with [Vertical Slice Architecture](./vertical-slice-and-packaging.md) and database constraints (`CHECK`, `UNIQUE`, `FOREIGN KEY`).

### Objective Decision Matrix (Khononov Heuristic)
| Business Logic Signal | Choose Transaction Script | Choose Rich Domain Model |
|---|---|---|
| CRUD / simple field validation / linear 2–3 step flows | **Yes (Default)** | No (over-engineering) |
| Complex interdependent state transitions & multi-rule invariants | No (duplication & bug risk) | **Yes** |
| Frequent rule changes by domain experts (Core Subdomain) | Fragile | **Yes (high ROI)** |
| Pure reporting / read-only list endpoints | **Yes** (direct SQL projection) | Never hydrate aggregates just to read! |

**Worked Example (Value Object + small Aggregate Root vs. lean Transaction Script in TypeScript):**

```typescript
// Tested with TypeScript 7 strict and Node.js — Rich Domain Model (Core Subdomain invariant guarded inside Aggregate Root)
export class Money {
  private constructor(readonly cents: number, readonly currency: "USD" | "BRL" | "EUR") {}
  static of(cents: number, currency: "USD" | "BRL" | "EUR"): Money {
    // isInteger accepts 2 ** 53 + 2, where neighbouring integers can no longer be told apart.
    if (!Number.isSafeInteger(cents) || cents < 0) throw new Error("Money must be a non-negative safe integer of cents");
    return new Money(cents, currency);
  }
  add(other: Money): Money {
    if (this.currency !== other.currency) throw new Error("Cannot add distinct currencies");
    return Money.of(this.cents + other.cents, this.currency);
  }
}

export class InvoiceAggregate {
  constructor(
    readonly id: string,
    private status: "draft" | "open" | "paid" | "void",
    private total: Money,
    public version: number,
  ) {}
  voidInvoice(): void {
    if (this.status === "paid") throw new Error("Paid invoices require credit note, cannot void");
    if (this.status === "void") throw new Error("Invoice is already void");
    this.status = "void";
  }
}
```

**Limits of `number` for money.** `Number.MAX_SAFE_INTEGER` is 9,007,199,254,740,991, about 90 trillion in a two-decimal currency. The check in `of` also runs on the result of `add`, so an overflowing sum is rejected instead of being rounded silently. Use `bigint` in the domain and `BIGINT` or `NUMERIC` in the database when totals can exceed that, and send the value as a string in JSON, because `JSON.stringify` throws on `bigint` and `JSON.parse` rounds large integers. Not every currency has two decimals (JPY has none, KWD has three), so store the minor-unit exponent with the currency. Apply percentages and exchange rates with one documented rounding rule **before** constructing `Money`; the constructor rejects fractions and does not choose a rounding rule for the caller.

**When the second invariant arrives.** Start with one rule, "a coupon takes at most 30% off", in one endpoint: a transaction script is enough. Then tax must be calculated on the discounted price and rounded per line. The two rules now depend on order. If only one endpoint applies them, keep the script and move both into one pure function, `priceOrder(lines, coupon) -> totals`, with table tests. Choose an aggregate when a **second write path** (checkout, admin edit, refund) must hold the same rules, or when the rules depend on state that changes over time, such as "no price change after payment". The signal is a rule that must hold in more than one place, not the number of rules.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest upfront cost for Transaction Script; Medium upfront cost for Rich Domain Models (mapping between persistence rows and encapsulated domain objects), paying off dramatically in Core Subdomains with > 5 interacting business rules.
- **Performance & scalability**: Oversized aggregates loading hundreds of child rows cause memory bloat and hot-row lock contention—keep aggregates small and use lean SQL read projections for queries.
- **Testing strategy**: Test Rich Domain Model invariants with 100% pure, zero-I/O unit tests (microseconds per test); test Transaction Scripts with focused integration tests against a real test DB verifying transactional rollback and SQL constraints.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: **Anemic Domain Model** (creating ceremonial entity classes with public getters/setters while keeping all logic in giant procedural `InvoiceService` classes—pays the boilerplate cost of OOP with none of its invariant protection!); giant Aggregates containing unbounded child lists (`Customer` holding 100,000 `Orders` in memory); hydrating full Domain Aggregates just to render a paginated GET table; letting Transaction Scripts grow into 600-line copy-pasted procedures with inconsistent invariant checks.
- **Multi-agent guidance**: Explicitly specify per module in your architecture plan whether a bounded context uses `Transaction Script` (default for Supporting/CRUD) or `Rich Domain Model` (Core Subdomain)—otherwise agents inconsistently mix styles within the same module.
- **Compatible approaches**: Pair Value Objects (low cost, high safety!) even inside Transaction Scripts; pair Rich Domain Models with [State Machines](./state-machines-and-data-oriented.md) and [CQRS, Event Sourcing, and Outbox](./cqrs-event-sourcing-and-outbox.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Transaction Script + immutable **Value Objects** for error-prone primitives (`Money`, `DateRange`, `TenantId`) + database `CHECK`/`UNIQUE` constraints.
- **Migration path**: Start with Transaction Script -> extract Value Objects -> promote high-churn, invariant-heavy entities into encapsulated Aggregate Roots as complexity actually materializes.
- **Validation checklist**:
  - [ ] Pattern choice (`Transaction Script` vs. `Rich Domain Model`) matches actual subdomain complexity.
  - [ ] Rich Domain entities expose intent-revealing behavior methods (no unguarded public status setters).
  - [ ] Aggregates are small, reference peer aggregates by ID only, and enforce optimistic concurrency (`version`).
  - [ ] Read/list queries never hydrate full write-side Aggregates unnecessarily.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://martinfowler.com/eaaCatalog/transactionScript.html | Martin Fowler | Patterns of Enterprise Application Architecture: Transaction Script & Domain Model (Addison-Wesley, 2002) | 2026-12-21 | Canonical definitions and complexity crossover point between Transaction Script and Domain Model |
| https://martinfowler.com/bliki/AnemicDomainModel.html | Martin Fowler | Anemic Domain Model (2003, enduring reference) | 2026-12-21 | Why getter/setter data-bag classes with separate procedural services negate Domain Model benefits |
| https://www.dddcommunity.org/library/vernon_2011/ | Vaughn Vernon | Effective Aggregate Design Parts I–III (2011) | 2026-12-21 | Small aggregate boundaries, reference by ID, one aggregate per transaction, and eventual consistency |
| https://www.oreilly.com/library/view/learning-domain-driven-design/9781098100124/ | Vlad Khononov | Learning Domain-Driven Design (O'Reilly, 2021) | 2026-12-21 | Objective decision heuristic mapping subdomain complexity to Transaction Script vs. Domain Model |
