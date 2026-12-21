---
id: knowledge.quality.observability
title: "Production Observability (OpenTelemetry & W3C Trace Context) and Structured Logging"
kind: knowledge
domain: quality
status: active
version: 0.1.0
aliases: [observability, o11y, knowledge.quality.observability--opentelemetry, w3c-trace-context, structured-logging, logging, canonical-log-lines, pii-redaction, knowledge.quality.logging]
covers: [knowledge.quality.observability, knowledge.quality.logging]
tags: [quality, observability, logging, opentelemetry, debugging, security]
depends_on: [core.security-policy, knowledge.operations.monitoring]
related: [knowledge.quality.debugging, knowledge.ai.model-evaluation, knowledge.security.privacy]
sources: ["https://www.w3.org/TR/trace-context/", "https://opentelemetry.io/docs/specs/otel/logs/", "https://opentelemetry.io/blog/2026/profiles-alpha/", "https://stripe.com/blog/canonical-log-lines"]
updated: 2026-12-21
---

# Production Observability (OpenTelemetry & W3C Trace Context) and Structured Logging

## Problem, Applicability, and Counterexamples

Allows engineers to diagnose novel, never-before-seen production failures in minutes—correlating user requests cleanly across APIs, databases, queues, and AI agents without guessing in the dark, blowing up logging bills, or leaking customer secrets/PII into telemetry storage.

**When to use**: Every deployed backend service, worker, queue consumer, cron job, and distributed workflow.

**When to avoid / Counterexamples**:
- Do not confuse **"shipping 50 GB/day of unstructured `console.log` spam"** with observability—unstructured prose logs without `trace_id` correlation burn massive SaaS ingestion budgets while staying impossible to query under incident pressure!
- Never rely on high-cardinality metric labels (`user_id`, `invoice_id`) in Prometheus—put bounded dimensions in Metrics and high-cardinality diagnostic context in **Traces** and **Wide Structured Logs**!

## Mechanism and Worked Example

### Observability Architecture: Correlated Traces, Metrics, Logs, and Profiles
Monitoring tells you *that* something is broken (known-unknowns); **Observability** lets you ask arbitrary high-cardinality questions about *why* it broke (unknown-unknowns) without deploying new debug code!
Standardize on vendor-neutral **OpenTelemetry (`OTLP`)** across all four telemetry signals (status verified 2026):
| Signal | OTel Status (2026) | Question Answered | Cardinality / Retention Strategy |
|---|---|---|---|
| **Metrics** | **Stable** | *Is an SLO burning right now?* (RED/USE rates, histograms) | Strictly **bounded labels** (`route_template`, `status_class`); long retention (30d–1y) |
| **Traces** | **Stable** | *Where in the distributed request path did time/errors occur?* | High-cardinality span attributes (`tenant_id`, `order_id`, `db.system`); **tail-sample** at OTel Collector (`100%` of errors & slow p99s + `1–5%` of healthy `200 OK`s) |
| **Logs** | **Stable** | *What exact structured domain context & error happened?* | Structured JSON correlated with `trace_id` + `span_id`; 14–30d hot retention + cold S3 archive |
| **Profiles** | **Public Alpha** *(Mar 2026)* | *Which exact function/line burned CPU or heap?* | OTLP Profiles / eBPF continuous sampling linked via `trace_id`/`span_id` (evaluate in staging before critical prod dependency!) |

- **Mandatory Context Propagation (W3C Trace Context)**: Propagate standard **`traceparent`** and **`baggage`** headers across *every* boundary—HTTP calls, gRPC metadata, CloudEvents/queue envelopes (`knowledge.architecture.event-driven`), and DB SQL comments (`sqlcommenter`)—so one `trace_id` stitches browser -> API -> SQL -> worker -> AI tool call into a single flamegraph!
- **Vendor Neutrality**: Emit standard `OTLP` to an **OpenTelemetry Collector** so switching backends (Grafana LGTM stack, Honeycomb, Datadog, ClickHouse, Jaeger/Tempo) requires changing 5 lines of collector YAML instead of rewriting application instrumentation!

### Structured JSON Logging, Wide Canonical Events, and PII Redaction
1. **Structured JSON Only (`stdout`/`stderr`)**: Emit one flat, machine-parseable JSON object per log entry to `stdout` (`pino`, Go `log/slog`, Python `structlog`, Rust `tracing-subscriber`), letting the container runtime/Collector route logs cleanly without local app-level file-rotation races!
2. **Wide Canonical Log Lines (Stripe Pattern)**: Instead of scattering 18 fragmented `"Starting request"`, `"Loaded user"`, `"Checking stock"`, `"Done"` log lines per HTTP call (18x log volume + impossible to correlate!), emit **one rich canonical summary event per completed request/job** containing: `timestamp` (UTC ISO-8601), `level`, `service`, `git_sha`, `trace_id`, `span_id`, `request_id`, `method`, `route`, `status_code`, `duration_ms`, `tenant_id`, `db_queries`, `db_ms`, `cache_hit`, and structured `error: { type, code, message, stack }` on failure!
3. **Disciplined Log Levels**:
   - `ERROR`: Actionable unexpected failure needing investigation (never log routine `404` or user-typo `422` validation errors as `ERROR`—that creates alert noise!).
   - `WARN`: Recoverable anomaly (fallback triggered, retry succeeded, approaching quota/deprecation).
   - `INFO`: Canonical request/job summary and major lifecycle milestones (startup, migration applied, config loaded).
   - `DEBUG`: Local dev or temporary scoped troubleshooting only—**disabled by default in production**.
4. **Mandatory Secret & PII Redaction (Defense in Depth)**:
   - Configure logger redaction paths (`authorization`, `cookie`, `set-cookie`, `password`, `token`, `secret`, `api_key`, `credit_card`, `cpf`, `ssn`, raw emails where unnecessary) directly inside the centralized logger middleware so accidental `logger.info({ req })` dumps **never** ship credentials or regulated PII into third-party log stores!
   - Guard against **Log Injection (CRLF / forged entries)** automatically by using JSON serialization (never concatenating untrusted user strings into plain-text log lines!).

   - **Path redaction is not a PII filter.** In Pino, `*.password` matches exactly one level: not a root `password`, not `req.body.user.password`, and never a secret inside a message, URL, or stack trace. Log an allowlisted event, and keep redaction as the second layer.

**Worked Example (allowlisted canonical event with redaction as a backstop, tested with Pino 10):**

```typescript
import pino from "pino";

const SECRET_KEYS = ["password", "secret", "token", "apiKey", "cardNumber", "authorization", "cookie"];

export const logger = pino({
  level: process.env.LOG_LEVEL ?? "info",
  timestamp: pino.stdTimeFunctions.isoTime,
  redact: {
    paths: [
      ...SECRET_KEYS.flatMap((k) => [k, `*.${k}`, `*.*.${k}`, `*.*.*.${k}`]), // root plus three levels, no deeper
      'req.headers["set-cookie"]',
    ],
    censor: "[REDACTED]",
  },
  base: { service: "billing-api", git_sha: process.env.GIT_SHA ?? "dev" },
});

const EVENT_FIELDS = [
  "trace_id", "request_id", "tenant_id", "method", "route", "status", "duration_ms", "db_queries", "error_code",
] as const;
type RequestEvent = Partial<Record<(typeof EVENT_FIELDS)[number], string | number>>;

// Primary control: copies known fields only, so an unexpected object never reaches the log store.
// `route` is the template ("/v1/invoices/:id"), not the URL, which can carry tokens and identifiers.
export function logRequest(event: RequestEvent): void {
  const safe = Object.fromEntries(EVENT_FIELDS.filter((k) => k in event).map((k) => [k, event[k]]));
  logger.info(safe, "http.request");
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for `pino`/`slog`/`structlog` + OTel SDK auto-instrumentation + OTel Collector; Medium–High if sending un-sampled noisy logs/traces to per-GB commercial SaaS APMs (wide canonical events + tail-based trace sampling routinely cut observability bills by **60%–85%** while *improving* diagnostic clarity!).
- **Performance & scalability**: Asynchronous non-blocking JSON loggers (`pino`, `slog`, `tracing`) add < 0.2 ms per request; never log multi-kilobyte request/response bodies synchronously on hot paths!
- **Testing strategy**: Unit-test the logger's redaction config explicitly (pass dummy `authorization: "Bearer secret123"` and assert output contains `"[REDACTED]"` and zero occurrences of `"secret123"`!), including at the root, at each nesting depth the application produces, and inside an `Error` message, and integration-test W3C `traceparent` propagation from HTTP ingress through async outbox/queue consumers.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Logging `Authorization` headers, session cookies, passwords, or customer PII (critical security & GDPR/LGPD breach!); emitting 25 chatty `INFO` lines per HTTP request instead of 1 wide canonical event; logging expected user `400`/`404` inputs at `ERROR` level; omitting `trace_id` from logs and RFC 9457 error responses (making incident correlation agonizing!); putting `user_id` into Prometheus metric labels (OOMs monitoring!); dropping `traceparent` across background queue boundaries; leaving `LOG_LEVEL=debug` enabled in production.
- **Multi-agent guidance**: Ban bare `console.log`/`print` in production service code (enforce via ESLint/Ruff); mandate the single centralized redacting JSON logger, canonical request/job summary events, and W3C `traceparent` propagation across every HTTP/RPC/queue call.
- **Compatible approaches**: Pair with [Monitoring and Health Checks](../operations/monitoring-and-health-checks.md), [Debugging and Profiling](./debugging-and-profiling.md), and [Model Evaluation and Tracing](../ai/model-evaluation-and-tracing.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Centralized redacting JSON logger (`stdout`) emitting 1 wide canonical event per request/job + W3C `traceparent` header correlation + OpenTelemetry `OTLP` metrics & tail-sampled traces (backed by Grafana/Loki/Tempo/Prometheus or ClickHouse).
- **Migration path**: Redacting JSON wide logs + `request_id` -> add OTel auto-instrumentation & W3C `traceparent` -> deploy OTel Collector with tail sampling & health-check drop filters -> evaluate OTel eBPF Profiles as it matures past Alpha.
- **Validation checklist**:
  - [ ] All services emit structured JSON logs to `stdout` via one centralized redacting logger (zero raw `console.log`/`print`).
  - [ ] Automated test proves secrets, cookies, tokens, and restricted PII are redacted before log emission.
  - [ ] Every request/job emits a wide canonical summary log correlated with W3C `trace_id`/`span_id` across HTTP and async queues.
  - [ ] Metrics enforce bounded label cardinality; traces use Collector tail sampling (100% errors/slow, sampled healthy traffic).

> **Verification note (Stage 3C):** Pino `redact.paths` only masks the explicitly configured paths. It does **not** automatically detect secrets embedded inside free-form strings, root-level keys omitted from the list, or arbitrarily nested objects; add allowlisted serializers and automated negative tests covering those shapes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.w3.org/TR/trace-context/ | W3C Distributed Tracing Working Group | W3C Trace Context Recommendation (traceparent / tracestate) | 2026-12-21 | Standardized cross-service distributed trace correlation header format |
| https://opentelemetry.io/docs/specs/otel/logs/ | OpenTelemetry / CNCF | OpenTelemetry Logs, Metrics & Traces Specifications (Stable, current 2026) | 2026-12-21 | Unified OTLP signal correlation via trace_id, span_id, and resource attributes |
| https://opentelemetry.io/blog/2026/profiles-alpha/ | OpenTelemetry Profiling SIG | OpenTelemetry Profiles Enters Public Alpha (March 26, 2026) | 2026-12-21 | Fourth OTel telemetry signal (OTLP Profiles / eBPF profiler) status and evaluation caveat |
| https://stripe.com/blog/canonical-log-lines | Brandur Leach / Stripe Engineering | Fast and Flexible Observability with Canonical Log Lines (2019, enduring pattern) | 2026-12-21 | Emitting one structured wide summary event per request instead of scattered prose log lines |
