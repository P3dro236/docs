"""Plan, recall@30 and warmed latency of the ANN step, on distinct clustered vectors and skewed tenants.

Usage: DSN=... python3 bench_rag_ann.py   (disposable database; about one minute)
"""
import os, time
import numpy as np, psycopg

D, N, Q = 256, 40_000, 60
rng = np.random.default_rng(7)
centers = rng.normal(size=(80, D))
def draw(n): return (centers[rng.zipf(1.4, n) % 80] + rng.normal(scale=0.9, size=(n, D))).astype(np.float32)
v = draw(N)
tenant = rng.choice([1, 2, 3, 4], N, p=[0.80, 0.15, 0.049, 0.001])
who = rng.choice(["a", "b", "c"], N, p=[0.6, 0.3, 0.1])
db = psycopg.connect(os.environ["DSN"], autocommit=True)
db.execute(f"DROP TABLE IF EXISTS ann; CREATE TABLE ann(tenant_id int, id int, acl text[], embedding halfvec({D}), PRIMARY KEY(tenant_id,id))")
with db.cursor() as c, c.copy("COPY ann FROM STDIN") as cp:
    for i in range(N):
        cp.write_row((int(tenant[i]), i, "{%s}" % who[i], "[" + ",".join(f"{x:.4f}" for x in v[i]) + "]"))
print("distinct vectors:", db.execute("SELECT count(DISTINCT embedding::text) FROM ann").fetchone()[0], "of", N)
db.execute("SET max_parallel_maintenance_workers=3")
db.execute("CREATE INDEX ann_hnsw ON ann USING hnsw (embedding halfvec_cosine_ops)"); db.execute("ANALYZE ann")
qs = ["[" + ",".join(f"{x:.4f}" for x in q) + "]" for q in draw(Q)]
W = "FROM ann WHERE tenant_id=%s AND acl && %s::text[] ORDER BY embedding <=> %s::halfvec"
def run(sql, args): return [r[0] for r in db.execute(sql, args, prepare=False).fetchall()]
plan = lambda s: " / ".join(l[0].strip() for l in db.execute("EXPLAIN (COSTS OFF) " + s, (1, ["a"], qs[0])).fetchall() if "Scan" in l[0] or "Sort" in l[0])
db.execute("SET hnsw.iterative_scan=relaxed_order")
print("plan, distance only :", plan(f"SELECT id {W} LIMIT 30"))
print("plan, distance + id :", plan(f"SELECT id {W}, id LIMIT 30"))
cte = f"WITH t AS MATERIALIZED (SELECT id, embedding <=> %s::halfvec AS d FROM ann WHERE tenant_id=%s AND acl && %s::text[] ORDER BY embedding <=> %s::halfvec LIMIT 30) SELECT id, ROW_NUMBER() OVER (ORDER BY d{{}}, id) FROM t"
for z in ("", " + 0"):
    p = [l[0].strip() for l in db.execute("EXPLAIN (COSTS OFF) " + cte.format(z), (qs[0], 1, ["a"], qs[0])).fetchall()]
    print(f"outer sort with 'd{z}':", next(l for l in p if "Sort" in l and "Key" not in l))
print("tenant rows iterative recall@30 min_rows p50ms p95ms exact_p95ms")
for t in (1, 2, 3, 4):
    n = db.execute("SELECT count(*) FROM ann WHERE tenant_id=%s AND acl && '{a}'", (t,)).fetchone()[0]
    db.execute("SET enable_indexscan=off; SET enable_bitmapscan=on")
    exact, ex_ms = [], []
    for q in qs:
        s = time.perf_counter(); exact.append(set(run(f"SELECT id {W} LIMIT 30", (t, ["a"], q)))); ex_ms.append((time.perf_counter() - s) * 1e3)
    db.execute("SET enable_indexscan=on")
    for mode in ("off", "relaxed_order"):
        # Force the HNSW path so its recall is what is measured; the planner may prefer an exact plan for small tenants.
        db.execute(f"SET hnsw.iterative_scan={mode}; SET enable_seqscan=off; SET enable_bitmapscan=off; SET enable_sort=off")
        for q in qs: run(f"SELECT id {W} LIMIT 30", (t, ["a"], q))
        rec, ms, rows = [], [], []
        for q, e in zip(qs, exact):
            s = time.perf_counter(); g = run(f"SELECT id {W} LIMIT 30", (t, ["a"], q)); ms.append((time.perf_counter() - s) * 1e3)
            rec.append(len(e & set(g)) / len(e)); rows.append(len(g))
        db.execute("RESET enable_seqscan; RESET enable_bitmapscan; RESET enable_sort")
        print(t, n, mode, f"{np.mean(rec):.3f}", min(rows), *(f"{np.percentile(ms, p):.1f}" for p in (50, 95)), f"{np.percentile(ex_ms, 95):.1f}")
