"""Checks on the library's own content: index, source lists and review triggers."""

import csv
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from _common import as_string_list, parse_frontmatter  # noqa: E402

KNOWLEDGE = ROOT / "knowledge"
MAX_ARTICLE_BYTES = 24_000  # about 6,000 tokens; move long examples out instead of raising it


def load_articles() -> dict[str, tuple[dict, str]]:
    """Map each article path, relative to knowledge/, to its metadata and text."""
    found = {}
    for path in sorted(KNOWLEDGE.glob("*/*.md")):
        text = path.read_text(encoding="utf-8")
        found[path.relative_to(KNOWLEDGE).as_posix()] = (parse_frontmatter(text).data, text)
    return found


ARTICLES = load_articles()


class KnowledgeIndex(unittest.TestCase):
    def setUp(self):
        self.text = (KNOWLEDGE / "README.md").read_text(encoding="utf-8")

    def test_every_article_is_indexed_once(self):
        index = self.text.split("\n## Index\n")[1]
        self.assertEqual(re.findall(r"^- \[.*\]\((\S+?\.md)\)", index, re.M), list(ARTICLES))

    def test_partial_articles_are_marked(self):
        marked = set(re.findall(r"^- \[.*\]\((\S+?\.md)\) .*· partial$", self.text, re.M))
        self.assertEqual(marked, {p for p, (meta, _) in ARTICLES.items() if meta["status"] == "partial"})


class ArticleSize(unittest.TestCase):
    def test_articles_fit_the_reading_budget(self):
        large = {p: size for p, (_, text) in ARTICLES.items() if (size := len(text.encode())) > MAX_ARTICLE_BYTES}
        self.assertEqual(large, {})


class Sources(unittest.TestCase):
    def test_frontmatter_lists_every_url_in_the_source_tables(self):
        for path, (meta, text) in ARTICLES.items():
            declared = {s for s in as_string_list(meta["sources"]) if s.startswith("http")}
            with self.subTest(article=path):
                self.assertEqual(declared, set(re.findall(r"^\| (https?://[^\s|>]+)", text, re.M)))


class ReviewTriggers(unittest.TestCase):
    def test_rows_are_complete_unique_and_resolve(self):
        with open(ROOT / "maintenance/review-triggers.csv", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertTrue(rows)
        self.assertEqual(len({r["topic_id"] for r in rows}), len(rows))
        for row in rows:
            with self.subTest(topic=row["topic_id"]):
                self.assertTrue(all(value and value.strip() for value in row.values()))
                meta, _ = ARTICLES[row["file_path"].removeprefix("knowledge/")]
                self.assertIn(row["topic_id"], [meta["id"], *as_string_list(meta["covers"])])


if __name__ == "__main__":
    unittest.main()
