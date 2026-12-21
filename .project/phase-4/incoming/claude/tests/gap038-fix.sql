\echo '== Proposed fix: ANN CTE orders by distance only; deterministic tiebreak applied to the 30 candidates afterwards'
EXPLAIN (COSTS OFF)
WITH semantic_top AS MATERIALIZED (
  SELECT id, tenant_id, embedding <=> '[1,2,3,4,5,6,7,8]' AS vec_dist
  FROM vchunks WHERE tenant_id = 1
  ORDER BY embedding <=> '[1,2,3,4,5,6,7,8]' LIMIT 30)
SELECT id, ROW_NUMBER() OVER (ORDER BY vec_dist ASC, id ASC) AS r_sem FROM semantic_top;
