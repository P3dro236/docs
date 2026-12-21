---
id: knowledge.backend.queues
title: "Durable Background Queues and Production Webhooks (Inbound & Outbound)"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [queues, job-queue, background-jobs, dlq, webhooks, standard-webhooks, hmac, knowledge.backend.webhooks]
covers: [knowledge.backend.queues, knowledge.backend.webhooks]
tags: [backend, queues, webhooks, async, security, reliability]
depends_on: [core.security-policy, knowledge.data.concurrency, knowledge.architecture.cqrs]
related: [knowledge.backend.resilience, knowledge.security.cors, knowledge.operations.monitoring]
sources: ["https://www.standardwebhooks.com/", "https://www.postgresql.org/docs/current/explicit-locking.html", "https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html", "https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/"]
updated: 2026-12-21
---

# Durable Background Queues and Production Webhooks (Inbound & Outbound)

## Problem, Applicability, and Counterexamples

Decouples slow, bursty, or fallible side effects (emails, PDF/media rendering, AI inference, billing sync, partner notifications) from fast user HTTP requests—and delivers signed, replay-safe event callbacks across untrusted network boundaries.

**When to use**: Any task taking > ~200–500 ms, calling flaky external vendors, needing scheduled retries, or notifying third-party customer systems of asynchronous state changes.

**When to avoid / Counterexamples**:
- **Do NOT provision a dedicated Kafka or RabbitMQ cluster** just to process 50–500 background jobs/sec when you already run PostgreSQL—a PostgreSQL `FOR UPDATE SKIP LOCKED` job queue (e.g., `River`, `Graphile Worker`, `Oban`, `pg-boss`) gives ACID atomic enqueue alongside domain writes with zero extra operational infrastructure!
- Never rely on fire-and-forget in-process promises (`void sendEmail()` after `res.json()`)—container restarts, OOMs, or serverless freeze immediately drop in-memory tasks silently.

## Mechanism and Worked Example

### Durable Background Job Queues and Worker Guarantees
| Queue Technology | Best Fit | Key Trade-off |
|---|---|---|
| **PostgreSQL `SKIP LOCKED`** (`River`, `Oban`, `Graphile Worker`, `pg-boss`) | Up to ~500–2,000 jobs/sec; transactional enqueue inside business TX | Shares primary DB IOPS; keep job payloads lean and purge completed rows |
| **Managed Cloud Queues** (AWS SQS, Cloud Tasks, Azure Service Bus) | Zero-ops scaling, per-message visibility timeout & native DLQ | No shared ACID TX with DB (pair with [Transactional Outbox](../architecture/cqrs-event-sourcing-and-outbox.md)) |
| **Valkey/Redis Queues** (`BullMQ`, `Sidekiq`, `Asynq`) | High-throughput sub-ms jobs & scheduled delays | Requires dedicated **`noeviction`** instance + AOF persistence so jobs are never evicted! |
| **Dedicated Brokers / Logs** (RabbitMQ, NATS JetStream, Kafka) | Complex routing topologies, multi-consumer event replay, tens of thousands+ msgs/sec | Higher cluster ops and monitoring overhead |

**Mandatory Worker Reliability Invariants**:
1. **At-least-once delivery -> 100% Idempotent Handlers**: A worker can finish work and crash right before ACK—the queue *will* redeliver the job after its visibility timeout expires. Guard every side effect with an idempotency key or unique constraint.
2. **Visibility timeouts & heartbeats**: Set visibility timeout > max expected execution time (or extend leases via heartbeat for long jobs) and enforce hard per-job execution timeouts so wedged workers cannot stall queues forever.
3. **Exponential backoff + Dead-Letter Queue (DLQ)**: Move permanently failing poison pills to a DLQ after `N` retries (e.g., 5–8 attempts), alert on DLQ depth > 0, and provide an audited CLI/admin replay tool once the root cause is fixed.
4. **Concurrency & fairness**: Cap worker concurrency per queue (bulkheads) and isolate slow/heavy queues (`ai-jobs`, `pdf-export`) from latency-sensitive queues (`transactional-email`, `webhook-ingest`) so bulk backfills never starve urgent tasks.

### Inbound and Outbound Webhooks (Standard Webhooks 1.0)
**Inbound Webhooks (Receiving from Stripe, GitHub, Twilio, etc.)**:
1. Capture the **exact raw request bytes** *before* JSON parsing (re-serializing parsed JSON breaks HMAC signatures!).
2. Verify the HMAC signature using **constant-time comparison** (`crypto.timingSafeEqual`) AND reject timestamps outside a tight tolerance window (e.g., `<= 5 minutes` replay protection).
3. Persist `(provider, event_id, raw_payload)` with a **`UNIQUE(provider, event_id)`** deduplication constraint, enqueue a background job atomically, and return **`200 OK` within 1–2 seconds** (processing heavy business logic synchronously triggers provider timeouts and cascading duplicate deliveries!).

**Outbound Webhooks (Delivering to Customer Endpoints)**:
1. Follow **Standard Webhooks 1.0** conventions: sign payloads with per-endpoint rotating secrets (`webhook-id`, `webhook-timestamp`, `webhook-signature` with `v1,<base64-hmac-sha256>` over `${id}.${timestamp}.${body}`), supporting dual active secrets during secret rotation!
2. **Mandatory SSRF protection (`API7:2023`)**: Customers supply arbitrary destination URLs! Allow `https://` only, resolve DNS safely, block all private/loopback/link-local/cloud-metadata CIDRs (`127.0.0.0/8`, `10.0.0.0/8`, `169.254.169.254`, `::1`), disable/re-validate redirects, and route outbound deliveries through a dedicated isolated egress proxy ([CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md)).
3. **Bounded retries & auto-disable**: Set strict short timeouts (e.g., 5–10s), retry non-2xx responses with exponential backoff + jitter over 24–72h (respecting `429 Retry-After`), expose delivery logs/manual replay to customers, and automatically pause/disable endpoints failing continuously for days with an owner alert.

**Worked Example (unexecuted Standard Webhooks inbound HMAC verify + fast-ack queue insert in TypeScript):**

```typescript
// Unexecuted example — constant-time HMAC verification + 5-min replay guard
import crypto from "node:crypto";

export function verifyStandardWebhook(
  rawBody: Buffer,
  headers: { id: string; timestampSec: string; signatureHeader: string },
  secretBytes: Buffer,
): boolean {
  const ts = Number(headers.timestampSec);
  if (!Number.isFinite(ts) || Math.abs(Date.now() / 1000 - ts) > 300) return false;

  const expected = crypto
    .createHmac("sha256", secretBytes)
    .update(`${headers.id}.${headers.timestampSec}.`)
    .update(rawBody)
    .digest();

  // Supports multiple space-delimited signatures during key rotation: "v1,<b64> v1,<b64>"
  return headers.signatureHeader.split(" ").some((part) => {
    const [ver, b64] = part.split(",", 2);
    if (ver !== "v1" || !b64) return false;
    const candidate = Buffer.from(b64, "base64");
    return candidate.length === expected.length && crypto.timingSafeEqual(expected, candidate);
  });
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for PostgreSQL `SKIP LOCKED` queues and inbound webhook verification; Medium for production multi-tenant outbound webhook dispatchers (egress SSRF proxy, secret rotation UI, delivery logs, circuit breakers).
- **Performance & scalability**: Monitor queue depth, **oldest-message age** (best leading indicator of worker starvation!), retry ratio, and DLQ counts continuously.
- **Testing strategy**: Test duplicate webhook redelivery (assert 1 domain effect), invalid/stale HMAC rejection, secret-rotation dual-signature acceptance, SSRF blocking against `127.0.0.1`/`169.254.169.254`, and worker crash-before-ACK idempotency.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Parsing JSON before HMAC signature check; using `===` string compare instead of `timingSafeEqual`; skipping timestamp replay checks; running 15-second business logic synchronously inside webhook HTTP handlers; forgetting SSRF IP validation on customer-configured outbound webhook URLs; placing background queues in an `allkeys-lru` Redis/Valkey cache instance (silent job eviction!); ignoring growing DLQs.
- **Multi-agent guidance**: Whenever an agent creates a webhook receiver, require raw-body signature verification, timestamp replay check, `UNIQUE(provider, event_id)` persistence, and async queue offload; whenever creating outbound webhooks, mandate HTTPS-only + SSRF IP blocking + Standard Webhooks signing.
- **Compatible approaches**: Pair with [Transactional Outbox](../architecture/cqrs-event-sourcing-and-outbox.md), [Resilience, Retries, and Rate Limits](./resilience-retries-and-rate-limits.md), and [PostgreSQL Engineering](../data/postgres.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: PostgreSQL `SKIP LOCKED` queue with isolated named queues + DLQ + Standard Webhooks HMAC signing + dedicated egress proxy for outbound customer webhooks (or a managed webhook dispatcher like Svix/Hookdeck when outbound webhooks are a core customer feature).
- **Migration path**: Postgres `SKIP LOCKED` queue -> managed SQS/Cloud Tasks + Outbox -> dedicated RabbitMQ/NATS/Kafka only when throughput, fan-out, or log-replay requirements exceed simpler queues.
- **Validation checklist**:
  - [ ] Every job handler is idempotent under at-least-once redelivery and bounded by execution timeout + DLQ.
  - [ ] Heavy/slow queues are isolated from latency-sensitive queues; oldest-message age and DLQ depth are alerted.
  - [ ] Inbound webhooks verify raw-body constant-time HMAC + timestamp window, deduplicate in DB, and ack `200` fast.
  - [ ] Outbound webhooks sign per Standard Webhooks 1.0, block SSRF private/metadata IPs, and auto-pause chronic failures.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.standardwebhooks.com/ | Standard Webhooks Community | Standard Webhooks Specification v1.0 | 2026-12-21 | Interoperable webhook-id/timestamp/signature headers, HMAC-SHA256 signing, and zero-downtime key rotation |
| https://www.postgresql.org/docs/current/explicit-locking.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: FOR UPDATE SKIP LOCKED (Nov 2026) | 2026-12-21 | Non-blocking transactional job queue polling inside PostgreSQL |
| https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html | OWASP Foundation | OWASP SSRF Prevention Cheat Sheet (current) | 2026-12-21 | Preventing SSRF when dispatching outbound HTTP requests to user-supplied webhook URLs |
| https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/ | David Yanacek / AWS Builders' Library | Avoiding Insurmountable Queue Backlogs | 2026-12-21 | Queue separation, oldest-message age monitoring, bounded retries, and DLQ hygiene |
