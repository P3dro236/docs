---
id: knowledge.architecture.vertical-slice
title: "Vertical Slice Architecture vs. Package-by-Layer Organization"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [vertical-slice, vsa, package-by-layer, package-by-feature, screaming-architecture, knowledge.architecture.package-by-layer]
covers: [knowledge.architecture.vertical-slice, knowledge.architecture.package-by-layer]
tags: [architecture, vertical-slice, package-by-layer, modularity]
depends_on: [knowledge.architecture.layered, knowledge.engineering.solid]
related: [knowledge.architecture.hexagonal, knowledge.architecture.cqrs, knowledge.collaboration.task-graph]
sources: ["https://www.jimmybogard.com/vertical-slice-architecture/", "https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/", "https://blog.cleancoder.com/uncle-bob/2011/09/30/Screaming-Architecture.html"]
updated: 2026-12-21
---

# Vertical Slice Architecture vs. Package-by-Layer Organization

## Problem, Applicability, and Counterexamples

Maximizes locality of change and parallel delivery speed by grouping code around user-facing business capabilities (vertical slices) rather than forcing every single feature edit to ripple across four distant technical folders.

**When to use**: Growing web APIs, SaaS products, and multi-developer/multi-agent repositories (> 10–15 endpoints) where features evolve independently and vary widely in internal complexity.

**When to avoid / Counterexamples**:
- Do not force Vertical Slice across a tiny 3-endpoint framework scaffold where default framework conventions (`routes/`, `db/`) already fit in a single screen.
- Do not let Vertical Slices duplicate **authoritative domain invariants** (billing math, security policies, tax rules) inconsistently across 12 slice folders—extract genuinely shared domain rules into a focused module `domain/` core while keeping slice-specific request/query plumbing isolated.

## Mechanism and Worked Example

### Vertical Slice Architecture (Use-Case-Scoped Modules)
Popularized by Jimmy Bogard (2018), Vertical Slice replaces rigid horizontal layers (`controllers/`, `services/`, `repositories/`, `dtos/`) with self-contained **feature/use-case slices** slicing vertically from HTTP/RPC entry down to persistence:
- **Minimize coupling *between* slices, maximize cohesion *within* a slice**: Adding or changing "Void Invoice" touches files inside `billing/slices/void-invoice/` without risking regressions in "List Invoices" or "Issue Invoice".
- **Proportional internal complexity per slice**: A simple read endpoint (`list-invoices`) runs a lean parameterized SQL query directly into a response DTO (zero ORM entity hydration or unnecessary service pass-throughs), while a high-risk state mutation (`issue-invoice`) delegates to rich domain Value Objects/Aggregates inside `billing/domain/`.
- **Cross-cutting concerns as composable middleware/pipeline behaviors**: Authentication, logging, tracing, validation, and transaction wrapping live in thin outer pipeline decorators—never copy-pasted inside every slice handler.

### Package-by-Layer Organization and Shotgun-Surgery Trade-offs
Grouping files strictly by technical stereotype (`src/controllers/`, `src/services/`, `src/repositories/`, `src/models/`) is familiar from textbook tutorials, but breaks down quickly at scale:
1. **Shotgun surgery**: Implementing one feature requires jumping across 4–6 distant directories and editing shared mega-classes (`OrderService` with 2,500 lines and 40 methods).
2. **Broken encapsulation**: Because `controllers/` must import from `services/` and `services/` from `repositories/`, nearly every internal class must be marked `public`/exported—making accidental cross-domain shortcuts trivial.
3. **Merge-conflict hotspot**: Multiple developers or parallel AI agents constantly collide in shared `OrderService.ts`, `OrderController.ts`, and `OrderRepository.ts` files.
- **When package-by-layer is still acceptable**: Micro-services or tiny utilities (< 10–15 files total) with uniform CRUD behavior and one single bounded domain.

### Objective Decision Criteria & File Structure Comparison
| Criterion | Package-by-Layer | Vertical Slice (inside Domain Modules) |
|---|---|---|
| Files touched per new feature | 4–6 distant folders + shared service classes | 1 cohesive slice directory + route registration |
| Encapsulation | Weak (everything public across layer packages) | Strong (slice internals private; shared domain explicit) |
| Parallel multi-agent safety | Poor (constant collisions in shared `*Service` files) | Excellent (each agent owns 1 disjoint slice folder) |
| Varying endpoint complexity | Forces all endpoints through identical heavy ceremony | Read slices stay lean SQL; write slices use rich domain |

```text
# Unexecuted example — Vertical Slices nested inside a Modular Monolith bounded context
src/modules/billing/
  domain/                      # Shared authoritative invariants (Money, Invoice state rules)
  slices/
    issue-invoice/
      handler.ts               # Schema validation + domain call + SQL insert
      handler.test.ts          # Co-located behavioral test
    list-invoices/
      handler.ts               # Direct indexed keyset SQL projection (no domain hydration)
      handler.test.ts
  index.ts                     # Public module facade + route registration
```

**Worked Example (unexecuted lean read slice vs. invariant-guarded write slice in TypeScript):**

```typescript
// Unexecuted example — src/modules/billing/slices/list-invoices/handler.ts (lean CQRS read slice)
export async function listInvoicesHandler(db: Db, tenantId: string, limit = 50) {
  const safeLimit = Math.min(Math.max(limit, 1), 100);
  return db.query(
    `SELECT id, status, total_cents, issued_at
     FROM invoices WHERE tenant_id = $1
     ORDER BY issued_at DESC, id DESC LIMIT $2`,
    [tenantId, safeLimit],
  );
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (pure directory & module organization; zero mandatory frameworks—avoid heavyweight mediator libraries if plain function imports suffice!).
- **Performance & scalability**: Eliminates needless object-mapping allocations on hot read paths and lets teams scale feature delivery linearly across developers without bottlenecking on monolithic `*Service` classes.
- **Testing strategy**: Co-locate fast slice-level integration tests (`handler.test.ts`) exercising the slice end-to-end against a real test database/in-memory fake rather than brittle unit tests mocking 3 horizontal pass-through layers.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Copy-pasting critical security/billing rules across 5 slices instead of hoisting authoritative invariants into `module/domain/` (violates knowledge DRY); introducing a magic reflection-based MediatR/event-bus indirection that hides "Go to Definition" navigation when direct typed handler imports work; letting slices import internals from *other* slices (creates horizontal spaghetti worse than layers!).
- **Multi-agent guidance**: Vertical Slice is the single highest-leverage code layout for parallel multi-agent work—assign each subagent one slice folder (`slices/<feature>/`) with zero overlap, reserving `routes.ts` wiring for the integration pass ([Task Graphs and Parallelism](../collaboration/task-graph-and-parallelism.md)).
- **Compatible approaches**: Pairs naturally with [Pragmatic Architecture and Boundaries](./pragmatic-architecture-and-boundaries.md), [Hexagonal and Onion](./hexagonal-and-onion.md), and [CQRS, Event Sourcing, and Outbox](./cqrs-event-sourcing-and-outbox.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Start new projects directly with **package-by-feature / Vertical Slices** grouped by domain module (costs zero extra effort over package-by-layer and scales cleanly from 5 to 500 endpoints).
- **Migration path**: From legacy package-by-layer -> stop adding new methods to giant `*Service` classes -> build every new feature as a vertical slice -> extract high-churn endpoints out of legacy services incrementally via Strangler refactoring ([Refactoring](../engineering/refactoring.md)).
- **Validation checklist**:
  - [ ] Features are grouped by domain/use-case capability rather than technical layer folders.
  - [ ] No slice imports private internals of another slice (enforced by linter).
  - [ ] Authoritative domain invariants and security policies live once in `domain/` / `policies/`.
  - [ ] Cross-cutting auth, validation, and logging run via shared pipeline middleware.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.jimmybogard.com/vertical-slice-architecture/ | Jimmy Bogard | Vertical Slice Architecture (2018, enduring reference) | 2026-12-21 | Organizing code along use-case axes to eliminate horizontal layer coupling |
| https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/ | Mark Richards & Neal Ford | Fundamentals of Software Architecture (2nd ed., O'Reilly, 2025) | 2026-12-21 | Domain partitioning vs. technical partitioning (package-by-layer) trade-offs and modularity |
| https://blog.cleancoder.com/uncle-bob/2011/09/30/Screaming-Architecture.html | Robert C. Martin | Screaming Architecture (2011) | 2026-12-21 | Structuring top-level repository layouts around domain capabilities rather than delivery frameworks |
