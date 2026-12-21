---
id: knowledge.architecture.cqrs
title: "CQRS, Event Sourcing, and the Transactional Outbox Pattern"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [cqrs, event-sourcing, projections, upcasting, transactional-outbox, outbox-pattern, dual-write, knowledge.architecture.event-sourcing, knowledge.architecture.outbox]
covers: [knowledge.architecture.cqrs, knowledge.architecture.event-sourcing, knowledge.architecture.outbox]
tags: [architecture, cqrs, event-sourcing, outbox, consistency, events]
depends_on: [knowledge.architecture.ddd, knowledge.data.transactions]
related: [knowledge.architecture.event-driven, knowledge.data.concurrency, knowledge.security.privacy]
sources: ["https://martinfowler.com/bliki/CQRS.html", "https://martinfowler.com/eaaDev/EventSourcing.html", "https://microservices.io/patterns/data/transactional-outbox.html", "https://www.postgresql.org/docs/current/explicit-locking.html"]
updated: 2026-12-21
---

# CQRS, Event Sourcing, and the Transactional Outbox Pattern

## Problem, Applicability, and Counterexamples

Separates write-side invariant enforcement from read-side query shapes, provides an immutable append-only audit/replay history when business requirements demand it, and eliminates the distributed dual-write bug whenever a database commit must reliably emit an asynchronous event.

**When to use**:
- **Logical (single-DB) CQRS**: Almost any non-trivial service where write models (strict invariants) and read screens (joined/filtered DTOs) diverge.
- **Transactional Outbox**: **Every** system that updates a database and publishes to a message broker, webhook dispatcher, or search/vector index.
- **Event Sourcing**: Strictly specialized domains where complete temporal history, replay/what-if auditing, or regulatory ledgers are core business requirements (accounting ledgers, trading/order books, collaborative version histories).

**When to avoid / Counterexamples**:
- **Never adopt full Event Sourcing + separate async read databases across a standard CRUD application**—Event Sourcing imposes permanent schema-evolution (upcasting), projection-lag UX, and GDPR/LGPD erasure complexity that rarely pays off outside ledger/audit-native bounded contexts.
- Do not confuse CQRS with Event Sourcing—you can and usually *should* use lightweight CQRS without Event Sourcing.

## Mechanism and Worked Example

### Command Query Responsibility Segregation (CQRS)
Separates **Commands** (state-mutating operations enforcing invariants and returning minimal acknowledgment/ID) from **Queries** (side-effect-free reads returning purpose-built view DTOs):
- **Level 1 — Logical Single-DB CQRS (recommended default, near-zero ops cost)**: Both sides share one PostgreSQL database. Commands invoke encapsulated domain logic/aggregates; Queries execute direct indexed SQL projections/views returning lean DTOs—zero ORM entity hydration overhead and **zero eventual consistency lag**!
- **Level 2 — Physical Read-Store CQRS**: Project writes asynchronously (via Outbox/CDC) into specialized read stores (PostgreSQL read replicas, Elasticsearch, Redis, DuckDB/ClickHouse) *only when* measured read load or specialized query shapes saturate Level 1. UIs must explicitly handle read-after-write eventual consistency (e.g., returning created entity ID/version or optimistic UI state).

### Event Sourcing, Projections, Upcasting, and Privacy
Persists every state change as an immutable past-tense **Domain Event** (`AccountOpened`, `FundsDeposited`, `FundsWithdrawn`) in an ordered per-aggregate stream (`(stream_id, stream_version)` with a `UNIQUE` constraint enforcing optimistic concurrency!).
- **State reconstruction & Snapshots**: Rehydrate current aggregate state by replaying its event stream (add periodic snapshots only for streams exceeding ~500–1,000 events).
- **Projections (Read Models)**: Idempotent event handlers subscribe to the append-only log to materialize query tables—tracking `last_processed_position` transactionally so projections can be wiped and rebuilt deterministically from event #1.
- **Schema Evolution (Upcasters)**: Immutable past events cannot be edited in place; treat event contracts as additive-only and maintain deterministic **upcaster** functions transforming `v1 -> v2` on read.
- **GDPR / LGPD Erasure Trap**: Because event logs are immutable, **never store raw PII directly inside event payloads** unless encrypted with a per-subject DEK (**crypto-shredding**, see [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md)) or stored by reference in a mutable/erasable PII vault table!

### Transactional Outbox Pattern (Eliminating Dual-Writes)
Writing to PostgreSQL and then calling `kafka.publish()` / `sqs.send()` is a **broken dual-write**: if the process crashes or the broker times out after `COMMIT`, the event is permanently lost; if published before `COMMIT` and the DB rolls back, a ghost event corrupts downstream consumers!
- **Mechanism**:
  1. Inside the **exact same ACID DB transaction** as the domain write, insert an event row into `outbox_events` (`id`, `aggregate_id`, `event_type`, `payload`, `created_at`, `published_at NULL`).
  2. A separate relay process—either a **polling publisher** using `FOR UPDATE SKIP LOCKED` (simplest!) or **log-based CDC** (Debezium)—publishes unpublished rows to the broker with **at-least-once delivery** and marks `published_at`.
  3. Downstream consumers enforce **idempotency** (`UNIQUE(event_id)` in a `processed_events` inbox table) so redelivered messages never double-apply!
  4. Partition or periodically purge published outbox rows (`published_at < NOW() - INTERVAL '7 days'`) to keep the outbox table tiny and RAM-resident.

**Worked Example (unexecuted PostgreSQL Transactional Outbox + `SKIP LOCKED` relay):**

```sql
-- Atomic domain update + outbox insert (no dual-write window)
BEGIN;
WITH updated AS (
  UPDATE orders SET status = 'paid', version = version + 1
  WHERE id = $1 AND status = 'open' AND version = $2
  RETURNING id
)
INSERT INTO outbox_events (id, aggregate_id, event_type, payload)
SELECT $3, id, 'billing.order.paid.v1', $4::jsonb
FROM updated;
-- INSERT 0 0 means the order was not open or its version changed: ROLLBACK and return a conflict.
COMMIT;

-- Relay worker (safe across multiple concurrent worker replicas):
-- SELECT id, event_type, payload FROM outbox_events
-- WHERE published_at IS NULL ORDER BY created_at ASC LIMIT 50
-- FOR UPDATE SKIP LOCKED;
-- Several relays can publish two events of one aggregate out of order. If order matters, partition relays by
-- aggregate_id, or let consumers drop events older than the aggregate version they already applied.
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for Logical Single-DB CQRS and Polling Transactional Outbox; High for Physical Read-Store CQRS; Very High for full Event Sourcing (event store, upcasters, idempotent projectors, replay tooling, crypto-shredding).
- **Performance & scalability**: Polling Outbox with a partial index (`WHERE published_at IS NULL`) sustains hundreds to thousands of events/sec with < 50–200 ms relay latency; switch to Debezium WAL CDC only when polling load or sub-10ms latency demands it.
- **Testing strategy**: Test Event Sourcing aggregates via Given-When-Then (`given(pastEvents) -> when(command) -> expect(newEvents)`); test Outbox atomicity (verify rollback leaves 0 outbox rows) and consumer idempotency (replaying the exact same `event_id` twice produces identical state).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Dual-writing DB + broker outside a transaction; using Event Sourcing just to get a compliance audit log (writing an append-only `audit_log` row in the same SQL transaction is 10x simpler!); storing unencrypted PII in immutable event streams (violates GDPR/LGPD erasure); applying full Event Sourcing globally across every module; forgetting a partial index and TTL purge on `outbox_events` (table bloats to millions of rows); omitting consumer-side idempotency (`processed_events` inbox).
- **Multi-agent guidance**: Default agents to **Logical Single-DB CQRS + Transactional Outbox** whenever async integration is required; require an explicit ADR and user approval (`core/approvals.md`) before introducing Event Sourcing.
- **Compatible approaches**: Pair with [Event-Driven Architecture and Sagas](./event-driven-and-sagas.md), [Transactions and Isolation](../data/transactions-and-isolation.md), and [Retention and Sync](../data/retention-and-sync.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Logical Single-DB CQRS (separate command handlers and lean SQL read queries) + append-only `audit_log` table + PostgreSQL `SKIP LOCKED` Transactional Outbox for reliable async events.
- **Migration path**: Unified service -> Logical CQRS -> Transactional Outbox (polling) -> Read replicas / async projections -> Debezium CDC / Event Sourcing strictly for ledger-native bounded contexts.
- **Validation checklist**:
  - [ ] Zero raw dual-writes exist between database commits and message brokers/webhooks (Outbox or CDC enforced).
  - [ ] Outbox table has a partial index on unpublished rows and an automated retention purge.
  - [ ] Every async event consumer is idempotent (`processed_events` unique constraint).
  - [ ] If Event Sourcing is used, event versioning/upcasting and PII crypto-shredding/vaulting are designed from day one.

> **Verification note (Stage 3C):** In PostgreSQL/SQLite, an optimistic-concurrency `UPDATE ... WHERE version = $expected` affecting **0 rows does not raise an error**. Gate the outbox `INSERT` on `RETURNING` (via CTE) or verify `rowcount == 1` before inserting.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://martinfowler.com/bliki/CQRS.html | Martin Fowler | CQRS (2011, enduring reference) | 2026-12-21 | Command/query separation benefits and explicit caution against applying CQRS globally |
| https://martinfowler.com/eaaDev/EventSourcing.html | Martin Fowler | Event Sourcing (2005, enduring reference) | 2026-12-21 | Append-only domain event log, state replay, snapshots, and external-interaction caveats |
| https://microservices.io/patterns/data/transactional-outbox.html | Chris Richardson | Microservices Patterns: Transactional Outbox (Manning, 2018) | 2026-12-21 | Atomic outbox table + relay/CDC solving distributed dual-write failures |
| https://www.postgresql.org/docs/current/explicit-locking.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: FOR UPDATE SKIP LOCKED (Nov 2026) | 2026-12-21 | Concurrent non-blocking worker claims for polling outbox relays |
