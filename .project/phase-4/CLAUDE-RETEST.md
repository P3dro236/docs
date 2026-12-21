# Claude — Phase 4 independent review follow-up

**Decision at f0eb11baaee83e399db99512c9dc562ab60b6058 — changes requested.** Implement and test the three corrections below in `P3dro236/docs` on `fix/phase-4-knowledge-integration`. This is a focused follow-up to [the execution report](RESULTS-20261221.md). Preserve completed work. No promotion to staging or main, PR, deployment, or expansion of the research scope.

Read [AGENTS.md](../../AGENTS.md). Check the remote, branch and working tree. Fetch and fast-forward the task branch if clean. Preserve other agents’ changes and recheck the diff if the branch has advanced. Keep new repository content in English and report to Pedro in Portuguese.

## 1. A008 / GAP-038 — enforce current permissions before both limits

[Retrieval article](../../knowledge/ai/rag-and-embeddings.md) · [Existing test](results-20261221/tests/test_rag_access.py)

The final check prevented disclosure in the independent test. However, stale grants filled both candidate lists and displaced all eight authorized results. The reproduction used SQLite with deterministic ranks. Repeat it with the published query on PostgreSQL and pgvector.

- Build a disposable fixture with 38 matching chunks for one tenant. The local permission arrays still allow the reader on every chunk. Only IDs 31–38 have active grants in `doc_acl`. Rank IDs 1–30 first in both retrieval paths. With exact search, demonstrate that the old query returns zero results.
- Check current tenant and principal grants before each candidate limit. Preserve composite keys and the authoritative final read. Avoid duplicate candidates when both user and group grants match. Document how new grants become visible if a denormalized filter remains.
- Require zero revoked candidates and exactly IDs 31–38 in the exact final result. Check snippets, repeated IDs across tenants, other principals, no grants and group grants. Remove each new check separately and show that the appropriate test fails. Rerun the existing suite only in an isolated database. Its setup drops tables.
- Measure approximate recall and latency separately. Vector ANN versus exact search does not answer the lexical comparison in [decisions-32.csv](results-20261221/coverage/decisions-32.csv). Compare native ranking with a versioned alternative on the same labeled queries, or leave that part open with the missing dependency and next test.

## 2. A154 — prevent restoration to an unverified database

[Recovery article](../../knowledge/security/backups-dr-and-incident-response.md) · [Existing test](results-20261221/tests/local-snippets/system.sh)

The example checks only that the URL is nonempty. A mock invocation reached `pg_restore --clean` with `postgresql://outside.invalid/other`, despite the article requiring an allowlist. No real database was accessed during that reproduction.

- Prefer a newly created disposable database with dedicated credentials and no production access. Avoid destructive cleanup where possible. Otherwise verify actual destination identity against independently trusted host and database values before any destructive action. Fail closed on ambiguity.
- Mock the database commands first. For empty input, a wrong host, a wrong database and failed identity checks, require a nonzero exit and zero restore calls. Never point a negative test at a real production server.
- Test the positive path on a disposable instance. Include empty, stale and financially inconsistent data. Make a broken business invariant fail the drill. Record the reference point for data loss and the elapsed time through application verification. Distinguish freshness checks from measured recovery objectives.

## 3. A004 — test dataset separation beyond exact duplicates

[Fine-tuning article](../../knowledge/ai/fine-tuning.md)

The current function rejects identical conversations. With the same customer and user question in both splits but different assistant answers, it reported zero leakage under optimized Python.

- Define the split contract. Check the selected entity or document key across splits and detect repeated inputs independently of assistant answers. Distinguish repeated prompts from complete duplicates and explain the limits for near-duplicates.
- Reject missing required group IDs or explicitly document the narrower scope of the helper. Do not claim that full-record hashes prove group isolation.
- Test identical records, same group with different inputs, same prompt with different answers, missing keys and legitimate disjoint data. Run under normal Python and `python3 -O`. Use explicit error handling. Extract the actual published example for the regression tests.

## Verification and handoff

Add regression fixtures and sanitized before/after evidence under a new `retest/` directory beside this file. Preserve original audit inputs and historical logs. Commit each fix with its tests, regenerate affected registry files and push validated commits to the task branch. Record the implementation SHAs in a follow-up checkpoint. Keep working on independent fixes if a runtime is unavailable.

Run from the repository root and record each exit code separately.

```bash
C=.project/phase-4/docs-20261221/04-staging/UPDATED-COVERAGE.csv
python3 -m unittest discover -s scripts/tests
python3 scripts/index.py --root . --strict --json
python3 scripts/validate.py --root . --json
python3 scripts/duplicates.py --root . --json
python3 scripts/graph.py --root . --json
python3 scripts/doctor.py --root . --json
python3 scripts/index.py --root . --strict --json
python3 scripts/audit.py --root . --coverage "$C" --json
python3 scripts/audit.py --root . --strict-release --json
python3 scripts/audit.py --root . --strict-release --coverage "$C" --json
```

The baseline passed 21 unit tests. Verify the second index pass changes no bytes. The three audits previously exited 1 with 171 unassessed entries, 11 partial articles, and 564 combined findings respectively. The combined count includes 382 partial rows in the historical coverage file. These groups overlap. Preserve the original ledger and reconcile changed topics in a separate evidence-backed overlay. Do not relabel unrelated entries to clear checks.

Update [tickets](tickets.csv), [operations](operations.csv) and [findings](findings.csv) only where directly applicable. Track the three article-level cases separately in `RETEST-RESULTS.md` beside this file. Reassess their scores against the rubric. A004 and A154 were exactly at 75. Do not reuse the self-assessed 86.07 as independent approval.

Finish with the tested SHA, changed files, commands, results, unavailable tests, remaining decisions and rollback instructions. Link the report and commits in your Portuguese response. Request independent re-review of the exact revision. Stop before merging.
