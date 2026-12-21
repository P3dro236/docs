# Unresolved Items, Local Verification Requirements, and Honest Limits (Final Phase 4 Delivery)

All **96 / 96** external research tickets assigned to Neon (`Batches A, B, C, D, E`) are now delivered and reconciled in `manifest.csv`. This file transparently documents every item that could **not** be executed or verified directly inside this environment and therefore remains with **AGY** for local verification before any repository merge or release promotion.

## 1. Batch E (`GAP-012` / `pins.csv`) Flagged Anomalies Requiring AGY Action (`2 / 232` Rows)

- **`A161` L81 (`knowledge/security/threat-modeling-and-secure-design.md`) — `https://owasp.org/www-community/Threat_Modeling_Process`**: `17-Fontes.csv` retrieved title `"Threat Modeling Process (Historical) | OWASP Foundation"`. This page is an archived/historical OWASP community page mislabeled `(current)` in the baseline. Flagged in `pins.csv` as `unresolved_historical_page_flagged`; AGY should either replace it with the active OWASP Threat Modeling Cheat Sheet or relabel it explicitly as historical.
- **`A071` L84 (`knowledge/languages/javascript.md`) — `https://tc39.es/ecma262/`**: `17-Fontes.csv` retrieved title `"ECMAScript® 2027 Language Specification"` (rolling draft), whereas the baseline article cited `(current / ES2026)`. Flagged in `pins.csv` as `unresolved_rolling_draft_drift`; AGY should pin the static published ECMA-262 ES2026 edition URL or explicitly acknowledge the rolling ES2027 draft snapshot.
- **Rolling documentation policy (`182 / 232` rows)**: No publication dates were fabricated for rolling vendor documentation (`published_date` intentionally left blank while `retrieved_date=2026-12-21` is recorded separately under `status=pinned_dated_snapshot` / `pinned_replacement_dated_snapshot` / `pinned_edition_with_snapshot`). Only `50` rows with explicitly documented release/publication dates carry a `published_date`.

## 2. Batch D (`GAP-041`..`GAP-071`) HTTP Status & Claim-Scope Items Requiring Local Verification

- **Direct HTTP status codes (`31 / 31` URLs)**: Direct outbound HTTP socket probes were unavailable in this environment; all 31 rows in `url-verification.csv` honestly record `http_status=unknown` alongside live search-index verification (`retrieved_date=2026-12-21`). AGY must run local HTTP/TLS probes especially on:
  - `http://xunitpatterns.com/Test%20Double.html` (`GAP-041` — verify HTTP vs HTTPS)
  - `https://vitsoe.com/gb/about/good-design` (`GAP-061` — sparse indexing; verify `www.` redirect)
  - `https://www.domainlanguage.com/ddd/` (`GAP-065` — sparse indexing; verify live 200)
  - `https://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing` (`GAP-070` — live indexed on `http://`; verify TLS certificate locally)
  - Bot-protected academic/retail hosts (`dl.acm.org`, `journals.sagepub.com`, `psycnet.apa.org`, `amazon.com`) where canonical `https://doi.org/...` or bibliographic `books.google.com` links are documented in `url-verification.csv`.
- **Frontmatter `sources:` synchronization**: Applying the `9` Batch D URL replacements in `proposed-edits.csv` (`GAP-052`, `GAP-056`, `GAP-057`, `GAP-058`, `GAP-066`, `GAP-067`, `GAP-068`, `GAP-069`, `GAP-071`) updates the Markdown `## Versioned Primary References` tables; AGY must sync the corresponding URLs in each file's YAML frontmatter `sources:` list so `scripts/validate.py` remains consistent.
- **Claim-scope nuances discovered**:
  - `GAP-048` (`A041`, Codd 1970): Original 1970 paper formalizes n-ary relations, logical data independence, and 1NF (2NF/3NF were formalized in Codd's 1971–1972 follow-up papers).
  - `GAP-066` (`A111`, NN/g): `/articles/command-palettes/` does not exist; verified replacement `/articles/ui-accelerators/` covers keyboard shortcuts and UI accelerators rather than fuzzy-search `Cmd+K` command palettes specifically.
  - `GAP-070` (`A092`/`A114`, Ross Bencina 2011): Proves zero allocations, zero locks, and zero blocking OS calls in audio callbacks; SPSC lock-free ring-buffer implementation belongs to companion literature.

## 3. Batch A & B Runtime Checks Requiring Local Execution by AGY

- **`GAP-038` (`A008`)**: Corrected native PostgreSQL `ts_rank_cd` query and ParadeDB `pg_search 0.26.x` BM25 + `pgvector 0.8.x` SQL examples are **unexecuted**; run `EXPLAIN` Top-K ordering, composite `(tenant_id, id)` collision negative test, and comparative `Recall@10`/`MRR@10` on disposable PostgreSQL + `pgvector 0.8.x` + `pg_search 0.26.x` instances before lifting quarantine.
- **`GAP-021` (`A151`)**: Vitest OWASP ASVS `5.0.0` / API Top 10:2023 negative test suite is **unexecuted**; bind synthetic snapshots and local loopback spy in a disposable test instance and verify mutation failure when role guards or redirect blocks are disabled.
- **`GAP-017` (`A147`)**: Isolated 3-commit SSH signing fixture (`unsigned`, `untrusted_valid`, `trusted_valid`) and protected-base CI verification loop are **unexecuted** (run locally on Git `2.34+`).
- **`GAP-018` (`A148`)**: GitHub Actions pre-review workflow (`dependency-review-action`, `codeql-action`, `diff-cover`) uses `<40-CHAR-PINNED-SHA>` placeholders and is **unexecuted**.
- **`GAP-019` (`A149`)**: Testcontainers PostgreSQL `17-alpine` transactional rollback test is **unexecuted**.
- **`GAP-022` (`A001`)**: Paired 200-task routing/workflow cost-and-regression benchmark requires local/API execution.
- **`GAP-028` (`A061`)**: Next.js `16.5.x` `updateTag` vs `revalidateTag(tag, 'max')` vs `revalidateTag(tag, { expire: 0 })` stale-read check requires local `next build && next start`.
- **`GAP-032` (`A096`)**: Electron `45.x` `preload.cjs` smoke test and negative ESM sandboxed preload probe require local Electron runtime execution.
- **`GAP-013`, `GAP-014`, `GAP-015`, `GAP-016`, `GAP-020`**: All JSONL, C#, TOML, YAML, and quantitative fixtures are **unexecuted** and labeled in prose immediately before each code fence.

## 4. Independent Pre-Existing Baseline Issues & Local-Ticket Observations (Not Counted as New Tickets)

- **Local-owned tickets reviewed in `decision-review.csv` (`observation_only_local_ticket`, `8` tickets owned by AGY)**: `GAP-023` (`A013`), `GAP-024` (`A031`), `GAP-025` (`A042`), `GAP-026` (`A044`), `GAP-027` (`A052`), `GAP-029` (`A072`), `GAP-039` (`A109`), `GAP-040` (`A120`). Zero entries in `manifest.csv`; zero double-counting.
- **Non-ticketed `DECISIONS.csv` observations (`observation_only_missing_decision`, `11` articles)**: `A002`, `A005`, `A024`, `A025`, `A081`, `A086`, `A091`, `A146`, `A152`, `A154`, `A160`.
- **Pre-existing baseline code-fence hygiene**: Baseline files `A001`, `A096` (Tauri JSON block), `A137`, `A144`, `A147`, `A148`, `A149`, `A150` contain Phase 2 `// Unexecuted example` or `"_unexecuted_example"` markers *inside* existing code fences; flagged for AGY cleanup during integration.
