\set ON_ERROR_STOP 1
DROP TABLE IF EXISTS vchunks;
CREATE TABLE vchunks(tenant_id int, id int, embedding vector(8), PRIMARY KEY(tenant_id,id));
INSERT INTO vchunks SELECT 1, i, ('['||array_to_string(array(select random()::float4 from generate_series(1,8)),',')||']')::vector FROM generate_series(1,50000) i;
CREATE INDEX ON vchunks USING hnsw (embedding vector_cosine_ops);
ANALYZE vchunks;
\echo '== A: ORDER BY distance only (pgvector documented pattern)'
EXPLAIN (COSTS OFF) SELECT id FROM vchunks ORDER BY embedding <=> '[1,2,3,4,5,6,7,8]' LIMIT 30;
\echo '== B: Neon pattern ORDER BY distance, id (tiebreaker)'
EXPLAIN (COSTS OFF) SELECT id, embedding <=> '[1,2,3,4,5,6,7,8]' AS vec_dist FROM vchunks ORDER BY vec_dist ASC, id ASC LIMIT 30;
\echo '== C: Neon pattern with tenant filter'
EXPLAIN (COSTS OFF) SELECT id, embedding <=> '[1,2,3,4,5,6,7,8]' AS vec_dist FROM vchunks WHERE tenant_id=1 ORDER BY vec_dist ASC, id ASC LIMIT 30;
\echo '== timing'
\timing on
SELECT count(*) FROM (SELECT id FROM vchunks ORDER BY embedding <=> '[1,2,3,4,5,6,7,8]' LIMIT 30) a;
SELECT count(*) FROM (SELECT id, embedding <=> '[1,2,3,4,5,6,7,8]' AS d FROM vchunks ORDER BY d, id LIMIT 30) b;
