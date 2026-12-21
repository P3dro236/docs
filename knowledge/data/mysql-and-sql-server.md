---
id: knowledge.data.mysql
title: "MySQL (9.7 / 8.4 LTS) and Microsoft SQL Server (2025) Engineering Guide"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [mysql, innodb, sql-server, mssql, tsql, knowledge.data.sql-server]
covers: [knowledge.data.mysql, knowledge.data.sql-server]
tags: [data, mysql, sql-server, relational, sql]
depends_on: [knowledge.data.relational]
related: [knowledge.data.postgres, knowledge.data.indexing, knowledge.data.transactions]
sources: ["https://blogs.oracle.com/mysql/mysql-july-2026-ga-releases-now-available", "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html", "https://support.microsoft.com/en-us/servicing/sql/sql-server-2025/kb5005684-build-versions", "https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide"]
updated: 2026-12-21
---

# MySQL (9.7 / 8.4 LTS) and Microsoft SQL Server (2025) Engineering Guide

## Problem, Applicability, and Counterexamples

Captures engine-specific storage architecture, release-track lifecycles, transaction/locking behaviors, and operational pitfalls when running MySQL or Microsoft SQL Server instead of PostgreSQL.

**When to use**: Existing MySQL/InnoDB or .NET/Windows enterprise SQL Server estates, SaaS platforms utilizing PlanetScale/Vitess/Aurora MySQL, or Microsoft ecosystems deeply integrated with T-SQL, Active Directory/Entra ID, and EF Core.

**When to avoid / Counterexamples**:
- Greenfield projects without existing MySQL or SQL Server ecosystem gravity generally get stronger standards compliance, transactional DDL, and extension breadth (`PostGIS`, `pgvector`, GIN/GiST) from [PostgreSQL](./postgres.md).
- Never deploy MySQL Innovation releases (`26.7`, `26.10`) into conservative production environments expecting multi-year patch support—Innovation tracks EOL on the next quarterly release.

## Mechanism and Worked Example

### MySQL (9.7 LTS / 8.4 LTS) Architecture and InnoDB Specifics
**Verified release tracks (Dec 2026)**:
- **Production LTS**: **MySQL 9.7 LTS** (released April 21, 2026; Premier + Extended support through April 2034; removes legacy `mysql_native_password`—requires `caching_sha2_password`) and **MySQL 8.4 LTS** (supported through April 2032). **MySQL 8.0 reached EOL in April 2026**—upgrade any 8.0 estate directly to 8.4 LTS or 9.7 LTS.
- **Innovation track**: Calendar-versioned quarterly releases (`26.7`, `26.10`) intended only for teams testing upcoming features on a quarterly upgrade cycle.
- **InnoDB storage invariants**:
  - Every InnoDB table is a **clustered B+ tree ordered by the Primary Key**. Secondary indexes store the **PK value** (not a physical row pointer) as the leaf payload—therefore a wide random `UUIDv4` PK bloats *every* secondary index and fragments clustered pages! Always use monotonic `BIGINT UNSIGNED AUTO_INCREMENT` or binary-ordered `UUID_TO_BIN(uuid, 1)` / `UUIDv7` (`BINARY(16)`).
  - Default isolation level is **`REPEATABLE READ`**, which introduces **gap locks and next-key locks** to prevent phantom reads—a frequent surprise causing unexpected deadlocks under concurrent range updates (switching to `READ COMMITTED` eliminates most gap locks when serializable phantom prevention is unneeded).
  - Always enforce `utf8mb4` (never legacy 3-byte `utf8`/`utf8mb3`) and strict SQL mode (`STRICT_TRANS_TABLES,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO`).
  - **DDL is NOT transactional**: An `ALTER TABLE` triggers an implicit commit—design rollback/expand-contract migrations carefully.

### Microsoft SQL Server (2025) Architecture and Operational Trade-offs
**Verified release baseline**: **SQL Server 2025 (`17.0.x`)**, GA with Cumulative Updates through CU10 in 2026 (running on Windows and Linux containers).
- **Engine strengths**: Mature query optimizer with Adaptive Query Processing & Query Store (built-in plan regression detection and plan forcing), native Columnstore indexes for HTAP workloads, Always On Availability Groups, tight Entra ID / Kerberos integration, and first-class EF Core / .NET tooling.
- **Critical concurrency trap**: Traditional SQL Server defaults to pessimistic **`READ COMMITTED` (locking reads)** where writers block readers and readers block writers! For modern web/API workloads, enable **`READ_COMMITTED_SNAPSHOT ON` (RCSI)** at database creation so readers consume row versions from `tempdb` / Accelerated Database Recovery (ADR) version store without blocking writers.
- **Licensing cost reality**: SQL Server Standard/Enterprise per-core licensing represents a major recurring budget commitment (`core/approvals.md`); verify TCO against PostgreSQL before selecting SQL Server for new cloud-native workloads.

**Worked Example (unexecuted InnoDB clustered-PK safe DDL & SQL Server RCSI enablement):**

```sql
-- Unexecuted example 1 — MySQL 9.7 LTS InnoDB table with compact monotonic PK + utf8mb4
CREATE TABLE orders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  tenant_id BINARY(16) NOT NULL,
  total_cents BIGINT NOT NULL CHECK (total_cents >= 0),
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  KEY idx_orders_tenant_created (tenant_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Unexecuted example 2 — SQL Server 2025 enabling non-blocking RCSI + Query Store
-- Needs no other open connection and waits without a limit; schedule it, or add WITH ROLLBACK IMMEDIATE to end them.
ALTER DATABASE AppDb SET READ_COMMITTED_SNAPSHOT ON;
ALTER DATABASE AppDb SET QUERY_STORE = ON (OPERATION_MODE = READ_WRITE);
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for managed MySQL LTS (RDS, Cloud SQL, Aurora) and Azure SQL; High licensing cost for self-managed SQL Server Enterprise/Standard cores.
- **Performance & scalability**: InnoDB primary-key lookups are exceptionally fast because the row lives directly in the PK leaf page; SQL Server Query Store simplifies diagnosing parameter-sniffing plan regressions in production.
- **Testing strategy**: Test against the exact target major engine version in CI (MySQL 9.7/8.4 LTS or SQL Server 2025 Linux container), verifying deadlock retry handling, strict SQL mode, and RCSI behavior.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running EOL MySQL 8.0 or Innovation releases in production; using `VARCHAR(36)` random UUIDv4 as an InnoDB clustered PK (severe write amplification + secondary index bloat); assuming MySQL `ALTER TABLE` rolls back on failure; running SQL Server web APIs with `READ_COMMITTED_SNAPSHOT OFF` causing reader/writer lock cascades; ignoring SQL Server parameter sniffing.
- **Multi-agent guidance**: Never let agents copy PostgreSQL-only idioms (`RETURNING` in MySQL, `ILIKE`, transactional DDL assumptions) into MySQL/SQL Server migrations; require explicit dialect verification.
- **Compatible approaches**: Pair with [Indexing Strategies](./indexing.md), [Transactions and Isolation](./transactions-and-isolation.md), and [Migrations and Seeds](./migrations-and-seeds.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Choose **PostgreSQL 19** for greenfield general-purpose apps; choose **MySQL 9.7 / 8.4 LTS** when existing team/platform standards mandate MySQL; choose **SQL Server 2025** (with RCSI + Query Store ON) when Microsoft enterprise licensing/ecosystem dictates it.
- **Migration path**: Upgrade MySQL 8.0 -> 8.4 LTS -> 9.7 LTS (using MySQL Shell Upgrade Checker and migrating off `mysql_native_password`); enable RCSI on legacy SQL Server after auditing any code relying on blocking reads.
- **Validation checklist**:
  - [ ] MySQL production runs a supported LTS line (8.4 LTS or 9.7 LTS) with `utf8mb4`, strict mode, and compact monotonic PKs.
  - [ ] SQL Server enables `READ_COMMITTED_SNAPSHOT ON` and `QUERY_STORE = ON` for OLTP workloads.
  - [ ] Licensing/managed-service cost is explicitly approved before provisioning SQL Server.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://blogs.oracle.com/mysql/mysql-july-2026-ga-releases-now-available | Oracle MySQL Team | MySQL GA Release Lifecycle — 9.7 LTS, 8.4 LTS, Calendar Innovation (July 2026) | 2026-12-21 | LTS vs. Innovation release tracks and quarterly maintenance cadence |
| https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html | Oracle / MySQL | MySQL 8.4 Reference Manual: Clustered and Secondary Indexes | 2026-12-21 | InnoDB clustered PK layout and PK payload inside secondary indexes |
| https://support.microsoft.com/en-us/servicing/sql/sql-server-2025/kb5005684-build-versions | Microsoft | SQL Server 2025 (17.0.x) Servicing & Build History (2026) | 2026-12-21 | Current SQL Server 2025 major release and Cumulative Update servicing |
| https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-transaction-locking-and-row-versioning-guide | Microsoft Learn | SQL Server Transaction Locking and Row Versioning Guide (current) | 2026-12-21 | READ_COMMITTED_SNAPSHOT (RCSI) row versioning vs. pessimistic locking reads |
