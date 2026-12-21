#!/usr/bin/env python3
"""Recalculate the rubric for the articles that phase 4 changed.

Usage: rescore.py <docs checkout>

Rules, chosen so that a score rises only for a recorded change:
- Rigor goes from 2 to 3 when the defect recorded for the article was fixed and
  the replacement was run or calculated. It never reaches 4 here, because most
  source claims were not checked against the source text.
- Utility rises by one level when the decision case requested for the article
  now has an answer: a worked result or a complete decision table. Not every
  table was run; ../coverage/decisions-32.csv says which.
- Policy rises by one level only for a recorded policy defect that was fixed.
- Structure and clarity do not change. Every other article keeps its score.
The author of the changes applied the rules, so an independent review must
confirm the result.
"""

import csv
import re
import sys
from pathlib import Path

PHASE = Path(sys.argv[1]).resolve() / ".project/phase-4"
WEIGHTS = {"R": 30, "U": 25, "S": 15, "P": 15, "C": 15}

RIGOR_UTILITY = "defect fixed and tested; decision case answered"
UTILITY = "decision case answered"
CHANGES = {
    "A001": ("RU", RIGOR_UTILITY),
    "A002": ("U", UTILITY + "; vendor multipliers still not confirmed, so rigor stays"),
    "A004": ("U", UTILITY),
    "A005": ("RU", "memory formula in GiB, calculated; " + UTILITY),
    "A006": ("U", UTILITY),
    "A008": ("RUP", "tenant and principal isolation tested with mutants; index use confirmed; " + UTILITY),
    "A013": ("RU", "money overflow and double void fixed and tested; " + UTILITY),
    "A024": ("U", UTILITY + "; lost event reproduced and fixed"),
    "A025": ("U", UTILITY),
    "A031": ("RU", RIGOR_UTILITY),
    "A042": ("RU", RIGOR_UTILITY),
    "A044": ("RU", RIGOR_UTILITY),
    "A052": ("RU", "contrast calculated for every token; " + UTILITY),
    "A061": ("RU", "cache behavior tested on a production build; " + UTILITY),
    "A072": ("RU", "sandbox tested on three runtimes; " + UTILITY),
    "A081": ("U", UTILITY + "; workflow checked with actionlint, not run"),
    "A086": ("U", UTILITY + "; partial apply reproduced with OpenTofu"),
    "A091": ("U", UTILITY + "; failed rollback tested"),
    "A094": ("U", UTILITY + "; partial write and interruption tested"),
    "A097": ("RU", "fencing upsert tested; durability boundary stated; decision case answered"),
    "A109": ("RUP", "evidence immutability, purge and restricted access tested on PostgreSQL"),
    "A120": ("RUP", "allowlist and redaction limits tested with canary values"),
    "A121": ("U", UTILITY + "; the recorded rigor defect was not identified, so rigor stays"),
    "A138": ("U", UTILITY),
    "A142": ("U", "comparison restated with the quoted figures and their limits"),
    "A144": ("U", "thresholds demonstrated with failing fixtures"),
    "A146": ("U", UTILITY),
    "A147": ("U", "signature trust demonstrated with a fixture"),
    "A148": ("U", "advice and blocking checks separated with a false-positive case"),
    "A150": ("U", UTILITY),
    "A151": ("U", "controls mapped to tests with seeded defects"),
    "A152": ("U", UTILITY + "; the recorded policy defect was not identified, so policy stays"),
    "A154": ("U", UTILITY + "; the recorded policy defect was not identified, so policy stays"),
    "A160": ("U", UTILITY),
}


def total(levels):
    return sum(WEIGHTS[k] * levels[k] for k in WEIGHTS) / 4


with open(PHASE / "incoming/claude/forms/scores.csv", encoding="utf-8", newline="") as handle:
    ledger = list(csv.DictReader(handle))

rows = []
for item in ledger:
    prior = re.match(r"prior [\d.]+ \(([\d, ]+)\)", item["evidence"])
    values = prior.group(1).split(",") if prior else [item[k] for k in WEIGHTS]
    before = dict(zip(WEIGHTS, map(int, values), strict=True))
    assert abs(total(before) - float(item["score"])) < 0.01, item["article_key"]
    after = dict(before)
    raised, reason = CHANGES.get(item["article_key"], ("", "inherited"))
    for key in raised:
        assert key != "R" or before[key] == 2, item["article_key"]
        after[key] = min(4, before[key] + 1)
    rows.append({
        "article_key": item["article_key"], "path": item["path"],
        "before_RUSPC": "/".join(map(str, before.values())), "before": total(before),
        "after_RUSPC": "/".join(map(str, after.values())), "after": total(after),
        "raised": raised, "reason": reason,
    })

with open(PHASE / "results-20261221/coverage/scores-162.csv", "w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

for column in ("before", "after"):
    scores = [r[column] for r in rows]
    levels = [min(map(int, r[column + "_RUSPC"].split("/"))) for r in rows]
    print(
        f"{column}: mean {sum(scores) / len(scores):.2f}, below 75: {sum(s < 75 for s in scores)}, "
        f"exactly 75: {sum(s == 75 for s in scores)}, any dimension at 2 or less: {sum(v <= 2 for v in levels)}, "
        f"90 or more: {sum(s >= 90 for s in scores)}"
    )
