---
id: knowledge.architecture.event-driven
title: "Event-Driven Architecture (AsyncAPI 3.1 / CloudEvents) and the Saga Pattern"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [eda, event-driven, cloudevents, asyncapi, saga, choreography, orchestration, compensating-transaction, knowledge.architecture.saga]
covers: [knowledge.architecture.event-driven, knowledge.architecture.saga]
tags: [architecture, event-driven, saga, messaging, distributed-systems]
depends_on: [knowledge.architecture.cqrs, knowledge.data.concurrency]
related: [knowledge.architecture.microservices, knowledge.data.retention, knowledge.operations.monitoring]
sources: ["https://martinfowler.com/articles/201701-event-driven.html", "https://cloudevents.io/", "https://www.asyncapi.com/docs/reference/specification/latest", "https://microservices.io/patterns/data/saga.html"]
updated: 2026-12-21
---

# Event-Driven Architecture (AsyncAPI 3.1 / CloudEvents) and the Saga Pattern

## Problem, Applicability, and Counterexamples

Decouples producers from downstream reactions across bounded contexts and coordinates multi-service business transactions safely *without* brittle distributed Two-Phase Commit (2PC) locks that degrade availability and throughput.

**When to use**: Multi-consumer domain notifications (order paid -> send receipt, update analytics, trigger fulfillment), bursty asynchronous processing, and multi-step business workflows spanning separate databases or third-party APIs (payments, inventory, shipping).

**When to avoid / Counterexamples**:
- Do not replace simple synchronous request-response flows requiring immediate user confirmation (e.g., checking password validity at login) with asynchronous message brokers—EDA trades instant synchronous simplicity for eventual consistency and distributed tracing complexity.
- Do not introduce Sagas when both tables live inside the same relational database—a single local ACID transaction ([Transactions and Isolation](../data/transactions-and-isolation.md)) is orders of magnitude simpler and stronger!

## Mechanism and Worked Example

### Event-Driven Architecture: Topologies, Contracts, and Delivery Semantics
Per Martin Fowler's canonical taxonomy, never conflate distinct message types:
- **Command** (`ChargePayment`): Imperative, directed to one specific receiver, can be rejected.
- **Event Notification** (`billing.invoice.paid.v1` containing `{ invoice_id, tenant_id }`): Thin immutable fact; consumers query back if they need extra fields—minimizes schema coupling while adding callback traffic.
- **Event-Carried State Transfer (ECST)**: Carries full snapshot payload so consumers maintain local read copies without calling upstream synchronously—boosts availability at the cost of stale-copy management and larger schemas.

**Interoperable Event Contracts (verified 2026)**:
- Envelope metadata: Adopt **CloudEvents v1.0.2** (CNCF Graduated Jan 2024; `specversion: "1.0"`, `id`, `source`, `type`, `time`, `datacontenttype`, plus `traceparent` for OpenTelemetry distributed trace propagation; paired with `CloudEvents SQL v1.0.0` for filtering).
- Contract documentation: Specify channels, operations, and versioned schemas in **AsyncAPI 3.1.0** (released early 2026; Linux Foundation; supports Kafka, RabbitMQ/AMQP, MQTT, WebSockets, NATS) and diff schemas in CI to enforce **backward-compatible additive evolution** (never remove/rename/narrow fields in an active event version!).
- **Delivery invariants**: Assume **at-least-once** and potentially **out-of-order** delivery across partitions/retries. Every producer writes through a [Transactional Outbox](./cqrs-event-sourcing-and-outbox.md); every consumer enforces **idempotency** (`UNIQUE(source, event_id)`), bounded retries with exponential backoff, and a **Dead-Letter Queue (DLQ)** with alerting and replay tooling for poison-pill payloads.

### Saga Pattern: Choreography vs. Orchestration and Compensating Transactions
A **Saga** (Garcia-Molina & Salem, 1987; modernized by Chris Richardson) executes a long-lived business workflow as a sequence of local ACID transactions $T_1, T_2, \dots, T_n$. If step $T_k$ fails permanently, the saga runs explicit semantic **compensating transactions** $C_{k-1}, \dots, C_1$ in reverse order (e.g., `VoidAuthorization`, `ReleaseInventory`—because committed local transactions cannot simply "SQL ROLLBACK" once visible to other users!):
- **Transaction classification**:
  - *Compensatable transactions*: Steps before the pivot that have a well-defined semantic undo (`ReserveStock` <-> `ReleaseStock`).
  - *Pivot transaction*: The go/no-go point (`CapturePayment`); if it succeeds, the saga moves strictly forward.
  - *Retryable transactions*: Steps after the pivot guaranteed to eventually succeed via idempotent retries (`ConfirmOrder`, `DispatchShipment`).
- **Choreography vs. Orchestration Decision Matrix**:
| Criterion | Choreography (Event-Reactive) | Orchestration (Central State Machine / Temporal) |
|---|---|---|
| Step count | **2–3 simple steps** | **4+ steps**, branching, timeouts, human approvals |
| Visibility & debugging | Scattered across subscriber repos ("event pinball") | Single centralized workflow state & execution history |
| Cyclic risk | High (accidental infinite event loops) | Low (explicit directed transition graph) |
| Infrastructure | Existing broker (Kafka/SQS/NATS) | Lightweight DB state machine or workflow engine (Temporal, Step Functions) |
- **Isolation anomaly awareness (ACD without I)**: Because intermediate saga states (`status = 'PENDING_PAYMENT'`) are immediately visible to concurrent requests, enforce **semantic locks** (explicit `PENDING` / `RESERVED` status flags) so other transactions do not double-allocate or cancel in-flight records mid-saga!

**Worked Example (unexecuted CloudEvents v1.0.2 envelope + Orchestrated Saga compensation matrix):**

```json
{
  "_unexecuted_example": "CloudEvents v1.0.2 JSON event envelope with W3C traceparent",
  "specversion": "1.0",
  "id": "evt_01JFX9Q7M4K2",
  "source": "/services/billing",
  "type": "com.example.billing.order.paid.v1",
  "time": "2026-12-21T07:00:00Z",
  "datacontenttype": "application/json",
  "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
  "data": { "orderId": "ord_9182", "tenantId": "ten_04", "totalCents": 4900, "currency": "USD" }
}
```

```markdown
<!-- Unexecuted saga specification: explicit semantic lock, pivot, and idempotent compensations -->
| Step | Type | Forward Command | Compensating Command | Semantic Lock State |
|---|---|---|---|---|
| 1 | Compensatable | `CreateOrderPending` | `MarkOrderCancelled` | `order.status = 'pending'` |
| 2 | Compensatable | `ReserveInventory` | `ReleaseInventory` | `reservation.status = 'held'` |
| 3 | **Pivot** | `CapturePayment` (Idempotency-Key=`orderId`) | *(none — if fails, run C2 -> C1)* | `payment.status = 'captured'` |
| 4 | Retryable | `ConfirmOrderAndQueueFulfillment` | *(retry until success + DLQ alert)* | `order.status = 'confirmed'` |
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium for Outbox + CloudEvents + AsyncAPI contracts; High for multi-service orchestrated Sagas (requires durable state/workflow engine, distributed tracing, DLQ replay runbooks, and reconciliation jobs).
- **Performance & scalability**: Async messaging smooths traffic spikes cleanly and isolates slow downstream subscribers; monitor consumer lag, oldest-unprocessed-message age, and DLQ depth continuously ([Monitoring and Health Checks](../operations/monitoring-and-health-checks.md)).
- **Testing strategy**: Test every consumer with duplicate events (idempotency), out-of-order events, and malformed poison pills (routed to DLQ without crashing the worker loop); test Saga compensation paths explicitly by injecting failures at step 2, step 3 (pivot), and step 4!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: "Event Pinball" (choreographing 8 services through implicit events until nobody can trace an order's lifecycle); omitting W3C `traceparent` propagation (orphaned distributed traces); assuming compensating actions cannot fail (compensations MUST also be idempotent and retried until completion!); breaking downstream consumers with unversioned payload field renames; ignoring DLQ alerts until weeks of dropped events pile up; forgetting semantic `PENDING` locks allowing dirty reads of mid-saga inventory.
- **Multi-agent guidance**: Freeze AsyncAPI / CloudEvents schemas in Wave 0 before dispatching producer and consumer agents in parallel; require every new event consumer PR to include an idempotency test and DLQ policy.
- **Compatible approaches**: Pair with [CQRS, Event Sourcing, and Outbox](./cqrs-event-sourcing-and-outbox.md), [State Machines](./state-machines-and-data-oriented.md), and `knowledge.backend.queues`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Local ACID transaction inside a Modular Monolith; when external/async steps exist, use a PostgreSQL `SKIP LOCKED` Outbox + simple DB-backed 3-step orchestrator state machine before introducing Kafka or Temporal.
- **Migration path**: Single ACID DB transaction -> PostgreSQL Outbox + simple async worker -> CloudEvents + AsyncAPI contracts over managed queue/broker -> Orchestrated Sagas (DB state machine or Temporal) for complex multi-service workflows.
- **Validation checklist**:
  - [ ] Events follow CloudEvents v1.0.2 envelope with `id`, `source`, `type`, `time`, and W3C `traceparent`.
  - [ ] Event contracts are documented in AsyncAPI 3.x and evolve additively (backward-compatible).
  - [ ] Every consumer is idempotent (`UNIQUE(source, id)`) with bounded retries and a monitored DLQ.
  - [ ] Multi-step Sagas explicitly classify compensatable, pivot, and retryable steps with semantic locks.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://martinfowler.com/articles/201701-event-driven.html | Martin Fowler | What do you mean by 'Event-Driven'? (2017, enduring reference) | 2026-12-21 | Distinguishing Event Notification, Event-Carried State Transfer, Event Sourcing, and CQRS |
| https://cloudevents.io/ | CNCF CloudEvents (Graduated Jan 2024) | CloudEvents Specification v1.0.2 & CloudEvents SQL v1.0.0 | 2026-12-21 | Standardized event envelope attributes (specversion 1.0, id, source, type) and deduplication semantics |
| https://www.asyncapi.com/docs/reference/specification/latest | AsyncAPI Initiative (Linux Foundation) | AsyncAPI Specification 3.1.0 (2026) | 2026-12-21 | Protocol-agnostic contract specification for event-driven channels, operations, and message schemas |
| https://microservices.io/patterns/data/saga.html | Chris Richardson | Microservices Patterns: Saga Pattern (Manning, 2018) | 2026-12-21 | Choreography vs. orchestration sagas, compensatable/pivot/retryable steps, and semantic locks |
