---
id: knowledge.data.columnar
title: "Specialist Storage Engines: Columnar (OLAP), Time-Series, Graph, and Vector Search"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [columnar, olap, duckdb, clickhouse, parquet, time-series, timescaledb, graph-db, neo4j, vector-db, pgvector, hnsw, knowledge.data.time-series, knowledge.data.graph, knowledge.data.vector]
covers: [knowledge.data.columnar, knowledge.data.time-series, knowledge.data.graph, knowledge.data.vector]
tags: [data, columnar, time-series, graph, vector, analytics, ai]
depends_on: [knowledge.data.relational, knowledge.data.postgres]
related: [knowledge.data.object-storage, knowledge.data.indexing]
sources: ["https://duckdb.org/release_calendar.html", "https://www.postgresql.org/about/news/pgvector-080-released-2952/", "https://docs.timescale.com/", "https://www.iso.org/standard/76120.html"]
updated: 2026-12-21
---

# Specialist Storage Engines: Columnar (OLAP), Time-Series, Graph, and Vector Search

## Problem, Applicability, and Counterexamples

Matches specialized access patterns—wide analytical aggregations, high-frequency sensor/metric streams, deep multi-hop relationship traversals, and high-dimensional embedding similarity—to the right engine *without* introducing unnecessary distributed infrastructure before scale actually demands it.

**When to use**: Analytical BI/dashboards scanning millions of rows, high-ingest IoT/telemetry metrics, multi-hop fraud/recommendation graphs, and hybrid semantic+lexical RAG retrieval.

**When to avoid / Counterexamples**:
- Never use a columnar OLAP store (ClickHouse, Parquet, BigQuery) for single-row OLTP `UPDATE`/`DELETE` mutations—columnar compression makes random single-row updates painfully expensive.
- Never spin up a separate Neo4j cluster or Pinecone cluster just to run a 2-hop SQL join or search 100,000 embeddings—PostgreSQL recursive CTEs and `pgvector` handle small-to-medium scale cleanly inside your existing ACID database!

## Mechanism and Worked Example

### Columnar Analytical Engines (OLAP: DuckDB 2.0 LTS, ClickHouse, Parquet)
Row stores read entire tuples off disk; **columnar engines** store each column contiguously, enabling 5x–20x compression (RLE/dictionary/delta) and SIMD vectorized scans that touch only the 3 columns named in `SELECT sum(amount) ... GROUP BY region`.
- **DuckDB 2.0.1 LTS** (`2.0.0 LTS` released Oct 21, 2026; `2.0.1 LTS` Nov 20, 2026; supported through Oct 2027): Zero-server embedded columnar SQL engine (plus v2.0 `CONNECT` server mode, `VARIANT` type, async I/O, and storage v2.0) querying local or S3 **Apache Parquet** / Iceberg files directly—optimal default for single-node analytics, ETL, and BI up to hundreds of gigabytes.
- **ClickHouse / BigQuery / Snowflake**: Choose for multi-terabyte concurrent real-time analytical dashboards and append-only clickstreams.

### Time-Series Storage (TimescaleDB, Prometheus, ClickHouse)
Time-series workloads share immutable append-only timestamps, high ingest rates, narrow time-window range scans, downsampling/rollups, and aggressive TTL expiration:
- **PostgreSQL + TimescaleDB (hypertables)**: Best default when telemetry must join cleanly with relational business metadata (devices, tenants, billing) and benefit from SQL continuous aggregates + native compression.
- **Prometheus / VictoriaMetrics**: Purpose-built for infrastructure/application operational metrics (`knowledge.operations.monitoring`), **not** high-cardinality user event logs (putting `user_id` or `request_id` into Prometheus labels explodes cardinality and OOMs servers!).
- **ClickHouse**: High-cardinality structured logs, traces, and billion-row product telemetry.

### Graph Databases vs. Relational Recursive CTEs
Evaluate hop depth and traversal shape objectively before adding a graph database (**Neo4j**, **Memgraph**, **Amazon Neptune**):
- **Stay in PostgreSQL (`WITH RECURSIVE`)** for trees, org charts, threaded comments, bill-of-materials, and fixed 1–3 hop joins—keeps ACID transactions, backups, and security policies unified.
- **Adopt a native Property Graph engine** (ISO **GQL** / Cypher, index-free adjacency) only when core product queries run variable-length 4+ hop traversals, shortest-path, centrality, or fraud-ring pattern detection across millions of dense edges where relational join fan-out degrades.

### Vector Similarity Search (pgvector vs. Dedicated Vector Engines)
Approximate Nearest Neighbor (ANN) indexes (**HNSW** = fast high-recall in-memory graph, slower build; **IVFFlat / DiskANN** = lower RAM, fast build) trade exact $O(N)$ brute-force recall for millisecond sub-linear search over embeddings (`knowledge.ai.embeddings`, `knowledge.ai.rag`).
- **Default up to ~1M–5M vectors**: **PostgreSQL + `pgvector` (0.8.x)** using `halfvec` (float16 halves index RAM!) + `HNSW` + `hnsw.iterative_scan = relaxed_order` (introduced in `pgvector 0.8.0` to solve selective `WHERE tenant_id = $1` pre/post-filter recall drops!). Keeps tenant and grant filtering, `tsvector` hybrid search, and document deletions **100% transactionally consistent** with zero sync lag.
- **Dedicated vector engine (Qdrant, Milvus, Weaviate, Elasticsearch)**: Justified only at tens of millions+ vectors, ultra-low latency high-QPS multi-shard vector workloads, or when decoupled ML teams manage independent retrieval clusters. Always enforce the tenant **and the current user or group grants** *inside* the vector query—never post-filter after top-k retrieval! A tenant filter alone still shows one user the documents of another.

**Worked Example (DuckDB Parquet analytics, unexecuted, and `pgvector 0.8` filtered HNSW search):**

```sql
-- Unexecuted example 1 — DuckDB 2.0 LTS querying partitioned Parquet directly from object storage
SELECT date_trunc('month', issued_at) AS month, currency, SUM(total_cents) AS rev_cents
FROM read_parquet('s3://analytics-bucket/invoices/year=2026/*.parquet')
GROUP BY 1, 2 ORDER BY 1 DESC;

-- Example 2 (tested on PostgreSQL 17 + pgvector 0.8.1) — iterative scan with tenant and current grants
-- doc_acl(tenant_id, doc_id, principal_id) is the grant table; $3 holds the caller's user and group IDs.
CREATE INDEX CONCURRENTLY idx_chunks_hnsw ON doc_chunks
  USING hnsw ((embedding::halfvec(1536)) halfvec_cosine_ops);

-- At query time inside transaction:
-- SET LOCAL hnsw.iterative_scan = relaxed_order;
SELECT k.id, k.content FROM doc_chunks k
WHERE k.tenant_id = $1
  AND EXISTS (
    SELECT 1 FROM doc_acl a
    WHERE a.tenant_id = k.tenant_id
      AND a.doc_id = k.doc_id
      AND a.principal_id = ANY ($3::text[])
  )
ORDER BY k.embedding::halfvec(1536) <=> $2::halfvec(1536) LIMIT 8;
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest when staying inside PostgreSQL (`pgvector`, TimescaleDB, recursive CTEs) or embedded DuckDB over Parquet; High operational/sync cost for every additional distributed database cluster added to production.
- **Performance & scalability**: Columnar Parquet + DuckDB scans tens of millions of rows in < 1 second on a single laptop/container; HNSW vector indexes require RAM proportional to `num_vectors * dimensions * bytes_per_dim` (quantizing `float32 -> halfvec/binary` cuts RAM 2x–32x—benchmark recall@k before quantizing!).
- **Testing strategy**: Measure retrieval `recall@k` on filtered tenant queries (comparing ANN vs. exact brute-force ground truth), verify high-cardinality protection on time-series metrics, and benchmark real hop depths before adopting a graph store.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Adding Pinecone/Neo4j/ClickHouse on day one for a 10,000-row MVP ("resume-driven polyglot persistence"); putting unbounded `user_id`/`session_id` tags into Prometheus metrics (cardinality OOM); running `pgvector` HNSW with selective `WHERE tenant_id = $1` without `iterative_scan` (returns fewer than `k` rows or misses relevant matches!); forgetting to delete vectors/graph nodes when a user requests GDPR/LGPD erasure; running heavy analytical `GROUP BY` scans directly against the primary OLTP database during peak traffic.
- **Multi-agent guidance**: Instruct `role.architect` and `role.data` to justify every specialist database with explicit scale thresholds (row/vector counts, QPS, latency SLO) proving PostgreSQL + DuckDB/Parquet cannot satisfy the workload cleanly.
- **Compatible approaches**: Pair with [PostgreSQL Engineering](./postgres.md), [Object Storage and Flat Files](./object-storage-and-flat-files.md), and [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: PostgreSQL 19 (OLTP + `tsvector` + `pgvector 0.8` + recursive CTEs + range partitions) + Parquet files in Object Storage queried via embedded DuckDB 2.0 LTS for analytics.
- **Migration path**: Postgres single engine -> export daily Parquet snapshots for DuckDB analytics -> add TimescaleDB / ClickHouse / Qdrant / Neo4j *only* when a specific measured workload saturates the simpler stack.
- **Validation checklist**:
  - [ ] Specialist engine adoption is backed by concrete measured workload/scale criteria (not speculation).
  - [ ] Vector queries enforce the tenant and the current grants before the `LIMIT` (`iterative_scan` enabled in `pgvector 0.8+`).
  - [ ] Time-series metric labels have strictly bounded cardinality.
  - [ ] Analytical/vector/graph replicas participate in privacy deletion and retention workflows.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://duckdb.org/release_calendar.html | DuckDB Foundation | DuckDB Release Calendar — v2.0.0 / v2.0.1 LTS (Oct–Nov 2026) | 2026-12-21 | Embedded columnar OLAP engine, LTS lifecycle, storage v2.0, VARIANT, and async I/O |
| https://www.postgresql.org/about/news/pgvector-080-released-2952/ | pgvector Maintainers / PostgreSQL | pgvector 0.8.x Documentation & Release Notes | 2026-12-21 | HNSW/IVFFlat vector indexing, halfvec quantization, and iterative_scan for filtered tenant queries |
| https://docs.timescale.com/ | Timescale | TimescaleDB Documentation (current) | 2026-12-21 | PostgreSQL hypertables, columnar compression, and continuous aggregates for time-series |
| https://www.iso.org/standard/76120.html | ISO/IEC | ISO/IEC 39075:2024 — Graph Query Language (GQL) | 2026-12-21 | International standard property-graph query language |
