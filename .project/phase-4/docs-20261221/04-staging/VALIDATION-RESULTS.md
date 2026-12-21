# Phase 3 Validation Results — Integrated `staging` (`3eb431d3199454387b9a604ec034cf8c6b703794`)

> **Repository:** `https://github.com/P3dro236/docs/tree/staging`
> **Staging base:** `0b041e00882253f23a861bb32b64cae3a58a7331` (`VERSION 0.1.0`)
> **Integrated `staging`:** `3eb431d3199454387b9a604ec034cf8c6b703794` (pushed to `origin/staging`, NO force push)
> **`main`:** `82528c9de10477ff61af53c3af18615d9556f002` (**UNTOUCHED**)
> **`scripts/` diff vs base:** `0` lines (validators NOT modified or weakened)

## 1. All 6 Repository Validators on Integrated `staging`

| Validator Command | Input / Ledger | Exit Code | Status | Counts / Findings |
|---|---|---:|---|---|
| `python3 scripts/index.py --root . --strict --json` (Run 1) | Repo tree | **`0`** | `ok` | `351` entries, `1,659` aliases, **`0` warnings** |
| `python3 scripts/index.py --root . --strict --json` (Run 2) | Repo tree | **`0`** | `ok` | `351` entries, `1,659` aliases, **`0` warnings**, **byte-identical** |
| `python3 scripts/validate.py --root . --json` | Repo tree | **`0`** | `ok` | **`0` findings** (`0` errors, `0` warnings) |
| `python3 scripts/duplicates.py --root . --json` | Repo tree | **`0`** | `ok` | **`0` exact duplicates** |
| `python3 scripts/graph.py --root . --json` | Repo tree | **`0`** | `ok` | **`0` unreachable nodes** |
| `python3 scripts/doctor.py --root . --json` | Repo tree | **`0`** | `ok` | `7 ok`, `7 unavailable` (optional CLIs), `0 failed` |
| `python3 scripts/audit.py --root . --coverage extracted/COVERAGE.csv --json` | Original unassessed CSV (553 rows) | **`1`** | `failed` | `773` findings: `553` `audit.coverage_unassessed`, `220` `audit.coverage_gap` |
| `python3 scripts/audit.py --root . --coverage deliverables/UPDATED-COVERAGE.csv --json` | Honest Phase 3 CSV (553 rows) | **`1`** | `failed` | **`171` findings**: `171` `audit.coverage_unassessed` (exact 171 non-Neon rows), **`0` `audit.coverage_gap`** |

> **Honest Note on `audit.py`:** `scripts/audit.py` exits `1` on `UPDATED-COVERAGE.csv` strictly because the 171 non-Neon rows remain honestly marked `unassessed`. It does **not** flag the 382 `partial` rows (proven by negative control `logs/audit-negative-control-partial.json`, which exited `0`). Neither the ledger nor `audit.py` was altered to force an artificial pass.

## 2. Updated Hard Gates (`G-01` .. `G-08`)

| Gate | Requirement | Before (`sim-literal`) | After (`staging 3eb431d`) | Status |
|---|---|---|---|---|
| `G-01` | ZIP security (0 traversal/symlink/exec/collisions) | PASS | **PASS** | Closed |
| `G-02` | 1:1 reconciliation (`382/382` IDs) | PASS | **PASS** | Closed |
| `G-03` | SHA-256 content integrity | PASS (note) | **PASS (note)** | `382/382` match; external hash for `06b` still human-pending |
| `G-04` | Triple-diff of 11 `extend` articles | PARTIAL | **PARTIAL** | 100% `staging` lines preserved; user local check outside Git pending |
| `G-05` | `validate.py` & `index.py --strict` = 0 | FAIL (29 / 26) | **PASS (0 / 0)** | Closed |
| `G-06` | `duplicates.py` & `graph.py` clean | PASS | **PASS** | Closed |
| `G-07` | Licensing & originality clearance | INCONCLUSIVE | **INCONCLUSIVE** | Human/legal sign-off required |
| `G-08` | `AGY-RETURN.md` 5 gates & numeric consistency | PASS (caveat) | **PASS (caveat)** | Filename `01a.zip` vs `01a-download.zip` (identical SHA) |

## 3. Updated KPIs (`M-01` .. `M-13`)

| KPI | Target | Observed on `staging 3eb431d` | Status |
|---|---|---|---|
| `M-01` | P1 `>= 95%` | `106/106` declared (`partial` pending batch gates) | Gate-Pending |
| `M-02` | P2 `>= 85%` | `226/226` declared | Gate-Pending |
| `M-03` | P3 `>= 70%` | `50/50` declared | Gate-Pending |
| `M-04` | `extend` `>= 31/32` | 8 substantive `extend` articles (`21` IDs) + `A137` open | **FAIL** |
| `M-05` | 151 `add` with 6/6 headings | `151/151` | **PASS** |
| `M-06` | Versioned primary refs (`>= 98%`) | **`232` local ref rows** still use `current`/`latest`/`living` (`tables/UNPINNED-REFS.csv`) | **FAIL / NEEDS PINNING** |
| `M-07` | Citation completeness incl. `claim` (`>= 98%`) | Local: `568/568`; batch `sources.md`: `0/539` have `Claim Supported` column | **FAIL (schema)** |
| `M-08` | Counterexample + alt + migration (`100%`) | `151/151` | **PASS** |
| `M-09` | Zero stubs & non-executed marks | `0` real stubs (3 regex false positives refuted) | **PASS** |
| `M-10` | Multi-ID `covers` + headings (`100%`) | `382/382` mapped & resolvable via `catalog.json` + `aliases.json` | **PASS** |
| `M-11` | `core/*` policy adherence (`100%`) | Improved (`A134`, `A141`, `A152`, `A159`); `A157` legal review pending | **PARTIAL** |
| `M-12` | Cross-artifact consistency | 15 batches, 162 docs, 382 IDs reconciled | **PASS** |
| `M-13` | Volatile domains w/ review trigger (`>= 75%`) | From `16-Expiração.csv`: **`11 / 135`** explicit (`8.1%`), `8` indirect, **`116` unverified** (`124` topics across `50` articles open) | **FAIL** |

## 4. Strict Rubric Summary

- **Mean:** `80.06` → **`84.09 / 100`** (gate `>= 85.00`; **-0.91**)
- **Rule A (`< 75`):** `34` (`20.99%`) → **`17` (`10.49%`)** (cap `<= 5%`, i.e. `<= 8`)
- **Rule B (`dim <= 2/4` only, score `>= 75`):** `38` → **`15`**
- **Excellence (`>= 90`):** `15` (`9.26%`) → **`29` (`17.90%`)**
- Full details: `QUALITY-REEVALUATION.md`, `TEST-INTEGRITY-REPORT.md`, `tables/REVALIDATED-RUBRIC.csv`, `tables/HIGH-ALERTS-15-STATUS.csv`.
