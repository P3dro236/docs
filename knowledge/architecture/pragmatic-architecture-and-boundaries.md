---
id: knowledge.architecture.layered
title: "Pragmatic Architecture: Proportionality, Monoliths, Layered, Feature-Based, and Clean Boundaries"
kind: knowledge
domain: architecture
status: partial
version: 0.1.0
covers:
  - knowledge.architecture.monolith
  - knowledge.architecture.modular-monolith
  - knowledge.architecture.layered
  - knowledge.architecture.feature-based
  - knowledge.architecture.clean
aliases:
  - pragmatic-architecture
  - layered-architecture
  - monolith
  - modular-monolith
  - feature-based
  - clean-architecture
  - knowledge.architecture.monolith
  - knowledge.architecture.modular-monolith
  - knowledge.architecture.feature-based
  - knowledge.architecture.clean
tags: [knowledge, architecture, monolith, modular-monolith, layered, feature-based, clean, boundaries]
depends_on: [core.constitution, core.approvals]
related:
  - area.knowledge
  - knowledge.engineering.kiss
  - knowledge.engineering.solid
  - knowledge.engineering.refactoring
  - knowledge.quality.debt
sources: [SRC-003, SRC-021]
provenance: "Normalized from user-owned local architecture standard SRC-003 and architectural diagnosis guide SRC-021."
updated: 2026-12-21
---

# Pragmatic Architecture: Proportionality, Monoliths, Layered, Feature-Based, and Clean Boundaries

Architecture must match the actual scale, domain complexity, and lifecycle stage of the system. Its governing principle is **architectural proportionality**: respect the project's existing structure and never force heavy architectural ceremony (such as Clean Architecture, Hexagonal Architecture, or tactical DDD) onto simple CRUD applications, small CLIs, or single-purpose utilities.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Guides teams in choosing and preserving maintainable module boundaries and dependency directions without under-structuring growing systems or over-engineering small ones.
- **When it applies**: Initial system design, architecture reviews, and incremental modularization of full-stack applications (JavaScript, TypeScript, React, Node.js, Express, Java, SQL, and C#).
- **Counterexamples (when NOT to escalate architectural layers)**:
  - Do not introduce separate `Domain`, `Application`, and `Infrastructure` projects with mirrored pass-through DTOs for a straightforward CRUD service or utility CLI.
  - Do not split a coherent monolith into distributed services before module boundaries, domain contracts, and independent deployment needs are proven.

## Mechanism and Worked Example

### Monolith and Proportionality

A well-structured monolith is the pragmatic default for scripts, small CLIs, lean CRUD services, and early-to-mid-stage applications. Match structural complexity to real system scale:

| System Scale / Complexity | Recommended Structural Style | What to Avoid |
|---|---|---|
| **Scripts, small CLIs, lean CRUDs** | Simple modules grouped by resource or feature (`routes/controllers -> services -> queries/models`) | Artificial `Domain/Application/Infrastructure` boilerplate, mirrored DTOs with no transformation, tactical DDD |
| **Medium, modular APIs and apps** | Clear separation across **Transport** (HTTP/CLI/UI), **Domain / Use Cases**, and **Data / Integrations** | Fat controllers, circular dependencies, business rules embedded in UI components or opaque SQL triggers |
| **Complex / multi-team systems** | Explicit domain/module boundaries (modular monolith), dependency inversion at external edges, versioned contracts | Direct imports into another module's internal tables or private helpers without a defined public interface |

### Layered Architecture and Dependency Flow

Enforce unidirectional dependency flow across three clear responsibilities:

1. **Transport / Presentation Layer** (React components, Express routes, Java/C# controllers):
   - Receives external input, validates schema and format, enforces authentication and authorization, delegates to the application/domain layer, and formats responses.
   - Must not embed complex business rules or scattered raw SQL queries.
2. **Domain Logic / Business Rules Layer**:
   - Composed primarily of cohesive, deterministic pure functions or focused domain services independent of HTTP `req`/`res` objects or UI component lifecycles.
3. **Persistence and External Integrations Layer** (SQL, ORMs, external HTTP APIs, storage):
   - Centralizes queries, transactions, and data mapping in dedicated modules.
   - Always uses **parameterized queries** and preserves schema and historical data compatibility.
4. **No Circular Dependencies**: Circular imports between modules or layers are prohibited. Break cycles by extracting shared contracts/types or inverting the dependency direction.

### Feature-Based Organization

Group cohesive files by business capability or resource (for example, `orders/`, `billing/`, `auth/`) rather than scattering one feature's routes, validation, services, and queries across distant technical folders—especially in growing JavaScript/TypeScript, React, Java, and C# codebases where developers change one feature at a time. Follow the repository's established convention (feature-based vs. package-by-layer) unless an approved refactoring explicitly migrates it.

### Modular Monolith

For complex or multi-team applications that do not justify distributed service overhead, organize the monolith into isolated domain modules with explicit public interfaces:

- Each module owns its internal domain logic and data access.
- Cross-module collaboration happens only through declared public contracts (versioned interfaces, services, or domain events), never by reaching into another module's internal files or private tables.
- External infrastructure dependencies are inverted at module edges so modules can be tested independently.

### Clean Architecture Boundaries and Restraint

Clean Architecture's core insight—pointing dependencies inward so business rules remain independent of frameworks, UI, and databases—is valuable in complex, long-lived systems with volatile external integrations. Apply that dependency rule **selectively at genuine volatility boundaries** rather than copying multi-layer boilerplate and redundant mapper classes across simple CRUD endpoints.

**Worked Example (Proportional Three-Boundary Separation in Node.js / Express):**

```text
src/
  modules/
    orders/
      orders.routes.ts       # Transport: schema validation, auth middleware, HTTP mapping
      orders.service.ts      # Domain: deterministic pricing & state rules (no req/res)
      orders.repository.ts   # Persistence: parameterized SQL queries & transactions
      orders.types.ts        # Public module contract exported to other modules
```

**Ecosystem-Specific Boundary Guidance:**
- **React / Frontend**: Separate server/remote data fetching state, local UI state, reusable hooks, and presentational components. Preserve existing copy, routes, accessibility, and visual behavior during structural changes.
- **Node.js / Express**: Validate `body`, `params`, and `query` with explicit edge schemas; centralize error handling in middleware; avoid mutable request-scoped global state.
- **Java / C#**: Maintain feature- or layer-aligned packages/namespaces consistent with repository conventions; prefer constructor dependency injection over field injection or mutable static singletons.
- **SQL**: Preserve historical migrations, keys, and constraints; never run destructive schema migrations without explicit approval; inspect indexes and N+1 query patterns when refactoring persistence boundaries.

## Implementation Cost and Maintenance

- **Initial setup cost**: Low for simple feature-grouped monoliths; increases with formal modular-monolith boundary enforcement and explicit contract versioning.
- **Ongoing maintenance**: Clear transport/domain/persistence boundaries keep business logic testable without spinning up HTTP servers or browsers, while proportionality prevents wasting engineering time maintaining pass-through boilerplate. *(Detailed operational cost comparisons across monolith, modular monolith, and distributed topologies are deferred to Phase 2.)*

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - **Premature architectural inflation**: Applying Clean Architecture or DDD ceremony to simple CRUD apps, creating mirrored DTOs and slow delivery.
  - **Anemic boundaries**: Placing SQL calls directly in HTTP handlers or complex business calculations directly in React JSX.
  - **Silent contract breakage**: Changing exported endpoints, event payloads, database schemas, or shared component props without backward-compatibility verification and explicit user approval ([core/approvals.md](../../core/approvals.md)).
  - **Circular module graphs**: Two features mutually importing internal helpers, preventing independent testing or extraction.
- **Compatible complementary approaches**:
  - Pragmatic SOLID and DIP ([../engineering/solid-and-modular-design.md](../engineering/solid-and-modular-design.md)).
  - Technical debt diagnosis ([../quality/technical-debt-diagnosis.md](../quality/technical-debt-diagnosis.md)).
  - Safe incremental refactoring ([../engineering/refactoring.md](../engineering/refactoring.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: Start with a clean single-deployable monolith organized by feature (`routes -> services -> queries`), with parameterized SQL and edge validation.
- **Migration path**:
  1. Introduce strict separation between transport handlers, pure domain functions, and persistence modules when controllers grow hard to test.
  2. Eliminate circular dependencies and define explicit public entrypoints per feature module to evolve into a **modular monolith**.
  3. Apply Clean Architecture dependency inversion only at volatile external edges (third-party gateways, storage engines, swappable runtimes), reserving service extraction for verified scaling or organizational boundaries.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standard `SRC-003` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Architectural proportionality matrix, dependency boundaries, stack guidelines, and contract compatibility |
| Owned diagnostic guide `SRC-021` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Coupling, layer-violation, and pragmatism-filter criteria |
| [core/approvals.md](../../core/approvals.md) | `0.1.0` | 2026-12-21 | Explicit user approval required for architecture or public-contract changes |

## Phase 2 Research Gaps

- Dedicated deep-dive comparisons with failure modes, operational cost, and enforcement tooling (such as ArchUnit, NetArchTest, dependency-cruiser, ESLint boundary rules) for `modular-monolith`, `clean`, `hexagonal`, `vertical-slice`, and `microservices` remain to be authored in Phase 2.
- Primary architectural literature references (Robert C. Martin's *Clean Architecture*, Richards & Ford's *Fundamentals of Software Architecture*, Fowler's *Patterns of Enterprise Application Architecture*) require versioned citation verification in Phase 2.
