#!/usr/bin/env python3
"""Run the published hybrid query against stale, repeated and overlapping grants.

Usage: rag_permissions.py ARTICLE [--expect-stale-failure]

The script creates its own database on the server in DSN and drops only that
database, so it cannot remove tables that it did not create. DSN must allow
CREATE DATABASE and the server must offer pgvector.
"""

import os
import re
import secrets
import sys

import psycopg
from psycopg import sql

SQL_BLOCK = re.compile(r"```sql\nBEGIN;.*?\n(WITH .*?;)\nCOMMIT;\n```", re.S)
article = open(sys.argv[1], encoding="utf-8").read()
published = re.sub(r"\$(\d)", r"%(p\1)s", SQL_BLOCK.search(article).group(1))


def vector(second):
    return "[" + ",".join(map(str, [1, second] + [0] * 1534)) + "]"


SCHEMA = """
CREATE EXTENSION vector;
CREATE TABLE doc_chunks (
  tenant_id int, id int, doc_id int NOT NULL, section_breadcrumb text NOT NULL, content text NOT NULL,
  fts tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
  embedding vector(1536) NOT NULL, acl_principals text[] NOT NULL, PRIMARY KEY (tenant_id, id));
CREATE TABLE doc_acl (tenant_id int, doc_id int, principal_id text, PRIMARY KEY (tenant_id, doc_id, principal_id));
"""


def load(db):
    """Tenant 1 is the audited case. Tenants 2 to 4 are controls with the same chunk IDs."""
    chunks, grants = [], []

    def add(tenant, chunk, array, granted, group):
        # A lower ID repeats the query term more often and has the closer vector, so it ranks first in both paths.
        text = " ".join(["deadlock"] * (45 - chunk)) + f" tenant{tenant} chunk{chunk} {group}"
        chunks.append((tenant, chunk, chunk, "s", text, vector(chunk / 100), array))
        grants.extend((tenant, chunk, who) for who in granted)

    for chunk in range(1, 39):
        # The array allows reader on every chunk. Only 31 to 38 still have a grant.
        add(1, chunk, ["reader"], ["reader"] if chunk > 30 else ["other"], "active" if chunk > 30 else "revoked")
        # Same IDs in another tenant.
        add(2, chunk, ["reader"], ["stranger"], "foreign")
    for chunk in range(1, 11):
        # User and group grants match at the same time.
        add(3, chunk, ["reader", "eng"], ["reader", "eng"], "both")
    for chunk in range(1, 11):
        # A new grant that never reached the array, through the group for even IDs and the user for odd ones.
        add(4, chunk, [], ["eng"] if chunk % 2 == 0 else ["reader"], "new")
    with db.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO doc_chunks (tenant_id, id, doc_id, section_breadcrumb, content, embedding, acl_principals)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s)", chunks)
        cursor.executemany("INSERT INTO doc_acl VALUES (%s, %s, %s)", grants)
    db.execute("ANALYZE")


def run(db, query, tenant, principals):
    with db.transaction():
        return db.execute(query, {"p1": "deadlock", "p2": tenant, "p3": vector(0), "p4": principals}).fetchall()


def candidates(db, query, cte, tenant, principals):
    head = query[: query.index("SELECT c.tenant_id")]
    return run(db, head + f"SELECT tenant_id, id FROM {cte}", tenant, principals)


def failures(db, query):
    """Return the names of the checks that fail."""
    failed = []

    def check(name, passed):
        if not passed:
            failed.append(name)

    active = set(range(31, 39))
    for cte in ("lexical_top", "semantic_top"):
        found = candidates(db, query, cte, 1, ["reader"])
        check(f"{cte}: no revoked candidate", {i for _, i in found} <= active)
        check(f"{cte}: all eight active candidates", {i for _, i in found} >= active)
        check(f"{cte}: one tenant", {t for t, _ in found} <= {1})
        both = candidates(db, query, cte, 3, ["reader", "eng"])
        check(f"{cte}: user and group grant give one candidate", len(both) == len(set(both)) == 10)
        new = candidates(db, query, cte, 4, ["reader", "eng"])
        check(f"{cte}: new user and group grants are visible", {i for _, i in new} == set(range(1, 11)))
        check(f"{cte}: group grant alone", {i for _, i in candidates(db, query, cte, 4, ["eng"])} == {2, 4, 6, 8, 10})
        for who in ([], ["mallory"]):
            check(f"{cte}: nothing for {who}", candidates(db, query, cte, 1, who) == [])

    final = run(db, query, 1, ["reader"])
    check("final: exactly 31 to 38", sorted(row[1] for row in final) == sorted(active))
    check("final: ranked order", [row[1] for row in final] == sorted(active))
    check("final: snippets are active and from tenant 1",
          all(f"tenant1 chunk{row[1]} active" in row[4] for row in final))
    check("final: no foreign tenant", run(db, query, 2, ["reader"]) == [])
    check("final: other principal", {row[1] for row in run(db, query, 1, ["other"])} == set(range(1, 9)))
    both = run(db, query, 3, ["reader", "eng"])
    check("final: no duplicate for two grants", len(both) == len({row[1] for row in both}) == 8)
    check("final: nothing without a grant", run(db, query, 1, []) == run(db, query, 1, ["mallory"]) == [])

    db.execute("DELETE FROM doc_acl WHERE tenant_id = 1 AND doc_id = 31 AND principal_id = 'reader'")
    check("final: revocation applies to the next query", 31 not in {row[1] for row in run(db, query, 1, ["reader"])})
    db.execute("INSERT INTO doc_acl VALUES (1, 31, 'reader')")
    return failed


def grant_checks(query):
    """Return the spans of the three EXISTS checks: lexical, semantic, final."""
    return [m.span() for m in re.finditer(r"\n  +AND EXISTS \(\n.*?\n  +\)(?=\n)", query, re.S)]


def without(query, *indexes):
    for start, end in reversed([grant_checks(query)[i] for i in indexes]):
        query = query[:start] + query[end:]
    return query


name = f"rag_retest_{secrets.token_hex(4)}"
with psycopg.connect(os.environ["DSN"], autocommit=True) as admin:
    admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    try:
        with psycopg.connect(os.environ["DSN"], dbname=name, autocommit=True) as db:
            db.execute(SCHEMA)
            load(db)
            print(db.execute("SHOW server_version").fetchone()[0], "pgvector",
                  db.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'").fetchone()[0],
                  "no vector index: exact search")
            final = sorted(row[1] for row in run(db, published, 1, ["reader"]))
            print("final IDs with 30 stale grants ranked first:", final)
            failed = failures(db, published)
            print("published query:", f"FAIL {failed}" if failed else "PASS")
            if "--expect-stale-failure" in sys.argv:
                sys.exit(not (final == [] and failed))
            survived = []
            mutants = {
                "lexical grant check removed": without(published, 0),
                "semantic grant check removed": without(published, 1),
                "all three grant checks removed": without(published, 0, 1, 2),
                "tenant missing from the lexical grant check": None,
                "tenant missing from the semantic grant check": None,
            }
            spans = grant_checks(published)
            assert len(spans) == 3, spans
            for index, label in ((0, "lexical"), (1, "semantic")):
                start, end = spans[index]
                block = published[start:end]
                changed = re.sub(r"a\.tenant_id = \w+\.tenant_id\n\s+AND ", "", block)
                assert changed != block
                mutants[f"tenant missing from the {label} grant check"] = published[:start] + changed + published[end:]
            for label, query in mutants.items():
                caught = failures(db, query)
                print(f"mutant [{label}]:", f"caught by {caught}" if caught else "NOT CAUGHT")
                survived += [] if caught else [label]
            # The final read repeats the check in the same statement, so removing it alone changes no result.
            alone = failures(db, without(published, 2))
            print("final check removed alone:", alone or "no visible change (same snapshot, second barrier)")
            backstop = run(db, without(published, 0, 1), 1, ["reader"])
            print("candidate checks removed, final check kept:", [r[1] for r in backstop],
                  "(empty: nothing disclosed, but authorized rows are lost)")
            sys.exit(bool(failed or survived or alone or backstop))
    finally:
        admin.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name)))
