---
id: knowledge.data.orm
title: "Data Access Layers: Raw SQL, Query Builders, ORMs, and N+1 Query Elimination"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [raw-sql, sqlc, query-builder, kysely, drizzle, orm, n-plus-one, knowledge.data.orm--dataloader, knowledge.data.raw-sql, knowledge.data.query-builder, knowledge.data.n-plus-one]
covers: [knowledge.data.raw-sql, knowledge.data.query-builder, knowledge.data.orm, knowledge.data.n-plus-one]
tags: [data, raw-sql, query-builder, orm, n-plus-one, performance]
depends_on: [knowledge.data.relational, knowledge.security.cors]
related: [knowledge.data.indexing, knowledge.data.transactions]
sources: ["https://docs.sqlc.dev/en/latest/", "https://kysely.dev/docs/intro", "https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html", "https://use-the-index-luke.com/sql/join"]
updated: 2026-12-21
---

# Data Access Layers: Raw SQL, Query Builders, ORMs, and N+1 Query Elimination

## Problem, Applicability, and Counterexamples

Balances developer ergonomics, compile-time type safety, SQL expressiveness, and predictable query execution across the data-access spectrum—while systematically preventing the #1 application-side database bottleneck: N+1 query cascades.

**When to use**: Choosing or refactoring the persistence layer of any backend service, API, GraphQL server, or worker.

**When to avoid / Counterexamples**:
- Never adopt an Active Record ORM that leaks database entities directly into HTTP responses (causes accidental mass-assignment/BOPLA and lazy-loading N+1 explosions in JSON serializers).
- Never hand-concatenate strings into raw SQL to handle optional filters—use parameterized clauses or a typed query builder.

## Mechanism and Worked Example

### Parameterized Raw SQL and SQL-First Codegen
Writing explicit parameterized SQL directly (or compiling `.sql` files into strictly typed functions via **`sqlc`**, **`PgTyped`**, **`SQLx`** compile-time checked macros, or **`jOOQ`**) gives 100% access to engine capabilities (CTEs, window functions, `LATERAL` joins, `FOR UPDATE SKIP LOCKED`, `ON CONFLICT`, `RETURNING`, `pgvector`) with zero hidden query generation. Ideal for performance-critical services, reporting/CQRS read models, and Go/Rust/Java backends.

### Typed Query Builders
Tools like **Kysely**, **Drizzle ORM** (SQL-like query API), **Knex**, **jOOQ**, or **SQLAlchemy Core** compose dynamic filters, joins, and pagination programmatically in host-language syntax with parameterized bindings and compile-time column/type checks—without hiding SQL semantics behind opaque entity graphs or dirty-tracking magic. **Strong default** for dynamic search/filter APIs where query structure varies per request.

### Object-Relational Mappers (ORMs) and Boundaries
Full ORMs (**Prisma**, **EF Core**, **Hibernate/JPA**, **SQLAlchemy ORM**, **Django ORM**, **TypeORM**) accelerate standard CRUD writes, relation loading, and schema tracking. Keep ORMs healthy with four strict rules:
1. **Disable implicit lazy loading** across network boundaries (fail loudly instead of firing hidden queries inside templates/serializers).
2. **Project explicit columns (`select`)** into response DTOs rather than hydrating entire 40-column entities (`SELECT *`).
3. **Drop down to raw SQL / query builder** immediately for complex aggregations, window functions, bulk upserts, or keyset pagination—never fight an ORM for 4 hours to express a 10-line SQL CTE.
4. Keep ORM models confined to the persistence adapter (`knowledge.architecture.hexagonal`) so domain logic and HTTP contracts remain decoupled.

### N+1 Query Detection and Elimination
An **N+1 bug** executes `1` query to fetch $N$ parent rows, then fires $N$ sequential queries inside a loop to fetch child rows (`1 + 100 = 101` round trips—turning a 4 ms endpoint into a 350 ms outage under load).
**Four deterministic fixes**:
1. **SQL `JOIN` or `LATERAL` / JSON aggregation**: Fetch parents + bounded children in 1 query (watch out for Cartesian row multiplication when joining 2+ independent 1:N child tables—use separate batched queries instead!).
2. **Batched `IN` / `ANY($1)` preload (2-query pattern)**: Fetch $N$ parent IDs -> run 1 query `WHERE parent_id = ANY($1::uuid[])` -> stitch in memory in $O(N)$. Cleanly avoids Cartesian explosions!
3. **Request-scoped DataLoader**: Mandatory for GraphQL resolvers (`knowledge.backend.graphql`) to coalesce sibling field lookups within a single event-loop tick.
4. **Automated CI query-count assertions**: Assert maximum SQL statement count per endpoint test (e.g., `expect(queryCount).toBeLessThanOrEqual(3)` for `N=5` AND `N=50` rows—if count grows with `N`, CI fails immediately!).

### Objective Selection Matrix
| Approach | Best Fit | Watch Out For |
|---|---|---|
| **SQL-first / `sqlc` / `SQLx`** | High-performance APIs, complex SQL/CTEs, Go/Rust | Dynamic optional filter permutations require care |
| **Typed Query Builder (Kysely / Drizzle / jOOQ)** | Dynamic search/filtering, TypeScript/JVM services wanting exact SQL control | Slightly more verbose for nested graph writes |
| **Full ORM (Prisma / EF Core / SQLAlchemy / Hibernate)** | Rapid CRUD apps, rich transactional unit-of-work writes | Lazy-load N+1, `SELECT *`, leaky entity-to-API coupling |

**Worked Example (unexecuted 2-query `ANY($1)` N+1 elimination in TypeScript):**

```typescript
// Unexecuted example — O(1) constant query count (2 queries total regardless of N)
export async function listOrdersWithItems(db: DbClient, tenantId: string, limit = 50) {
  const orders = await db.query<Order>(
    `SELECT id, status, total_cents FROM orders WHERE tenant_id = $1 ORDER BY created_at DESC LIMIT $2`,
    [tenantId, limit],
  );
  if (orders.length === 0) return [];
  const orderIds = orders.map((o) => o.id);
  const items = await db.query<OrderItem>(
    `SELECT order_id, product_id, quantity FROM order_items WHERE order_id = ANY($1::uuid[])`,
    [orderIds],
  );
  const byOrder = Map.groupBy(items, (i) => i.order_id);
  return orders.map((o) => ({ ...o, items: byOrder.get(o.id) ?? [] }));
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest long-term debugging cost for SQL-first / Typed Query Builders (what you write is what executes); ORMs save initial CRUD boilerplate but require strict discipline to prevent hidden performance regressions.
- **Performance & scalability**: Eliminating N+1 queries and `SELECT *` routinely yields 5x–50x p99 latency improvements and cuts DB CPU/connection saturation dramatically.
- **Testing strategy**: Add a lightweight query-counter hook to integration tests verifying constant $O(1)$ query count as fixture size scales from 2 rows to 25 rows.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running `await db.find(...)` inside a `for`/`map` loop; joining three 1:N tables simultaneously causing $A \times B \times C$ duplicate rows; passing unbounded `IN (...)` arrays with 50,000 IDs (chunk batches to <= 1,000–5,000 or use `ANY($1)` / temp tables); interpolating user input into raw SQL fragments inside ORM `.raw()` escapes.
- **Multi-agent guidance**: Instruct agents to never call repository/DB methods inside loops, always inspect generated SQL in tests, and map DB records to explicit output DTOs.
- **Compatible approaches**: Pair with [Indexing Strategies](./indexing.md) and [CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Typed query builder (Kysely / Drizzle / jOOQ) or SQL-first codegen (`sqlc` / `SQLx`) + parameterized raw SQL for complex queries + query-count assertions in integration tests.
- **Migration path**: ORM for initial CRUD -> disable lazy loading + add `select` projections -> replace hot/complex ORM queries with typed query builder or parameterized raw SQL views.
- **Validation checklist**:
  - [ ] 100% of queries use parameterized bindings (zero string interpolation of user inputs).
  - [ ] Implicit lazy loading is disabled across all ORM configurations.
  - [ ] List/graph endpoints execute $O(1)$ SQL queries independent of result count $N$ (verified in tests).
  - [ ] Queries project only needed columns into explicit DTOs (no raw `SELECT *` leaked to clients).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://docs.sqlc.dev/en/latest/ | sqlc Maintainers | sqlc Documentation (docs snapshot retrieved 2026-12-21) | 2026-12-21 | Compile-time type-safe code generation directly from parameterized SQL |
| https://kysely.dev/docs/intro | Kysely Maintainers | Kysely Type-Safe SQL Query Builder Documentation (current) | 2026-12-21 | Composable type-safe dynamic SQL query construction |
| https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html | SQLAlchemy Project | SQLAlchemy 2.0 Documentation: Relationship Loading Techniques | 2026-12-21 | Preventing N+1 queries via selectinload/joinedload and raiseload guards |
| https://use-the-index-luke.com/sql/join | Markus Winand | Use The Index, Luke!: Join Operations & N+1 Overhead | 2026-12-21 | Network round-trip latency cost of N+1 loops vs. set-based retrieval |
