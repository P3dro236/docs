"""Regression tests that extract and run examples from the knowledge articles.

Each test reads the published text, so a change that brings a defect back fails here.
Tests that need a database are in .project/phase-4/retest/tests.
"""

import re
import unittest
from pathlib import Path

KNOWLEDGE = Path(__file__).resolve().parents[2] / "knowledge"


def block(article: str, language: str, marker: str) -> str:
    """Return the only fenced block of an article that contains the marker."""
    text = (KNOWLEDGE / article).read_text(encoding="utf-8")
    found = [b for b in re.findall(rf"^```{language}\n(.*?)^```", text, re.S | re.M) if marker in b]
    if len(found) != 1:
        raise LookupError(f"{article}: {len(found)} {language} blocks contain {marker!r}")
    return found[0]


class RetrievalGrants(unittest.TestCase):
    """Every limited read of doc_chunks checks the current grants before the limit."""

    GRANT = re.compile(
        r"EXISTS \(\s*SELECT 1 FROM doc_acl a\s*WHERE a\.tenant_id = (\w+)\.tenant_id\s*"
        r"AND a\.doc_id = \1\.doc_id\s*AND a\.principal_id = ANY \(\$\d::text\[\]\)\s*\)"
    )

    def check(self, article: str, reads: int):
        sql = re.sub(r"--.*", "", block(article, "sql", "doc_acl"))
        limited = [part for part in re.split(r"LIMIT \d+", sql)[:-1] if "FROM doc_chunks" in part or "JOIN doc_chunks" in part]
        self.assertEqual(len(limited), reads)
        for part in limited:
            read = part[max(part.rfind("FROM doc_chunks"), part.rfind("JOIN doc_chunks")):]
            self.assertRegex(read, self.GRANT)
            self.assertRegex(read, r"WHERE \w+\.tenant_id = \$\d")

    def test_hybrid_query(self):
        self.check("ai/rag-and-embeddings.md", reads=3)

    def test_vector_query(self):
        self.check("data/analytical-time-series-graph-and-vector.md", reads=1)


if __name__ == "__main__":
    unittest.main()
