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
sources: [SRC-003, SRC-021, "https://martinfowler.com/bliki/MonolithFirst.html", "https://martinfowler.com/eaaCatalog/", "https://www.archunit.org/userguide/html/000_Index.html", "https://github.com/sverweij/dependency-cruiser", "https://www.oreilly.com/library/view/fundamentals-of-software/9781492043447/"]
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
- **Ongoing maintenance**: Clear transport/domain/persistence boundaries keep business logic testable without spinning up HTTP servers or browsers, while proportionality prevents wasting engineering time maintaining pass-through boilerplate.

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

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://martinfowler.com/bliki/MonolithFirst.html | Martin Fowler | MonolithFirst (2015, enduring guidance) | 2026-12-21 | Empirical rationale for starting with a modular monolith before distributed extraction |
| https://martinfowler.com/eaaCatalog/ | Martin Fowler | Patterns of Enterprise Application Architecture (Addison-Wesley, 2002) | 2026-12-21 | Foundational layered, domain model, and transaction script patterns |
| https://www.archunit.org/userguide/html/000_Index.html | ArchUnit Maintainers | ArchUnit User Guide (1.x) | 2026-12-21 | Automated JVM architectural fitness tests for layers and slices |
| https://github.com/sverweij/dependency-cruiser | Sander Verweij / dependency-cruiser | dependency-cruiser Documentation (current) | 2026-12-21 | Static dependency graph validation for JS/TS module and layer isolation |
| https://www.oreilly.com/library/view/fundamentals-of-software/9781492043447/ | Mark Richards & Neal Ford | Fundamentals of Software Architecture (O'Reilly, 2020; 2nd ed. 2025) | 2026-12-21 | Architectural characteristics, modularity trade-offs, and fitness functions |

## Extended Guidance

### Objective Decision Matrix, Failure Modes, and Automated Enforcement

| Architectural Style | Objective Fit Criteria | Dominant Failure Mode | Operational & Scaling Profile | Automated Boundary Tooling |
|---|---|---|---|---|
| **Monolith** | 1–8 engineers, single release cadence, domain still stabilizing | Unchecked cross-module imports ("big ball of mud") | Lowest ops cost; scales via vertical sizing + stateless horizontal replicas | Import lint rules, peer review |
| **Layered** | Uniform CRUD/business rules where horizontal reuse is stable | Pass-through sinkhole layers; shotgun surgery across 4+ folders per feature | Low ops cost; slower parallel delivery as team grows | `dependency-cruiser`, ArchUnit, NetArchTest |
| **Feature-Based** | Product teams owning end-to-end vertical user journeys | Duplicated domain invariants or unguarded sibling-feature imports | Low ops cost; strong locality of change | ESLint `boundaries` / `import/no-restricted-paths` |
| **Modular Monolith** | Growing multi-domain system needing strong isolation without network-split overhead | Direct cross-module SQL joins/writes bypassing module public facades | Low–Medium ops; preserves single-DB ACID transactions and sub-ms calls | Spring Modulith, ArchUnit, `dependency-cruiser`, separate DB schemas |
| **Clean / Hexagonal** | High-complexity core domain needing framework/storage independence | Premature interface/DTO explosion for trivial CRUD endpoints | Medium authoring cost; fast pure unit tests and durable domain core | ArchUnit, NetArchTest, Go `internal/` packages |

#### The same product at two scales

Take one order and billing product. Team boundaries and operational needs decide its structure, not the domain.

| | 3 engineers, one deployable | 28 engineers in 4 squads, payment isolation, traffic peaks |
|---|---|---|
| Start with | Monolith grouped by feature, one database, a lint rule against import cycles | Modular monolith with boundaries enforced in CI and one schema per module |
| Too much | Layers of mirrored DTOs, or four services: every change crosses boilerplate before the domain is stable | Splitting everything: network calls, sagas and several databases for modules that never needed them |
| Signal to move on | A migration in one module breaks another because it joined its tables directly | Squads cannot release without coordinating, a fault in the catalog takes payments down, or the audit scope must shrink |
| Next step | Module facades and enforced import rules. Days to weeks | Extract only the module with that problem, along its existing facade |
| Cost of being wrong | Low. Code is still in one place | High. Merging services back means undoing protocols, pipelines and split data |

The Dependency Rule in Robert C. Martin's *Clean Architecture* (Prentice Hall, 2017, ISBN 978-0-13-449416-6) says that source dependencies point inward, toward higher-level policy. This library applies it only where the outer detail is likely to change. Elsewhere the extra layers cost more than they protect.

#### Enforcement tools

| Tool | Ecosystem | Useful rules | Limits |
|---|---|---|---|
| ArchUnit 1.5.1 | JVM, reads bytecode inside JUnit | Layers, onion, cycle checks, `FreezingArchRule` for legacy code | Must support your class file version. Check it before a JDK upgrade |
| NetArchTest.eNhancedEdition 1.4.5 | .NET, reads IL inside the test runner | Namespace dependencies, slices, explanations of failures | A fork, not fully compatible with the original NetArchTest 1.3.2, which is largely inactive |
| dependency-cruiser 18.9.1 | JavaScript and TypeScript imports | Forbidden paths, cycles, unresolvable imports | Sees imports only, not shared tables or runtime lookups |

Prove the check works before you rely on it: add one forbidden import on a throwaway branch and confirm that CI fails and names the file and the rule.

### Practical Implementation (Unexecuted Automated Architecture Fitness Rule)

```javascript
// .dependency-cruiser.cjs (unexecuted example — enforces modular monolith + clean inward dependency)
module.exports = {
  forbidden: [
    {
      name: "no-cross-module-internals",
      severity: "error",
      from: { path: "^src/modules/([^/]+)/" },
      to: { path: "^src/modules/([^/]+)/internal/", pathNot: "^src/modules/$1/" }
    },
    {
      name: "domain-never-imports-infrastructure",
      severity: "error",
      from: { path: "^src/modules/[^/]+/domain/" },
      to: { path: "^src/(infra|http|db|adapters)/" }
    }
  ]
};
```

### Testing, Multi-Agent Guidance, and Migration Path

- **Testing strategy**: Run architecture fitness checks (`dependency-cruiser`, ArchUnit, NetArchTest, or Go `internal/` visibility) as blocking CI steps so boundary violations fail before merge.
- **Multi-agent guidance**: Assign each parallel agent ownership of one bounded module (`src/modules/<domain>/`) after freezing its public facade contract; block cross-module `internal/` imports in automated checks.
- **Migration rule**: Enforce in-process module boundaries and data ownership inside the monolith *before* considering extraction to `knowledge.architecture.microservices` (see also `knowledge.architecture.hexagonal`, `knowledge.architecture.vertical-slice`). Extracting an un-modularized monolith creates a distributed monolith with network latency and partial failures.
- **Validation checklist**:
  - [ ] Every module exposes an explicit public entrypoint and hides internal storage/helpers.
  - [ ] Dependency-direction fitness rules run automatically in CI.
  - [ ] No module reads or writes another module's private database tables directly.

