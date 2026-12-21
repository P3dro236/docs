---
id: knowledge.backend.resilience
title: "Backend Resilience, Safe Retries with Jitter, and Rate Limiting (GCRA / Token Bucket)"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [resilience, timeouts, bulkhead, circuit-breaker, load-shedding, retries, jitter, rate-limits, gcra, token-bucket, knowledge.backend.retries, knowledge.backend.rate-limits]
covers: [knowledge.backend.resilience, knowledge.backend.retries, knowledge.backend.rate-limits]
tags: [backend, resilience, retries, rate-limits, reliability, security]
depends_on: [core.security-policy, knowledge.backend.rest, knowledge.data.concurrency]
related: [knowledge.ai.fallback, knowledge.operations.monitoring, knowledge.security.authentication]
sources: ["https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/", "https://sre.google/sre-book/handling-overload/", "https://datatracker.ietf.org/doc/html/rfc6585", "https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/"]
updated: 2026-12-21
---

# Backend Resilience, Safe Retries with Jitter, and Rate Limiting (GCRA / Token Bucket)

## Problem, Applicability, and Counterexamples

Prevents a single degraded third-party API, database hiccup, credential-stuffing wave, or synchronized retry storm from exhausting connection pools and cascading into a complete service meltdown.

**When to use**: Every outbound HTTP/RPC/DB client, every public-facing HTTP/GraphQL/WebSocket endpoint, and every login/OTP/AI cost-bearing route.

**When to avoid / Counterexamples**:
- **Never retry non-idempotent mutations** (`POST /charges`, `POST /orders`) without a verified server-side idempotency key ([Concurrency Control and Idempotency](../data/concurrency-locks-and-idempotency.md)).
- **Never retry permanent `4xx` errors** (`400`, `401`, `403`, `404`, `422`)—retrying invalid requests wastes quota and masks client defects.
- Do not add a heavy service mesh solely to get basic timeouts and retries—configure explicit deadlines, full-jitter retries, and bulkheads directly in your HTTP/DB client factories first!

## Mechanism and Worked Example

### Timeouts, Bulkheads, Circuit Breakers, and Load Shedding
Layer four deterministic survival controls in every service:
1. **Explicit Deadlines Everywhere**: Never rely on language/SDK default infinite timeouts! Set distinct **connect timeout** (e.g., 1–3s), **read/request timeout** (e.g., 5–15s), and **overall end-to-end deadline** propagated via `AbortSignal` / `context.Context`. Remember: an API handler whose own deadline has 800 ms left must pass `800 ms`—not a fresh 10s timeout—to downstream calls!
2. **Bulkheads (Resource Partitioning)**: Separate HTTP connection pools, DB pools, and worker queues per dependency/priority tier so a stalled payment or AI vendor saturates only its own narrow pool (e.g., max 20 sockets) while unrelated health checks and core read APIs stay fast.
3. **Circuit Breakers**: Track rolling failure/timeout ratios per downstream dependency. When errors breach threshold (e.g., > 50% over 20 requests), trip **Open** to fast-fail immediately (protecting both your threads and the struggling downstream!), then admit a small probe in **Half-Open** state after cooldown to recover cleanly.
4. **Adaptive Load Shedding & Graceful Degradation**: When inbound concurrency or queue wait crosses budget, immediately reject low-priority requests with **`503 Service Unavailable` + `Retry-After`** rather than letting every request time out simultaneously (goodput collapses to zero without load shedding!).

### Safe Retries, Exponential Backoff with Full Jitter, and Retry Budgets
Retries turn brief blips into invisible successes—or turn brownouts into total outages if engineered naively:
- **Eligibility rule**: Retry ONLY transient network/transport failures, `408`, `429` (honoring server `Retry-After`!), `502`, `503`, and `504` on **idempotent** operations (or `POST` carrying a verified `Idempotency-Key`).
- **Capped Exponential Backoff with Full Jitter** (AWS Builders' Library):
  $$\text{sleep\_ms} = \text{random}\big(0,\; \min(\text{cap\_ms},\; \text{base\_ms} \times 2^{\text{attempt}})\big)$$
  Full jitter spreads retrying clients evenly across the window, eliminating synchronized thundering-herd spikes.
- **Anti-amplification & Retry Budgets**:
  - **Retry at ONE layer only** (typically the outermost edge caller or explicit client—never let layer A retry 3x -> calling layer B retrying 3x -> calling layer C retrying 3x = **$27\times$ retry storm**!).
  - Enforce a client-side **Retry Budget** (Google SRE: cap retries at <= **10%** of total request volume) so if a downstream is genuinely down, retries automatically throttle themselves instead of doubling traffic onto a dying server!

### Rate Limiting Algorithms and HTTP RateLimit Semantics
Protect both **availability** (CPU/DB/LLM spend) and **security** (credential stuffing, OTP brute-force, scraping):
| Algorithm | State per Key | Burst Behavior | Best Fit |
|---|---|---|---|
| **GCRA (Generic Cell Rate Algorithm) / Token Bucket** *(Recommended default)* | Tiny (1 timestamp or 2 numbers) | Smooth sustained rate + explicit bounded burst allowance | General APIs, per-tenant quotas, Valkey/Redis atomic Lua limiters |
| **Sliding Window Counter** | 2 counters (current + prev window) | Smooths fixed-window boundary 2x burst spike | Simple low-memory HTTP quotas |
| **Fixed Window Counter** | 1 counter | Vulnerable to **2x burst spike** at window boundary (`:59` + `:01`) | Coarse internal guards only |
| **Concurrency Limiter** | 1 active gauge (semaphore) | Caps simultaneous in-flight heavy ops (PDF/AI/exports) | Protecting CPU/RAM/DB pools regardless of request duration |

- **Multi-dimensional keying**: Never limit *only* by client IP (corporate/university/mobile NATs put thousands of legitimate users behind one IP, while botnets rotate IPs!). Combine distinct tiers:
  - *Strict*: Login/MFA/password-reset keyed by `(normalized_account_id)` AND `(ip_subnet)`.
  - *Standard*: Authenticated APIs keyed by `(tenant_id, api_key_or_user_id)` with cost-weighted tokens for expensive endpoints (exports, search, AI).
- **Standard HTTP Rate-Limit Signaling**: Return **`429 Too Many Requests`** (RFC 6585) with **`Retry-After`** (seconds), optionally accompanied by IETF **`draft-ietf-httpapi-ratelimit-headers`** (rev `-12`, updated Nov 20, 2026) Structured Field headers **`RateLimit-Policy`** (`"default";q=100;w=60`) and **`RateLimit`** (`"default";r=0;t=18`) so well-behaved SDKs back off proactively *before* hitting 429!
- **Fail-open vs. Fail-closed on Limiter Store Outage**: If Redis/Valkey is unreachable, choose explicitly per route: **fail closed** (or fall back to conservative in-memory per-instance limit) on security/cost-critical endpoints (login, OTP, paid AI); **fail open** (with in-memory fallback + loud alert) on general low-risk read endpoints.

**Worked Example (unexecuted Full-Jitter retry + atomic Valkey/Redis GCRA Lua check):**

```typescript
// Unexecuted example — capped Full Jitter backoff honoring Retry-After
export function computeBackoffMs(attempt: number, retryAfterSec?: number, baseMs = 100, capMs = 5000): number {
  if (retryAfterSec && retryAfterSec > 0) {
    const requestedMs = retryAfterSec * 1000;
    if (requestedMs > capMs) return -1; // Signal caller to fail fast instead of retrying before server Retry-After
    return requestedMs;
  }
  const ceiling = Math.min(capMs, baseMs * 2 ** attempt);
  return Math.floor(Math.random() * ceiling);
}
```

```lua
-- Unexecuted example — Atomic GCRA rate limiter in Valkey/Redis (1 timestamp key per tenant)
-- KEYS[1]=key, ARGV[1]=now_ms, ARGV[2]=emission_interval_ms, ARGV[3]=burst_tolerance_ms
local now = tonumber(ARGV[1])
local interval = tonumber(ARGV[2])
local burst = tonumber(ARGV[3])
local tat = tonumber(redis.call("GET", KEYS[1])) or now
local allow_at = tat - burst
if now < allow_at then
  return {0, allow_at - now} -- Denied, retry_after_ms
end
local new_tat = math.max(tat, now) + interval
redis.call("PSETEX", KEYS[1], math.ceil((new_tat - now) + burst), new_tat)
return {1, 0} -- Allowed
```

**Decision: a mutating request timed out.** A timeout says nothing about whether the server applied the change.

| Situation | Action |
|---|---|
| No idempotency key, or the server ignores it | Do not retry. Read the state (`GET` by client reference), then decide. |
| Key supported, time and budget left | Retry with the **same** key and an identical body. A new key is a new charge. |
| `Retry-After` is longer than the remaining deadline | Do not wait and do not retry early. Return a pending state, or queue the work with its key. |
| Retry budget spent | Fail now. The dependency is down for everyone; more attempts prolong it. |
| Server returns `409` for the key | The first attempt is still running. Back off with the same key. |

Test it with a stub that applies the effect and then drops the response: after the retry there must be one effect.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (centralized HTTP client wrapper + Valkey/Redis atomic GCRA middleware + proxy edge limits); prevents catastrophic incidents and billing spikes at pennies/month.
- **Performance & scalability**: Atomic Lua GCRA executes in < 0.3 ms in Valkey 9.2 with 1 tiny key per active principal and zero race conditions across replicas.
- **Testing strategy**: Fault-injection tests simulating 10s upstream hangs (verify deadline aborts promptly), `429 Retry-After` honoring, circuit-breaker open/half-open recovery, non-retry of `400`/`401`, and burst + sustained rate-limit enforcement across concurrent requests.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using default infinite timeouts in HTTP/DB clients; retrying without jitter (synchronized retry storms); stacking retries at gateway + service + SDK layers ($3^3 = 27\times$ load amplification); retrying non-idempotent `POST` requests without `Idempotency-Key`; non-atomic `GET -> INCR -> EXPIRE` Redis rate limiters (race condition leaks bursts and orphans keys without TTL if crash occurs between `INCR` and `EXPIRE`—always use an atomic Lua script!); trusting unvalidated client `X-Forwarded-For` headers for IP rate limiting; ignoring concurrency limits on slow heavy endpoints.
- **Multi-agent guidance**: Require a single shared resilient HTTP client factory (`src/infra/http-client.ts`) enforcing explicit connect/read timeouts, full jitter, and retry-eligibility rules—forbid agents from sprinkling bare `fetch(url)` calls without `AbortSignal.timeout(...)`!
- **Compatible approaches**: Pair with [Concurrency Control and Idempotency](../data/concurrency-locks-and-idempotency.md), [Caching, Quotas, and Token Cost](../ai/caching-quotas-and-token-cost.md), and [Monitoring and Health Checks](../operations/monitoring-and-health-checks.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Explicit `AbortSignal.timeout(...)` on every outbound call + idempotent 2–3x full-jitter retry helper + reverse-proxy / in-memory GCRA limiter for single-node VPS, upgrading to Valkey atomic Lua GCRA when running multiple replicas.
- **Migration path**: Timeouts + single-node GCRA -> Valkey atomic GCRA + multi-dimensional login/tenant limits -> per-dependency bulkheads + circuit breakers + retry budgets + adaptive load shedding.
- **Validation checklist**:
  - [ ] Every outbound HTTP/RPC/DB call sets explicit connect and request timeouts/deadlines.
  - [ ] Retries apply strictly to transient errors on idempotent ops with Full Jitter and a retry budget (zero multi-hop retry stacking).
  - [ ] Public, auth, and cost-bearing routes enforce atomic GCRA/token-bucket rate limits returning `429` + `Retry-After`.
  - [ ] Rate-limiter fallback posture (fail-closed vs. in-memory fail-open) is explicitly configured per route sensitivity.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ | Marc Brooker / AWS Builders' Library | Timeouts, Retries, and Backoff with Jitter (enduring reference) | 2026-12-21 | Full jitter formula, retry amplification hazards, and retry budgets |
| https://sre.google/sre-book/handling-overload/ | Google SRE | Site Reliability Engineering: Handling Overload (O'Reilly, 2016) | 2026-12-21 | Load shedding, client-side throttling, criticality tiers, and 10% retry budgets |
| https://datatracker.ietf.org/doc/html/rfc6585 | IETF | RFC 6585: Additional HTTP Status Codes (429 Too Many Requests) | 2026-12-21 | Standard HTTP 429 and Retry-After rate-limiting semantics |
| https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/ | IETF HTTPAPI Working Group | RateLimit Header Fields for HTTP (draft-12, Nov 20, 2026) | 2026-12-21 | Emerging RateLimit-Policy and RateLimit (r/t/pk) Structured Field response headers |
