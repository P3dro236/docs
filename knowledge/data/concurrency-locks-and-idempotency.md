---
id: knowledge.data.concurrency
title: "Concurrency Control (OCC vs. PCC), Database Locking, and Idempotency Keys"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [concurrency, occ, pcc, optimistic-locking, pessimistic-locking, locks, deadlocks, idempotency, knowledge.data.locks, knowledge.data.idempotency]
covers: [knowledge.data.concurrency, knowledge.data.locks, knowledge.data.idempotency]
tags: [data, concurrency, locks, idempotency, reliability]
depends_on: [knowledge.data.transactions]
related: [knowledge.data.postgres, knowledge.security.authorization]
sources: ["https://www.postgresql.org/docs/current/explicit-locking.html", "https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/", "https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html"]
updated: 2026-12-21
---

# Concurrency Control (OCC vs. PCC), Database Locking, and Idempotency Keys

## Problem, Applicability, and Counterexamples

Prevents lost updates, deadlocks, double-charging, and duplicate side effects when multiple users, retries, webhooks, or workers mutate shared state simultaneously.

**When to use**: Financial ledgers, inventory/booking reservations, collaborative record editing, job queues, payment endpoints, and webhook consumers.

**When to avoid / Counterexamples**:
- Do not add Redis distributed locks (Redlock) to protect rows that already live in one relational database—database row locks (`FOR UPDATE`) and unique constraints provide far stronger safety guarantees without clock-drift split-brain risks.

## Mechanism and Worked Example

### Optimistic vs. Pessimistic Concurrency Control
| Strategy | Mechanism | Best Fit | Trade-off |
|---|---|---|---|
| **Optimistic (OCC)** | Include monotonic `version` (or `updated_at` / HTTP `ETag`) column; execute `UPDATE ... SET ..., version = version + 1 WHERE id = $1 AND version = $2`; `0 rows affected` -> conflict (`409 Conflict`) | Low-to-moderate contention, human editing forms (edit-think-save workflows) | Zero locks held during user think-time; wastes work under intense hot-row contention |
| **Pessimistic (PCC)** | Lock target rows up front (`SELECT ... FOR UPDATE` / `FOR NO KEY UPDATE`) inside a short transaction | High-contention hot rows (wallet balances, seat inventory, coupon redemptions) | Serializes writers cleanly without retry storms; requires strict lock ordering to prevent deadlocks |
| **Atomic Conditional SQL** | Single statement combining check + mutation: `UPDATE accounts SET balance_cents = balance_cents - $2 WHERE id = $1 AND balance_cents >= $2 RETURNING balance_cents` | Simple single-row balance/counter updates | Fastest, simplest, zero read-modify-write window |

### Row Locks, Advisory Locks, Deadlock Prevention, and Distributed Locks
- **Lock modes**: Use `FOR NO KEY UPDATE` (PostgreSQL) when updating non-key columns so foreign-key checks on child tables are not blocked. Use `FOR UPDATE SKIP LOCKED` for multi-worker job queues and `FOR UPDATE NOWAIT` to fail fast instead of queueing indefinitely.
- **Deterministic lock ordering (Deadlock prevention)**: Deadlocks happen when TX A locks row 1 then row 2 while TX B locks row 2 then row 1. **Always sort entity IDs ascending** before locking multiple rows (e.g., transfer between `min(from_id, to_id)` first, then `max(from_id, to_id)`). This only removes cycles among the rows it covers, and only if **every** code path that touches them uses the same order. A cycle can still form through foreign-key checks on parent rows, unique-index waits, a multi-row `UPDATE` without a prior ordered lock, triggers, or a second table. Keep the retry for `SQLSTATE 40P01` and a `lock_timeout`.
- **Advisory locks (`pg_advisory_xact_lock`)**: Lightweight application-scoped locks inside PostgreSQL useful for serializing singleton cron jobs or tenant-level migrations without creating dummy rows—prefer transaction-scoped (`_xact_`) over session-scoped (safe under PgBouncer transaction pooling!).
- **Distributed locks caution**: If coordinating across completely separate non-DB resources, require **monotonic fencing tokens** validated by the downstream storage service (Kleppmann's fencing-token requirement)—lease-only locks without fencing tokens fail under GC pauses and network partitions.

### Idempotency Keys and Replay-Safe Mutations
Networks guarantee at-least-once delivery at best (mobile retries, proxy timeouts, webhook redeliveries). Make every non-idempotent mutation (`POST /charges`, webhook handlers, queue consumers) replay-safe:
1. Client sends a unique `Idempotency-Key` (UUID) per logical intent (aligned with IETF `draft-ietf-httpapi-idempotency-key-header`).
2. Store `(tenant_id, idempotency_key)` with a **`UNIQUE` constraint**, a `request_hash` (SHA-256 of canonical request payload), `status` (`in_progress` | `completed`), and stored response payload inside the **same database transaction** as the domain write (or claim key up front -> execute -> persist final response). The two variants behave differently. With one transaction, a concurrent duplicate waits on the unique index until the first commits, so nobody ever reads `in_progress`; a crash rolls the claim back. With a claim committed first, duplicates see `in_progress`, but a crash leaves the key stuck: add a lease (`locked_until`) and a rule for who may take it over.
3. Behavior on replay:
   - Same key + **different** `request_hash` -> return `422 Unprocessable Content` (catches client bugs reusing keys for different charges!).
   - Same key + `in_progress` -> return `409 Conflict` (concurrent duplicate in flight).
   - Same key + `completed` -> return the exact cached response without re-executing side effects.
4. Prune expired idempotency records after a documented window (e.g., 24–72h).

**Worked Example (ordered transfer locks + idempotency key table, run on PostgreSQL 17):**

```sql
-- Idempotency ledger + ordered row locks
CREATE TABLE idempotency_keys (
  tenant_id UUID NOT NULL,
  key TEXT NOT NULL,
  request_hash BYTEA NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('in_progress', 'completed')),
  response_status INT,
  response_body JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY (tenant_id, key)
);

-- Both accounts locked in ascending ID order. Safe only if every other writer of accounts does the same.
-- SELECT id, balance_cents FROM accounts
-- WHERE id IN ($1, $2) ORDER BY id ASC FOR UPDATE;
```

**Two requests, one key, different payloads.** Claim the key as the first statement of the transaction that applies the effect:

```sql
INSERT INTO idempotency_keys (tenant_id, key, request_hash, status)
VALUES ($1, $2, $3, 'completed')
ON CONFLICT (tenant_id, key) DO NOTHING
RETURNING key;
```

| Time | Request A: pay 100, key K | Request B: pay 900, key K |
|---|---|---|
| 1 | Inserts K with hash(100): one row | |
| 2 | Applies the charge | Insert of K **waits** on A's uncommitted row |
| 3 | Stores the response, commits | Insert returns no row |
| 4 | | Reads K, finds hash(100), its own is hash(900): `422`, no charge |

If A rolls back at step 3, B's insert succeeds and B is charged, which is correct because A had no effect. If B carried the same hash, it would return A's stored response. Without the hash check, B would receive "success" for an amount that was never charged. Tested on PostgreSQL 17 with two connections, for commit and rollback.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for atomic conditional SQL and OCC `version` columns; Low–Medium for full idempotency-key middleware + retention cleanup job.
- **Performance & scalability**: Ordered `FOR UPDATE` + `lock_timeout` prevents cascading lock waits; keep idempotency tables lean with TTL partitioning or scheduled batch purges.
- **Testing strategy**: Concurrency tests firing 10 simultaneous identical `POST` requests with the same `Idempotency-Key` (assert exactly 1 ledger entry created) and reversed-order pair transfers (`A->B` and `B->A` concurrently, assert that every transfer completes and the total balance is unchanged, and count `40P01` retries separately).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Read-then-update in app code without OCC `version` or `FOR UPDATE` (classic lost-update/double-spend bug); locking rows in arbitrary user-supplied order (deadlocks under load); implementing idempotency check in Redis *outside* the DB transaction (race window between cache miss and DB commit); skipping `request_hash` comparison on reused idempotency keys; using session-level `pg_advisory_lock` behind PgBouncer transaction pooling.
- **Multi-agent guidance**: Require every payment, credit, quota-decrement, and webhook-ingestion handler authored by an agent to specify either an atomic SQL predicate, OCC `version`, or a DB-enforced `idempotency_keys` constraint.
- **Compatible approaches**: Pair with [Transactions and Isolation](./transactions-and-isolation.md) and [Authorization and Business Rules](../security/authorization-and-access-control.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Atomic conditional SQL for counters/balances + `version` OCC column on editable entities + `UNIQUE(provider, event_id)` for webhooks + `Idempotency-Key` table for mutating financial APIs.
- **Migration path**: Natural unique keys -> OCC `version` + HTTP `ETag`/`If-Match` -> DB-backed idempotency middleware -> ordered `FOR UPDATE` on high-contention hot balances.
- **Validation checklist**:
  - [ ] Every financial/inventory/quota mutation is race-safe (atomic SQL, OCC, or ordered `FOR UPDATE`).
  - [ ] Multi-row lock acquisitions sort keys deterministically and set `lock_timeout`.
  - [ ] Mutating `POST` and webhook endpoints enforce DB-backed idempotency keys with payload-hash verification.
  - [ ] Concurrency tests verify zero double-spends under parallel requests, and `40P01` is retried rather than returned to the user.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.postgresql.org/docs/current/explicit-locking.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Explicit Locking & Advisory Locks (Nov 2026) | 2026-12-21 | Row lock modes (FOR UPDATE, FOR NO KEY UPDATE, SKIP LOCKED), deadlocks, and advisory locks |
| https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/ | IETF HTTPAPI Working Group | The Idempotency-Key HTTP Header Field (Internet-Draft) | 2026-12-21 | Standardized HTTP Idempotency-Key semantics, payload mismatch 422, and in-flight 409 behavior |
| https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html | Martin Kleppmann | How to Do Distributed Locking (2016, enduring reference) | 2026-12-21 | Why lease-only distributed locks fail without monotonic fencing tokens |
