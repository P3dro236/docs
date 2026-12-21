---
id: knowledge.backend.local-first
title: "Local-First and Offline-First Backend & Sync Architecture"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [local-first, offline-first, sync-engine, crdt, hlc, yjs, automerge, powersync, opfs, knowledge.backend.offline-first]
covers: [knowledge.backend.local-first, knowledge.backend.offline-first]
tags: [backend, local-first, offline-first, sync, crdt, sqlite]
depends_on: [knowledge.data.sqlite, knowledge.data.retention]
related: [knowledge.backend.modular-services, knowledge.data.concurrency, knowledge.security.secrets]
sources: ["https://www.inkandswitch.com/local-first/", "https://docs.yjs.dev/", "https://automerge.org/docs/hello/", "https://cse.buffalo.edu/tech-reports/2014-04.pdf"]
updated: 2026-12-21
---

# Local-First and Offline-First Backend & Sync Architecture

## Problem, Applicability, and Counterexamples

Delivers zero-millisecond interactive UI reads/writes, uninterrupted productivity on airplanes/poor mobile networks, and durable user data ownership—while solving the hard distributed-systems problems of multi-device synchronization, conflict resolution, and client schema drift.

**When to use**: Note-taking/PKM tools, desktop developer/audio/creative tools (e.g., local hardware controllers, DAW preset managers, local-first agent dashboards), field-service mobile apps, and real-time collaborative editors.

**When to avoid / Counterexamples**:
- **Do NOT choose client-authoritative local-first/CRDT sync for strongly centralized invariant domains** (bank account transfers, real-time seat/hotel inventory locking, high-frequency auctions, authoritative RBAC/billing enforcement)—those require a single central server authority to prevent double-spends!
- Do not build a custom general-purpose sync engine from scratch for a standard always-online B2B CRUD app; a normal API + server-cache library (`TanStack Query`) is 10x simpler.

## Mechanism and Worked Example

### Local-First Software Architecture (Client-Primary Store)
Articulated by Martin Kleppmann et al. (*Ink & Switch*, 2019), **Local-First** flips traditional client-server architecture:
1. **Local database is primary**: All UI reads and writes execute synchronously/locally against an embedded database (**SQLite** on desktop/mobile or **SQLite-WASM + OPFS / IndexedDB** in browsers) -> **0 ms network wait, zero loading spinners**!
2. **Network is an asynchronous sync transport**: A background sync engine replicates deltas between devices and an optional cloud relay/backup server whenever connectivity is available.
3. **Long-term user ownership & privacy**: Users retain working files/SQLite databases even if the vendor shuts down; optionally supports end-to-end encryption (E2EE) so the sync relay stores opaque ciphertexts.

### Offline-First Sync Engines, Clocks, and Conflict Resolution
An **Offline-First** app queues user intents durably on disk while disconnected and reconciles cleanly upon reconnect (using proven engines like **PowerSync**, **ElectricSQL**, **Replicache/Zero**, **Yjs**, or **Automerge**, or a narrow custom pull/push delta log):

#### Core Sync Protocol Invariants
1. **Durable local outbox (`pending_ops`)**: Persist every offline mutation with a client-generated **idempotent `op_id` (UUID)**, `entity_type`, `entity_id`, `base_version`, and `patch` inside the local SQLite database—survives browser refresh and app crashes!
2. **Server monotonic cursor (`sync_seq`) for Pull**: Never pull changes using client wall-clock timestamps (`WHERE updated_at > last_sync` misses rows due to clock skew and long-running transactions!). Use a strictly monotonic **server sequence/checkpoint token** (`sync_seq`) and include **deletion tombstones** (`deleted_at` / `tombstones` table) so offline devices learn about deleted records!
3. **Choose conflict resolution explicitly per entity type**:
| Conflict Strategy | How It Works | Best Fit | Limitation |
|---|---|---|---|
| **Server-Authoritative Command Validation** | Client replays intent (`AddToCart`, `SubmitExpense`); server validates against live invariants and returns accepted state or explicit conflict error | Business records, inventory, permissions, financial workflows | Requires clear UI conflict/rejection handling |
| **Per-Field LWW with Hybrid Logical Clocks (HLC)** | Merges independent fields cleanly; resolves same-field edits via HLC (`wall_ms + logical_counter + node_id`)—immune to raw `Date.now()` drift! | User settings, profile metadata, structured tags/properties | Concurrent edits to the *same* paragraph overwrite silently |
| **CRDTs (Yjs / Automerge / Loro)** | Mathematically guaranteed Strong Eventual Consistency (commutative/associative/idempotent merges) with zero central coordinator | Collaborative rich text, whiteboards, playlists, shared lists | Higher metadata/memory overhead; unsuitable for non-commutative balances |
4. **Multi-version client schema compatibility**: Offline mobile/desktop installs may sit disconnected for weeks running older app versions! Make sync payloads **additive-only** (`schema_version`), preserve unknown fields on pass-through, and provide a clean "force resync from server snapshot" escape hatch if a device lags past tombstone retention window.

**Worked Example (unexecuted local SQLite offline mutation queue + push/pull sync envelope):**

```sql
-- Unexecuted example — Local SQLite 3.55 WAL offline mutation outbox
CREATE TABLE pending_mutations (
  op_id TEXT PRIMARY KEY,              -- Idempotent UUID deduplicated on server
  entity_type TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  base_version INTEGER NOT NULL,
  hlc TEXT NOT NULL,                   -- Hybrid Logical Clock (never raw Date.now()!)
  payload_json TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('pending', 'in_flight', 'conflict', 'acked'))
) STRICT;
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: High if hand-rolling custom bidirectional sync + conflict resolution + multi-version migrations; Medium when leveraging mature sync engines (PowerSync / Yjs / Automerge) or restricting offline mode to read-cache + narrow append-only drafts.
- **Performance & scalability**: Local SQLite/OPFS queries finish in < 1 ms regardless of network quality; bound initial sync payload sizes (sync only active workspace/tenant slice—never download a 10 GB multi-tenant database onto a phone!).
- **Testing strategy**: Build deterministic **network-partition & fuzz tests**: disconnect Device A and Device B, mutate overlapping and disjoint fields under simulated clock skew (`+3h`/`-3h`), duplicate/reorder network packets, reconnect, and assert both devices converge to identical valid state with zero lost acknowledged writes!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using raw client `Date.now()` for Last-Write-Wins (a single laptop with a clock set 1 day ahead overwrites every teammate's edits!); forgetting deletion tombstones (deleted items "zombie-resurrect" when an offline tablet reconnects!); pruning tombstones without forcing full resync on ancient clients; syncing an unbounded global dataset into browser IndexedDB/OPFS hitting OS storage-eviction limits; omitting server-side authorization checks when validating replayed offline mutations; adopting CRDTs for bank balances or seat quotas.
- **Multi-agent guidance**: Clarify upfront whether the product truly needs **Local-First** (client DB primary), **Offline Read/Queue** (server authoritative, local cache + queued drafts), or **Online-Only**—never over-engineer CRDT sync when simple queued drafts or online server-cache suffices.
- **Compatible approaches**: Pair with [SQLite and Embedded Databases](../data/sqlite-and-embedded.md), [Retention and Sync](../data/retention-and-sync.md), and [Secrets, Keys, and TLS](../security/secrets-keys-and-tls.md) (encrypted local vaults / optional E2EE).

## Simpler Alternatives and Migration Path

- **Minimal default**: Start with online-first + optimistic UI updates + local draft autosave (SQLite/IndexedDB) before committing to full bidirectional multi-device sync; for true Local-First apps, use **SQLite WAL + PowerSync/ElectricSQL** (relational sync) or **Yjs/Automerge** (collaborative documents).
- **Migration path**: Online API -> read-only offline cache -> append-only offline mutation outbox with server reconciliation -> managed/open-source sync engine or CRDTs for true multi-device local-first collaboration.
- **Validation checklist**:
  - [ ] Sync scope is explicitly bounded per user/workspace and enforces server-side authz on both pull and push.
  - [ ] Pull uses monotonic server sequence cursors + deletion tombstones (zero raw client-clock `updated_at` pulls).
  - [ ] Conflict strategy (server validation, HLC field-LWW, or CRDT) is declared per entity and tested under simulated clock skew & packet duplication.
  - [ ] Sync payloads evolve additively and include a full-snapshot resync fallback for long-disconnected clients.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.inkandswitch.com/local-first/ | Martin Kleppmann, Adam Wiggins, Peter van Hardenberg & Mark McGranaghan (Ink & Switch) | Local-First Software: You Own Your Data, in spite of the Cloud (Onward! 2019) | 2026-12-21 | Seven ideals of local-first architecture, client-primary persistence, and CRDT collaboration |
| https://docs.yjs.dev/ | Yjs Project (Kevin Jahns) | Yjs CRDT Framework Documentation (current) | 2026-12-21 | Production-proven text/map/array CRDT synchronization and offline persistence |
| https://automerge.org/docs/hello/ | Automerge Project | Automerge CRDT Documentation (current) | 2026-12-21 | Local-first JSON CRDT storage format, history, and multi-device sync protocol |
| https://cse.buffalo.edu/tech-reports/2014-04.pdf | Sandeep S. Kulkarni et al. | Logical Physical Clocks and Consistent Snapshots in Globally Distributed Databases (2014) | 2026-12-21 | Hybrid Logical Clocks (HLC) combining physical time with causal logical counters against clock skew |
