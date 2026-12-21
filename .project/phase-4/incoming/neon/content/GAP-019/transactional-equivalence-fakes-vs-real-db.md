<!-- Additive fragment for GAP-019 (A149: knowledge/quality/regression-and-characterization-testing.md) -->
<!-- Target heading: ### Practical Implementation (Unexecuted Behavioral Fake vs. Brittle Mock) -->

#### Transactional-Equivalence Caveat: In-Memory Fakes vs. Real Databases

- **Realistic constraint**: A backend service persists financial orders and idempotency keys in PostgreSQL (`17.x`) using `UNIQUE` partial indexes, `FOREIGN KEY` constraints, `SELECT ... FOR UPDATE`, and multi-statement ACID transactions. The team wants fast (< 5 s) local unit tests while still guaranteeing that migrations, rollbacks, and concurrent writes behave identically in production.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Layered split — in-memory `Map` fake for pure domain unit tests + ephemeral real-engine container (Testcontainers PostgreSQL matching prod major version) for repository/contract integration tests (simplest adequate option)**: Keeps pure domain calculation tests running in milliseconds without Docker, while ensuring every SQL query, constraint, migration, and transaction boundary runs against the actual production database engine (Testcontainers Official Guides; PostgreSQL 17 Documentation).
  2. **Substituting an embedded in-memory SQL engine (H2 or SQLite `:memory:`) for PostgreSQL across all integration tests**: Avoids Docker startup overhead (~3–5 s per container), but introduces silent dialect and concurrency divergence.
- **Failure that changes the answer (four non-equivalent behaviors that in-memory fakes hide)**:
  1. **Partial-transaction rollback**: A `Map`-backed `FakeOrderRepo` that mutates `orders` and then throws while writing `outbox_events` leaves the first mutation committed in memory unless the fake manually re-implements transaction snapshots; H2/SQLite also diverge from PostgreSQL on transactional DDL and `SAVEPOINT` error-state recovery.
  2. **MVCC isolation and row-level locking**: Single-threaded in-memory fakes and SQLite's coarse write-locking cannot reproduce PostgreSQL `READ COMMITTED` lost updates, `REPEATABLE READ`/`SERIALIZABLE` `SQLSTATE 40001` serialization aborts, or `FOR UPDATE SKIP LOCKED` multi-worker contention.
  3. **Constraints, partial indexes, and dialect semantics**: Fakes and H2/SQLite routinely miss PostgreSQL `EXCLUDE USING gist`, partial `UNIQUE ... WHERE deleted_at IS NULL`, `ON CONFLICT` target inference, `JSONB` containment (`@>`), case/collation sorting, and deferred foreign keys.
  4. **Outer-transaction rollback illusion in test harnesses**: Wrapping an entire integration test inside a single database transaction that rolls back in `afterEach` hides `AFTER COMMIT` side effects, separate-connection visibility, connection-pool exhaustion, and `SERIALIZABLE` retry loops across distinct sessions.
- **Cost of changing course**:
  - Keeping domain logic pure behind a narrow repository port makes adding a Testcontainers PostgreSQL suite alongside existing unit tests additive (1–2 days, amortized with one shared container per test file and per-test schema/table truncation). Conversely, relying on H2/SQLite dialect workarounds embeds non-portable SQL compromises that require rewriting queries and tests when production concurrency bugs surface.

The following unexecuted TypeScript integration test demonstrates verifying transactional rollback atomicity and unique-constraint enforcement against a real PostgreSQL 17 container via Testcontainers (using two distinct queries/sessions rather than a mocked or `Map`-backed fake).

```typescript
import { PostgreSqlContainer } from "@testcontainers/postgresql";
import { Pool } from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";

describe("OrderRepository transactional equivalence (PostgreSQL 17)", () => {
  let container: Awaited<ReturnType<PostgreSqlContainer["start"]>>;
  let pool: Pool;

  beforeAll(async () => {
    container = await new PostgreSqlContainer("postgres:17-alpine").start();
    pool = new Pool({ connectionString: container.getConnectionUri() });
    await applySqlMigrations(pool);
  }, 60_000);

  afterAll(async () => {
    await pool.end();
    await container.stop();
  });

  it("rolls back order insert atomically when outbox constraint fails", async () => {
    await expect(
      createOrderWithOutbox(pool, { orderId: "ord-1", tenantId: "t-1", forceInvalidOutboxPayload: true })
    ).rejects.toThrow();

    const { rows } = await pool.query("SELECT id FROM orders WHERE id = $1", ["ord-1"]);
    expect(rows).toHaveLength(0);
  });
});
```

- **Observable acceptance test**: Run the same rollback and partial-unique-index test suite against (a) a naive `Map`-backed fake and (b) the Testcontainers `postgres:17-alpine` fixture. Confirm that intentionally omitting `ROLLBACK` on an error path or breaking a partial unique constraint passes erroneously on the naive fake (demonstrating its blind spot) and fails deterministically against the containerized PostgreSQL instance.
