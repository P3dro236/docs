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
sources: ["https://arxiv.org/abs/2005.11401", "https://www.anthropic.com/news/contextual-retrieval", "https://www.postgresql.org/about/news/pgvector-080-released-2952/", "https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf"]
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
1. **Ingestion Pipeline**: Parse source cleanly (preserve Markdown headings, tables, and code blocks) -> attach rich metadata (`doc_id`, `tenant_id`, `acl_principals`, `source_url`, `updated_at`, `section_breadcrumb`) -> structure-aware chunking + contextual header -> compute lexical (`tsvector`/BM25) + dense embedding indexes -> handle **incremental updates and hard deletions** deterministically so stale or erased documents vanish immediately.
2. **Query Pipeline**:
   - **Mandatory pre-filter ACL security invariant**: Enforce `tenant_id` and user/group **ACL filters inside the database/search query *before* chunks ever enter the LLM prompt**—never retrieve globally and ask the prompt to "ignore unauthorized docs" (OWASP `LLM02` Sensitive Information Disclosure)!
   - **Hybrid Retrieval + Reranking**: Combine **BM25 lexical search** + **dense vector search** via **Reciprocal Rank Fusion (RRF)** (`score = sum(1 / (60 + rank_i))`), fetch top 20–50 candidates, then optionally score with a **cross-encoder reranker** to pass only the crisp top 5–8 chunks into generation.
   - **Grounded Generation**: Require inline citation tags referencing supplied `doc_id`s and explicit **"insufficient evidence in provided sources"** abstention when retrieval returns no supporting passages.

### Embeddings, Structure-Aware Chunking, and Hybrid RRF Retrieval
- **Chunking**: Never split naively by raw character counts that slice Markdown tables, SQL queries, or paragraphs mid-sentence. Split along document structure (headings -> paragraphs -> bounded token target ~300–800 tokens with modest overlap) and **prepend a concise contextual breadcrumb** (document title + section heading + optional short LLM contextual summary—Anthropic *Contextual Retrieval* demonstrated ~49% fewer failed retrievals with contextual embeddings + BM25, rising to ~67% with reranking).
- **Embedding lifecycle invariant**: Embedding vector spaces are **incompatible across models and dimensions**. Always store `(embedding_model_id, dimensions, chunker_version)` alongside vectors; upgrading an embedding model requires a background shadow re-index before switching queries (expand-contract!).
- **Storage default**: Up to ~1M–5M chunks, run hybrid `tsvector` + `pgvector 0.8+` (`halfvec` + `HNSW` + `hnsw.iterative_scan = relaxed_order`) directly inside **PostgreSQL** ([Specialist Storage Engines](../data/analytical-time-series-graph-and-vector.md)) so ACL filtering, transactions, and GDPR/LGPD deletions stay 100% atomic!

**Worked Example (unexecuted ACL-enforced hybrid RRF query in PostgreSQL + `pgvector 0.8`):**

```sql
-- Unexecuted example — tenant-isolated hybrid BM25 + vector RRF retrieval in PostgreSQL
SET LOCAL hnsw.iterative_scan = relaxed_order;

WITH lexical AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(fts, websearch_to_tsquery('english', $1)) DESC) AS r_lex
  FROM doc_chunks
  WHERE tenant_id = $2 AND fts @@ websearch_to_tsquery('english', $1)
  LIMIT 30
),
semantic AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY embedding::halfvec(1536) <=> $3::halfvec(1536)) AS r_sem
  FROM doc_chunks
  WHERE tenant_id = $2
  ORDER BY embedding::halfvec(1536) <=> $3::halfvec(1536)
  LIMIT 30
)
SELECT c.id, c.doc_id, c.section_breadcrumb, c.content,
       COALESCE(1.0 / (60 + l.r_lex), 0) + COALESCE(1.0 / (60 + s.r_sem), 0) AS rrf_score
FROM lexical l
FULL OUTER JOIN semantic s ON l.id = s.id
JOIN doc_chunks c ON c.id = COALESCE(l.id, s.id)
ORDER BY rrf_score DESC
LIMIT 8;
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium using PostgreSQL `tsvector` + `pgvector`; High when maintaining separate synced vector clusters, OCR pipelines for messy PDFs, and continuous incremental re-indexing.
- **Performance & scalability**: Hybrid retrieval in Postgres executes in 15–60 ms; cross-encoder reranking adds ~50–150 ms while frequently letting you send half as many chunks to the generator (net *lower* total latency and token spend!).
- **Testing strategy**: **Evaluate retrieval and generation separately!** Measure retrieval `Recall@k` / `MRR` on a golden `(query -> expected_doc_ids)` set before tuning prompts, then measure generator faithfulness (supported by retrieved chunks) and abstention accuracy on unanswerable queries.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Skipping lexical BM25 on code/docs corpora; filtering tenant ACLs *after* top-k vector retrieval (leaks or returns 0 results!); ignoring `hnsw.iterative_scan` in `pgvector` under selective tenant filters; mixing vectors from two different embedding models in one column; leaving deleted/revoked documents inside the vector index; allowing retrieved text to hijack agent tools (indirect prompt injection—always delimit retrieved chunks as untrusted data!).
- **Multi-agent guidance**: Keep RAG retrieval behind a dedicated, ACL-enforced `search_knowledge` tool with deterministic source IDs rather than exposing raw vector DB credentials to agents.
- **Compatible approaches**: Pair with [Specialist Storage Engines](../data/analytical-time-series-graph-and-vector.md), [Model Evaluation and Tracing](./model-evaluation-and-tracing.md), and [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Prefix-cached direct context for small corpora (< 50k–100k tokens); PostgreSQL full-text (`tsvector`) + `pgvector` hybrid RRF for larger corpora before introducing any dedicated vector database.
- **Migration path**: Direct prompt caching -> SQL full-text search -> PostgreSQL hybrid (`tsvector` + `pgvector` + contextual headers) -> add cross-encoder reranker -> dedicated vector engine only at multi-million scale.
- **Validation checklist**:
  - [ ] Corpus size justifies RAG over simpler prefix-cached long context.
  - [ ] Tenant and document ACL filters execute *inside* retrieval queries before LLM input.
  - [ ] Retrieval combines lexical (BM25/`tsvector`) and semantic vectors via RRF with structure-aware chunks.
  - [ ] Source updates and GDPR/LGPD deletions propagate cleanly to the chunk index; retrieval `Recall@k` is tracked in evals.

> **Verification note (Stage 3C):** PostgreSQL `ts_rank_cd` computes **cover-density ranking**, not true BM25 (it lacks corpus-wide IDF weighting, term-frequency saturation, and average-document-length normalization). Always attach an explicit `ORDER BY` before `LIMIT` inside CTEs/windows and scope joins by tenant/document composite keys.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://arxiv.org/abs/2005.11401 | Patrick Lewis et al. | Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, NeurIPS (2020) | 2026-12-21 | Foundational RAG separation of parametric weights from updatable non-parametric retrieval |
| https://www.anthropic.com/news/contextual-retrieval | Anthropic | Introducing Contextual Retrieval (Sept 2024) | 2026-12-21 | Empirical retrieval failure reduction using contextual chunk headers, BM25 hybrid search, and reranking |
| https://www.postgresql.org/about/news/pgvector-080-released-2952/ | pgvector Maintainers / PostgreSQL | pgvector 0.8.x Release & Documentation | 2026-12-21 | halfvec HNSW indexing and iterative_scan preventing selective ACL filter recall collapse |
| https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf | Gordon V. Cormack, Charles L. A. Clarke & Stefan Buettcher | Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods, SIGIR (2009) | 2026-12-21 | Parameter-light RRF rank aggregation formula (k=60) combining lexical and dense retrieval |
