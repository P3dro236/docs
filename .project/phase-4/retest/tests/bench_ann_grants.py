#!/usr/bin/env python3
"""Recall@30 and warmed latency of the vector branch when grants come from doc_acl.

Usage: DSN=... bench_ann_grants.py
Synthetic data: 40,000 distinct clustered vectors with 256 dimensions, four tenants of very different size.
Creates and drops its own database. Takes about one minute. Timings depend on the machine.
"""

import os
import secrets
import time

import numpy as np
import psycopg

DIMENSIONS, ROWS, QUERIES = 256, 40_000, 40
rng = np.random.default_rng(7)
centers = rng.normal(size=(80, DIMENSIONS))


def draw(count):
    return (centers[rng.zipf(1.4, count) % 80] + rng.normal(scale=0.9, size=(count, DIMENSIONS))).astype(np.float32)


def text(vector):
    return "[" + ",".join(f"{x:.4f}" for x in vector) + "]"


GRANT = """EXISTS (SELECT 1 FROM doc_acl a WHERE a.tenant_id = k.tenant_id AND a.doc_id = k.id
           AND a.principal_id = ANY (%(who)s::text[]))"""
ARRAY = "k.principals && %(who)s::text[]"
QUERY = """SELECT k.id FROM doc_chunks k WHERE k.tenant_id = %(tenant)s AND {}
           ORDER BY k.embedding <=> %(q)s::halfvec LIMIT 30"""


def main():
    name = f"ann_retest_{secrets.token_hex(4)}"
    with psycopg.connect(os.environ["DSN"], autocommit=True) as admin:
        admin.execute(f"CREATE DATABASE {name}")
        try:
            with psycopg.connect(os.environ["DSN"], dbname=name, autocommit=True) as db:
                measure(db)
        finally:
            admin.execute(f"DROP DATABASE {name} WITH (FORCE)")


def measure(db):
    vectors = draw(ROWS)
    tenants = rng.choice([1, 2, 3, 4], ROWS, p=[0.80, 0.15, 0.049, 0.001])
    owners = rng.choice(["a", "b", "c"], ROWS, p=[0.6, 0.3, 0.1])
    db.execute(f"""CREATE EXTENSION vector;
      CREATE TABLE doc_chunks (tenant_id int, id int, principals text[], embedding halfvec({DIMENSIONS}),
                               PRIMARY KEY (tenant_id, id));
      CREATE TABLE doc_acl (tenant_id int, doc_id int, principal_id text,
                            PRIMARY KEY (tenant_id, doc_id, principal_id))""")
    with db.cursor() as cursor:
        with cursor.copy("COPY doc_chunks FROM STDIN") as copy:
            for i in range(ROWS):
                copy.write_row((int(tenants[i]), i, "{%s}" % owners[i], text(vectors[i])))
        with cursor.copy("COPY doc_acl FROM STDIN") as copy:
            for i in range(ROWS):
                copy.write_row((int(tenants[i]), i, str(owners[i])))
    db.execute("SET max_parallel_maintenance_workers = 3")
    db.execute("CREATE INDEX ON doc_chunks USING hnsw (embedding halfvec_cosine_ops)")
    db.execute("VACUUM ANALYZE")
    db.execute("SET hnsw.iterative_scan = relaxed_order")
    questions = [text(q) for q in draw(QUERIES)]

    def run(query, tenant, **settings):
        for key, value in settings.items():
            db.execute(f"SET {key} = {value}")
        parameters = [{"tenant": tenant, "who": ["a"], "q": q} for q in questions]
        plan = "\n".join(r[0] for r in db.execute("EXPLAIN (COSTS OFF) " + query, parameters[0], prepare=False))
        for p in parameters[:10]:
            db.execute(query, p, prepare=False).fetchall()
        rows, times = [], []
        for p in parameters:
            start = time.perf_counter()
            rows.append({r[0] for r in db.execute(query, p, prepare=False)})
            times.append((time.perf_counter() - start) * 1000)
        for key in settings:
            db.execute(f"RESET {key}")
        return rows, times, "HNSW" if "hnsw" in plan or "embedding_idx" in plan else "exact"

    print(db.execute("SHOW server_version").fetchone()[0], "pgvector",
          db.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'").fetchone()[0],
          f"{ROWS} rows, {DIMENSIONS} dimensions, {QUERIES} queries, relaxed_order")
    print(f"{'tenant':<7}{'visible':>8}  {'filter':<8}{'path':<26}{'recall@30':>10}{'fewest rows':>12}{'p50 ms':>8}{'p95 ms':>8}")
    forced = {"enable_seqscan": "off", "enable_bitmapscan": "off", "enable_sort": "off"}
    for tenant in (1, 2, 3, 4):
        visible = db.execute("SELECT count(*) FROM doc_acl WHERE tenant_id = %s AND principal_id = 'a'", (tenant,)).fetchone()[0]
        exact, *_ = run(QUERY.format(GRANT + " AND true"), tenant, enable_indexscan="off", enable_indexonlyscan="on")
        for label, condition in (("doc_acl", GRANT), ("array", ARRAY)):
            for path, settings in (("exact", {"enable_indexscan": "off"}), ("planner's choice", {}), ("HNSW forced", forced)):
                rows, times, used = run(QUERY.format(condition), tenant, **settings)
                recall = np.mean([len(e & g) / len(e) for e, g in zip(exact, rows, strict=True)])
                shown = f"{path} ({used})" if path.startswith("pl") else path if used in path else f"{path}, got {used}"
                print(f"{tenant:<7}{visible:>8}  {label:<8}{shown:<26}{recall:>10.3f}{min(map(len, rows)):>12}"
                      f"{np.percentile(times, 50):>8.1f}{np.percentile(times, 95):>8.1f}")


main()
