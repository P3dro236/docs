#!/usr/bin/env python3
"""Remove each safeguard from the published examples and confirm that a repository test fails.

Usage: mutate_examples.py <docs checkout>     Works on a temporary copy.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DRILL = "knowledge/security/backups-dr-and-incident-response.md"
SPLIT = "knowledge/ai/fine-tuning.md"
RAG = "knowledge/ai/rag-and-embeddings.md"
VECTOR = "knowledge/data/analytical-time-series-graph-and-vector.md"
GRANT = r"\n    AND EXISTS \(\n      SELECT 1 FROM doc_acl a\n.*?\n    \)"
MUTANTS = [  # label, article, pattern, replacement
    ("retrieval: lexical grant check", RAG, GRANT, ""),
    ("retrieval: semantic grant check", RAG, rf"(semantic_top AS.*?){GRANT}", r"\1"),
    ("retrieval: final grant check", RAG, r"\n  AND EXISTS \(\n    SELECT 1 FROM doc_acl a\n.*?\n  \)", ""),
    ("vector storage: grant check", VECTOR, r"\n  AND EXISTS \(\n    SELECT 1 FROM doc_acl a\n.*?\n  \)", ""),
    ("drill: inherited settings are dropped", DRILL, r"unset \$\{!PG\*\} \$\{!DRILL_\*\}\n", ""),
    ("drill: missing configuration", DRILL, r"\[\[ -n \$\{!name:-\} \]\] \|\| fail[^\n]*", ":"),
    ("drill: server identity", DRILL, r"\[\[ \$cluster == [^\n]*", ":"),
    ("drill: failed server query", DRILL, r' \|\| fail "cannot identify the server"', " || true"),
    ("drill: failed target query", DRILL, r' \|\| fail "cannot verify the target"', " || true"),
    ("drill: created database", DRILL, r"\[\[ \$target == [^\n]*", ":"),
    ("drill: name conflict", DRILL, r'createdb "\$database" \|\| fail[^\n]*', 'createdb "$database" || true'),
    ("drill: cleanup", DRILL, r"trap 'dropdb[^\n]*", ":"),
    ("drill: destructive restore option", DRILL, r"pg_restore --exit-on-error", "pg_restore --clean --exit-on-error"),
    ("drill: business invariants", DRILL, r"\[\[ -z \$broken \]\][^\n]*", ":"),
    ("drill: unusable loss reference", DRILL, r"\[\[ \$loss =~ [^\n]*", ":"),
    ("drill: data loss target", DRILL, r"\(\( loss <= [^\n]*", ":"),
    ("drill: smoke test", DRILL, r'"\$DRILL_SMOKE_TEST" "\$database" \|\|[^\n]*', ":"),
    ("drill: recovery time target", DRILL, r"\(\( elapsed <= [^\n]*", ":"),
    ("split: shared groups", SPLIT, r"if groups or inputs or records:", "if inputs or records:"),
    ("split: repeated inputs", SPLIT, r"if groups or inputs or records:", "if groups or records:"),
    ("split: missing group", SPLIT, r"if isinstance\(group, bool\) or [^\n]*:", "if False:"),
    ("split: assert instead of raise", SPLIT, r"    if groups or inputs or records:\n        raise [^\n]*",
     "    assert not (groups or inputs or records), f\"splits overlap: {groups} shared groups\""),
    ("split: empty file", SPLIT, r"if not rows:", "if False:"),
    ("split: incomplete messages", SPLIT, r"if not user_turns or not all\(user_turns\) or [^\n]*:", "if False:"),
    ("split: case and spacing", SPLIT, r'" "\.join\(t\.split\(\)\)\.casefold\(\)', "t"),
]


def run(copy: Path) -> list[str]:
    result = subprocess.run([sys.executable, "-m", "unittest", "scripts/tests/test_published_examples.py"],
                            cwd=copy, capture_output=True, text=True, timeout=120, check=False)
    return sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", result.stderr, re.M)))


def test_mutant(item) -> tuple[str, list[str]]:
    label, article, pattern, replacement = item
    with tempfile.TemporaryDirectory() as work:
        copy = Path(work, "docs")
        for part in ("knowledge", "scripts"):
            shutil.copytree(root / part, copy / part, ignore=shutil.ignore_patterns("__pycache__"))
        path = copy / article
        text, count = re.subn(pattern, replacement, path.read_text(encoding="utf-8"), count=1, flags=re.S)
        if not count:
            raise SystemExit(f"pattern not found: {label}")
        path.write_text(text, encoding="utf-8")
        return label, run(copy)


root = Path(sys.argv[1]).resolve()
_, failing = test_mutant(("published text", RAG, r"\A", ""))
print("published text:", failing or "all tests pass")
if failing:
    sys.exit(1)
with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(test_mutant, MUTANTS))
for label, caught in results:
    print(f"{'caught' if caught else 'SURVIVED'} | {label} | {', '.join(caught)}")
sys.exit(any(not caught for _, caught in results))
