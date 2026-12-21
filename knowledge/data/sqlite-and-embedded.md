---
id: knowledge.data.sqlite
title: "SQLite (3.55) and Embedded Databases for Local-First, Edge, and Single-Node Apps"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [sqlite, sqlite3, wal, embedded-db, litestream, local-db, knowledge.data.embedded]
covers: [knowledge.data.sqlite, knowledge.data.embedded]
tags: [data, sqlite, embedded, relational, local-first]
depends_on: [knowledge.data.relational]
related: [knowledge.data.postgres, knowledge.data.retention, knowledge.data.columnar]
sources: ["https://www.sqlite.org/changes.html", "https://www.sqlite.org/wal.html", "https://www.sqlite.org/stricttables.html", "https://litestream.io/how-it-works/"]
updated: 2026-12-21
---

# SQLite (3.55) and Embedded Databases for Local-First, Edge, and Single-Node Apps

## Problem, Applicability, and Counterexamples

Delivers zero-network-latency ACID persistence inside the application process itself—eliminating database server administration for desktop/mobile apps, CLI tools, edge nodes, and single-server web applications.

**When to use**: Desktop/mobile/local-first apps, CLI developer tools, read-heavy or moderate-write single-node web backends (hundreds to thousands of writes/sec on NVMe), per-tenant isolated databases, and fast ephemeral integration tests (when SQLite is the actual target engine).

**When to avoid / Counterexamples**:
- Multi-writer horizontally scaled web servers sharing one mutable dataset over NFS/EFS/SMB network filesystems (file locking over network filesystems risks database corruption—use PostgreSQL or a distributed consensus wrapper).
- High-concurrency write-heavy OLTP needing simultaneous multi-table write transactions across many CPU cores (SQLite allows **one writer at a time** per database file).

## Mechanism and Worked Example

### SQLite Architecture, WAL Mode, and Production Pragmas
**Verified version baseline**: **SQLite 3.55.0** (released December 7, 2026; follows `3.54.0` on Oct 9, 2026 with `SQLITE_LIMIT_CTES` hardening and planner upgrades).
Out-of-the-box SQLite defaults prioritize backward compatibility over concurrency and strictness. Always configure these mandatory connection pragmas immediately on open:
- `PRAGMA journal_mode = WAL;` — Write-Ahead Logging lets concurrent readers execute simultaneously with one writer and boosts write throughput dramatically.
- `PRAGMA synchronous = NORMAL;` — Safe against app/OS crashes in WAL mode while avoiding an `fsync` per commit (use `FULL` only if power-loss durability of the very last uncommitted WAL checkpoint is paramount).
- `PRAGMA foreign_keys = ON;` — **OFF by default in SQLite!** Must be enabled on *every* connection.
- `PRAGMA busy_timeout = 5000;` — Wait up to 5 seconds instead of throwing immediate `SQLITE_BUSY` on brief write contention.
- **Strict typing & write transactions**: Declare tables with `STRICT` (available since 3.37, prevents silent insertion of `"abc"` into `INTEGER` columns!), use `BEGIN IMMEDIATE` for write transactions (prevents deadlocks caused by deferred read-to-write upgrades returning `SQLITE_BUSY` regardless of `busy_timeout`), and run `PRAGMA optimize;` periodically on connection close.

### Embedded Storage Engines (SQLite, DuckDB, RocksDB/LMDB)
Choose the embedded engine by access pattern:
| Engine | Storage Model | Best Fit |
|---|---|---|
| **SQLite** | Row-oriented B-tree SQL | General OLTP, app state, local-first sync, single-node web apps |
| **DuckDB 2.0 LTS** | Columnar vectorized SQL | Local OLAP analytics, Parquet/CSV querying, BI notebooks |
| **LMDB / redb / RocksDB** | Ordered Key-Value LSM/B+ tree | High-write-rate embedded indexes, blockchain/node state, local caches |

**Backups & Replication**: Never copy an active WAL-mode SQLite file with `cp` while writes occur (produces torn/corrupt snapshots). Use the SQLite Online Backup API, `VACUUM INTO 'backup.db'`, or continuous WAL streaming (`Litestream` to S3-compatible object storage).

**Worked Example (unexecuted production SQLite initialization + `STRICT` table):**

```sql
-- Unexecuted example — mandatory per-connection production pragmas (SQLite 3.55)
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 5000;
PRAGMA temp_store = MEMORY;
PRAGMA cache_size = -64000; -- ~64 MiB page cache

CREATE TABLE tasks (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5),
  created_at TEXT NOT NULL
) STRICT;
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest possible operational overhead (single file + WAL/SHM sidecars; zero daemon, zero port, zero credentials).
- **Performance & scalability**: Eliminates TCP round-trip latency completely (microsecond queries—making N+1 queries far less lethal locally than over a network, though still worth avoiding). Single-writer ceiling scales smoothly to tens of thousands of reads/sec and thousands of small batched writes/sec on local NVMe.
- **Testing strategy**: Test write-contention paths using concurrent `BEGIN IMMEDIATE` transactions; never substitute SQLite to test PostgreSQL-targeted production queries (dialect/locking mismatch hides real bugs).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Forgetting `PRAGMA foreign_keys = ON` per connection; omitting `STRICT` (silent dynamic type affinity bugs); using plain `BEGIN` (deferred) for read-then-write transactions causing un-retried `SQLITE_BUSY` errors; placing SQLite files on NFS/SMB/container ephemeral layers; backing up live WAL databases with naive `cp`.
- **Multi-agent guidance**: Whenever an agent opens a SQLite connection in code, require a single centralized `openDatabase()` factory that enforces WAL, `foreign_keys = ON`, `busy_timeout`, and `BEGIN IMMEDIATE` helper wrappers.
- **Compatible approaches**: Pair with [Retention and Sync](./retention-and-sync.md) for local-first desktop/mobile apps and [PostgreSQL Engineering](./postgres.md) when migrating to multi-node server backends.

## Simpler Alternatives and Migration Path

- **Minimal default**: Single SQLite file in WAL mode + `STRICT` tables + `foreign_keys = ON` + `Litestream` / `VACUUM INTO` backups to encrypted object storage.
- **Migration path**: Single-node SQLite -> optimize with WAL + `BEGIN IMMEDIATE` + Litestream -> migrate to PostgreSQL when multi-writer horizontal scaling, complex concurrent writes, or cross-node HA becomes a bottleneck.
- **Validation checklist**:
  - [ ] `journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout>=5000` enforced on every connection.
  - [ ] All tables use `STRICT` mode and explicit `CHECK` constraints.
  - [ ] Write transactions start with `BEGIN IMMEDIATE`.
  - [ ] Backups use `VACUUM INTO`, Online Backup API, or Litestream—never raw `cp` on a live WAL DB.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.sqlite.org/changes.html | SQLite Consortium | SQLite Release History (v3.55.0, Dec 7, 2026) | 2026-12-21 | Current SQLite 3.55.0 release, planner improvements, and hardening |
| https://www.sqlite.org/wal.html | SQLite Consortium | SQLite Write-Ahead Logging Documentation (current) | 2026-12-21 | WAL concurrency semantics, checkpointing, and network-filesystem restrictions |
| https://www.sqlite.org/stricttables.html | SQLite Consortium | SQLite STRICT Tables Documentation (current) | 2026-12-21 | Enforcing static column types instead of legacy dynamic type affinity |
| https://litestream.io/how-it-works/ | Litestream Project | Litestream Documentation (current) | 2026-12-21 | Continuous asynchronous SQLite WAL replication to object storage |
