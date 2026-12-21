\set ON_ERROR_STOP 1
DROP TABLE IF EXISTS doc_chunks;
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE doc_chunks(tenant_id int, id int, doc_id int, section_breadcrumb text, content text,
  fts tsvector, embedding vector(8), PRIMARY KEY(tenant_id,id));
-- tenant 1: 100 matching rows inserted in REVERSE relevance (row i has i repetitions of 'deadlock')
INSERT INTO doc_chunks SELECT 1, i, i, 't1', repeat('deadlock ',i)||'filler', to_tsvector('english',repeat('deadlock ',i)||'filler'),
  ('['||array_to_string(array(select (i*0.001+k)::float4 from generate_series(1,8) k),',')||']')::vector FROM generate_series(1,100) i;
-- tenant 2: colliding ids 1..100, also matching
INSERT INTO doc_chunks SELECT 2, i, 1000+i, 't2-SECRET', 'deadlock other tenant', to_tsvector('english','deadlock other tenant'),
  ('['||array_to_string(array(select (i*0.001+k)::float4 from generate_series(1,8) k),',')||']')::vector FROM generate_series(1,100) i;
ANALYZE doc_chunks;
\echo '== T1 baseline lexical CTE (LIMIT without ORDER BY): ids returned vs true top-30'
WITH lexical AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(fts, websearch_to_tsquery('english','deadlock')) DESC) AS r_lex
  FROM doc_chunks WHERE tenant_id = 1 AND fts @@ websearch_to_tsquery('english','deadlock') LIMIT 30)
SELECT min(id) AS min_id_returned, max(r_lex) AS max_rank FROM lexical;
\echo '== T2 baseline final JOIN without tenant (colliding ids): rows from tenant 2 leaked into tenant 1 result?'
WITH lexical AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(fts, websearch_to_tsquery('english','deadlock')) DESC) AS r_lex
  FROM doc_chunks WHERE tenant_id = 1 AND fts @@ websearch_to_tsquery('english','deadlock') LIMIT 30),
semantic AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY embedding <=> '[1,2,3,4,5,6,7,8]') AS r_sem
  FROM doc_chunks WHERE tenant_id = 1 ORDER BY embedding <=> '[1,2,3,4,5,6,7,8]' LIMIT 30)
SELECT count(*) AS total_rows, count(*) FILTER (WHERE c.tenant_id=2) AS leaked_tenant2_rows FROM (
SELECT c.tenant_id FROM lexical l FULL OUTER JOIN semantic s ON l.id = s.id
JOIN doc_chunks c ON c.id = COALESCE(l.id, s.id)) c;
\echo '== T3 Neon corrected query (native): any tenant 2 rows? deterministic order?'
WITH lexical_top AS (
  SELECT id, tenant_id, ts_rank_cd(fts, websearch_to_tsquery('english','deadlock')) AS fts_score
  FROM doc_chunks WHERE tenant_id = 1 AND fts @@ websearch_to_tsquery('english','deadlock')
  ORDER BY fts_score DESC, id ASC LIMIT 30),
lexical AS (SELECT id, tenant_id, ROW_NUMBER() OVER (ORDER BY fts_score DESC, id ASC) AS r_lex FROM lexical_top),
semantic_top AS (
  SELECT id, tenant_id, embedding <=> '[1,2,3,4,5,6,7,8]' AS vec_dist
  FROM doc_chunks WHERE tenant_id = 1 ORDER BY vec_dist ASC, id ASC LIMIT 30),
semantic AS (SELECT id, tenant_id, ROW_NUMBER() OVER (ORDER BY vec_dist ASC, id ASC) AS r_sem FROM semantic_top)
SELECT count(*) AS rows, count(*) FILTER (WHERE tenant_id=2) AS tenant2_rows, min(id) AS min_id, string_agg(id::text, ',' ORDER BY rrf_score DESC, id) AS top_ids FROM (
SELECT c.tenant_id, c.id, COALESCE(1.0/(60+l.r_lex),0)+COALESCE(1.0/(60+s.r_sem),0) AS rrf_score
FROM lexical l FULL OUTER JOIN semantic s ON l.tenant_id = s.tenant_id AND l.id = s.id
JOIN doc_chunks c ON c.tenant_id = COALESCE(l.tenant_id, s.tenant_id) AND c.id = COALESCE(l.id, s.id)
WHERE c.tenant_id = 1 ORDER BY rrf_score DESC, c.id ASC LIMIT 8) q;
