#!/usr/bin/env python3
"""Rebuild the evidence tables in ../coverage from the ledgers and the live articles.

Usage: build_coverage.py <docs checkout>
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
PHASE = ROOT / ".project/phase-4"
OUT = PHASE / "results-20261221/coverage"
CLAUDE = PHASE / "incoming/claude"


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{name}: {len(rows)} rows")


articles = {
    str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in sorted((ROOT / "knowledge").glob("*/*.md"))
}
live_rows = {}
for path, text in articles.items():
    for line in text.splitlines():
        if match := re.match(r"^\| (https?://[^\s|]+) \|", line):
            cells = [c.strip() for c in line.strip("|\n ").split(" | ")]
            live_rows.setdefault(match.group(1), []).append((path, cells))

# Sources read during this phase, beyond the ones the earlier audit opened.
urls = {r["url"]: r for r in read(OUT / "url-checks.csv")}
opened_before = {r["url_or_registry"] for r in read(CLAUDE / "sources/sources-opened-by-claude.csv")}

sources = []
for row in read(CLAUDE / "sources/source-map-review.csv"):
    url = row["original_url"]
    check = urls.get(url)
    if check:
        method, claim = check["method"], check["claim"]
    elif url in opened_before:
        method, claim = "opened in the earlier audit", "supported"
    else:
        method, claim = "inherited", "not checked against the source text"
    sources.append({
        "batch": row["batch"], "line": row["line"], "original_url": url,
        "in_live_articles": "yes" if url in live_rows else "replaced",
        "verification_method": method, "claim_status": claim,
    })
write("sources-539.csv", sources)
print("  ", Counter(r["claim_status"] for r in sources), Counter(r["in_live_articles"] for r in sources))

pins = []
review = read(CLAUDE / "sources/pins-review.csv")
for row, neon in zip(review, read(PHASE / "incoming/neon/pins.csv"), strict=True):
    here = [cells for path, cells in live_rows.get(row["original_url"], []) if path == row["file_path"]]
    pins.append({
        "article_key": row["article_key"], "file_path": row["file_path"], "url": row["original_url"],
        "ledger_status": row["neon_status"], "review_class": row["claude_class"],
        "live_version_text": here[0][2] if here else "row replaced",
        "retrieved": neon["retrieved_date"],
        "published": neon["published_date"] or "not recorded",
    })
write("pins-232.csv", pins)
print("  ", Counter(r["review_class"] for r in pins))

manual = {r["id"]: r for r in read(OUT / "destinations-manual-25.csv")}
catalog = {e["id"]: e for e in json.loads((ROOT / "registry/catalog.json").read_text(encoding="utf-8"))["entries"]}
owner = {}
for entry in catalog.values():
    for topic in [entry["id"], *entry.get("covers", [])]:
        owner.setdefault(topic, entry["path"])
destinations = []
for row in read(CLAUDE / "id-resolution-382.csv"):
    resolved = owner.get(row["id"], "")
    destinations.append({
        "id": row["id"], "path": row["path"], "resolves_to": resolved,
        "resolves": "yes" if resolved == row["path"] else "NO",
        "section_check": row["section_check"],
        "manual_review": manual[row["id"]]["heading"] if row["id"] in manual else "",
    })
write("destinations-382.csv", destinations)
print("  ", Counter(r["resolves"] for r in destinations), Counter(r["section_check"] for r in destinations))

EXERCISED = {
    "helper": "Command run on this revision; see the clean worktree log. Contract document is not in the repository",
    "adapter": "Installed twice with identical result; discovery by the host was not tested",
}
others = []
for row in read(PHASE / "docs-20261221/04-staging/UPDATED-COVERAGE.csv"):
    if row["status"] != "unassessed":
        continue
    path = row["canonical_path"] or row["suggested_path"]
    others.append({
        "id": row["id"], "kind": row["kind"], "path": path,
        "file_exists": "yes" if (ROOT / path).is_file() else "NO",
        "in_catalog": "yes" if row["id"] in catalog else ("n/a" if row["kind"] == "helper" else "NO"),
        "evidence": EXERCISED.get(row["kind"], "Structure only: frontmatter, links and IDs validate"),
        "status": "open: content not assessed",
    })
write("unassessed-171.csv", others)
print("  ", Counter((r["file_exists"], r["in_catalog"]) for r in others))
