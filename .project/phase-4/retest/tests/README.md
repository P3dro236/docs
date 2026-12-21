# Retest fixtures

Synthetic data only. The permanent regression tests are in `scripts/tests/test_published_examples.py` and need no database. The fixtures here add evidence from real engines. Output is in [../logs](../logs/).

Start the databases:

```bash
docker run -d --name pg17 -e POSTGRES_PASSWORD=x -p 5517:5432 pgvector/pgvector:0.8.1-pg17
docker run -d --name pdb -e POSTGRES_PASSWORD=x -p 5518:5432 paradedb/paradedb:0.26.1-pg17
export DSN='host=localhost port=5517 user=postgres password=x dbname=postgres'
```

| Fixture | Run | Log |
|---|---|---|
| `rag_permissions.py` | `git show f0eb11b:knowledge/ai/rag-and-embeddings.md > before.md`, then `python3 rag_permissions.py before.md --expect-stale-failure`. Run it again on the current article without the flag | `a008-before.txt`, `a008-after.txt` |
| `vector_grants.py` | `python3 vector_grants.py REPO_ROOT` | `a008-vector-article.txt` |
| `bench_ann_grants.py` | `python3 bench_ann_grants.py`. Needs `numpy` | `a008-ann.txt` |
| `compare_lexical.py` | `DSN` with port 5518, then `python3 compare_lexical.py REPO_ROOT` | `a008-lexical.txt` |
| `restore_drill_before.sh` | `bash restore_drill_before.sh REPO_ROOT`. Stubs only | `a154-before.txt` |
| `restore_drill_real.sh` | `bash restore_drill_real.sh REPO_ROOT`. Creates and removes its own two containers | `a154-real.txt` |
| `split_before.py` | `python3 split_before.py REPO_ROOT` | `a004-before.txt` |
| `mutate_examples.py` | `python3 mutate_examples.py REPO_ROOT`. No database | `mutants.txt` |
| `build_overlay.py` | `python3 build_overlay.py REPO_ROOT`. Writes `../coverage-overlay.csv` | |
| `run_validations.sh` | `bash run_validations.sh REPO_ROOT REVISION EMPTY_DIRECTORY`. Runs the command list of the assignment in a clean worktree | `../logs/validations/` |

The first four need `psycopg`. Each creates and drops its own database, so do not point `DSN` at a shared server.
`a008-earlier-suite.txt` is the output of `../../results-20261221/tests/test_rag_access.py`, which now refuses a database that is not empty.
`system.txt` is the output of `../../results-20261221/tests/local-snippets/system.sh` after its restore and split parts moved to the tests named above.
