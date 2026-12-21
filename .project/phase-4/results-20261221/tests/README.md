# Phase 4 test fixtures

Synthetic data only. Each fixture was run on 2026-12-21 and its output is in [../logs](../logs/).

| Fixture | Run |
|---|---|
| `test_rag_access.py` | `docker run -d -e POSTGRES_PASSWORD=x -p 5517:5432 pgvector/pgvector:0.8.1-pg17`, then `DSN='host=localhost port=5517 user=postgres password=x' python3 test_rag_access.py REPO_ROOT`. Needs `psycopg`. |
| `bench_rag_ann.py` | Same database. Needs `numpy`. Timings depend on the machine. |
| `nextjs-cache/` | Copy outside the repository. `npm i && echo 1 > state && STATE=$PWD/state npx next build`, start with `STATE=$PWD/state npx next start -p 3055`, then `STATE=$PWD/state node check.cjs`. Needs Playwright with Chromium. |
| `electron-preload/` | Copy outside the repository. `npm i electron@VERSION esbuild mitt`, bundle with `npx esbuild src/preload.ts --bundle --format=cjs --platform=browser --external:electron --outfile=app/bundled.cjs`, then run `electron app/main.cjs` as a non-root user. Do not pass `--no-sandbox`. |
