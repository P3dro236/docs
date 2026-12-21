---
id: knowledge.data.migrations
title: "Zero-Downtime Database Migrations (Expand-Contract) and Deterministic Seeding"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [migrations, expand-contract, zero-downtime-ddl, lock-timeout, seeds, fixtures, knowledge.data.seeds]
covers: [knowledge.data.migrations, knowledge.data.seeds]
tags: [data, migrations, seeds, schema-evolution, recovery]
depends_on: [knowledge.data.relational, core.approvals]
related: [knowledge.data.postgres, knowledge.data.indexing, knowledge.security.backups]
sources: ["https://www.postgresql.org/docs/current/sql-altertable.html", "https://martinfowler.com/bliki/ParallelChange.html", "https://squawkhq.com/docs/rules"]
updated: 2026-12-21
---

# Zero-Downtime Database Migrations (Expand-Contract) and Deterministic Seeding

## Problem, Applicability, and Counterexamples

Evolves production database schemas safely alongside rolling application deployments without blocking live queries on table locks, corrupting in-flight requests, or creating irreproducible local/CI test environments.

**When to use**: Every schema change beyond initial empty-database bootstrap, plus every project needing reproducible local dev and automated test data.

**When to avoid / Counterexamples**:
- Never rely on ORM auto-sync (`synchronize: true`, `hibernate.hbm2ddl.auto=update`) in staging or production—silent automatic DDL drops columns or acquires destructive `ACCESS EXCLUSIVE` locks during traffic peaks.
- Never write "down" migrations that blindly `DROP COLUMN`/`DROP TABLE` on production rollbacks—once new traffic writes data into a column, rolling back by dropping it permanently destroys user data!

## Mechanism and Worked Example

### Zero-Downtime Schema Migrations (Expand-Contract & Lock Safety)
During rolling deployments, **version $N$ (old code) and version $N+1$ (new code) run simultaneously against the same database**. Every schema change MUST remain **backward-compatible** with the currently running release using the **Expand -> Migrate/Backfill -> Contract** pattern:
1. **Expand (Release 1)**: Add nullable columns, new tables, or new `CONCURRENTLY` indexes; add `CHECK`/`FOREIGN KEY` constraints as **`NOT VALID`** first (PostgreSQL acquires only a light `SHARE UPDATE EXCLUSIVE` lock during `VALIDATE CONSTRAINT`, avoiding full table scan under `ACCESS EXCLUSIVE`!). Deploy code that **dual-writes** old + new shape while reading old shape.
2. **Backfill (Out-of-band batched job)**: Populate existing historical rows in bounded chunks (e.g., 1,000–5,000 rows per transaction with short sleep pauses) so WAL, replication lag, and autovacuum stay calm—never run a single `UPDATE million_row_table SET col = ...` inside a migration!
3. **Switch Reads (Release 2)**: Switch reads to the new column/table, verify zero mismatches, and stop writing the old column.
4. **Contract (Release 3 — explicit approval gate)**: Drop obsolete columns/tables *only after* verifying zero live code versions, views, or BI queries reference them (`core/approvals.md`).

**Mandatory PostgreSQL lock-safety guardrails**:
- Always set **`SET lock_timeout = '3s';`** and **`SET statement_timeout = '10s';`** at the top of every DDL migration! Even a "fast metadata-only" `ALTER TABLE` waits behind a long-running `SELECT` and blocks *all* subsequent queries in the lock queue until it finishes—`lock_timeout` aborts the migration cleanly instead of taking down production.
- Never run `CREATE INDEX` without `CONCURRENTLY` on populated live tables; never change a column's physical type (`INT -> BIGINT`, `TEXT -> JSONB`) in-place on huge tables (triggers a full table rewrite under `ACCESS EXCLUSIVE`—use Expand-Contract instead).
- **Backup & rollback discipline**: Take a verified pre-migration snapshot / confirm continuous WAL PITR (`knowledge.security.backups`) before destructive or major DDL, and treat production rollbacks as **forward-fix + code rollback against backward-compatible schema**, not destructive `down.sql`.

### Deterministic Database Seeding and Fixtures
Separate three strictly distinct data categories:
1. **Reference / Lookup Data** (currencies, permissions, system roles): **Idempotent** (`INSERT ... ON CONFLICT DO UPDATE/NOTHING`), versioned alongside migrations, safe to run in all environments including production.
2. **Development Seeds** (synthetic realistic accounts, multi-tenant sample orders): Deterministic fixed UUIDs and fixed timestamps, **strictly forbidden in production** zero real PII. `NODE_ENV` and `ALLOW_DEV_SEED` describe the process, not the database it is connected to. Make the seed ask the database: continue only if `system_identifier` from `pg_control_system()` is on a list of development servers, or the database was created by this run ([restore drill example](../security/backups-dr-and-incident-response.md)).
3. **Test Fixtures**: Minimal per-test factory builders scoped to one test transaction/schema so tests never depend on global seed ordering or mutate each other's rows.

**Worked Example (lock-safe PostgreSQL Expand migration + `NOT VALID` constraint):**

```sql
-- Tested on PostgreSQL 17. Two files, because most tools run each file in ONE transaction, and a transaction keeps
-- its strongest lock until COMMIT: validating in the first file would scan the table under ACCESS EXCLUSIVE.

-- 0014_expand_invoice_currency.sql
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

-- Step 1: Metadata-only instant column add (PG 11+ fast default without table rewrite)
ALTER TABLE invoices ADD COLUMN IF NOT EXISTS currency_code CHAR(3);

-- Step 2: Add constraint WITHOUT scanning table under ACCESS EXCLUSIVE lock
ALTER TABLE invoices
  ADD CONSTRAINT chk_invoices_currency_code
  CHECK (currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$') NOT VALID;

-- 0015_validate_invoice_currency.sql (a separate transaction, after 0014 has committed)
-- Step 3: Validate existing rows under the lighter SHARE UPDATE EXCLUSIVE lock (allows reads & writes).
-- The scan takes time on a large table, so it needs its own statement_timeout.
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '30min';
ALTER TABLE invoices VALIDATE CONSTRAINT chk_invoices_currency_code;
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for forward-only versioned SQL migrations (`golang-migrate`, `Flyway`, `Liquibase`, `Atlas`, `Alembic`, `Prisma Migrate`, `Drizzle Kit`); Medium discipline cost for multi-release Expand-Contract renames/splits.
- **Performance & scalability**: Proper `lock_timeout`, `CONCURRENTLY`, `NOT VALID`, and batched backfills eliminate migration-induced outages entirely at any table size.
- **Testing strategy**: CI must run all migrations from scratch on an empty DB **and** test applying new migrations against a seeded snapshot of the previous schema version, plus automated migration linting (`squawk` / `strong_migrations`).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Editing an already-applied migration file in Git instead of adding a new forward migration; running heavy million-row backfills inside deploy startup hooks (causes crash-looping containers); omitting `lock_timeout` on `ALTER TABLE`; running `db:seed` against production; seeding real customer emails/data into dev/staging databases.
- **Multi-agent guidance**: Forbid agents from modifying historical applied migrations or running destructive `DROP`/`TRUNCATE` DDL without explicit approval; require every generated migration to include `SET lock_timeout` and backward-compatibility notes.
- **Compatible approaches**: Pair with [PostgreSQL Engineering](./postgres.md), [Indexing Strategies](./indexing.md), and [Backups, DR, and Incident Response](../security/backups-dr-and-incident-response.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Forward-only plain SQL migrations tracked in a `schema_migrations` table + `SET lock_timeout = '3s'` + `squawk` CI lint + idempotent reference seed script.
- **Migration path**: Plain forward SQL migrations -> automated CI migration-from-zero + linter -> Expand-Contract multi-step protocol once live zero-downtime traffic exists -> declarative schema diff verification (`Atlas`/`Bytebase`).
- **Validation checklist**:
  - [ ] Migrations are immutable once applied to staging/production (forward-only).
  - [ ] Every live DDL migration sets `lock_timeout` and avoids blocking table rewrites / non-concurrent index builds.
  - [ ] Schema changes remain backward-compatible with release $N$ during rolling rollout of $N+1$.
  - [ ] Dev seeds use synthetic deterministic data and hard-refuse execution in production.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.postgresql.org/docs/current/sql-altertable.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: ALTER TABLE, NOT VALID, and Lock Levels (Nov 2026) | 2026-12-21 | Table lock modes, fast column defaults, and non-blocking NOT VALID / VALIDATE CONSTRAINT |
| https://martinfowler.com/bliki/ParallelChange.html | Danilo Sato / Martin Fowler | Parallel Change / Expand-and-Contract (2014, enduring reference) | 2026-12-21 | Three-phase backward-compatible schema and contract evolution |
| https://squawkhq.com/docs/rules | Squawk Maintainers | Squawk PostgreSQL Migration Linter Rules (current) | 2026-12-21 | Automated detection of lock-unsafe PostgreSQL DDL patterns |
