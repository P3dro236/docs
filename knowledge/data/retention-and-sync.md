---
id: knowledge.data.retention
title: "Data Retention Lifecycles, Archival, and Multi-Device / Multi-Store Synchronization"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [retention, ttl, archival, data-sync, cdc, debezium, knowledge.data.retention--hlc, knowledge.data.retention--crdt, knowledge.data.sync]
covers: [knowledge.data.retention, knowledge.data.sync]
tags: [data, retention, sync, lifecycle, compliance]
depends_on: [knowledge.data.relational, knowledge.security.privacy]
related: [knowledge.data.postgres, knowledge.data.sqlite, knowledge.data.object-storage]
sources: ["https://www.postgresql.org/docs/current/ddl-partitioning.html", "https://www.postgresql.org/docs/current/logical-replication.html", "https://debezium.io/documentation/reference/stable/"]
updated: 2026-12-21
---

# Data Retention Lifecycles, Archival, and Multi-Device / Multi-Store Synchronization

## Problem, Applicability, and Counterexamples

Controls runaway storage/index bloat and statutory privacy risk by enforcing automated data expiration—and keeps derived stores, analytics warehouses, and offline clients consistently synchronized without brittle ad-hoc polling scripts.

**When to use**: Any system storing logs, sessions, events, webhooks, user PII, search/vector indexes, or offline/multi-device client databases.

**When to avoid / Counterexamples**:
- Never implement multi-master bidirectional database-to-database active-active sync unless latency/regulatory locality genuinely demands it—conflict resolution across two live relational primaries is vastly harder than single-primary + read replicas or scoped client sync.

## Mechanism and Worked Example

### Retention Policies, TTL Partitioning, and Tiered Archival
Every table in the Data Dictionary must declare an explicit lifecycle: **hot retention window**, **cold archive target** (e.g., compressed Parquet in Object Storage), and **hard deletion / legal-hold policy** (aligned with [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md) — confirm statutory fiscal/labor retention periods with legal counsel).
- **Drop partitions instead of mass `DELETE`**: On high-volume append-only tables (`audit_events`, `telemetry`, `webhook_deliveries`), partition by month/week and expire old data with `DROP TABLE events_2025_11` (instant metadata operation, zero vacuum bloat, zero dead-tuple storms!).
- **Batched deletes for non-partitioned tables**: Delete in bounded loops (`DELETE FROM sessions WHERE id IN (SELECT id FROM sessions WHERE expires_at < NOW() LIMIT 2000)`) with short pauses to keep replication lag and IOPS smooth.
- **Hot -> Warm -> Cold tiering**: Export aged read-rarely history to immutable Parquet files in cheap object storage (`knowledge.data.object-storage`) before dropping from expensive NVMe OLTP storage.

- **Expiry is a read rule; deletion is cleanup**: A TTL job or partition drop runs on a schedule, so a row can outlive its deadline by a full interval, or indefinitely if the job stops. When an expired row must not be used (sessions, reset tokens, consent-bound data), filter it on every read (`WHERE id = $1 AND expires_at > now()`) and alert when the oldest expired row is older than the promised deletion window. Stores with native TTL have the same gap: check the documented delay before promising a deadline. Deleted rows also remain in backups, replicas, and WAL until those expire.

### Data Synchronization: CDC, Replication, and Offline Client Sync
Select the sync mechanism by topology:
1. **Server-to-Derived Store (Search, Vector, Analytics, Cache)**:
   - **Transactional Outbox** (`knowledge.architecture.outbox`): App writes domain row + outbox event atomically; relay updates search/vector/analytics with at-least-once idempotent upserts. Simplest to operate.
   - **Log-Based CDC (Change Data Capture — e.g., Debezium reading PostgreSQL logical replication WAL)**: No application write-path change (but `wal_level = logical` adds WAL volume and decoding costs CPU), emits committed row changes in commit order per slot; DDL and, by default, sequences are not included, ideal when syncing dozens of tables into data lakes/warehouses. Watch out for **abandoned replication slots** filling primary disk with un-recycled WAL—always configure `max_slot_wal_keep_size` and alert on slot lag!
2. **Client-to-Server / Offline-First Sync**:
   - **Pull + Push Delta Protocol**: Assign a **server-generated monotonic sequence/cursor (`sync_seq`)** (never rely on raw client wall-clock timestamps—device clocks drift by minutes/years!). Clients pull changes `WHERE sync_seq > last_seen_seq` and push queued local mutations tagged with `op_id` (idempotent) + `base_version`.
   - **Conflict Resolution**: Choose explicitly per entity—**Server-authoritative validation** (reject stale financial/inventory writes), **Field-level LWW with Hybrid Logical Clocks (HLC)** (profile settings), or **CRDTs** (Yjs / Automerge) for concurrent collaborative text/canvas editing.

**Worked Example (unexecuted PostgreSQL retention partition drop + safe CDC WAL limit):**

```sql
-- Unexecuted example — O(1) instant retention expiration via declarative range partitions
CREATE TABLE webhook_deliveries (
  id BIGINT GENERATED ALWAYS AS IDENTITY,
  received_at TIMESTAMPTZ NOT NULL,
  payload JSONB NOT NULL,
  PRIMARY KEY (id, received_at)
) PARTITION BY RANGE (received_at);

-- Monthly archival/expiration (after verified export to cold Parquet if required):
-- ALTER TABLE webhook_deliveries DETACH PARTITION webhook_deliveries_2026_09 CONCURRENTLY;
-- DROP TABLE webhook_deliveries_2026_09;
```

**Offline deletion without resurrection.** Phone P holds note 7 at version 3 and goes offline. The note is then deleted on the server.

| P returns after | Server holds | Result |
|---|---|---|
| 5 days, with a pending edit of note 7 | Tombstone at version 4 | `base_version` 3 is older than 4: reject the edit, send the deletion |
| 5 days, without edits | Tombstone | The delta includes the tombstone, and P deletes its copy |
| 100 days, tombstones purged after 90 | Nothing | The server cannot tell "deleted" from "never seen". Do not accept P's copy |

The last row needs a rule. Store the oldest cursor that the tombstones still cover. When a client's cursor is older, refuse the delta (`410 Gone` or a `resync_required` code): the client discards its synced rows, downloads a new snapshot, and offers its unsent edits to the user for review. An update for an unknown ID must never become an insert. Set the tombstone period longer than the longest supported offline time, and keep only the ID, version, and deletion time in it, so a privacy deletion still removes the content at once.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for batched TTL jobs and monthly range partitions (automated via `pg_partman` or scheduled cron); Medium–High for Debezium CDC pipelines and multi-device offline conflict resolution.
- **Performance & scalability**: Dropping expired partitions keeps working-set indexes permanently inside RAM, sustaining flat query latency year after year.
- **Testing strategy**: Test partition creation/detachment ahead of month rollovers, verify CDC consumer idempotency under replayed events, and test client sync under simulated clock skew (+2h/-2h) and duplicate offline pushes.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running `DELETE FROM logs WHERE created_at < NOW() - INTERVAL '90 days'` in a single massive transaction (holds row locks and an old snapshot for its whole duration, spikes WAL, leaves millions of dead tuples for vacuum); forgetting `max_slot_wal_keep_size` on PostgreSQL logical replication slots (fills disk -> primary DB crashes!); syncing offline edits using uncalibrated client `Date.now()` timestamps; forgetting to sync deletions (tombstones) so deleted records stay orphaned on clients or search indexes forever.
- **Multi-agent guidance**: Require every agent creating log/event/session/outbox tables to include an explicit expiration index or partitioning plan and a documented deletion/tombstone strategy.
- **Compatible approaches**: Pair with [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md), [Object Storage and Flat Files](./object-storage-and-flat-files.md), and [SQLite and Embedded Databases](./sqlite-and-embedded.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Batched indexed TTL cleanup cron for small tables + monthly range partitions for append-only event/log tables + Transactional Outbox for syncing derived indexes.
- **Migration path**: Scheduled batched TTL cleanup -> declarative time partitioning + Parquet cold archival -> logical CDC (Debezium + `max_slot_wal_keep_size`) for enterprise analytics feeds.
- **Validation checklist**:
  - [ ] Every table has a documented retention TTL or explicit permanent/legal-hold classification.
  - [ ] Reads of expirable data filter on `expires_at`; the cleanup job has an alert for overdue rows.
  - [ ] Append-only high-volume tables use time partitioning rather than massive unbounded `DELETE`s.
  - [ ] PostgreSQL logical replication slots enforce `max_slot_wal_keep_size` and lag alerts.
  - [ ] Client sync protocols use server monotonic cursors, idempotent operation IDs, and deletion tombstones.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.postgresql.org/docs/current/ddl-partitioning.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Table Partitioning & DETACH CONCURRENTLY (Nov 2026) | 2026-12-21 | Range partitioning and non-blocking partition detachment for retention management |
| https://www.postgresql.org/docs/current/logical-replication.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Logical Replication & max_slot_wal_keep_size | 2026-12-21 | WAL-based CDC streaming and protecting primary disk from stalled replication slots |
| https://debezium.io/documentation/reference/stable/ | Debezium Community | Debezium Reference Documentation (current) | 2026-12-21 | Log-based Change Data Capture architecture and outbox event routing |
