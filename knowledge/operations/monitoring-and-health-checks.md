---
id: knowledge.operations.monitoring
title: "Production Monitoring (RED/USE, SLOs, OpenTelemetry, Prometheus 3.x) and Health Checks"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [monitoring, alerting, slo, prometheus, opentelemetry, health-checks, liveness, readiness, knowledge.operations.health-checks]
covers: [knowledge.operations.monitoring, knowledge.operations.health-checks]
tags: [operations, monitoring, health-checks, observability, reliability]
depends_on: [core.quality-policy]
related: [knowledge.operations.rollback, knowledge.operations.kubernetes, knowledge.security.backups]
sources: ["https://sre.google/workbook/alerting-on-slos/", "https://opentelemetry.io/blog/2026/", "https://prometheus.io/docs/prometheus/latest/feature_flags/", "https://www.brendangregg.com/usemethod.html"]
updated: 2026-12-21
---

# Production Monitoring (RED/USE, SLOs, OpenTelemetry, Prometheus 3.x) and Health Checks

## Problem, Applicability, and Counterexamples

Detects user-facing degradation before customers report it, distinguishes actionable incidents from noisy false alarms, and gives load balancers/orchestrators accurate signals about when an instance can safely receive traffic.

**When to use**: Every deployed service, background worker, database, reverse proxy, and cron job running in staging or production.

**When to avoid / Counterexamples**:
- Never alert on-call engineers on raw CPU spikes (`CPU > 80%`) when latency and error rates are healthy—symptom-based alerts tied to user-visible SLOs prevent alert fatigue and burnout.
- Never wire external third-party API health (Stripe, OpenAI, SMTP) into a container's `/livez` liveness endpoint—a third-party hiccup will trigger cascading container restarts across your entire fleet!

## Mechanism and Worked Example

### Monitoring Signals, SLO Burn Alerts, and OpenTelemetry/Prometheus 3.x
Monitor every service through two complementary frameworks:
- **RED Method** (request-driven services): **R**ate (req/sec), **E**rrors (5xx / failed jobs), **D**uration (p50/p95/p99 histograms—never rely on averages, which hide tail-latency disasters!).
- **USE Method** (infrastructure resources — CPU, RAM, disk IOPS, DB connection pool, queue depth): **U**tilization, **S**aturation (queue length/wait time), **E**rrors.
- **Alert on SLO Error-Budget Burn, Not Causes**: Define explicit user-centric SLIs (e.g., `99.9%` of non-4xx API requests complete in `< 300ms` over 30 days) and trigger pages using **multi-window, multi-burn-rate alerts** (Google SRE Workbook: fast-burn page when burning 2% of 30-day budget in 1h; slow-burn ticket when burning 5% in 6h). Also alert on **dead-man / missing telemetry** (an empty dashboard caused by a broken exporter or stalled cron looks identical to "0 errors" unless monitored!).
- **Modern OpenTelemetry + Prometheus 3.x stack (verified Dec 2026)**:
  - Emit vendor-neutral traces, metrics, and structured logs via **OpenTelemetry** (`OTLP` + `opentelemetry-collector-contrib v1.6.0+` where the Transform Processor reached v1 stable Dec 2026; JS SDK 3.0 released Nov 2026; signed auto-instrumentation Linux packages available Dec 2026).
  - Store/scrape operational metrics with **Prometheus 3.x** (`v3.15+`, Sept 2026: **native histograms stable**, **UTF-8 metric/label names default**, stable `--agent` scrape-and-forward mode, and native `--web.enable-otlp-receiver` ingestion).
  - **Strict cardinality rule**: Never put unbounded identifiers (`user_id`, `tenant_id`, `request_id`, raw URL paths with IDs) into metric labels—keep metric label cardinality bounded (`route_template="/v1/invoices/:id"`) and put high-cardinality IDs in structured logs and distributed traces!

### Health Checks: Liveness, Readiness, Startup, and Synthetic Probes
Expose distinct endpoints with explicit responsibilities:
| Endpoint | Question Answered | Dependencies Checked | Failure Action |
|---|---|---|---|
| **`GET /livez`** (Liveness) | Is the process alive and event loop / deadlock-free? | **Process internals ONLY** (zero DB/network calls!) | Orchestrator restarts the container |
| **`GET /readyz`** (Readiness) | Can this instance serve live traffic right now? | Critical local/core readiness (pool warm, migrations applied, primary DB reachable with short 500ms timeout, not draining `SIGTERM`) | Load balancer removes instance from rotation (no restart!) |
| **`GET /startupz`** (Startup) | Has slow initial bootstrap finished? | One-time boot/cache/model load | Suppresses liveness/readiness until ready or timeout |
| **External Synthetic Probe** | Can real users reach our site over public DNS + TLS? | External uptime check (Uptime Kuma, Better Stack, Blackbox Exporter) hitting public HTTPS endpoint + TLS cert expiry monitor (`< 14 days` warn!) | Pages on-call even if internal cluster network/DNS/TLS is dead |

**Worked Example (tested `/livez`, `/readyz`, and graceful `SIGTERM` drain in TypeScript):**

```typescript
// Tested with Express 5: distinct liveness and readiness, then drain, close, and a hard deadline.
const LB_DRAIN_MS = 5_000;  // at least one readiness period x failure threshold
const DEADLINE_MS = 20_000; // must end before the orchestrator sends SIGKILL (Kubernetes default 30s, Docker 10s)
let isShuttingDown = false;

app.get("/livez", (_req, res) => {
  res.status(200).json({ status: "alive" }); // Zero external I/O — prevents restart cascades
});

app.get("/readyz", async (_req, res) => {
  if (isShuttingDown) return res.status(503).json({ status: "draining" });
  try {
    await db.queryWithTimeout("SELECT 1", 500);
    return res.status(200).json({ status: "ready" });
  } catch {
    return res.status(503).json({ status: "db_unreachable" });
  }
});

const server = app.listen(3000);

process.once("SIGTERM", async () => {
  isShuttingDown = true; // /readyz fails from now on; requests are still served
  setTimeout(() => process.exit(1), DEADLINE_MS).unref();
  await new Promise((r) => setTimeout(r, LB_DRAIN_MS)); // let the load balancer stop routing here
  setInterval(() => server.closeIdleConnections(), 250).unref(); // keep-alive sockets that turn idle after close()
  server.close(async () => { // stops accepting and waits for active requests
    await db.end();
    process.exit(0);
  });
});
```

Flipping readiness alone is not a graceful shutdown: a `SIGTERM` listener removes Node's default exit, so without `server.close()` the process keeps running until `SIGKILL` cuts active requests. WebSocket and server-sent event connections never finish by themselves; close them explicitly. Queue workers need the same sequence: stop taking jobs, finish or return the current one, then exit.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for Prometheus 3.x + Grafana + Uptime Kuma / Blackbox Exporter + structured JSON logs; High if sending unfiltered debug traces/logs to commercial per-GB SaaS APMs (tail-sample traces and drop noisy healthcheck spans at the OTel Collector!).
- **Performance & scalability**: Keep `/readyz` checks lightweight (< 5–20 ms) and cached briefly (e.g., 1–2s) so 50 load balancer nodes polling every 5s cannot flood the database with health-check queries.
- **Testing strategy**: Integration-test `/livez` (200 even if DB is stopped), `/readyz` (503 when DB is unreachable or `SIGTERM` received), and test alert routing end-to-end quarterly.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting `SELECT 1` or third-party Stripe checks inside `/livez` (restarts healthy app pods during transient DB/vendor blips); checking only internal health without an external HTTPS/DNS/TLS-expiry monitor (miss expired certs and DNS failures!); unbounded metric label cardinality (`user_id` -> Prometheus OOM); exposing unauthenticated `/metrics` or detailed dependency version errors on public internet routes (bind `/metrics` to internal port/network only!).
- **Multi-agent guidance**: Every new backend service authored by an agent must expose separate `/livez` and `/readyz` endpoints, handle `SIGTERM` (fail readiness, drain, close, exit before the deadline), and avoid high-cardinality metric labels.
- **Compatible approaches**: Pair with [Rollback and Deployment Safety](./rollback-and-deployment-safety.md), [Backups, DR, and Incident Response](../security/backups-dr-and-incident-response.md), and `knowledge.quality.observability` / `knowledge.quality.logging`.

## Simpler Alternatives and Migration Path

- **Minimal default (personal / small prod)**: Separate `/livez` + `/readyz` + structured JSON logs + external uptime & TLS-expiry monitor (Uptime Kuma / Healthchecks.io) + disk/RAM/backup alerts.
- **Migration path**: Uptime + structured logs -> Prometheus 3.x + Grafana + Alertmanager SLO burn alerts -> OpenTelemetry Collector unifying traces, metrics, and correlated logs across services.
- **Validation checklist**:
  - [ ] `/livez` checks zero external dependencies; `/readyz` checks critical local readiness and flips `503` on `SIGTERM`.
  - [ ] External synthetic HTTPS probe monitors uptime and TLS certificate expiry (`< 14 days` alert).
  - [ ] Metric labels have bounded cardinality; `/metrics` is never exposed unauthenticated on public internet.
  - [ ] Alerts trigger on user-visible SLO error/latency burn, disk saturation, and missing backup/cron heartbeats.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://sre.google/workbook/alerting-on-slos/ | Google SRE | The Site Reliability Workbook: Alerting on SLOs (O'Reilly, 2018) | 2026-12-21 | Multi-window, multi-burn-rate error budget alerting replacing noisy threshold pages |
| https://opentelemetry.io/blog/2026/ | OpenTelemetry / CNCF | OpenTelemetry 2026 Releases (Collector Contrib v1.6.0, JS SDK 3.0, Linux Packages) | 2026-12-21 | Vendor-neutral OTLP traces/metrics/logs, stable Transform processor, and missing-telemetry monitoring |
| https://prometheus.io/docs/prometheus/latest/feature_flags/ | Prometheus / CNCF | Prometheus 3.x Documentation (v3.15+, Sept 2026) | 2026-12-21 | Stable native histograms, UTF-8 naming, Agent mode, and native OTLP metric receiver |
| https://www.brendangregg.com/usemethod.html | Brendan Gregg | The USE Method (enduring systems performance methodology) | 2026-12-21 | Utilization, Saturation, and Errors checklist for infrastructure resources |
