<!-- Additive fragment for GAP-014 (A138: knowledge/architecture/pragmatic-architecture-and-boundaries.md) -->
<!-- Target heading: ### Objective Decision Matrix, Failure Modes, and Automated Enforcement -->

#### Individualized Primary Source: Robert C. Martin's *Clean Architecture*

- **Canonical citation**: Robert C. Martin, *Clean Architecture: A Craftsman's Guide to Software Structure and Design* (Robert C. Martin Series, 1st ed., Prentice Hall / Pearson, 2017, ISBN `978-0-13-449416-6`).
- **Scoped claim**: Martin formalizes the **Dependency Rule**—source-code dependencies must point strictly inward toward higher-level domain policies, isolating business rules from delivery frameworks, UI, and persistence details so the cost of change stays bounded over a system's lifetime. As Martin himself notes in the work's framing, architecture is justified by the *cost of change*: applying concentric boundary layers where no volatility exists creates speculative generality rather than maintainability.

#### Same Product at Two Scales: Why Team Boundaries and Operational Needs Change the Architecture

Consider the **same e-commerce Order & Billing product** (catalog browsing, cart checkout, payment capture, and invoice ledger) evaluated at two distinct organizational and operational scales:

| Dimension | Scale A: Early Product (3 Engineers, 1 Deployable) | Scale B: Multi-Team Growth (28 Engineers, 4 Squads, PCI & Peak-Traffic Isolation) |
|---|---|---|
| **Realistic constraint** | Single shared Postgres database, 1 release cadence per week, requirements changing rapidly while finding product-market fit, minimal ops budget. | Four autonomous squads (Catalog, Checkout, Billing/Ledger, Fulfillment) shipping multiple times daily; Billing requires strict PCI/audit isolation and independent rollback while Catalog faces 20x read bursts during promotions. |
| **Simplest adequate choice** | **Feature-grouped monolith** (`routes -> service -> repository` under `src/modules/orders/`, `src/modules/billing/`) with parameterized SQL and lightweight import rules blocking cycles. | **Modular monolith with CI-enforced boundaries and separate DB schemas** as the default step—escalating to **selective service extraction (only Billing/Ledger or Catalog read path)** when deployment blast radius, PCI scope, or independent scaling cannot be satisfied inside one runtime. |
| **Failure that changes the answer** | If Scale A adopts Clean Architecture DTO mirroring or 4 microservices upfront, cross-feature changes stall behind boilerplate and distributed debugging before domain boundaries stabilize. Conversely, when Scale A hits 15+ engineers and Squad A's direct SQL join onto Squad B's internal `ledger_entries` table causes a production outage during a schema migration, an unenforced monolith stops being adequate. | In Scale B, if two squads cannot deploy without coordinating weekly freeze windows, or if a Catalog memory leak takes down Payment capture, in-process isolation alone fails operational availability/compliance requirements—justifying selective extraction along already-enforced module facades. |
| **Cost of changing course** | Adding `dependency-cruiser` / ArchUnit / NetArchTest rules and extracting module facades from a clean feature-grouped monolith takes days to weeks. | Merging prematurely split microservices back into a modular monolith requires unwinding network protocols, dual-write sagas, separate CI pipelines, and distributed databases (months of engineering effort). |

#### Boundary Enforcement Tool Comparison (Pinned Versions)

| Tool & Pinned Version | Target Ecosystem & Mechanism | Native Architectural Rules | Notable Operational Trade-Off / Caveat |
|---|---|---|---|
| **ArchUnit `1.5.1`** (Sep 25, 2026) | JVM (Java/Kotlin); parses compiled bytecode via relocated ASM inside standard JUnit tests | `layeredArchitecture()`, `onionArchitecture()`, `slices().matching(...).should().beFreeOfCycles()`, `FreezingArchRule` for incremental legacy adoption | JVM bytecode ceiling tracks relocated ASM version (`1.4.2+` supports up to Java 26 / class file major version 70; verify JDK compatibility on major Java upgrades) |
| **NetArchTest** — upstream `BenMorris/NetArchTest` `1.3.2` vs. **`NetArchTest.eNhancedEdition` `1.4.5`** (Jun 4, 2025) | .NET Standard 2.0 (C#/F#); inspects compiled IL via `Mono.Cecil` inside xUnit/NUnit/MSTest | Fluent `Types.InAssembly(...).That().ResideInNamespace(...).ShouldNot().HaveDependencyOn(...)`; `eNhancedEdition` adds `Slices`, immutability checks, access-modifier rules, and failure `Explanation` diagnostics | Upstream `BenMorris/NetArchTest` has been largely inactive for ~3 years; teams requiring modern C# constructs (structs/enums/slices/diagnostics) should evaluate `NetArchTest.eNhancedEdition 1.4.5` (note: not 100% backward-compatible with `1.3.2`) |
| **dependency-cruiser `18.9.1`** (Dec 2026) | JavaScript / TypeScript (Node, ESM/CJS, TS/SWC); static source & import graph analyzer CLI | Custom JSON/JS forbidden/allowed rules (`not-to-unresolvable`, `no-circular`, regex module-internal blocking, `type-only` export awareness), visual dependency graphs | Operates on static imports (does not catch runtime dynamic reflection or indirect DB table sharing); `18.9.1` replaced $O(N^2)$ reachability/dependent scans with $O(V+E)$ traversals for large monorepos |

The following unexecuted C# xUnit test demonstrates enforcing inward Clean Architecture and modular-monolith boundaries with `NetArchTest.eNhancedEdition` (`1.4.5`).

```csharp
using NetArchTest.Rules;
using Xunit;

public sealed class ArchitectureBoundaryTests
{
    [Fact]
    public void Domain_Must_Not_Depend_On_Infrastructure_Or_Transport()
    {
        var result = Types.InAssembly(typeof(OrdersDomainMarker).Assembly)
            .That()
            .ResideInNamespace("App.Modules.Orders.Domain")
            .ShouldNot()
            .HaveDependencyOnAny("App.Infrastructure", "App.Api", "App.Modules.Billing.Internal")
            .GetResult();

        Assert.True(result.IsSuccessful, string.Join(", ", result.FailingTypeNames ?? []));
    }
}
```

- **Observable acceptance test**: Introduce a deliberate synthetic violation in a disposable branch—an import from `Orders.Domain` into `Billing.Internal` or `Infrastructure.Db`—and execute the pinned CI boundary check (`mvn test` / `dotnet test` / `npx depcruise`). Confirm the check exits non-zero naming both the offending type/file and the violated rule, and exits `0` once the call routes through the module's public facade contract.
