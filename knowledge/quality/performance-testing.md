---
id: knowledge.quality.performance
title: "Performance & Load Testing (Grafana k6): Workload Modeling, Coordinated Omission, and SLO Gates"
kind: knowledge
domain: quality
status: active
version: 0.1.0
aliases: [performance-testing, load-testing, stress-testing, soak-testing, k6, coordinated-omission]
covers: [knowledge.quality.performance]
tags: [quality, performance, load-testing, scalability, reliability]
depends_on: [core.quality-policy, knowledge.operations.monitoring]
related: [knowledge.quality.debugging, knowledge.backend.resilience, knowledge.data.indexing]
sources: ["https://grafana.com/docs/k6/latest/", "https://www.infoq.com/presentations/latency-response-time/", "https://sre.google/sre-book/service-level-objectives/"]
updated: 2026-12-21
---

# Performance & Load Testing (Grafana k6): Workload Modeling, Coordinated Omission, and SLO Gates

## Problem, Applicability, and Counterexamples

Proves that an API, database, or queue sustains expected and peak real-world traffic within latency and error SLOs *before* launch—exposing connection-pool exhaustion, memory leaks, lock contention, and autoscaling cliffs that functional tests never trigger.

**When to use**: Before major public launches, high-traffic seasonal events, database/runtime migrations, architectural refactors, and continuously on critical hot-path APIs in staging CI.

**When to avoid / Counterexamples**:
- **NEVER run unannounced load tests against production or shared third-party SaaS APIs** (causes self-inflicted DDoS, violates vendor ToS, and incurs surprise paid API/egress bills—always test against an isolated production-mirrored `staging` environment with stubbed third parties!).
- Never declare victory from an empty-database load test—querying a 50-row staging table produces fake `2ms` latency that explodes to `4,000ms` once production reaches 5 million rows!

## Mechanism and Worked Example

### Load Test Taxonomy, Arrival-Rate Modeling, and Automated SLO Regression Gates

#### 1. Six Distinct Performance Test Types (Grafana k6 Taxonomy)
| Test Type | Traffic Shape | Question Answered | Cadence |
|---|---|---|---|
| **Smoke** | 1–5 VUs, 1 min | Does the test script work and return 0 errors at minimal concurrency? | Every PR / before larger runs |
| **Average-Load** | Typical daily RPS for 10–30 min | Do p95/p99 latency, error rate, CPU, and DB pool meet SLOs under normal traffic? | Weekly / pre-release |
| **Stress** | Ramp above peak (2x–5x) | How does the system degrade under overload? Does load shedding (`503`) protect core health and recover cleanly afterward? | Pre-launch / quarterly |
| **Spike** | Sudden 10x vertical burst | Do autoscalers, PgBouncer pools, caches, and rate limiters survive flash crowds without OOM/crash loops? | Pre-event / major launch |
| **Soak / Endurance** | Moderate load for **4–24 hours** | Are there slow memory leaks, goroutine/FD leaks, DB bloat, or connection-pool leaks? | Major releases / runtime upgrades |
| **Breakpoint** | Unbounded linear ramp until failure | What exact RPS/concurrency breaks first (CPU, DB locks, RAM, or network)? | Capacity planning |

#### 2. Four Critical Scientific Load-Testing Invariants
1. **Eliminate *Coordinated Omission* (Use Open-Model Arrival Rate!)**:
   - Classic *closed-model* Virtual User (VU) loops (`request -> wait -> sleep`) slow down whenever the server stalls—hiding catastrophic multi-second tail latencies because VUs stop sending new requests while waiting!
   - Always use **open-model arrival-rate executors** (k6 `constant-arrival-rate` / `ramping-arrival-rate`) that inject new requests at a fixed target RPS regardless of server slowness, measuring **true tail latency (`p95`, `p99`, `p99.9`)** honestly!
2. **Production-Realistic Data Volume & Access Distribution**:
   - Seed staging DB with **realistic production-scale synthetic row counts** (100k–10M rows) and **Zipfian / realistic key distribution** (hitting 1 cached row `id=1` 100,000 times benchmarks your L1 cache, not your database!).
3. **Never Neglect the Load Generator Itself**:
   - Monitor the k6/load-generator machine's own CPU, RAM, and ephemeral TCP ports (`ulimit -n`, `TIME_WAIT`)—a saturated load generator produces fake slow latency numbers!
4. **Correlate Client Percentiles with Server USE/RED Telemetry**:
   - Run every load test alongside live **Prometheus/Grafana/pprof/pg_stat_statements** dashboards ([Monitoring and Health Checks](../operations/monitoring-and-health-checks.md)) so you immediately see *which* bottleneck saturated first (CPU, DB connections, lock waits, GC pauses, or disk IOPS).

**Worked Example (unexecuted Grafana k6 open-model arrival-rate load test with hard SLO thresholds):**

```javascript
// tests/perf/invoices-load.js (unexecuted example — Grafana k6 arrival-rate SLO gate)
import http from "k6/http";
import { check } from "k6";

export const options = {
  scenarios: {
    steady_api_load: {
      executor: "constant-arrival-rate", // Open model — avoids Coordinated Omission!
      rate: 200,                         // 200 requests per second
      timeUnit: "1s",
      duration: "5m",
      preAllocatedVUs: 50,
      maxVUs: 250,
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.005"],     // < 0.5% error rate
    http_req_duration: ["p(95)<250", "p(99)<600"], // Hard SLO gate (fails CI exit code!)
  },
};

export default function () {
  const res = http.get(`${__ENV.STAGING_URL}/v1/invoices?limit=25`, {
    headers: { Authorization: `Bearer ${__ENV.SYNTHETIC_TOKEN}` },
  });
  check(res, { "status is 200": (r) => r.status === 200 });
}
```

**Why the average hides the stall.** Simulation of a service that takes 100 ms and freezes once for 4 seconds in a 60-second test:

| Load model | Requests | p50 | p99 | Maximum | Slower than 1 s |
|---|---:|---:|---:|---:|---:|
| Closed: 10 users, each waits for its answer | 5,600 | 100 ms | **100 ms** | 4.1 s | 10 |
| Open: 100 requests per second, always | 6,000 | 100 ms | **3.8 s** | 4.1 s | 630 |

Both averaged about 100 requests per second. In the closed test the ten users stopped sending during the freeze, so the requests that real users would have sent are missing from the data. To make a run reproducible, record with the result: commit and image digest, instance sizes, dataset size and seed, arrival rate and duration, warm-up excluded from the statistics, request mix, and generator CPU. Repeat it three times and compare the spread before calling a 5% change real.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for open-source **Grafana k6** scripts committed in Git alongside APIs; Medium to maintain realistic-volume anonymized/synthetic staging datasets and isolated load-test infra.
- **Performance & scalability**: Catching one missing composite index, N+1 query, or undersized PgBouncer pool in staging prevents costly emergency over-provisioning and P1 launch outages.
- **Testing strategy**: Run fast 1-minute smoke/benchmark checks in CI on hot paths (tracking regression trends against baseline) and full Stress/Soak runs in staging before major releases.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Measuring only **mean/average latency** (averages hide 5-second p99 disasters completely!); using closed-model VU loops causing Coordinated Omission; testing against a 100-row empty staging DB; hitting a single cached ID repeatedly; running load tests against live production or live paid third-party Stripe/LLM endpoints; saturating the load-generator client itself; running a load test without capturing server CPU/DB/memory telemetry to diagnose *why* it slowed down.
- **Multi-agent guidance**: Keep k6 performance scripts versioned in `tests/perf/` using `constant-arrival-rate` / `ramping-arrival-rate` with explicit `thresholds` tied to service SLOs; never permit agents to point load generators at production URLs (`core/approvals.md`).
- **Compatible approaches**: Pair with [Debugging and Profiling](./debugging-and-profiling.md), [Indexing Strategies](../data/indexing.md), and [Backend Resilience](../backend/resilience-retries-and-rate-limits.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Commit 2–3 **Grafana k6** open-model scripts (`smoke`, `load`, `spike`) targeting isolated realistic-volume staging with explicit p95/p99 + error-rate `thresholds`, paired with `EXPLAIN (ANALYZE, BUFFERS)` and Prometheus dashboards.
- **Migration path**: Micro-benchmarks (`go test -bench`, `criterion`, `vitest bench`) -> k6 smoke + average-load in staging -> k6 stress/soak/breakpoint + `k6 browser` hybrid checks + continuous profiling during load runs.
- **Validation checklist**:
  - [ ] Load tests run strictly against isolated staging with realistic data volumes and stubbed third parties.
  - [ ] Scripts use open-model arrival-rate executors (`constant-arrival-rate`) avoiding Coordinated Omission.
  - [ ] Automated `thresholds` enforce p95/p99 latency and error-rate SLOs (never mean latency alone).
  - [ ] Server RED/USE metrics and DB `pg_stat_statements` are observed concurrently to pinpoint the first saturated resource.

> **Verification note (Stage 3C):** In k6, `check()` assertions alone do **not** cause a non-zero exit code; attach corresponding `thresholds` (e.g., `checks: ['rate>0.99']`) to enforce CI failure gates.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://grafana.com/docs/k6/latest/ | Grafana Labs | Grafana k6 Load & Performance Testing Documentation (current 2026) | 2026-12-21 | Open-model arrival-rate executors, smoke/load/stress/soak/spike/breakpoint taxonomy, thresholds, and OTel output |
| https://www.infoq.com/presentations/latency-response-time/ | Gil Tene (Azul Systems) | How NOT to Measure Latency — Coordinated Omission (enduring canonical reference) | 2026-12-21 | Why closed-loop VU benchmarks hide severe tail-latency stalls and why percentiles matter over averages |
| https://sre.google/sre-book/service-level-objectives/ | Google SRE | Site Reliability Engineering: Service Level Objectives (O'Reilly, 2016) | 2026-12-21 | Translating user-centric latency and availability SLOs into enforceable performance test thresholds |
