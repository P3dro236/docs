---
id: knowledge.data.caching
title: "Caching Strategies, In-Memory Data Stores, and Key-Value Engines (Valkey 9.2 / Redis)"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [caching, cache-aside, stampede, in-memory, valkey, redis, key-value, dynamodb, knowledge.data.in-memory, knowledge.data.key-value]
covers: [knowledge.data.caching, knowledge.data.in-memory, knowledge.data.key-value]
tags: [data, caching, in-memory, key-value, performance]
depends_on: [knowledge.data.relational]
related: [knowledge.data.postgres, knowledge.data.indexing, knowledge.security.secrets]
sources: ["https://valkey.io/download/", "https://redis.io/docs/latest/develop/reference/eviction/", "https://aws.amazon.com/builders-library/caching-challenges-and-strategies/"]
updated: 2026-12-21
---

# Caching Strategies, In-Memory Data Stores, and Key-Value Engines (Valkey 9.2 / Redis)

## Problem, Applicability, and Counterexamples

Slashes read latency from tens of milliseconds to sub-millisecond and shields primary databases from repetitive hot-read traffic—without introducing stale-data bugs, cache stampedes, or silent memory evictions.

**When to use**: Read-heavy hot lookups (session tokens, feature flags, compiled permissions, rate-limit counters, expensive precomputed responses) *after* primary DB queries are properly indexed.

**When to avoid / Counterexamples**:
- **Never bolt on a cache to mask an unindexed SQL query or N+1 bug**—fix the index/query first!
- Do not cache highly personalized, write-heavy, single-read data where cache hit ratio stays below ~50–70% (adds serialization + network overhead for negligible DB relief).
- Never store authoritative irreplaceable financial ledger state exclusively in a volatile RAM cache.

## Mechanism and Worked Example

### Caching Topologies, Invalidation, and Stampede Defense
- **Cache-Aside (Lazy Loading — default)**: App reads cache -> on miss, reads DB -> writes cache with bounded TTL + jitter (`ttl * (0.9 + random*0.2)` prevents synchronized expiration waves). On DB write, **update DB first, then delete (invalidate) cache key** (prefer explicit deletion over write-updating cache to avoid out-of-order concurrent write races).
- **Read-Through / Write-Through / Write-Behind**: Write-behind (buffer writes in RAM, flush asynchronously) boosts write throughput but risks data loss on node crash—use only for reconstructible counters/analytics.
- **Cache Stampede (Thundering Herd) Defense**: When a viral key expires simultaneously across 500 workers, all 500 slam the DB. Mitigate with: (1) **singleflight / request coalescing** (only 1 worker recomputes while peers await its promise), (2) **probabilistic early expiration (XFetch)** or **stale-while-revalidate**, and (3) **negative caching** (short 10–30s TTL for "not found" sentinel) to block cache-penetration attacks querying random nonexistent IDs.
- **Namespace & Versioned Keys**: Format every key deterministically with tenant and schema version (`v2:t:{tenantId}:user:{userId}`)—prevents cross-tenant leakage and allows zero-downtime cache format upgrades.

### In-Memory Data Stores (Valkey 9.2 / Redis / Process Caches)
- **Tier 1 — In-process bounded LRU cache** (`lru-cache`, Caffeine, Go `otter`): Zero network hop (nanoseconds), ideal for tiny slow-changing config/JWKS keys; beware per-replica inconsistency and strictly cap max entries/bytes to prevent heap OOM.
- **Tier 2 — Shared in-memory server (**Valkey 9.2.2** — released Dec 9, 2026 under Linux Foundation BSD license — or **Redis**)**: Sub-millisecond shared network store with rich primitives (Strings, Hashes, Sets, B+ tree Sorted Sets in Valkey 9.2, Streams, Lua atomic scripts for GCRA rate limits). Configure explicit `maxmemory` and eviction policy deliberately: **`allkeys-lru`/`allkeys-lfu`** for pure caches, vs. **`noeviction`** on a *separate* instance when storing sessions, queues, or rate-limit state (never mix evictable caches with non-evictable queues in one `maxmemory` instance!). Valkey 9.2 also adds forkless snapshots/sync and LZ4/Zstd replication compression reducing memory headroom spikes.

### Durable Key-Value Engines (DynamoDB, RocksDB, Etcd)
When workloads need durable, disk-backed, predictable single-digit millisecond $O(1)$ point lookups at massive scale (shopping carts, session vaults, IoT device state, distributed config):
- **Managed cloud KV (Amazon DynamoDB, Cloudflare KV/Workers)**: Scales horizontally transparently when access patterns are known upfront and partition keys distribute load evenly (avoid hot partitions on monolithic keys like `date=2026-12-21`).
- **Consensus KV (etcd, Consul)**: Small strongly consistent cluster metadata/leader election only (strict size/throughput limits; never for application business tables).
- **Embedded KV (RocksDB, LMDB)**: Local high-throughput storage engines underlying larger databases.

**Worked Example (tenant-scoped cache-aside with jittered TTL + singleflight coalescing in TypeScript):**

```typescript
// Tested — tenant-scoped key, TTL jitter, in-process singleflight
const inflight = new Map<string, Promise<unknown>>();

export async function cachedFetch<T>(
  cache: KvClient,
  tenantId: string,
  resourceKey: string,
  baseTtlSec: number,
  loader: () => Promise<T>,
): Promise<T> {
  const key = `v1:t:${tenantId}:${resourceKey}`;
  const hit = await cache.get(key).catch(() => null); // a cache outage is a miss, not an error
  if (hit !== null) return JSON.parse(hit) as T;

  if (!inflight.has(key)) {
    const work = loader().then(async (val) => {
      const jitteredTtl = Math.max(5, Math.round(baseTtlSec * (0.9 + Math.random() * 0.2)));
      await cache.set(key, JSON.stringify(val), { EX: jitteredTtl }).catch(() => {}); // report as a metric
      return val;
    }).finally(() => inflight.delete(key));
    inflight.set(key, work);
  }
  return inflight.get(key) as Promise<T>;
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for in-process LRU; Low–Medium for managed Valkey/Redis; High operational cost if caching is bolted haphazardly across dozens of write paths without centralized invalidation.
- **Performance & scalability**: Measure **cache hit ratio**, **eviction rate**, and **DB load under cold-cache restart**—your primary database MUST survive a cold cache warm-up (rate-limited/coalesced) without collapsing!
- **Testing strategy**: Test cache-miss fallback, post-write invalidation visibility, cross-tenant key isolation, and graceful degradation when the cache server is unreachable (fail open to DB for read caches; fail closed for security/auth revocations!).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running `KEYS *` in production Valkey/Redis (blocks single-threaded event loop—use `SCAN`); sharing one Valkey instance for both `allkeys-lru` cache and durable job queues (jobs get silently evicted!); omitting tenant ID from cache keys (catastrophic cross-tenant data leak!); caching without TTLs (unbounded memory growth); expecting the app to stay up only while cache stays warm (untested cold-start cliff).
- **Multi-agent guidance**: Never allow agents to introduce Redis/Valkey prematurely when indexed PostgreSQL meets latency budgets; if caching is approved, require explicit versioned tenant-scoped keys, TTL jitter, and cache-failure behavior.
- **Compatible approaches**: Pair with [Indexing Strategies](./indexing.md) and [Secrets, Keys, and TLS](../security/secrets-keys-and-tls.md) (TLS + ACL roles in Valkey 9.2).

## Simpler Alternatives and Migration Path

- **Minimal default**: Properly indexed PostgreSQL + HTTP `Cache-Control`/`ETag` headers at CDN/proxy + tiny bounded in-process LRU for static metadata before provisioning a separate cache server.
- **Migration path**: Indexed DB + HTTP caching -> in-process LRU -> dedicated Valkey 9.2 instance (separate cache vs. session/queue instances) -> singleflight + stale-while-revalidate.
- **Validation checklist**:
  - [ ] Primary DB query is indexed and measured before adding cache complexity.
  - [ ] All cache keys include schema version and `tenant_id` namespace.
  - [ ] Every cached entry has a bounded TTL with random jitter; stampede coalescing protects hot keys.
  - [ ] Evictable caches are isolated from non-evictable sessions/queues (`maxmemory-policy` verified).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://valkey.io/download/ | Valkey / Linux Foundation | Valkey 9.2.2 Release (Dec 9, 2026) | 2026-12-21 | Open-source BSD in-memory key-value datastore, ACL roles, B+ tree sorted sets, and forkless snapshots |
| https://redis.io/docs/latest/develop/reference/eviction/ | Redis | Redis Key Eviction Documentation (Redis 8.x docs snapshot retrieved 2026-12-21) | 2026-12-21 | maxmemory eviction modes (allkeys-lru/lfu/lrm vs. noeviction) and memory management |
| https://aws.amazon.com/builders-library/caching-challenges-and-strategies/ | AWS Builders' Library | Caching Challenges and Strategies (current) | 2026-12-21 | Cache-aside, TTL jitter, stampede mitigation, cold-cache recovery, and invalidation pitfalls |
