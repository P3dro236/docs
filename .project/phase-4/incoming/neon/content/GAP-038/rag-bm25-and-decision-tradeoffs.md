<!-- Additive fragment for GAP-038 (A008: knowledge/ai/rag-and-embeddings.md) -->
<!-- Target heading: ### Embeddings, Structure-Aware Chunking, and Hybrid RRF Retrieval -->

#### Lexical Ranking Trade-Off: Native PostgreSQL `ts_rank_cd` vs. Pinned `pg_search` BM25

- **Realistic constraint**: A multi-tenant SaaS knowledge base stores 400,000 technical document chunks (changelogs, runbooks, and RFCs ranging from 80 to 4,500 tokens) in PostgreSQL alongside `pgvector 0.8.x`. Queries combine exact identifiers (`SQLSTATE 40001`, CLI flags) with multi-term natural-language symptoms, and strict `tenant_id` isolation is mandatory before any chunk enters an LLM prompt.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Native PostgreSQL `tsvector` + `ts_rank_cd` + `pgvector 0.8.x` (simplest adequate option)**: Requires zero third-party lexical extension, runs on every managed PostgreSQL provider, is preserved automatically by logical `pg_dump`, and suffices when chunk lengths are relatively uniform and exact lexical matching matters more than corpus-wide inverse document frequency (IDF) or term-frequency (TF) saturation. Label this path explicitly as cover-density full-text search rather than BM25 (PostgreSQL 17 Documentation, Section 12.3).
  2. **ParadeDB `pg_search` (pinned `0.26.0`–`0.26.1`) BM25 + `pgvector 0.8.x`**: Provides true Tantivy-backed BM25 scoring (IDF weighting, TF saturation, and field-length normalization) inside PostgreSQL ACID transactions without operating a separate Elasticsearch/OpenSearch cluster.
- **Failure that changes the answer**:
  - **Escalates from `ts_rank_cd` to `pg_search` BM25**: Verbose documents repeating boilerplate terms crowd out concise authoritative runbooks because `ts_rank_cd` lacks corpus-wide IDF weighting and BM25 TF saturation, causing measured `Recall@10` or `MRR@10` on the golden query set to fall below acceptance threshold.
  - **Blocks `pg_search` adoption**: Managed PostgreSQL disallows `shared_preload_libraries = 'pg_search'`, the table requires multiple independent search indexes (capped at one `pg_search` index per relation in `0.26.0`), or workload is dominated by high-concurrency single-term lookups where `pg_search 0.26.0` fieldnorm-in-postings storage shows latency regressions compared to multi-term disjunctions.
- **Cost of changing course**:
  - Migrating from native `tsvector` to `pg_search` keeps the table schema and RRF query contract intact, but requires loading `pg_search` in `shared_preload_libraries` (server restart), building the BM25 index, swapping the lexical CTE SQL, and replacing logical `pg_dump` backups with physical backups (`pgBackRest`) because `pg_dump` omits Tantivy BM25 index files and forces rebuild on restore.
  - Reverting from `pg_search` to native `tsvector` requires maintaining a GIN index on `fts` and swapping back the lexical CTE.

The following unexecuted SQL example defines a tenant-scoped ParadeDB `pg_search` (`0.26.0`+) BM25 index and hybrid RRF query paired with `pgvector 0.8.x`, enforcing explicit `ORDER BY` before `LIMIT` in every CTE (PostgreSQL 17 Documentation, Section 7.6) and composite `(tenant_id, id)` joins. Note that `key_field` is deprecated as a no-op starting in `pg_search 0.26.0`; verify syntax against the exact installed minor version.

```sql
CREATE INDEX IF NOT EXISTS doc_chunks_bm25_idx
  ON doc_chunks
  USING bm25 (id, tenant_id, content);

SET LOCAL hnsw.iterative_scan = relaxed_order;

WITH lexical_top AS (
  SELECT id, tenant_id, pdb.score(id) AS bm25_score
  FROM doc_chunks
  WHERE tenant_id = $2
    AND content ||| $1
  ORDER BY bm25_score DESC, id ASC
  LIMIT 30
),
lexical AS (
  SELECT id, tenant_id,
         ROW_NUMBER() OVER (ORDER BY bm25_score DESC, id ASC) AS r_lex
  FROM lexical_top
),
semantic_top AS (
  SELECT id, tenant_id,
         embedding::halfvec(1536) <=> $3::halfvec(1536) AS vec_dist
  FROM doc_chunks
  WHERE tenant_id = $2
  ORDER BY vec_dist ASC, id ASC
  LIMIT 30
),
semantic AS (
  SELECT id, tenant_id,
         ROW_NUMBER() OVER (ORDER BY vec_dist ASC, id ASC) AS r_sem
  FROM semantic_top
)
SELECT c.tenant_id, c.id, c.doc_id, c.section_breadcrumb, c.content,
       COALESCE(1.0 / (60 + l.r_lex), 0) + COALESCE(1.0 / (60 + s.r_sem), 0) AS rrf_score
FROM lexical l
FULL OUTER JOIN semantic s
  ON l.tenant_id = s.tenant_id AND l.id = s.id
JOIN doc_chunks c
  ON c.tenant_id = COALESCE(l.tenant_id, s.tenant_id)
 AND c.id = COALESCE(l.id, s.id)
WHERE c.tenant_id = $2
ORDER BY rrf_score DESC, c.id ASC
LIMIT 8;
```

- **Observable acceptance test (including mandatory negative controls)**:
  1. **Negative control — deterministic Top-K ordering**: On a synthetic fixture of 100 matching rows inserted in reverse relevance order, run `EXPLAIN (COSTS OFF)` on the lexical CTE and verify an explicit sort or index-order scan matching `ORDER BY ... DESC, id ASC` executes before `LIMIT 30`. Confirm removing `ORDER BY` before `LIMIT` fails the test by returning lower-ranked rows ahead of the highest-scoring row.
  2. **Negative control — composite tenant boundary**: Seed two synthetic tenants (`tenant_a`, `tenant_b`) with colliding local chunk IDs; query as `tenant_a` and assert zero rows from `tenant_b` appear in lexical, semantic, or final fused output.
  3. **Comparative relevance on identical corpus**: Evaluate native `ts_rank_cd` and pinned `pg_search 0.26.x` BM25 on the same synthetic corpus containing a concise 120-token runbook and a 3,000-token log repeating one query term 40 times; record `Recall@10`, `MRR@10`, and p95 latency for both single-term and multi-term queries before adopting `pg_search`.
