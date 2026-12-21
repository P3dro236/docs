---
id: knowledge.data.transactions
title: "ACID Transactions and SQL Isolation Levels (Read Committed, Snapshot/RR, Serializable)"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [transactions, acid, isolation-levels, read-committed, repeatable-read, serializable, write-skew, knowledge.data.isolation]
covers: [knowledge.data.transactions, knowledge.data.isolation]
tags: [data, transactions, isolation, acid, consistency]
depends_on: [knowledge.data.relational]
related: [knowledge.data.concurrency, knowledge.data.postgres, knowledge.data.mysql]
sources: ["https://www.postgresql.org/docs/current/transaction-iso.html", "https://dl.acm.org/doi/10.1145/223784.223785", "https://dataintensive.net/"]
updated: 2026-12-21
---

# ACID Transactions and SQL Isolation Levels (Read Committed, Snapshot/RR, Serializable)

## Problem, Applicability, and Counterexamples

Guarantees all-or-nothing multi-statement state transitions and prevents subtle race anomalies (dirty reads, non-repeatable reads, lost updates, phantom reads, and write skew) under concurrent load.

**When to use**: Every multi-step state mutation (ledger transfers, inventory reservation, order + outbox event writes, tenant onboarding) and any multi-query report requiring a consistent point-in-time view.

**When to avoid / Counterexamples**:
- **Never hold an open database transaction across external network calls** (Stripe API, LLM inference, SMTP email, webhooks)—slow third-party calls hold row locks and DB connections open until the entire pool collapses! Split into: TX 1 (reserve/mark `pending`) -> external HTTP call -> TX 2 (commit final state / reconcile).

## Mechanism and Worked Example

### ACID Transaction Boundaries and Design Rules
- **Atomicity**: Every write in the block commits together or rolls back completely (including on application crashes via WAL recovery).
- **Consistency**: Transactions transition the database strictly from one constraint-valid state to another (enforced by `CHECK`, `UNIQUE`, `FK`, `EXCLUDE`).
- **Isolation**: Concurrent transactions do not observe intermediate torn states or violate invariants according to the chosen isolation level.
- **Durability**: Once `COMMIT` returns, committed state survives process/host crash via flushed WAL logs.
- **Keep transactions tiny and deterministic**: Compute CPU work, validate inputs, and make external API calls *before* `BEGIN`; issue only bounded indexed reads/writes inside the transaction; always enforce `statement_timeout` and `idle_in_transaction_session_timeout` (e.g., 10–30s) so leaked transactions never block autovacuum or hold locks forever.

### Isolation Levels and Concurrency Anomalies
ANSI SQL-92 defined 4 levels, while Berenson et al. (1995) showed real MVCC engines exhibit subtle differences (**Lost Update** and **Write Skew**):

| Isolation Level | Prevented Anomalies | Remaining Risk | Engine Notes & Default Fit |
|---|---|---|---|
| **Read Uncommitted** | None | Dirty reads/writes | Treated as `READ COMMITTED` in PostgreSQL; **never use** for correctness-sensitive logic |
| **Read Committed** *(PG default; SQL Server w/ RCSI)* | Dirty reads, dirty writes | Non-repeatable reads, lost updates, write skew | Good general default for simple single-row updates; pair with atomic `UPDATE ... WHERE` or `SELECT ... FOR UPDATE` for read-modify-write |
| **Repeatable Read / Snapshot Isolation** *(MySQL InnoDB default)* | Dirty reads, non-repeatable reads, lost updates (PG aborts conflicting updates with `40001`) | **Write skew** (two TXs read overlapping sets and update *disjoint* rows violating a cross-row invariant, e.g., last on-call doctor going off shift) | Ideal for multi-query consistent reports/exports and single-entity optimistic transactions; must retry `SQLSTATE 40001` |
| **Serializable** *(PG SSI)* | All anomalies including **write skew** & phantoms | Serialization failure aborts (`SQLSTATE 40001` / `40P01`) requiring **mandatory application retry loops** | Use for complex cross-row financial/scheduling invariants when explicit row locking is error-prone |

**Worked Example (tested PostgreSQL `SERIALIZABLE` retry loop in TypeScript):**

```typescript
// Tested with pg on PostgreSQL 17: bounded retry for SQLSTATE 40001 / 40P01.
// The connection returns to the pool before the backoff, so waiting retries cannot exhaust it.
export async function withSerializableTx<T>(pool: PgPool, fn: (tx: PgClient) => Promise<T>): Promise<T> {
  for (let attempt = 0; attempt < 4; attempt++) {
    const client = await pool.connect();
    let broken: Error | undefined;
    try {
      await client.query("BEGIN ISOLATION LEVEL SERIALIZABLE");
      const result = await fn(client);
      await client.query("COMMIT");
      return result;
    } catch (err: any) {
      await client.query("ROLLBACK").catch((e: Error) => { broken = e; }); // unusable connection
      const retryable = err?.code === "40001" || err?.code === "40P01"; // serialization_failure / deadlock
      if (!retryable || attempt === 3) throw err;
    } finally {
      client.release(broken); // a truthy argument discards the connection instead of reusing it
    }
    await new Promise((r) => setTimeout(r, Math.floor(Math.random() * 50 * 2 ** attempt)));
  }
  throw new Error("Unreachable");
}
```

If the connection drops while `COMMIT` is in flight, the outcome is unknown: the transaction may have committed. The loop above does not retry that case, because retrying is only safe when `fn` is idempotent (for example, guarded by an idempotency key).

**One interleaving, two levels.** Rule: at least one doctor stays on call. Alice and Bob are both on call and both leave.

| Step | T1 (Alice) | T2 (Bob) | `REPEATABLE READ` | `SERIALIZABLE` |
|---|---|---|---|---|
| 1 | Counts on-call: 2 | Counts on-call: 2 | Allowed | Allowed |
| 2 | Sets Alice off | Sets Bob off | Different rows, no conflict | Allowed so far |
| 3 | Commits | Commits | **Both commit: nobody on call** | One fails with `40001` |
| 4 | | Retry counts 1 | (never happens) | Refuses to leave |

Tested on PostgreSQL 17 at both levels. For one known invariant, a narrower option is to lock what all writers share, for example `SELECT ... FROM shifts WHERE id = $1 FOR UPDATE` on the parent row: it works under `READ COMMITTED` and makes writers wait instead of retry. Locking only the row that each doctor changes would not help, because the rows differ.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for `READ COMMITTED` + atomic SQL updates; Medium for `REPEATABLE READ`/`SERIALIZABLE` because every caller MUST wrap the transaction in an idempotent retry loop (zero external side effects inside the retryable closure!).
- **Performance & scalability**: PostgreSQL SSI (`SERIALIZABLE`) does not block readers/writers with coarse locks, making it fast under low contention, while abort rate rises under hot-key contention (where explicit pessimistic `FOR UPDATE` locks serialize cleanly without wasted retries).
- **Testing strategy**: Write concurrency tests opening two real DB connections simultaneously with synchronization barriers (`Promise.all`) to prove write-skew or double-spend races are rejected.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Calling third-party HTTP/LLM APIs inside an open SQL transaction; using `SERIALIZABLE` without a `40001` retry handler (causes random user-facing 500s); assuming `REPEATABLE READ` in PostgreSQL prevents write skew (Snapshot Isolation does NOT prevent write skew!); running external side effects (sending email) inside a retryable transaction closure (causes duplicate emails on retry—use Transactional Outbox instead); forgetting `idle_in_transaction_session_timeout` (blocks PostgreSQL vacuum and causes runaway bloat).
- **Multi-agent guidance**: Reject any diff that performs `fetch()`, file I/O, or queue publish inside a `db.transaction(...)` callback.
- **Compatible approaches**: Pair with [Concurrency Control, Locks, and Idempotency](./concurrency-locks-and-idempotency.md) and [PostgreSQL Engineering](./postgres.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: `READ COMMITTED` + atomic conditional `UPDATE ... WHERE version = $1` (or `balance >= $2`) for single-row invariants; escalate to `REPEATABLE READ` for consistent snapshots or `SERIALIZABLE` (with retry wrapper) for cross-row invariants.
- **Migration path**: `READ COMMITTED` atomic SQL -> explicit `FOR UPDATE` on hot balances -> `SERIALIZABLE` retry helper on complex multi-row invariants -> Transactional Outbox for cross-service workflows.
- **Validation checklist**:
  - [ ] Zero external HTTP/RPC/email/AI calls execute inside open DB transactions.
  - [ ] `statement_timeout` and `idle_in_transaction_session_timeout` are configured in production.
  - [ ] Every `REPEATABLE READ` / `SERIALIZABLE` call site retries `40001`/`40P01` cleanly with zero non-DB side effects inside the closure.
  - [ ] Cross-row invariants are verified under concurrent two-connection integration tests.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.postgresql.org/docs/current/transaction-iso.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: Transaction Isolation (Nov 2026) | 2026-12-21 | PostgreSQL Read Committed, Repeatable Read (Snapshot), and Serializable (SSI) semantics |
| https://dl.acm.org/doi/10.1145/223784.223785 | Hal Berenson et al. | A Critique of ANSI SQL Isolation Levels, ACM SIGMOD (1995) | 2026-12-21 | Formal analysis of Snapshot Isolation, Lost Updates, and Write Skew anomalies |
| https://dataintensive.net/ | Martin Kleppmann | Designing Data-Intensive Applications, Ch. 7: Transactions (O'Reilly, 2017) | 2026-12-21 | Practical engineering guide to weak isolation traps, write skew, and SSI |
