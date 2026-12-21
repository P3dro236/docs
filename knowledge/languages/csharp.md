---
id: knowledge.languages.csharp
title: "Modern C# (14 / 15) and .NET (10 LTS / 11 STS): Union Types, Async, Native AOT, and Tooling"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [csharp, c-sharp, dotnet, dotnet-10-lts, dotnet-11, csharp-15, aspnet-core, native-aot]
covers: [knowledge.languages.csharp]
tags: [languages, csharp, dotnet, backend, games, desktop]
depends_on: [core.quality-policy]
related: [knowledge.languages.java, knowledge.data.mysql, knowledge.architecture.vertical-slice]
sources: ["https://devblogs.microsoft.com/dotnet/announcing-dotnet-11/", "https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15", "https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines"]
updated: 2026-12-21
---

# Modern C# (14 / 15) and .NET (10 LTS / 11 STS): Union Types, Async, Native AOT, and Tooling

## Problem, Applicability, and Counterexamples

Combines high-throughput JIT/Native-AOT performance, ergonomic static typing (nullable reference types, records, pattern matching, C# 15 union types), and a batteries-included standard library across web APIs, cloud-native services, desktop apps, and Unity game development.

**When to use**: High-performance web APIs (`ASP.NET Core`), enterprise Azure/Microsoft ecosystems, Unity C# game logic, cross-platform desktop UIs (Avalonia / .NET MAUI), and low-latency tooling with Native AOT.

**When to avoid / Counterexamples**:
- Hard real-time OS kernels or tiny bare-metal microcontrollers without OS runtime (choose [C / C++](./c-and-cpp.md) or [Rust](./rust.md)).
- Never deploy EOL .NET versions—**.NET 8 and .NET 9 both reached End of Support on November 10, 2026**!

## Mechanism and Worked Example

### C# 15 / .NET 11 & .NET 10 LTS Baseline, Idioms, and Tooling
**Verified release baselines (Dec 2026)**:
- **.NET 10 LTS (C# 14)**: Recommended production Long-Term Support baseline (3-year lifecycle).
- **.NET 11 STS (C# 15)** (released November 10, 2026; 2-year STS support): Introduces **C# 15 `union` types** & **closed hierarchies** with compiler-verified exhaustive `switch` expressions (eliminating third-party `OneOf` boilerplate!), collection expression arguments, extension indexers, Native AOT CLI host, `System.IO.Compression` Zstandard, ASP.NET Core 11 generating **OpenAPI 3.2** by default, and EF Core 11 `FullJoin` + improved JSON/complex-type translation (note raised x86-64-v2 CPU baseline!).

#### Core C# Production Invariants
1. **Enable strict nullable reference types & analyzers globally**: Set `<Nullable>enable</Nullable>`, `<ImplicitUsings>enable</ImplicitUsings>`, and `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` in `Directory.Build.props`.
2. **Async/Await safety (`CancellationToken` everywhere!)**:
   - **Never call `.Result` or `.Wait()` on a `Task`** (causes thread-pool starvation and deadlocks!).
   - **Never write `async void`** except for top-level GUI event handlers (unhandled exceptions crash the entire process!).
   - Thread `CancellationToken ct` from ASP.NET Core endpoints straight down into EF Core / Dapper / `HttpClient` calls so aborted requests cancel DB queries immediately.
3. **HTTP & Data Access hygiene**: Always obtain `HttpClient` via `IHttpClientFactory` (never `new HttpClient()` per request—exhausts OS TCP sockets via `TIME_WAIT`!). Use `AsNoTracking()` on EF Core read queries and drop down to **Dapper** / raw SQL for complex reporting. Use **`record`** / **`readonly record struct`** and `Span<T>` / `ReadOnlySpan<char>` to avoid unnecessary heap allocations on hot paths.
4. **Native AOT trade-off**: Publish with `<PublishAot>true</PublishAot>` for CLIs, serverless functions, and slim microservices (instant startup, minimal RAM, source-generated `System.Text.Json`), while keeping standard JIT CoreCLR for heavy reflection-based enterprise apps.

**Worked Example (unexecuted C# 15 `union` type + `CancellationToken`-aware Minimal API handler):**

```csharp
// Unexecuted example — C# 15 (.NET 11) exhaustive union type + async CancellationToken hygiene
public readonly record struct InvoicePaid(Guid InvoiceId, long TotalCents);
public readonly record struct InvoiceDeclined(string Code);
public union PaymentOutcome(InvoicePaid, InvoiceDeclined);

public static string FormatOutcome(PaymentOutcome outcome) => outcome switch
{
    InvoicePaid p     => $"Paid {p.TotalCents} cents ({p.InvoiceId})",
    InvoiceDeclined d => $"Declined: {d.Code}",
};
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (`dotnet` CLI, `Directory.Build.props`, Central Package Management `Directory.Packages.props`, Roslyn analyzers, and NetArchTest fitness rules work identically across Linux, macOS, and Windows).
- **Performance & scalability**: ASP.NET Core Kestrel + .NET 10/11 JIT ranks among the fastest production web stacks on TechEmpower benchmarks; Native AOT shrinks container images and cold starts drastically.
- **Testing strategy**: xUnit / TUnit + `WebApplicationFactory` + Testcontainers (real Postgres/SQL Server) + Roslyn static analyzers + NetArchTest boundary verification.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Staying on EOL `.NET 8` or `.NET 9` (EOL Nov 10, 2026); blocking async code with `.Result`/`.Wait()` (sync-over-async thread-pool starvation); instantiating `new HttpClient()` inside a `using` block per request (socket exhaustion!); registering a Scoped EF Core `DbContext` inside a Singleton service (captive dependency bug—enable `ValidateScopes = true`!); omitting `AsNoTracking()` on read-only EF Core lists.
- **Multi-agent guidance**: Commit `global.json` pinning the SDK version and `Directory.Build.props` enforcing `<Nullable>enable</Nullable>` + `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` so agents receive immediate compile-time guardrails.
- **Compatible approaches**: Pair with [Vertical Slice Architecture](../architecture/vertical-slice-and-packaging.md), [PostgreSQL](../data/postgres.md) (`Npgsql`), and [Docker](../operations/docker-and-compose.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **.NET 10 LTS** (C# 14) for conservative 3-year enterprise stability, or **.NET 11** (C# 15) for new apps wanting native union types and OpenAPI 3.2 defaults + Minimal APIs + Dapper/EF Core (`AsNoTracking`).
- **Migration path**: Upgrade EOL .NET 8/9 -> .NET 10 LTS or .NET 11 -> enable Central Package Management + Roslyn analyzers -> adopt Native AOT selectively on CLIs/serverless workers.
- **Validation checklist**:
  - [ ] Targets supported `.NET 10 LTS` or `.NET 11 STS` (zero EOL .NET 8/9).
  - [ ] `<Nullable>enable</Nullable>` and Roslyn analyzers enforced in `Directory.Build.props`.
  - [ ] Zero `.Result`/`.Wait()`/`async void`; `CancellationToken` threaded end-to-end; `HttpClient` via `IHttpClientFactory`.
  - [ ] DI container validates scopes (`ValidateScopes` + `ValidateOnBuild`) on startup.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://devblogs.microsoft.com/dotnet/announcing-dotnet-11/ | Microsoft .NET Team | Announcing .NET 11 & .NET 10 LTS Support Status (Nov 10, 2026) | 2026-12-21 | .NET 11 STS release, .NET 10 LTS recommendation, .NET 8/9 EOL Nov 10, 2026, and ASP.NET Core 11 OpenAPI 3.2 |
| https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-15 | Microsoft Learn | What's New in C# 15 (Nov 10, 2026) | 2026-12-21 | C# 15 union types, closed hierarchies, collection expression arguments, and memory-safety preview |
| https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines | Microsoft Learn | HttpClient Guidelines for .NET (current) | 2026-12-21 | IHttpClientFactory pooling and avoiding socket exhaustion |
