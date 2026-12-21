#!/usr/bin/env python3
"""Write ../coverage-overlay.csv: retest evidence for the changed topics, beside the original ledger.

Usage: build_overlay.py <docs checkout>     Never changes the original ledger.
"""
import csv
import sys
from pathlib import Path

phase = Path(sys.argv[1]).resolve() / ".project/phase-4"
ledger = phase / "docs-20261221/04-staging/UPDATED-COVERAGE.csv"
SUITE = "scripts/tests/test_published_examples.py"
GATES = "Independent review; ledger gates G-04, G-07, M-07 and M-13"
# article: (retest result, commit, evidence, limits)
ARTICLES = {
    "knowledge/ai/rag-and-embeddings.md": (
        "defect fixed", "25baeaa", f"{SUITE} RetrievalGrants; logs a008-*.txt", "Synthetic vectors; relevance labels are derived, not judged"),
    "knowledge/security/backups-dr-and-incident-response.md": (
        "defect fixed", "1b717bf", f"{SUITE} RestoreDrill; logs a154-*.txt", "Local containers only; no managed provider and no large backup. Covers the restore example, not incident response"),
    "knowledge/ai/fine-tuning.md": (
        "defect fixed", "97f91cc", f"{SUITE} DatasetSplit; log a004-before.txt", "No training run; near-duplicates are not detected"),
    "knowledge/data/analytical-time-series-graph-and-vector.md": (
        "similar defect fixed", "25baeaa", f"{SUITE} RetrievalGrants; log a008-vector-article.txt", "Only the vector example was tested"),
    "knowledge/data/migrations-and-seeds.md": (
        "guidance corrected", "1b717bf", "Text review", "No test"),
    "knowledge/ai/caching-quotas-and-token-cost.md": (
        "guidance corrected", "97f91cc", "Text review", "No test"),
    "knowledge/ai/model-evaluation-and-tracing.md": (
        "guidance corrected", "97f91cc", "Text review", "No test"),
    "skills/backup-check/SKILL.md": (
        "guidance corrected", "1b717bf", "Text review", "No test; the entry was never assessed"),
}
FIELDS = ["id", "canonical_path", "ledger_status", "status_after_retest", "retest_result", "commit", "evidence", "limits", "still_needed"]
with open(ledger, encoding="utf-8", newline="") as handle:
    rows = [row for row in csv.DictReader(handle) if row["canonical_path"] in ARTICLES]
with open(phase / "retest/coverage-overlay.csv", "w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(FIELDS)
    for row in rows:
        result, commit, evidence, limits = ARTICLES[row["canonical_path"]]
        # The author cannot close a row: every status stays as the ledger has it.
        writer.writerow([row["id"], row["canonical_path"], row["status"], row["status"], result, commit, evidence, limits, GATES])
print(f"{len(rows)} rows")
