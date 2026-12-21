"""Negative controls for index, validate and audit on small synthetic libraries."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from audit import run_audit  # noqa: E402
from index import build_index_data  # noqa: E402
from validate import run_validate  # noqa: E402


def article(cid: str, *, covers=(), aliases=(), depends=(), status="active", body="Body.") -> str:
    def items(values):
        return "[" + ", ".join(values) + "]"

    return (
        f"---\nid: {cid}\ntitle: T\nkind: knowledge\nstatus: {status}\nversion: 0.1.0\n"
        f"covers: {items(covers)}\naliases: {items(aliases)}\ndepends_on: {items(depends)}\n---\n\n{body}\n"
    )


class Library(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "knowledge").mkdir()

    def write(self, name: str, text: str, newline: str = "\n") -> None:
        (self.root / "knowledge" / name).write_text(text, encoding="utf-8", newline=newline)

    def index(self):
        built, warnings = build_index_data(self.root)
        outputs = {k: json.loads(v) for k, v in built["outputs"].items() if k.endswith(".json")}
        return outputs, [w["rule"] for w in warnings]

    def test_covered_topic_resolves_without_alias(self):
        self.write("a.md", article("k.a", covers=["k.a", "k.topic"]))
        outputs, warnings = self.index()
        self.assertEqual(outputs["aliases.json"]["aliases"]["k.topic"]["id"], "k.a")
        self.assertEqual(warnings, [])

    def test_duplicate_covers_are_reported(self):
        self.write("a.md", article("k.a", covers=["k.topic"]))
        self.write("b.md", article("k.b", covers=["k.topic"]))
        self.assertIn("covers.duplicate", self.index()[1])

    def test_covering_another_canonical_id_is_reported(self):
        self.write("a.md", article("k.a", covers=["k.b"]))
        self.write("b.md", article("k.b"))
        self.assertIn("covers.duplicate", self.index()[1])

    def test_covered_topic_colliding_with_alias_is_reported(self):
        self.write("a.md", article("k.a", covers=["k.topic"]))
        self.write("b.md", article("k.b", aliases=["k.topic"]))
        self.assertIn("alias.duplicate", self.index()[1])

    def test_content_digest_tracks_body_but_not_line_endings(self):
        def digest():
            return self.index()[0]["catalog.json"]["entries"][0]["content_sha256"]

        self.write("a.md", article("k.a"))
        original = digest()
        self.write("a.md", article("k.a"), newline="\r\n")
        self.assertEqual(digest(), original)
        self.write("a.md", article("k.a", body="Changed."))
        self.assertNotEqual(digest(), original)

    def test_cycle_through_covered_topic_is_found(self):
        self.write("a.md", article("k.a", covers=["k.topic"], depends=["k.b"]))
        self.write("b.md", article("k.b", depends=["k.topic"]))
        code, payload = run_validate(root=self.root)
        self.assertEqual((code, [f["rule"] for f in payload["findings"]]), (1, ["dependency.cycle"]))

    def test_dangling_dependency_is_still_found(self):
        self.write("a.md", article("k.a", depends=["k.missing"]))
        _, payload = run_validate(root=self.root)
        self.assertEqual([f["rule"] for f in payload["findings"]], ["dependency.dangling"])

    def test_control_character_fails_validation(self):
        self.write("a.md", article("k.a", body="$\x0crac{1}{2}$"))
        self.assertEqual(run_validate(root=self.root)[0], 1)

    def test_partial_blocks_only_a_strict_release(self):
        self.write("a.md", article("k.a", status="partial"))
        coverage = self.root / "coverage.csv"
        with coverage.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerows([["id", "status", "gap", "canonical_path"], ["k.a", "partial", "open", "knowledge/a.md"]])
        self.assertEqual(run_audit(root=self.root, coverage_csv=coverage)[0], 0)
        code, payload = run_audit(root=self.root, coverage_csv=coverage, strict_release=True)
        self.assertEqual(code, 1)
        self.assertEqual({f["rule"] for f in payload["findings"]}, {"audit.partial_status", "audit.coverage_partial"})


if __name__ == "__main__":
    unittest.main()
