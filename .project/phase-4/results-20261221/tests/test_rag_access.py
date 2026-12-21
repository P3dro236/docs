"""Run the SQL published in knowledge/ai/rag-and-embeddings.md against PostgreSQL + pgvector.

Usage: DSN=... python3 test_rag_access.py REPO_ROOT
Needs an empty disposable database. The script stops if the database already has tables.
Updated for the retest: candidate queries now check doc_acl, and ../../retest/tests/rag_permissions.py
covers stale and new grants. The log of the first run is unchanged in ../logs/rag-access.txt.
"""
import os, re, sys
import psycopg

root = sys.argv[1]
text = open(f"{root}/knowledge/ai/rag-and-embeddings.md", encoding="utf-8").read()
sql = re.search(r"```sql\nBEGIN;.*?\n(WITH .*?;)\nCOMMIT;\n```", text, re.S).group(1)
SQL = re.sub(r"\$(\d)", lambda m: f"%(p{m.group(1)})s", sql)
db = psycopg.connect(os.environ["DSN"], autocommit=True)

def vec(*head):
    return "[" + ",".join(map(str, list(head) + [0.001] * (1536 - len(head)))) + "]"

if db.execute("SELECT count(*) FROM pg_stat_user_tables").fetchone()[0]:
    sys.exit("refusing to run: the database is not empty")
db.execute("""
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE doc_chunks (tenant_id int, id int, doc_id int, section_breadcrumb text, content text,
  fts tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
  embedding vector(1536), acl_principals text[] NOT NULL, PRIMARY KEY (tenant_id, id));
CREATE TABLE doc_acl (tenant_id int, doc_id int, principal_id text, PRIMARY KEY (tenant_id, doc_id, principal_id));
""")
# Same chunk ids in both tenants. Tenant 1: docs 1-10 for alice, 11-20 for bob, 21-22 for both (group "eng").
rows, acl = [], set()
for tenant in (1, 2):
    for i in range(1, 23):
        who = ["carol"] if tenant == 2 else ["alice"] if i <= 10 else ["bob"] if i <= 20 else ["eng"]
        rows.append((tenant, i, i, "s", f"deadlock t{tenant} doc{i} owner {who[0]}", vec(1, i / 100), who))
        acl |= {(tenant, i, w) for w in who}
# 60 higher-ranked rows alice may not see: they would fill LIMIT 30 if authorization ran after it.
for i in range(100, 160):
    rows.append((1, i, i, "s", "deadlock deadlock deadlock restricted", vec(1, 0), ["bob"]))
    acl.add((1, i, "bob"))
with db.cursor() as c:
    c.executemany("INSERT INTO doc_chunks(tenant_id,id,doc_id,section_breadcrumb,content,embedding,acl_principals)"
                  " VALUES (%s,%s,%s,%s,%s,%s,%s)", rows)
    c.executemany("INSERT INTO doc_acl VALUES (%s,%s,%s)", list(acl))
db.execute("CREATE INDEX ON doc_chunks USING hnsw ((embedding::halfvec(1536)) halfvec_cosine_ops); ANALYZE")

def ask(tenant, principals, q=SQL):
    with db.transaction():
        db.execute("SET LOCAL hnsw.iterative_scan = relaxed_order")
        return db.execute(q, {"p1": "deadlock", "p2": tenant, "p3": vec(1, 0), "p4": principals}).fetchall()

def candidates(tenant, principals, cte, q=SQL):
    head = q[: q.index("SELECT c.tenant_id")]
    return ask(tenant, principals, head + f"SELECT t.tenant_id, t.id, k.acl_principals FROM {cte} t JOIN doc_chunks k USING (tenant_id, id)")

def suite(q=SQL):
    """Return the names of failing checks."""
    bad = []
    def check(name, ok):
        if not ok: bad.append(name)
    for who, ids in (("alice", set(range(1, 11)) | {21, 22}), ("bob", set(range(11, 23)) | set(range(100, 160)))):
        p = [who, "eng"]
        for cte in ("lexical_top", "semantic_top"):
            got = candidates(1, p, cte, q)
            check(f"{who} {cte} authorized", all(t == 1 and set(a) & set(p) for t, _, a in got))
            check(f"{who} {cte} complete", len({i for _, i, _ in got} & ids) == min(30, len(ids)))
        final = ask(1, p, q)
        check(f"{who} final", len(final) == 8 and all(r[0] == 1 and r[1] in ids for r in final))
        check(f"{who} snippets", all("t2" not in r[4] and (who == "bob" or "bob" not in r[4] and "restricted" not in r[4]) for r in final))
    check("no grants", ask(1, ["mallory"], q) == [] and ask(1, [], q) == [])
    check("wrong tenant", ask(2, ["alice", "eng"], q) == [])
    # Revoked in the authoritative table while the denormalized array is stale.
    db.execute("DELETE FROM doc_acl WHERE tenant_id=1 AND doc_id=1 AND principal_id='alice'")
    check("revoked", 1 not in {r[1] for r in ask(1, ["alice", "eng"], q)})
    db.execute("INSERT INTO doc_acl VALUES (1,1,'alice')")
    check("repeatable", ask(1, ["alice", "eng"], q) == ask(1, ["alice", "eng"], q))
    return bad

fails = suite()
print("published query:", "PASS" if not fails else f"FAIL {fails}")

spans = [m.span() for m in re.finditer(r"\n  +AND EXISTS \(\n.*?\n  +\)(?=\n)", SQL, re.S)]
assert len(spans) == 3, spans
cut = lambda i: SQL[:spans[i][0]] + SQL[spans[i][1]:]
mutants = {
    "lexical without grant check": cut(0),
    "semantic without grant check": cut(1),
    "joins by id only": SQL.replace("USING (tenant_id, id)", "ON l.id = s.id")
        .replace("SELECT tenant_id, id,\n         COALESCE", "SELECT COALESCE(l.tenant_id, s.tenant_id) AS tenant_id, COALESCE(l.id, s.id) AS id,\n         COALESCE")
        .replace("c.tenant_id = f.tenant_id AND ", "").replace("WHERE c.tenant_id = %(p2)s\n  AND EXISTS", "WHERE EXISTS")
        .replace("a.tenant_id = c.tenant_id\n      AND ", ""),
}
ok = not fails
for name, q in mutants.items():
    assert q != SQL, name
    caught = suite(q)
    ok &= bool(caught)
    print(f"mutant [{name}]:", f"caught by {caught}" if caught else "NOT CAUGHT")
print(db.execute("select version()").fetchone()[0].split(" on ")[0], "pgvector", db.execute("select extversion from pg_extension where extname='vector'").fetchone()[0])
sys.exit(not ok)
