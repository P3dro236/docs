#!/usr/bin/env python3
"""Run the pgvector example of the vector storage article. Usage: DSN=... vector_grants.py <docs checkout>

Creates and drops its own database.
"""

import os
import re
import secrets
import sys

import psycopg

text = open(f"{sys.argv[1]}/knowledge/data/analytical-time-series-graph-and-vector.md", encoding="utf-8").read()
index = re.search(r"CREATE INDEX CONCURRENTLY idx_chunks_hnsw.*?;", text, re.S).group(0)
query = re.search(r"SELECT k\.id, k\.content FROM doc_chunks k.*?;", text, re.S).group(0)
query = re.sub(r"\$(\d)", r"%(p\1)s", query)


def vector(second):
    return "[" + ",".join(map(str, [1, second] + [0] * 1534)) + "]"


name = f"vector_retest_{secrets.token_hex(4)}"
with psycopg.connect(os.environ["DSN"], autocommit=True) as admin:
    admin.execute(f"CREATE DATABASE {name}")
    try:
        with psycopg.connect(os.environ["DSN"], dbname=name, autocommit=True) as db:
            db.execute("""CREATE EXTENSION vector;
              CREATE TABLE doc_chunks (tenant_id int, id int, doc_id int, content text, embedding vector(1536),
                                       PRIMARY KEY (tenant_id, id));
              CREATE TABLE doc_acl (tenant_id int, doc_id int, principal_id text,
                                    PRIMARY KEY (tenant_id, doc_id, principal_id))""")
            for chunk in range(1, 31):
                db.execute("INSERT INTO doc_chunks VALUES (1, %s, %s, 'c', %s)", (chunk, chunk, vector(chunk / 100)))
                db.execute("INSERT INTO doc_acl VALUES (1, %s, %s)", (chunk, "reader" if chunk > 24 else "other"))
            db.execute(index)

            def ask(sql, who):
                with db.transaction():
                    db.execute("SET LOCAL hnsw.iterative_scan = relaxed_order")
                    return sorted(r[0] for r in db.execute(sql, {"p1": 1, "p2": vector(0), "p3": who}))

            tenant_only = re.sub(r"\n  AND EXISTS \(.*?\n  \)", "", query, flags=re.S)
            assert tenant_only != query
            results = {
                "reader sees only granted chunks": ask(query, ["reader"]) == list(range(25, 31)),
                "no grant, no rows": ask(query, ["mallory"]) == ask(query, []) == [],
                "control: with the tenant filter alone, mallory sees other users' chunks":
                    len(ask(tenant_only, ["mallory"])) == 8,
            }
            for label, passed in results.items():
                print("PASS" if passed else "FAIL", label)
            sys.exit(not all(results.values()))
    finally:
        admin.execute(f"DROP DATABASE {name} WITH (FORCE)")
