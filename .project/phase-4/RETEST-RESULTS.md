# Phase 4 retest results · 2026-12-21

**The three audited defects are confirmed, fixed and tested by their author. They need an independent re-review.** Nothing was merged or promoted: `main` (`82528c9`) and `staging` (`cb00191`) are unchanged, and no pull request exists.

- Branch: `fix/phase-4-knowledge-integration`
- **Tested revision: `7e9a73f84fbf3b15aba9e9223d486760c7b90592`.** The commit that adds this report changes only `.project/`.
- Audited revision: `f0eb11baaee83e399db99512c9dc562ab60b6058`. Assignment: [CLAUDE-RETEST.md](CLAUDE-RETEST.md)

| Case | Audit finding | Fix | State |
|---|---|---|---|
| A008, retrieval | Confirmed on PostgreSQL | `25baeaa` | Fixed, awaiting review |
| A154, restore | Confirmed with stubs | `1b717bf` | Fixed, awaiting review |
| A004, dataset split | Confirmed, also under `python3 -O` | `97f91cc` | Fixed, awaiting review |

## A008: stale grants hid authorized results

[Article](../../knowledge/ai/rag-and-embeddings.md)

- **Reproduced.** With 30 revoked chunks ranked first, the published query on PostgreSQL 17.8 with pgvector 0.8.1 returned no rows instead of IDs 31 to 38. [Before](retest/logs/a008-before.txt)
- **Cause.** Both candidate queries trusted a copy of the grants stored on each chunk. The current grants were read only after both limits of 30.
- **Fix.** Both candidate queries now check `doc_acl` by tenant, document and principal before the limit. `EXISTS` avoids duplicates when a user and a group both match. The copy is gone from the example. The article says that a system that keeps one must update it before a new grant becomes visible.
- **Result.** Exactly 31 to 38, and no revoked candidate in either list. Snippets, repeated IDs in another tenant, other principals, no grants and group grants pass. Five weakened queries are caught. [After](retest/logs/a008-after.txt)
- **The final check is redundant in this query.** All parts read one snapshot, so removing the final check alone changes no result. It stays as a second barrier, and a text test requires it.
- **Vector recall and latency**, 40,000 synthetic rows: for the largest tenant the index found 84.1% of the exact top 30 with a median of 2.5 ms, against 19.7 ms for exact search. For a tenant with 21 rows the forced index found 44.4%; the planner chose exact search. [Log](retest/logs/a008-ann.txt)
- **Lexical ranking**, measured separately on 1,311 chunks of this library with the same queries. [Log](retest/logs/a008-lexical.txt)

| Queries | Method | Correct article in the first 10 | Mean reciprocal rank |
|---|---|---:|---:|
| 162 article titles | `ts_rank_cd`, all words | 4.9% | 0.049 |
| | `ts_rank_cd`, any word | 100% | 0.876 |
| | BM25 (pg_search 0.26.1), all words | 8.0% | 0.080 |
| | BM25, any word | 100% | 0.916 |
| 382 topic names | `ts_rank_cd`, all words | 94.5% | 0.770 |
| | `ts_rank_cd`, any word | 93.7% | 0.722 |
| | BM25, all words | 94.8% | 0.733 |
| | BM25, any word | 95.0% | 0.734 |

On this corpus, requiring all words or any word matters more than the ranking engine. The labels come from titles and topic names; no person judged them.

## A154: the drill could restore into any database

[Article](../../knowledge/security/backups-dr-and-incident-response.md)

- **Reproduced.** An empty URL was refused, but `postgresql://outside.invalid/other` reached `pg_restore --clean` and the script ended with exit 0. [Before](retest/logs/a154-before.txt)
- **Cause.** The script treated a variable that was not empty as proof of an isolated target. It also called the age of the newest row the measured data loss.
- **Fix.** The script accepts no destination. It drops inherited connection settings, reads the server from a file owned by root, and compares the PostgreSQL system identifier. It creates its own database, checks that it is empty, restores without `--clean`, and drops only that database.
- **Stub tests.** Empty configuration, wrong host, wrong database and failed identity queries all give a nonzero exit and zero restore calls.
- **Real servers.** Eleven checks pass on two disposable containers, one of which stands in for production. Empty data, stale data, a one-cent imbalance and missing ledger lines all fail the drill. The stand-in stayed unchanged. [Log](retest/logs/a154-real.txt)
- **Objectives.** Data loss is the last commit in the source, recorded outside the backup, minus the newest restored record: 900 seconds in the test. Time runs from the script start to the application smoke test. It was one second or less here because the data is tiny, and it says nothing about a real recovery.

## A004: the split check missed shared customers and questions

[Article](../../knowledge/ai/fine-tuning.md)

- **Reproduced.** The same customer and question with another answer gave `leakage: 0`, with and without `-O`. So did the same customer with another question. [Before](retest/logs/a004-before.txt)
- **Cause.** The check compared whole conversations, including the answer, and knew nothing about groups.
- **Fix.** Each record needs a `group_id`. The check rejects a group or a user input that occurs in both files, whatever the answer or system prompt, and rejects missing IDs, incomplete records and empty files.
- **Result.** Eight tests run the published code under `python3` and `python3 -O`. They cover identical records, same group with other inputs, same input with other answers, missing IDs and valid separate data.
- **Limit.** Paraphrases, translations and a single shared turn are not found. Neither is a wrong `group_id`. The article says so and asks for a separate similarity search.

## Similar problems in related articles

| File | Problem | Change | Tested |
|---|---|---|---|
| [Vector storage](../../knowledge/data/analytical-time-series-graph-and-vector.md) | The example claimed strict access control but filtered by tenant only, so it exposed chunks of other users | Current grant check before the limit | [Yes, on PostgreSQL](retest/logs/a008-vector-article.txt) |
| [Response caching](../../knowledge/ai/caching-quotas-and-token-cost.md) | A cached answer could outlive the reader's access to its sources | Check current grants on every source | Text only |
| [Migrations and seeds](../../knowledge/data/migrations-and-seeds.md) | An environment name was the only guard before development data was written | Check the identity of the database | Text only |
| [Model evaluation](../../knowledge/ai/model-evaluation-and-tracing.md) | No rule for a customer or document in both sets | Rule and link to the split check | Text only |
| [Backup check skill](../../skills/backup-check/SKILL.md) | Did not ask for target identity, invariants or measured loss | Added | Text only |

This was a search for the same three patterns in related files, not a new review of all 162 articles.

## Permanent tests

[test_published_examples.py](../../scripts/tests/test_published_examples.py) extracts the examples from the articles, so an edit that removes a safeguard fails the suite. It has 21 tests and needs no database. [Removing each of 25 safeguards](retest/logs/mutants.txt) makes at least one test fail. The retrieval tests check the query text; its behavior needs the [database fixtures](retest/tests/README.md).

## Validation

Run in a clean worktree of the tested revision. [Summary](retest/logs/validations/summary.txt)

| Command | Exit | Result |
|---|---:|---|
| `python3 -m unittest discover -s scripts/tests` | 0 | 42 tests, up from 21 |
| `index.py --strict` | 0 | |
| `validate.py` | 0 | 0 errors, 0 warnings |
| `duplicates.py` | 0 | |
| `graph.py` | 0 | |
| `doctor.py` | 0 | |
| `index.py --strict`, second pass | 0 | No byte changed; the committed registry is current |
| `audit.py --coverage` | **1** | 171 entries never assessed |
| `audit.py --strict-release` | **1** | 11 partial articles |
| `audit.py --strict-release --coverage` | **1** | 564 findings, of which 382 are partial rows of the historical ledger |
| `budget.py`, `git diff --check` | 0 | Extra checks |
| `sha256sum -c skills.sha256` | **1** | Expected: 13 skills changed since that snapshot |

The three audits fail exactly as before. No entry was relabeled to clear them. Versions: Python 3.13.18, PostgreSQL 17.8 and 17.11, pgvector 0.8.1, pg_search 0.26.1. On the tested revision I reran the retrieval, vector storage, restore and mutation fixtures. The vector benchmark, the lexical comparison and the earlier access suite ran when their example was committed in `25baeaa`, and that article has not changed since.

## Scores and records

| Article | Published at `f0eb11b` | Corrected for `f0eb11b` | Now |
|---|---:|---:|---:|
| A008 | 82.50 | 61.25 | 82.50 |
| A154 | 75.00 | 61.25 | 75.00 |
| A004 | 75.00 | 61.25 | 75.00 |

I scored these articles too high before: the defects put them below the limit of 75. With the correction, the mean at `f0eb11b` was 85.77 instead of 86.07, with three articles below 75. The scores after the fix are again my own assessment and are not an approval. None is above its earlier value, and A154 and A004 have no margin. [Reasons per dimension](retest/scores.csv)

- [Coverage overlay](retest/coverage-overlay.csv): 18 topics touched by this work. All keep their status, because the author cannot close them. The original ledger is unchanged.
- Updated rows: GAP-038 in [tickets](tickets.csv) and [operations](operations.csv); F-02, F-13 and F-22 in [findings](findings.csv); A004, A008 and A154 in the [decision cases](results-20261221/coverage/decisions-32.csv).

## Remaining risks and tests not run

- The restore drill never ran on a managed provider, with a large backup, or with a real application. Some providers may hide the system identifier; the drill then refuses to run.
- A physical copy of production has the same system identifier as production. The article requires a server created separately.
- Retrieval was measured on synthetic vectors and one small corpus. Approximate search can still miss authorized results.
- The dataset check does not find near-duplicates, and no model was trained.
- Four of the five related changes are text without a test.
- Everything here was written and tested by the same author.

## Open decisions

These are unchanged from the [earlier report](RESULTS-20261221.md#open-decisions). Pedro decides on GAP-001 to GAP-005 and GAP-012, on replacing wrong text in place, and on a mandatory sample review. GAP-017 and GAP-018 need a disposable GitHub repository, and GAP-046 and GAP-062 need access to a paper and a book. GAP-011 still has 506 unchecked source claims.

## Request for independent re-review

Review `git diff f0eb11b..7e9a73f`. Suggested attacks:

1. Remove a grant check from the retrieval query, or add a new kind of grant, and run [rag_permissions.py](retest/tests/rag_permissions.py).
2. Make the restore drill reach a server that is not in its configuration file. Use stubs or disposable servers only.
3. Build two dataset files that share information and still pass the split check, beyond the documented limits.
4. Score A004, A008 and A154 without looking at the scores above.

## Rollback

Reverting the four commits from last to first was tested and gives back the exact tree of `9c0ff62`. Each revert brings the defect back. To undo one commit alone, revert it, run `python3 scripts/index.py --root .`, and commit the registry; shared files may conflict.

| Commit | Content |
|---|---|
| `7e9a73f` | Trackers, overlay, scores, changelog |
| `97f91cc` | Dataset split, evaluation and caching guidance |
| `1b717bf` | Restore drill, seeds guidance, backup skill |
| `25baeaa` | Retrieval and vector storage |
