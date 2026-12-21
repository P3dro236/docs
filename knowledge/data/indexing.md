---
id: knowledge.data.indexing
title: "Database Indexing Strategies: B-Tree, Composite Order, Covering, Partial, GIN/GiST, and BRIN"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [indexing, b-tree, composite-index, covering-index, partial-index, gin, brin, explain-analyze]
covers: [knowledge.data.indexing]
tags: [data, indexing, performance, sql, query-tuning]
depends_on: [knowledge.data.relational]
related: [knowledge.data.postgres, knowledge.data.query-builder, knowledge.data.n-plus-one]
sources: ["https://www.postgresql.org/docs/current/indexes.html", "https://use-the-index-luke.com/", "https://www.postgresql.org/docs/current/using-explain.html"]
updated: 2026-12-21
---

# Database Indexing Strategies: B-Tree, Composite Order, Covering, Partial, GIN/GiST, and BRIN

## Problem, Applicability, and Counterexamples

Cuts query latency from full-table $O(N)$ scans to $O(\log N)$ indexed lookups while controlling write amplification, storage bloat, and lock contention during index creation.

**When to use**: Every table expected to exceed a few thousand rows—guided strictly by real `WHERE`, `JOIN`, `ORDER BY`, and `UNIQUE` access patterns rather than guesswork.

**When to avoid / Counterexamples**:
- Do not add a separate single-column index on every column of a table—redundant indexes slow down every `INSERT`/`UPDATE`/`DELETE`, block PostgreSQL Heap-Only Tuple (HOT) updates, and bloat RAM buffer pools.
- Do not index low-cardinality boolean/status flags in isolation (`WHERE is_active = true` returning 80% of rows); the planner rightly prefers a sequential scan—use a **partial index** on the rare subset (`WHERE status = 'pending'`) instead.

## Mechanism and Worked Example

### Index Data Structures, Composite Column Order, and Execution Plans

#### Choosing the Right Index Type
| Index Type | Best Access Pattern | Trade-off |
|---|---|---|
| **B-Tree** (default) | Equality (`=`), ranges (`<`, `>`, `BETWEEN`), prefix `LIKE 'abc%'`, `ORDER BY`, keyset pagination | General-purpose workhorse; ~20–30% write/storage cost per extra index |
| **Composite B-Tree `(a, b, c)`** | Multi-column filters & sorts—follow **ESR / Equality-First Rule**: equality columns first -> sort/range columns next | Leftmost-prefix rule: `(tenant_id, status, created_at)` serves `(tenant_id)` and `(tenant_id, status)` too, eliminating redundant single-column indexes |
| **Covering (`INCLUDE`)** | High-frequency reads enabling **Index-Only Scans** without heap table fetches (`CREATE INDEX ... ON t (tenant_id, created_at) INCLUDE (total_cents, status)`) | Larger index footprint; requires up-to-date PostgreSQL visibility map (healthy autovacuum) |
| **Partial (`WHERE ...`)** | Indexing only hot/rare rows (`WHERE processed_at IS NULL`, `WHERE deleted_at IS NULL`) | Tiny RAM-resident index; query `WHERE` clause MUST imply the index predicate |
| **Expression / Functional** | Case-insensitive lookups (`LOWER(email)`) or JSON field extraction | Query must repeat the exact indexed expression |
| **GIN (Generalized Inverted)** | PostgreSQL `JSONB` containment (`@>`), array overlap, and full-text `tsvector` | Slower updates (`fastupdate` pending list); not for `<`/`>` ordering |
| **GiST / SP-GiST** | Geospatial (`PostGIS`), ranges (`tstzrange`), trigram similarity (`pg_trgm`), `EXCLUDE` constraints | Larger/slower than B-tree for plain scalars |
| **BRIN (Block Range)** | Massive append-only time-series/log tables physically correlated with `created_at` | Kilobytes instead of gigabytes; useless if physical row order is scrambled |

#### Critical Rules for Production Query Plans
1. **Sargability (Search ARGument ABLE)**: Keep indexed columns bare on one side of comparisons. `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'` uses an index; `WHERE EXTRACT(YEAR FROM created_at) = 2026` disables a plain B-tree index!
2. **Always index foreign-key child columns** (PostgreSQL does not create FK indexes automatically).
3. **Zero-downtime index builds**: On live PostgreSQL tables, always build/drop indexes with **`CREATE INDEX CONCURRENTLY`** / **`DROP INDEX CONCURRENTLY`** (runs outside a transaction block) so table writes are never blocked by `SHARE` locks!
4. **Verify with `EXPLAIN (ANALYZE, BUFFERS)`**: Inspect **buffer reads (`shared hit` vs. `shared read`)**, row-estimate accuracy (`rows=` vs. `actual rows=`), and scan type (`Index Only Scan` / `Index Scan` vs. `Seq Scan` / `Sort` spilling to disk) on realistic production data volumes—small 50-row dev tables always look fast.

**Worked Example (unexecuted composite keyset + partial queue index in PostgreSQL 19):**

```sql
-- Unexecuted example — non-blocking production indexes tailored to real access patterns
-- 1. Serves tenant-scoped cursor pagination + covering Index-Only Scan
CREATE INDEX CONCURRENTLY idx_invoices_tenant_cursor
  ON invoices (tenant_id, created_at DESC, id DESC)
  INCLUDE (status, total_cents);

-- 2. Tiny partial index keeping only unprocessed outbox rows in RAM
CREATE INDEX CONCURRENTLY idx_outbox_pending
  ON outbox_events (created_at)
  WHERE published_at IS NULL;

-- Verify plan with buffers (run in staging with realistic row counts):
-- EXPLAIN (ANALYZE, BUFFERS)
-- SELECT id, status, total_cents FROM invoices
-- WHERE tenant_id = $1 AND (created_at, id) < ($2, $3)
-- ORDER BY created_at DESC, id DESC LIMIT 50;
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low authoring cost; ongoing cost is paid on **every write** (WAL volume, B-tree page splits, autovacuum index cleanup) and shared buffer RAM pressure.
- **Performance & scalability**: Audit unused and duplicate indexes quarterly (`pg_stat_user_indexes` where `idx_scan = 0` over > 30 days, excluding unique/PK constraints) and drop dead indexes (with explicit approval per `core/approvals.md`) to recover write throughput and RAM.
- **Testing strategy**: Run `EXPLAIN (ANALYZE, BUFFERS)` on realistic seeded datasets (e.g., 100k–1M synthetic rows) for every P1 query before shipping.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Wrapping indexed columns in functions (`DATE(created_at) = ...`, `LOWER(email)` without expression index); leading wildcard `LIKE '%term%'` on plain B-tree (use `pg_trgm` GIN or full-text `tsvector`); putting range column before equality column in a composite index; running non-`CONCURRENTLY` `CREATE INDEX` on a busy production table (causes outage); forgetting to check for `INVALID` indexes left behind if `CREATE INDEX CONCURRENTLY` fails midway.
- **Multi-agent guidance**: Require agents adding new queries or endpoints to supply the supporting index (respecting ESR column order and `CONCURRENTLY` for live migrations) and forbid blanket single-column indexing of every table column.
- **Compatible approaches**: Pair with [Query Access and N+1 Prevention](./query-access-and-n-plus-one.md) and [Migrations and Seeds](./migrations-and-seeds.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: PK + FK child indexes + 1–2 composite B-tree indexes matching primary tenant-scoped `WHERE` + `ORDER BY` queries + partial indexes for sparse active/pending subsets.
- **Migration path**: Baseline PK/FK/composite B-trees -> measure slow queries via `pg_stat_statements` -> add covering `INCLUDE` or partial indexes -> add GIN (`tsvector`/`pg_trgm`) or BRIN on append-only partitions -> prune unused indexes.
- **Validation checklist**:
  - [ ] Every foreign-key child column has a supporting index.
  - [ ] Composite indexes follow equality-first -> sort/range column ordering without redundant prefix duplicates.
  - [ ] Predicates are sargable (no unindexed functions on filtered columns).
  - [ ] Live production index DDL uses `CONCURRENTLY` (or engine online-DDL equivalent) and checks for invalid indexes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.postgresql.org/docs/current/indexes.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Indexes & CREATE INDEX CONCURRENTLY (Nov 2026) | 2026-12-21 | B-tree, GIN, GiST, BRIN, covering INCLUDE, partial indexes, and concurrent builds |
| https://use-the-index-luke.com/ | Markus Winand | SQL Performance Explained / Use The Index, Luke! (current) | 2026-12-21 | Composite index column order, sargability, keyset pagination, and execution plan analysis |
| https://www.postgresql.org/docs/current/using-explain.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Using EXPLAIN | 2026-12-21 | Interpreting EXPLAIN (ANALYZE, BUFFERS) plans and row-estimate drift |
