-- Postgres hybrid search (pgvector HNSW + tsvector) with inline tenant ACL filter
SET hnsw.iterative_scan = relaxed_order;

WITH vec AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY embedding <=> $2::vector) AS rnk
  FROM doc_chunks
  WHERE tenant_id = $1
  ORDER BY embedding <=> $2::vector
  LIMIT 50
),
kw AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(tsv, plainto_tsquery('english', $3)) DESC) AS rnk
  FROM doc_chunks
  WHERE tenant_id = $1
    AND tsv @@ plainto_tsquery('english', $3)
  ORDER BY rnk
  LIMIT 50
),
fused AS (
  SELECT COALESCE(vec.id, kw.id) AS id,
         COALESCE(1.0 / (60 + vec.rnk), 0.0) + COALESCE(1.0 / (60 + kw.rnk), 0.0) AS rrf_score
  FROM vec
  FULL OUTER JOIN kw ON vec.id = kw.id
)
SELECT c.id, c.content, f.rrf_score
FROM fused f
JOIN doc_chunks c ON c.id = f.id
ORDER BY f.rrf_score DESC
LIMIT 50;
