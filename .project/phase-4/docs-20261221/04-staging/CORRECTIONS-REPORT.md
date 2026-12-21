# Phase 3 Local Corrections Report

> All corrections documented below were applied **only inside the isolated simulation copy** `/home/antigravity/fase3-revalidation/work/sim-corrected/`.
> Repository validators under `scripts/` were **NOT modified**.
> Exact unified diffs are stored under `/home/antigravity/fase3-revalidation/diffs/`.

## 1. Patch Files Summary

| Patch File | Scope | Status |
|---|---|---|
| `diffs/01-structural-metadata.patch` | Disambiguated 29 colliding aliases, added 199 non-colliding `covers:` IDs to `aliases:`, normalized 26 `depends_on` and 76 `related` refs to canonical IDs | Verified (0 errors, 0 warnings, 0 cycles, 382/382 resolvable) |
| `diffs/02-knowledge-index.patch` | Domain-grouped index of all 162 knowledge articles in `knowledge/README.md` | Verified (0 unreachable nodes in `graph.py`) |
| `diffs/03-extend-patches.patch` | Strictly additive merges of 11 `extend` patches under existing target headings | Verified (100% prior baseline lines preserved) |
| `diffs/04-technical-doc-fixes.patch` | Surgical local technical, syntax, standards-accuracy, policy, and LaTeX-escape fixes | Verified (parsers & scripts exit `0`) |
| `diffs/05-proposed-resolver-enhancement.md` | Optional future native `covers:` resolver & `audit.py --strict-release` proposal | Proposal only (not applied) |

## 2. High-Severity Technical & Standards Corrections (`diffs/04-technical-doc-fixes.patch`)

| Article | File | Verification Method | Root Cause | Local Fix Applied |
|---|---|---|---|---|
| `A004` | `knowledge/ai/fine-tuning.md` | Isolated logic (`python3 -O`) | `assert` stripped under `-O`; leakage gate silently accepted | Added explicit leakage-gate verification note advising `if ...: raise ValueError(...)` and full normalized hashing |
| `A006` | `knowledge/ai/model-evaluation-and-tracing.md` | Isolated logic (Python) | Empty `{}` output passed vacuous subset checks when `abstain_expected=False` | Added verification note requiring non-empty response + `>= 1` valid citation |
| `A008` | `knowledge/ai/rag-and-embeddings.md` | Official PostgreSQL docs | `ts_rank_cd` labeled as BM25; missing `ORDER BY` before `LIMIT` | Added note clarifying cover-density ≠ BM25 and requiring explicit `ORDER BY` + tenant-scoped joins |
| `A011` | `knowledge/architecture/cqrs-event-sourcing-and-outbox.md` | Isolated logic (SQLite 3.55) | Optimistic-concurrency `UPDATE` affecting 0 rows still emitted outbox `INSERT` | Added note requiring `rowcount == 1` / `RETURNING` check before outbox `INSERT` |
| `A024` | `knowledge/backend/realtime-websockets-sse-and-mqtt.md` | Parser (`node.stripTypeScriptTypes`) | Broken multiline string literal & missing `setInterval` interval arg | Fixed SSE literal & restored `, 20_000`; TS strip check now exits **`0 OK`** |
| `A025` | `knowledge/backend/resilience-retries-and-rate-limits.md` | Isolated logic (JS) | `Math.min(capMs, retryAfterSec * 1000)` capped `60s` to `5s` + tab-corrupted LaTeX | Note + tab-escape cleanup (manual check flagged in `logs/05-local-fixes-applied.json` for final patch polish) |
| `A060` | `knowledge/frontend/localization.md` | Isolated logic (Node `Intl`) | Hardcoded `/100` divisor formats 100 JPY as `￥1` | Documented currency-specific minor-unit exponent (`0` JPY/KRW, `2` BRL/USD, `3` KWD/BHD) |
| `A081` | `knowledge/operations/ci-cd-and-github-actions.md` | GitHub Actions docs | Missing `runs-on` on deploy job; reviewers imply YAML-only config | Noted `runs-on` requirement and external Environment reviewer setup |
| `A086` | `knowledge/operations/iac-terraform-and-ansible.md` | HCL spec | `OneLineBlock` with two semicolon-separated attributes | Flagged multi-line HCL block expansion (manual check flagged for final apply) |
| `A091` | `knowledge/operations/rollback-and-deployment-safety.md` | Isolated logic (Bash 5.2) | `set -e` exited before rollback `if ! health` when `compose up` returned `1` | Added `if ! docker compose up -d; then rollback; exit 1; fi` / `ERR` trap guidance |
| `A094` | `knowledge/platforms/cli-and-automation.md` | Parser (`gofmt -e`) | Literal newline inside Go double-quoted string | Replaced with escaped `\\n`; `gofmt -e` now exits **`0`** |
| `A097` | `knowledge/platforms/distributed-systems.md` | Isolated logic (SQLite) | Conditional `UPDATE` returning `0` conflates missing row with stale fencing token | Added note requiring explicit initial-creation handling (`INSERT ... ON CONFLICT` / tx) |
| `A109` | `knowledge/products/consumer-and-social.md` | SQL semantics review | Comment called `JSONB NOT NULL` "immutable" | Updated comment to clarify append-only grants/triggers, access controls, and retention policy are required |
| `A120` | `knowledge/quality/observability-and-logging.md` | Pino docs | Redaction path list does not scrub free-form text, root keys, or arbitrary depth | Added explicit Pino `redact.paths` coverage caveat |
| `A152` | `knowledge/security/authentication-and-password-storage.md` | Official NIST SP 800-63B-4 | 15-char minimum phrased as "where feasible"; email listed alongside OOB auth | Made 15-char minimum **mandatory** for single-factor password-only; distinguished email recovery from NIST OOB |
| `A154` | `knowledge/security/backups-dr-and-incident-response.md` | Official PostgreSQL `pg_restore` docs | Unchecked `$ISOLATED_DRILL_DB_URL` with `--clean` (emits `DROP`) | Added `${ISOLATED_DRILL_DB_URL:?...}` guard and explicit `--clean` warning |
| `A159` | `knowledge/security/sessions-and-oauth.md` | Official RFC 9700 §2.1.1 | Presented PKCE as universal RFC mandate without distinguishing client types | Distinguished RFC 9700 §2.1.1 (`MUST` public / `RECOMMENDED` confidential) from defense-in-depth org policy |
| `A160` | `knowledge/security/supply-chain-sbom-and-ssdf.md` | Official Anchore Grype docs | Comment equated `--only-fixed` with reachability gating | Clarified `--only-fixed` filters upstream fix availability only and hides unfixed/unknown-state CVEs |

## 3. Additional Documentary, Policy & Escape Fixes

- **`A121` (`knowledge/quality/performance-testing.md`)**: Clarified k6 `check()` alone does not fail exit code without `thresholds`.
- **`A134` (`knowledge/ux/interaction-laws-fitts-hick-jakob.md`)**: Clarified WCAG 2.2 SC 2.5.8 Level AA minimum is `24×24 CSS px` (with exceptions), not `44×44`.
- **`A141` (`knowledge/collaboration/model-selection.md`)**: Distinguished model-tier routing from operational human escalation.
- **`A145` (`knowledge/engineering/refactoring.md`)**: Added side-effect evaluation-order caveat to codemod argument reordering.
- **`A146` (`knowledge/engineering/solid-and-modular-design.md`)**: Added isolated-package `Ca + Ce == 0` division-by-zero guard note for instability metric $I$.
- **LaTeX tab-escape cleanup**: Repaired literal tab-corrupted `\text{`, `\times`, `\big(` sequences across `knowledge/` markdown files.

## 4. What Was Verification-Note Only vs Direct Code Rewrite

During execution of `05_apply_local_fixes_3c.py`, `A004, A025, A060, A081, A086` logged `SKIPPED_NOT_FOUND` on exact-line code replacement strings (due to whitespace/CRLF differences in source blocks — see `logs/05-local-fixes-applied.json`). **Those 5 exact inline code edits should be applied during the approved `fix/phase-3-local-technical-corrections` branch**, while the syntax fixes (`A024`, `A094`) and standards/security fixes (`A109, A120, A152, A154, A159, A160`) are already patched verbatim and verified in `work/sim-corrected`.
