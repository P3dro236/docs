---
id: knowledge.languages.sql
title: "Modern SQL (ISO/IEC 9075:2023): Set-Based Idioms, Window Functions, CTEs, and Dialect Portability"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [sql, sql-2023, window-functions, cte, set-based-sql, query-language]
covers: [knowledge.languages.sql]
tags: [languages, sql, data, relational, databases]
depends_on: [core.security-policy, knowledge.data.relational]
related: [knowledge.data.postgres, knowledge.data.sqlite, knowledge.data.indexing, knowledge.data.raw-sql]
sources: ["https://www.iso.org/standard/76583.html", "https://www.postgresql.org/docs/current/tutorial-window.html", "https://docs.sqlfluff.com/en/stable/"]
updated: 2026-12-21
---

# Modern SQL (ISO/IEC 9075:2023): Set-Based Idioms, Window Functions, CTEs, and Dialect Portability

## Problem, Applicability, and Counterexamples

Turns SQL from a passive CRUD persistence glue into a concise, declarative, set-based computation language—eliminating slow row-by-row application loops, `NULL` three-valued logic bugs, and SQL injection vulnerabilities across PostgreSQL, SQLite, MySQL, SQL Server, and DuckDB.

**When to use**: Every application reading, aggregating, filtering, ranking, migrating, or auditing data in relational or columnar SQL engines.

**When to avoid / Counterexamples**:
- Do not pack complex third-party API orchestration, email rendering, or multi-service business workflows into opaque 500-line PL/pgSQL triggers/stored procedures—keep declarative data querying, integrity constraints, and set transformations in SQL while keeping external orchestration in version-controlled application code.

## Mechanism and Worked Example

### SQL:2023 Standard, Set-Based Idioms, Window Functions, and Portability
**Verified standard baseline (Dec 2026)**: **ISO/IEC 9075:2023 (SQL:2023)**—standardizes SQL/JSON data types & path expressions, Property Graph Queries (`SQL/PGQ`), `UNIQUE NULLS NOT DISTINCT`, `ANY_VALUE()`, `GREATEST`/`LEAST`, and enhanced `MERGE` semantics.

#### High-Leverage Modern SQL Idioms
1. **Set-based thinking over RBAR (Row-By-Agonizing-Row)**: Replace application loops issuing 500 `UPDATE` statements with one atomic set-based `INSERT ... ON CONFLICT DO UPDATE` (PostgreSQL/SQLite) or `MERGE` (SQL:2023 / PG 15+ / SQL Server) statement.
2. **Window Functions (`OVER (PARTITION BY ... ORDER BY ...)`)**: Compute running totals, rankings (`ROW_NUMBER()`, `DENSE_RANK()`), deduplication ("latest row per tenant"), moving averages, and period-over-period diffs (`LAG()`/`LEAD()`) in a single pass without self-joins or subqueries!
3. **CTEs (`WITH` and `WITH RECURSIVE`)**: Break multi-step analytical or hierarchical tree queries into readable named steps. Note: PostgreSQL 12+ inlines non-recursive CTEs automatically unless `MATERIALIZED` is explicitly requested; always guard `WITH RECURSIVE` with a depth counter (`WHERE depth < 20`) or `CYCLE` clause to block infinite cycles!
4. **Three-Valued Logic (`TRUE`, `FALSE`, `UNKNOWN`) Trap**:
   - `NULL = NULL` evaluates to **`UNKNOWN`**, NOT `TRUE`! Always test with `IS NULL`, `IS NOT NULL`, or `IS DISTINCT FROM` (`IS NOT DISTINCT FROM`).
   - **`NOT IN (subquery)` silently returns 0 rows** if the subquery contains even a single `NULL`! Always prefer **`NOT EXISTS (SELECT 1 FROM ...)`** or `LEFT JOIN ... WHERE right.id IS NULL`.
5. **Security & Dialect Discipline**:
   - **100% Parameterized Bindings** (`$1`, `?`, `@p1`) for all data values; strict static allowlist mapping for dynamic identifiers (`ORDER BY` column/direction).
   - Explicitly know dialect divergences when writing portable SQL: string concat (`||` standard vs. `CONCAT` in MySQL), boolean literals, `TIMESTAMPTZ` vs. SQLite ISO-8601 `TEXT`, `ILIKE` (PostgreSQL only) vs. `LOWER(...)`, and `RETURNING` support across engines.

**Worked Example (unexecuted SQL:2023 / PostgreSQL 19 window-function deduplication + safe `NOT EXISTS`):**

```sql
-- Unexecuted example — latest paid invoice per tenant via ROW_NUMBER() + NULL-safe NOT EXISTS
WITH ranked_invoices AS (
  SELECT
    id, tenant_id, total_cents, issued_at,
    ROW_NUMBER() OVER (PARTITION BY tenant_id ORDER BY issued_at DESC, id DESC) AS rn
  FROM invoices
  WHERE status = 'paid'
)
SELECT r.tenant_id, r.id AS latest_invoice_id, r.total_cents
FROM ranked_invoices r
WHERE r.rn = 1
  AND NOT EXISTS (
    SELECT 1 FROM tenant_suspensions s
    WHERE s.tenant_id = r.tenant_id AND s.lifted_at IS NULL
  );
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Zero external runtime dependencies; readable formatted SQL (`sqlfluff` linter/formatter) lives transparently in `.sql` files or typed query builders (`sqlc`, Kysely, Drizzle).
- **Performance & scalability**: Pushing filtering, aggregation, and window ranking into the database engine eliminates transferring millions of raw rows over the network to application RAM—always inspect non-trivial queries with `EXPLAIN (ANALYZE, BUFFERS)` ([Indexing Strategies](../data/indexing.md)).
- **Testing strategy**: Lint SQL with `sqlfluff` (pinned to target dialect), run integration tests against the real target engine container (including `NULL` edge cases and empty result sets), and assert constant query plans/counts.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using `NOT IN (SELECT nullable_col ...)` (silent empty results on any `NULL`!); comparing `col = NULL` instead of `IS NULL`; writing `SELECT *` in production queries (breaks on column additions and prevents Index-Only Scans); string-interpolating variables into SQL (SQL injection!); relying on implicit row ordering without an explicit `ORDER BY`; assuming SQLite and PostgreSQL execute identical SQL semantics.
- **Multi-agent guidance**: Require agents to use explicit column lists, parameterized placeholders, `NOT EXISTS` instead of `NOT IN`, deterministic `ORDER BY` tie-breakers, and exact target-engine dialect syntax (never mixing MySQL backticks into PostgreSQL!).
- **Compatible approaches**: Pair with [Indexing Strategies](../data/indexing.md), [Query Access and N+1](../data/query-access-and-n-plus-one.md), and [PostgreSQL Engineering](../data/postgres.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Explicit, formatted, parameterized SQL (direct or via `sqlc` / Kysely / Drizzle) leveraging CTEs and window functions before introducing procedural loops or external ETL engines.
- **Migration path**: Basic CRUD queries -> add CTEs + window functions + `EXPLAIN (ANALYZE, BUFFERS)` -> adopt `sqlfluff` dialect linting + `sqlc` / typed query builder -> offload heavy BI scans to DuckDB/Parquet only when OLTP load warrants it.
- **Validation checklist**:
  - [ ] 100% of dynamic values use parameterized placeholders; dynamic sort columns map through strict allowlists.
  - [ ] Zero `NOT IN (subquery)` on nullable columns (uses `NOT EXISTS` or `IS DISTINCT FROM`).
  - [ ] Explicit column projections (zero `SELECT *` in production paths) and explicit `ORDER BY` tie-breakers.
  - [ ] Queries verified against the actual target engine dialect with `EXPLAIN (ANALYZE, BUFFERS)`.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.iso.org/standard/76583.html | ISO/IEC | ISO/IEC 9075:2023 — Information technology — Database languages SQL (SQL:2023) | 2026-12-21 | Current international SQL standard (SQL/JSON, SQL/PGQ, UNIQUE NULLS NOT DISTINCT, MERGE) |
| https://www.postgresql.org/docs/current/tutorial-window.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Window Functions & CTEs (Nov 2026) | 2026-12-21 | OVER/PARTITION BY ranking, running aggregates, and WITH RECURSIVE cycle guards |
| https://docs.sqlfluff.com/en/stable/ | SQLFluff Maintainers | SQLFluff Dialect-Aware SQL Linter & Formatter Documentation (current) | 2026-12-21 | Automated SQL style, dialect conformance, and anti-pattern checks in CI |
