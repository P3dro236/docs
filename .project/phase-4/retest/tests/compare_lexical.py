#!/usr/bin/env python3
"""Compare PostgreSQL ranking with BM25 (ParadeDB pg_search) on the same labeled queries.

Usage: DSN=... compare_lexical.py <docs checkout>
Corpus: the sections of the knowledge articles, without frontmatter, title and source tables.
Labels: each article title, and each covered topic ID, should find the article it came from.
The labels are derived from the library, not judged by people, so use the result to compare
engines on this corpus and not as a general quality figure. Creates and drops its own database.
"""

import os
import re
import secrets
import sys
import time
from pathlib import Path

import psycopg

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts"))
from _common import as_string_list, parse_frontmatter  # noqa: E402

chunks, titles, topics = [], [], []
for number, path in enumerate(sorted((root / "knowledge").glob("*/*.md")), 1):
    parsed = parse_frontmatter(path.read_text(encoding="utf-8"))
    body = parsed.body.split("\n## Versioned Primary References")[0]
    body = re.sub(r"\A\s*# .*\n", "", body)
    for section in re.split(r"\n(?=##+ )", body):
        if section.strip():
            chunks.append((len(chunks) + 1, number, section))
    titles.append((re.sub(r"[^\w\s]", " ", parsed.data["title"]), number))
    for topic in as_string_list(parsed.data["covers"]):
        topics.append((topic.rsplit(".", 1)[1].replace("-", " "), number))

NATIVE = """WITH q AS (SELECT {} AS query)
  SELECT doc_id, ts_rank_cd(fts, query) AS score FROM chunks, q WHERE fts @@ query
  ORDER BY score DESC, id LIMIT 30"""
METHODS = {
    "ts_rank_cd, all words": NATIVE.format("websearch_to_tsquery('english', %(q)s)"),
    "ts_rank_cd, any word": NATIVE.format(
        "replace(plainto_tsquery('english', %(q)s)::text, ' & ', ' | ')::tsquery"),
    "BM25, all words": """SELECT doc_id, pdb.score(id) AS score FROM chunks WHERE content &&& %(q)s
                         ORDER BY score DESC, id LIMIT 30""",
    "BM25, any word": """SELECT doc_id, pdb.score(id) AS score FROM chunks WHERE content ||| %(q)s
                         ORDER BY score DESC, id LIMIT 30""",
}

name = f"lexical_retest_{secrets.token_hex(4)}"
with psycopg.connect(os.environ["DSN"], autocommit=True) as admin:
    admin.execute(f"CREATE DATABASE {name}")
    try:
        with psycopg.connect(os.environ["DSN"], dbname=name, autocommit=True) as db:
            db.execute("""CREATE EXTENSION IF NOT EXISTS pg_search;
              CREATE TABLE chunks (id int PRIMARY KEY, doc_id int, content text,
                fts tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED)""")
            with db.cursor() as cursor:
                cursor.executemany("INSERT INTO chunks (id, doc_id, content) VALUES (%s, %s, %s)", chunks)
            db.execute("CREATE INDEX ON chunks USING gin (fts)")
            db.execute("""CREATE INDEX ON chunks USING paradedb
              (id, (content::pdb.simple('stemmer=english', 'stopwords_language=english')))""")
            db.execute("VACUUM ANALYZE")
            print(db.execute("SHOW server_version").fetchone()[0], "pg_search",
                  db.execute("SELECT extversion FROM pg_extension WHERE extname = 'pg_search'").fetchone()[0],
                  f"{len(chunks)} chunks, {len(titles)} articles")
            print(f"{'queries':<21}{'method':<24}{'hit@10':>8}{'MRR@10':>8}{'no rows':>9}{'p50 ms':>8}")
            for label, queries in (("article titles", titles), ("topic names", topics)):
                for method, query in METHODS.items():
                    hits, reciprocal, empty, times = 0, 0.0, 0, []
                    for words, expected in queries:
                        start = time.perf_counter()
                        rows = db.execute(query, {"q": words}).fetchall()
                        times.append((time.perf_counter() - start) * 1000)
                        ranked = list(dict.fromkeys(row[0] for row in rows))[:10]
                        empty += not rows
                        if expected in ranked:
                            hits += 1
                            reciprocal += 1 / (ranked.index(expected) + 1)
                    count = len(queries)
                    print(f"{label + f' ({count})':<21}{method:<24}{hits / count:>8.3f}{reciprocal / count:>8.3f}"
                          f"{empty:>9}{sorted(times)[count // 2]:>8.1f}")
    finally:
        admin.execute(f"DROP DATABASE {name} WITH (FORCE)")
