---
id: knowledge.data.relational
title: "Relational Theory, Normalization (1NF–BCNF), Controlled Denormalization, and Integrity Constraints"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [relational, rdbms, normalization, 3nf, bcnf, denormalization, constraints, foreign-keys, knowledge.data.normalization, knowledge.data.denormalization, knowledge.data.constraints]
covers: [knowledge.data.relational, knowledge.data.normalization, knowledge.data.denormalization, knowledge.data.constraints]
tags: [data, relational, normalization, denormalization, constraints, integrity]
depends_on: [knowledge.data.conceptual-model]
related: [knowledge.data.postgres, knowledge.data.indexing, knowledge.data.transactions]
sources: ["https://dl.acm.org/doi/10.1145/362384.362685", "https://www.postgresql.org/docs/current/ddl-constraints.html", "https://dataintensive.net/"]
updated: 2026-12-21
---

# Relational Theory, Normalization (1NF–BCNF), Controlled Denormalization, and Integrity Constraints

## Problem, Applicability, and Counterexamples

Eliminates update, insertion, and deletion anomalies by storing each fact once and enforcing structural invariants inside the database engine—while defining strict criteria for when controlled redundancy (denormalization) is justified for read performance.

**When to use**: Nearly all OLTP business applications (users, accounts, billing, inventory, bookings, permissions, workflows)—relational databases remain the safest default for general-purpose persistence.

**When to avoid / Counterexamples**:
- Do not denormalize preemptively "because joins are slow"—modern relational engines execute indexed primary/foreign-key joins in microseconds, while unguarded denormalization creates silent data drift.
- Do not force ultra-wide analytical logs or raw immutable binary blobs into normalized OLTP tables (see [Analytical, Time-Series, Graph, and Vector](./analytical-time-series-graph-and-vector.md) and [Object Storage and Flat Files](./object-storage-and-flat-files.md)).

## Mechanism and Worked Example

### Relational Model Foundations and Default Choice
Grounded in E. F. Codd's relational algebra (1970): data lives in unordered sets of typed tuples (relations) manipulated declaratively via SQL, decoupling logical correctness from physical access paths (indexes, execution plans). Choose relational storage first unless a concrete measured workload demands a specialist engine.

### Normalization (1NF, 2NF, 3NF, BCNF)
Target **3NF / BCNF** as the baseline OLTP write schema:
- **1NF (Atomic values & no repeating groups)**: Eliminate comma-separated lists (`"tag1,tag2"`) or numbered columns (`phone1`, `phone2`); give each relation a defined primary key.
- **2NF (No partial dependency on composite PK)**: Every non-key attribute depends on the *entire* primary key (e.g., `product_name` belongs in `products`, not duplicated inside `(order_id, product_id)` unless capturing an immutable historical point-in-time snapshot).
- **3NF (No transitive dependency)**: Non-key attributes depend on "the key, the whole key, and nothing but the key" (`city_name` derived from `postal_code` lives in a lookup table, not repeated per address row).
- **BCNF (Boyce-Codd Normal Form)**: Every determinant is a candidate key (eliminates edge-case overlapping composite-key anomalies).
- **Historical snapshots are NOT normalization violations**: Storing `unit_price_cents_at_purchase` on `order_items` represents a *distinct temporal fact* (price when ordered), not redundant duplication of current catalog price!

### Evidence-Based Denormalization
Introduce deliberate redundancy **only after** profiling confirms an indexed 3NF query fails an explicit latency SLO (and caching/read replicas are insufficient). Safe denormalization patterns:
1. **Materialized Views / Rollup Tables**: Derived aggregates refreshed on schedule or incrementally—source of truth stays 3NF.
2. **Generated Columns (`GENERATED ALWAYS AS ... STORED`)**: Engine-maintained derived columns guaranteed never to drift.
3. **Counter Caches / Embedded Read Copies**: Maintained atomically inside the same write transaction (or via transactional outbox) with a scheduled reconciliation job verifying drift = 0.

### Database-Enforced Integrity Constraints
Application-layer validation is bypassed by migrations, scripts, background workers, and concurrent race conditions. Enforce core invariants **in the database engine**:
- `PRIMARY KEY` (prefer immutable surrogate keys like `BIGINT GENERATED ALWAYS AS IDENTITY` or time-ordered `UUIDv7` over mutable natural keys like `email`).
- `FOREIGN KEY` with explicit `ON DELETE` behavior (`RESTRICT` default; `CASCADE` only for strict owned child rows; `SET NULL` for optional references).
- `UNIQUE` (including partial unique indexes like `UNIQUE (email) WHERE deleted_at IS NULL` and `NULLS NOT DISTINCT` in PostgreSQL 15+ when needed).
- `NOT NULL`, `CHECK` constraints (ranges, enums, cross-column invariants like `CHECK (ends_at > starts_at)`), and PostgreSQL `EXCLUDE USING gist` constraints (preventing overlapping room bookings or date ranges at the engine level!).

**Worked Example (unexecuted 3NF schema with temporal snapshot + exclusion constraint in PostgreSQL):**

```sql
-- Unexecuted example — 3NF order items + DB-enforced integrity constraints
CREATE TABLE order_items (
  order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
  product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
  quantity INT NOT NULL CHECK (quantity > 0),
  unit_price_cents_at_purchase BIGINT NOT NULL CHECK (unit_price_cents_at_purchase >= 0),
  line_total_cents BIGINT GENERATED ALWAYS AS (quantity * unit_price_cents_at_purchase) STORED,
  PRIMARY KEY (order_id, product_id)
);
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest long-term maintenance cost for 3NF + strict DB constraints; High maintenance cost for manually synchronized denormalized copies (every write path must update every copy).
- **Performance & scalability**: `CHECK` and `NOT NULL` cost near zero; `FOREIGN KEY` checks require indexing the referencing FK column (PostgreSQL does *not* auto-index FK columns—forgetting this causes full table scans on parent `DELETE`/`UPDATE`!).
- **Testing strategy**: Write database-level integration tests verifying that invalid states (negative amounts, orphan FKs, duplicate unique keys, overlapping periods) raise constraint errors even when bypassing application services.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Entity-Attribute-Value (EAV) tables destroying typing, constraints, and query planning; using JSON blobs for core relational entities with foreign keys; omitting `FOREIGN KEY` constraints ("we enforce it in the ORM"—guarantees orphan rows within months); forgetting to index FK columns; prematurely denormalizing without `EXPLAIN ANALYZE` proof.
- **Multi-agent guidance**: Instruct coding agents to always mirror domain invariants in SQL `CHECK`/`UNIQUE`/`NOT NULL`/`FOREIGN KEY` constraints alongside TypeScript/Python validators, and to distinguish temporal snapshots from accidental duplication.
- **Compatible approaches**: Pair with [PostgreSQL Engineering](./postgres.md), [Indexing Strategies](./indexing.md), and [Transactions and Isolation](./transactions-and-isolation.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: 3NF relational tables + `BIGINT` identity or `UUIDv7` PKs + explicit `FOREIGN KEY`, `NOT NULL`, `UNIQUE`, and `CHECK` constraints + `GENERATED ALWAYS` columns for derived values.
- **Migration path**: Normalized 3NF schema -> add composite/covering indexes -> add materialized views or read caches -> introduce controlled denormalized rollups only with reconciliation checks.
- **Validation checklist**:
  - [ ] Write tables satisfy 3NF (temporal snapshots explicitly named `_at_<event>`).
  - [ ] Every foreign key has an explicit `ON DELETE` policy and a supporting index on the child column.
  - [ ] Domain invariants (`>= 0`, valid statuses, range order, uniqueness) are enforced by DB constraints.
  - [ ] Any denormalized column documents its authoritative source, update mechanism, and drift reconciliation check.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://dl.acm.org/doi/10.1145/362384.362685 | Edgar F. Codd | A Relational Model of Data for Large Shared Data Banks, CACM (1970) | 2026-12-21 | Relational model, data independence, and first normal form (elimination of nonsimple domains); later normal forms are not defined here |
| https://www.postgresql.org/docs/current/ddl-constraints.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Constraints (Nov 2026) | 2026-12-21 | CHECK, NOT NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY, and EXCLUSION constraints |
| https://dataintensive.net/ | Martin Kleppmann | Designing Data-Intensive Applications (O'Reilly, 2017) | 2026-12-21 | Relational vs. document trade-offs, normalization, and derived data views |
