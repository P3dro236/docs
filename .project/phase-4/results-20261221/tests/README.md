# Phase 4 test fixtures

Synthetic data only. Each fixture was run on 2026-12-21 and its output is in [../logs](../logs/).

| Fixture | Run |
|---|---|
| `test_rag_access.py` | `docker run -d -e POSTGRES_PASSWORD=x -p 5517:5432 pgvector/pgvector:0.8.1-pg17`, then `DSN='host=localhost port=5517 user=postgres password=x' python3 test_rag_access.py REPO_ROOT`. Needs `psycopg`. |
| `bench_rag_ann.py` | Same database. Needs `numpy`. Timings depend on the machine. |
| `nextjs-cache/` | Copy outside the repository. `npm i && echo 1 > state && STATE=$PWD/state npx next build`, start with `STATE=$PWD/state npx next start -p 3055`, then `STATE=$PWD/state node check.cjs`. Needs Playwright with Chromium. |
| `local-snippets/snippets.mjs` | Same database. Create an empty npm project with `"type": "module"`, install `pg pino express esbuild typescript @types/node @types/pg @types/express`, then run `node PATH/snippets.mjs REPO_ROOT` in it. It extracts the TypeScript and SQL blocks from the current articles. |
| `local-snippets/*.sh` | `bash SCRIPT REPO_ROOT`. Need `lua5.4`, Git and Node.js, Go, or Docker with network access, respectively for `lua_sandbox`, `bisect`, `go_errgroup`, `compose_and_image`. |
| `local-snippets/snippets2.mjs` | As `snippets.mjs`, plus `react@19 react-dom@19` and Playwright with Chromium. |
| `local-snippets/system.sh` | Rust, C++, Python, OpenSSH, `pg_restore`, workflow, and systemd blocks. Run as root in a disposable machine; requirements are in its header. |
| `local-snippets/decisions.sh` | Behaviour behind the decision tables: idempotency races, write skew, inbox, Lua versions, CLI write errors, rollback script, partial apply. `TOFU=PATH bash decisions.sh REPO_ROOT`; requirements are in its header. |
| `decision_numbers.py` | Prints the calculated values used in the decision tables. |
| `asvs-negative/harness.ts` | Application stub for the negative test suite in `knowledge/security/appsec-audit-vectors.md`. Extract that block with `extract.py` next to the stub and run it with Vitest. The log also lists each seeded defect and the test that caught it. |
| `complexity/` | `ruff check --select C901`, `eslint -c eslint.config.mjs`, `gocognit` and `gocyclo` on the nested and flat variants. The thresholds are in the article and the log. |
| `test_signed_commits.sh` | `bash test_signed_commits.sh`. Needs Git 2.34 or later and `ssh-keygen`. It isolates the global Git configuration and creates temporary keys. |
| `extract.py` | Prints the fenced block that contains a marker: `extract.py ARTICLE LANGUAGE MARKER`. |
| `electron-preload/` | Copy outside the repository. `npm i electron@VERSION esbuild mitt`, bundle with `npx esbuild src/preload.ts --bundle --format=cjs --platform=browser --external:electron --outfile=app/bundled.cjs`, then run `electron app/main.cjs` as a non-root user. Do not pass `--no-sandbox`. |
| `install_idempotence.sh` | `bash install_idempotence.sh REPO_ROOT`. Installs each adapter twice into a temporary project. |
| `build_coverage.py`, `rescore.py` | `python3 SCRIPT REPO_ROOT`. Rebuild the tables in [../coverage](../coverage/). |
