---
id: knowledge.ai.rag
title: "Retrieval-Augmented Generation (RAG), Embeddings, Chunking, and Hybrid Search"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [rag, retrieval-augmented-generation, embeddings, chunking, hybrid-search, reranking, rrf, knowledge.ai.embeddings]
covers: [knowledge.ai.rag, knowledge.ai.embeddings]
tags: [ai, rag, embeddings, retrieval, search]
depends_on: [core.security-policy, knowledge.ai.prompting, knowledge.data.columnar]
related: [knowledge.ai.model-evaluation, knowledge.ai.fine-tuning, knowledge.data.postgres]
sources: ["https://arxiv.org/abs/2005.11401", "https://www.anthropic.com/news/contextual-retrieval", "https://www.postgresql.org/about/news/pgvector-080-released-2952/", "https://github.com/pgvector/pgvector#iterative-index-scans", "https://www.postgresql.org/docs/17/textsearch-controls.html", "https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf"]
updated: 2026-12-21
---

# Retrieval-Augmented Generation (RAG), Embeddings, Chunking, and Hybrid Search

## Problem, Applicability, and Counterexamples

Grounds language model answers in private, rapidly changing, or verifiable domain corpora with inline citations—eliminating stale-weight hallucinations without retraining models whenever documents change.

**When to use**: Documentation/codebase Q&A, customer support grounded in live policies/tickets, internal knowledge bases, and auditable research workflows exceeding a single cached prompt window.

**When to avoid / Counterexamples**:
- **Do NOT build a vector RAG pipeline when the entire authoritative corpus is <= 30k–100k tokens** and fits cleanly inside a prefix-cached long-context prompt (direct cached context achieves higher recall and zero chunking/sync infrastructure!).
- Do not rely on pure dense vector similarity alone for technical/enterprise corpora heavy in exact identifiers (error codes `SQLSTATE 40001`, SKU numbers, API symbol names, version strings)—dense embeddings routinely miss exact lexical matches.

## Mechanism and Worked Example

### Production RAG Pipeline, Grounding, and ACL Isolation
Split RAG into two decoupled, independently measurable pipelines:
1. **Ingestion Pipeline**: Parse source cleanly (preserve Markdown headings, tables, and code blocks) -> attach rich metadata (`doc_id`, `tenant_id`, `source_url`, `updated_at`, `section_breadcrumb`) -> structure-aware chunking + contextual header -> compute lexical (`tsvector`, or BM25 where an engine provides it) + dense embedding indexes -> handle **incremental updates and hard deletions** deterministically so stale or erased documents vanish immediately.
2. **Query Pipeline**:
   - **Mandatory pre-filter ACL security invariant**: Enforce `tenant_id` and **current** user/group grants **inside every candidate query, before its `LIMIT`**—never retrieve globally and ask the prompt to "ignore unauthorized docs" (OWASP `LLM02` Sensitive Information Disclosure)!
   - **Hybrid Retrieval + Reranking**: Combine **lexical search** (`ts_rank_cd` or BM25) + **dense vector search** via **Reciprocal Rank Fusion (RRF)** (`score = sum(1 / (60 + rank_i))`), fetch top 20–50 candidates, then optionally score with a **cross-encoder reranker** to pass only the crisp top 5–8 chunks into generation.
   - **Grounded Generation**: Require inline citation tags referencing supplied `doc_id`s and explicit **"insufficient evidence in provided sources"** abstention when retrieval returns no supporting passages.

### Embeddings, Structure-Aware Chunking, and Hybrid RRF Retrieval
- **Chunking**: Never split naively by raw character counts that slice Markdown tables, SQL queries, or paragraphs mid-sentence. Split along document structure (headings -> paragraphs -> bounded token target ~300–800 tokens with modest overlap) and **prepend a concise contextual breadcrumb** (document title + section heading + optional short LLM contextual summary—Anthropic *Contextual Retrieval* demonstrated ~49% fewer failed retrievals with contextual embeddings + BM25, rising to ~67% with reranking).
- **Embedding lifecycle invariant**: Embedding vector spaces are **incompatible across models and dimensions**. Always store `(embedding_model_id, dimensions, chunker_version)` alongside vectors; upgrading an embedding model requires a background shadow re-index before switching queries (expand-contract!).
- **Storage default**: Up to ~1M–5M chunks, run hybrid `tsvector` + `pgvector 0.8+` (`halfvec` + `HNSW` + `hnsw.iterative_scan = relaxed_order`) directly inside **PostgreSQL** ([Specialist Storage Engines](../data/analytical-time-series-graph-and-vector.md)) so ACL filtering, transactions, and GDPR/LGPD deletions stay 100% atomic!

**Worked example: native PostgreSQL full-text search + `pgvector` with RRF.** Tested on PostgreSQL 17.8 with pgvector 0.8.1 on synthetic data. Assumed schema: `doc_chunks` has primary key `(tenant_id, id)` and an HNSW expression index on `(embedding::halfvec(1536)) halfvec_cosine_ops`. `doc_acl(tenant_id, doc_id, principal_id)` is the only grant table; its primary key covers all three columns.

Parameters: `$1` query text, `$2` tenant, `$3` query vector, `$4` the caller's user and group IDs. Resolve `$2` and `$4` from the authenticated session on the server. Never accept them from the client or from model output.

```sql
BEGIN;
SET LOCAL hnsw.iterative_scan = relaxed_order;

WITH lexical_top AS (
  SELECT k.tenant_id, k.id,
         ts_rank_cd(k.fts, websearch_to_tsquery('english', $1)) AS fts_score
  FROM doc_chunks k
  WHERE k.tenant_id = $2
    AND EXISTS (
      SELECT 1 FROM doc_acl a
      WHERE a.tenant_id = k.tenant_id
        AND a.doc_id = k.doc_id
        AND a.principal_id = ANY ($4::text[])
    )
    AND k.fts @@ websearch_to_tsquery('english', $1)
  ORDER BY fts_score DESC, k.id
  LIMIT 30
),
lexical AS (
  SELECT tenant_id, id,
         ROW_NUMBER() OVER (ORDER BY fts_score DESC, id) AS r_lex
  FROM lexical_top
),
semantic_top AS MATERIALIZED (
  SELECT k.tenant_id, k.id,
         k.embedding::halfvec(1536) <=> $3::halfvec(1536) AS vec_dist
  FROM doc_chunks k
  WHERE k.tenant_id = $2
    AND EXISTS (
      SELECT 1 FROM doc_acl a
      WHERE a.tenant_id = k.tenant_id
        AND a.doc_id = k.doc_id
        AND a.principal_id = ANY ($4::text[])
    )
  ORDER BY k.embedding::halfvec(1536) <=> $3::halfvec(1536)
  LIMIT 30
),
semantic AS (
  SELECT tenant_id, id,
         ROW_NUMBER() OVER (ORDER BY vec_dist + 0, id) AS r_sem
  FROM semantic_top
),
fused AS (
  SELECT tenant_id, id,
         COALESCE(1.0 / (60 + l.r_lex), 0) + COALESCE(1.0 / (60 + s.r_sem), 0) AS rrf_score
  FROM lexical l
  FULL OUTER JOIN semantic s USING (tenant_id, id)
)
SELECT c.tenant_id, c.id, c.doc_id, c.section_breadcrumb, c.content, f.rrf_score
FROM fused f
JOIN doc_chunks c ON c.tenant_id = f.tenant_id AND c.id = f.id
WHERE c.tenant_id = $2
  AND EXISTS (
    SELECT 1 FROM doc_acl a
    WHERE a.tenant_id = c.tenant_id
      AND a.doc_id = c.doc_id
      AND a.principal_id = ANY ($4::text[])
  )
ORDER BY f.rrf_score DESC, c.id
LIMIT 8;
COMMIT;
```

Why each part is there:

- **Current grants are checked before each `LIMIT`.** If a candidate query trusted a copied permission list, revoked chunks could fill all 30 places. The final check would hide them, but the chunks that the caller may read would already be lost. `EXISTS` also returns a chunk once when a user grant and a group grant both match.
- **The final read checks again.** All parts of one statement see the same snapshot, so today this repeats the candidate checks. It is a second barrier if someone later edits a candidate query or fetches the content in a separate statement.
- **Composite keys go through fusion.** Joining on `id` alone returns another tenant's row whenever IDs repeat across tenants.
- **The vector query orders by distance only.** With `id` added to that `ORDER BY`, PostgreSQL either sorts every matching row or places an incremental sort above the index scan that trusts an order `relaxed_order` does not guarantee. The tie-break belongs in the outer `ROW_NUMBER`. It makes ranks repeatable within the 30 candidates, but does not decide which tied rows enter them.
- **`vec_dist + 0` forces a real sort.** `relaxed_order` can return rows slightly out of order, and PostgreSQL 17 would otherwise trust the CTE's declared order ([pgvector, iterative index scans](https://github.com/pgvector/pgvector#iterative-index-scans)).
- **HNSW is approximate.** An iterative scan stops at `hnsw.max_scan_tuples` (default 20,000), so a small tenant in a large shared index can get fewer rows than it is entitled to. In a 40,000-row synthetic test with grants read from `doc_acl`, HNSW found 84% of the true top 30 for the largest tenant (median 2.5 ms instead of 20 ms). For a tenant with 21 visible rows, a forced HNSW scan found 44% and took 58 ms; the exact scan took 1 ms, and the planner chose it. Measure recall per tenant size, and check with `EXPLAIN` which path small tenants get. Use partitions or partial indexes when large tenants need separate indexes.

Add row-level security on both tables as a second barrier when the application role is not the table owner. It does not replace the explicit predicates, which keep the intent visible and testable.

**Copying grants into the chunk row.** A `principals text[]` column on `doc_chunks` can be an extra filter if measurements show that `EXISTS` is too slow. Add it next to the `EXISTS`, never instead of it. The copy then has one failure mode left: a new grant stays invisible until the array is updated. Update the array in the transaction that changes `doc_acl`, or publish the maximum delay and monitor it.

**Access tests to keep in CI**: more than 30 higher-ranked chunks whose grant was revoked; repeated chunk IDs in two tenants; two principals in one tenant; user and group grants on one document; a new grant; and a caller without grants. Check both candidate sets and the returned `content`, not only the final IDs. Remove one check at a time and confirm that a test fails. Use exact search for these tests, so that a missing row is an authorization defect and not an approximation.

#### When native ranking is not enough

**First check which words must match.** `websearch_to_tsquery` requires every word. Exact identifiers want that, but a long question then often matches no chunk, and the hybrid query silently becomes vector-only. On the sections of this library (1,311 chunks, PostgreSQL 17.11, `pg_search` 0.26.1), with labels derived from article titles and topic names:

| Lexical query | 162 long titles: hit@10 / MRR@10 | 382 short topic names: hit@10 / MRR@10 |
|---|---:|---:|
| `ts_rank_cd`, all words | 0.05 / 0.05 | 0.95 / 0.77 |
| `ts_rank_cd`, any word | 1.00 / 0.88 | 0.94 / 0.72 |
| BM25, all words | 0.08 / 0.08 | 0.95 / 0.73 |
| BM25, any word | 1.00 / 0.92 | 0.95 / 0.73 |

Here the matching rule mattered far more than the engine. Log how often the lexical branch returns nothing. If that is common, run a second query with the words joined by `|` when the first returns too few rows. These labels were not judged by people, so repeat the comparison on your own questions.

`ts_rank_cd` is cover-density ranking. It has no corpus-wide term rarity (IDF) and no BM25 term-frequency saturation, so long documents that repeat a common term can outrank a short authoritative one. Start with it anyway: it needs no extra extension and works on managed PostgreSQL. Move to a BM25 engine only when `Recall@k` or `MRR` on your golden queries misses its target because of ranking.

| Option | Choose it when | Cost of switching |
|---|---|---|
| Native `tsvector` + `ts_rank_cd` | Exact identifiers dominate and measured recall is adequate | None. Keep a GIN index on `fts` |
| BM25 extension such as ParadeDB `pg_search` | Ranking quality is the measured problem and your provider allows the extension | New index and new lexical CTE. Fusion and authorization stay the same. Pin the version and test its syntax, because the index access method and operators have changed between releases |
| Separate search engine | Search needs its own scaling or features | Sync pipeline, deletion lag, and a second place to enforce ACLs |

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium using PostgreSQL `tsvector` + `pgvector`; High when maintaining separate synced vector clusters, OCR pipelines for messy PDFs, and continuous incremental re-indexing.
- **Performance & scalability**: Hybrid retrieval in Postgres executes in 15–60 ms; cross-encoder reranking adds ~50–150 ms while frequently letting you send half as many chunks to the generator (net *lower* total latency and token spend!).
- **Testing strategy**: **Evaluate retrieval and generation separately!** Measure retrieval `Recall@k` / `MRR` on a golden `(query -> expected_doc_ids)` set before tuning prompts, then measure generator faithfulness (supported by retrieved chunks) and abstention accuracy on unanswerable queries.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Skipping lexical search on code/docs corpora; filtering tenant ACLs *after* top-k vector retrieval (leaks or returns 0 results!); ignoring `hnsw.iterative_scan` in `pgvector` under selective tenant filters; mixing vectors from two different embedding models in one column; leaving deleted/revoked documents inside the vector index; allowing retrieved text to hijack agent tools (indirect prompt injection—always delimit retrieved chunks as untrusted data!).
- **Multi-agent guidance**: Keep RAG retrieval behind a dedicated, ACL-enforced `search_knowledge` tool with deterministic source IDs rather than exposing raw vector DB credentials to agents.
- **Compatible approaches**: Pair with [Specialist Storage Engines](../data/analytical-time-series-graph-and-vector.md), [Model Evaluation and Tracing](./model-evaluation-and-tracing.md), and [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Prefix-cached direct context for small corpora (< 50k–100k tokens); PostgreSQL full-text (`tsvector`) + `pgvector` hybrid RRF for larger corpora before introducing any dedicated vector database.
- **Migration path**: Direct prompt caching -> SQL full-text search -> PostgreSQL hybrid (`tsvector` + `pgvector` + contextual headers) -> add cross-encoder reranker -> dedicated vector engine only at multi-million scale.
- **Validation checklist**:
  - [ ] Corpus size justifies RAG over simpler prefix-cached long context.
  - [ ] Tenant and principal filters run before both candidate limits and again on the final read, with negative tests for each.
  - [ ] Retrieval combines lexical (`tsvector` or BM25) and semantic vectors via RRF with structure-aware chunks.
  - [ ] Source updates and GDPR/LGPD deletions propagate cleanly to the chunk index; retrieval `Recall@k` is tracked in evals.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://arxiv.org/abs/2005.11401 | Patrick Lewis et al. | Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, NeurIPS (2020) | 2026-12-21 | Foundational RAG separation of parametric weights from updatable non-parametric retrieval |
| https://www.anthropic.com/news/contextual-retrieval | Anthropic | Introducing Contextual Retrieval (Sept 2024) | 2026-12-21 | Empirical retrieval failure reduction using contextual chunk headers, BM25 hybrid search, and reranking |
| https://www.postgresql.org/about/news/pgvector-080-released-2952/ | pgvector Maintainers / PostgreSQL | pgvector 0.8.x Release & Documentation | 2026-12-21 | halfvec HNSW indexing and iterative_scan preventing selective ACL filter recall collapse |
| https://github.com/pgvector/pgvector#iterative-index-scans | pgvector Maintainers | pgvector README, iterative index scans (0.8+) | 2026-12-21 | Approximate filtering, `relaxed_order`, `max_scan_tuples`, and re-sorting a materialized CTE with `distance + 0` |
| https://www.postgresql.org/docs/17/textsearch-controls.html | PostgreSQL Global Development Group | PostgreSQL 17, section 12.3 | 2026-12-21 | `ts_rank_cd` computes cover-density ranking without global corpus information |
| https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf | Gordon V. Cormack, Charles L. A. Clarke & Stefan Buettcher | Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods, SIGIR (2009) | 2026-12-21 | Parameter-light RRF rank aggregation formula (k=60) combining lexical and dense retrieval |
