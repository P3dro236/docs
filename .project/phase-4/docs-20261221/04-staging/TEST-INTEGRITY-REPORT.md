# Phase 3 Test Integrity Report

> **Strict Classification Rule:** Every check executed in Phase 3 is separated into its exact verification category. A syntax check is NEVER reported as a unit test; a logical simulation (or mock) is NEVER reported as execution in the original technology runtime.

## 1. Summary by Verification Category

| Category | Definition | Tests Executed |
|---|---|---|
| **1. Syntax Verification** | Parser/AST/formatter validation without executing behavior | Python `ast.parse`, Node 22 `stripTypeScriptTypes` (`A024`, full corpus scan), `bash -n` (`A091`), `gofmt -e` (`A069`, `A094`), `json.loads` |
| **2. Logical Simulation** | Synthetic in-memory/mocked reproduction of control flow or edge conditions | `A004` (`python3 -O` assert stripping), `A006` (vacuous `{}` subset check), `A025` (`Retry-After` cap math), `A060` (Node `Intl.NumberFormat` JPY), `A091` (mocked `docker`/`curl` under `set -euo pipefail`), `A097` (SQLite conditional `UPDATE` 0-row ambiguity), `A146` (`Ca+Ce==0` division by zero) |
| **3. Unit Test** | Direct execution of functions extracted verbatim from patched documents | `A004` (`validate_sft_split` under `python3 -O` with temp JSONL), `A006` (`score_rag_case` with `{}`), `A025` (`computeBackoffMs(1, 60, 100, 5000)` → `-1`), `A060` (`formatCurrency(100, 'JPY', 'ja-JP', 0)` → `￥100`) |
| **4. Integration Test** | Repository-wide multi-component pipeline checks | All 6 unmodified `scripts/*.py` on `base-run`, `sim-literal`, and integrated `staging` (`3eb431d`); double-rebuild `index.py --strict` byte-identical idempotency; `382/382` topic lookup via `registry/catalog.json` + `registry/aliases.json`; `audit.py` negative control |
| **5. Execution in Original Technology Environment** | Executed directly inside the real target runtime/engine | **`A011` on real disposable PostgreSQL 16.16** (`logs/test-a011-postgres16.json`). **Not executed** for Go external module (`A069` offline), GitHub Actions runners (`A081`), OpenTofu/Ansible (`A086`), Docker Compose services (`A091`), k6 (`A121`), Pino (`A120`), Grype (`A160`), Valkey/Redis Lua, Electron (`A096`). |

## 2. Highlighted Real-Runtime Tests

### `A011` — PostgreSQL 16.16 Disposable Cluster (`logs/test-a011-postgres16.json`)
- **Environment:** `PostgreSQL 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)` disposable user-owned cluster (`/tmp/pg16-a011-test`, Unix socket only, stopped and deleted immediately after test).
- **Case 1 (Original Neon 2-statement SQL, version mismatch `2 != 1`):**
  - `UPDATE 0` (no error raised) → `INSERT 0 1` → `COMMIT` → `order_ver=2|status=open`, **`outbox_count=1`** *(ghost event reproduced natively in PostgreSQL 16.16)*.
- **Case 2 (Patched Branch 3 PostgreSQL writable CTE, version mismatch `2 != 1`):**
  - `INSERT 0 0` → `COMMIT` → `order_ver=2|status=open`, **`outbox_count=0`** *(ghost event eliminated)*.
- **Case 3 (Patched Branch 3 PostgreSQL writable CTE, matching version `2 == 2`):**
  - `INSERT 0 1` → `COMMIT` → `order_ver=3|status=paid`, **`outbox_count=1`**.
- **Residual limit:** Concurrent relay workers (`FOR UPDATE SKIP LOCKED`) were not load-tested in parallel sessions.

### `A069` — Go 1.24.3 Verification (`logs/test-a069-go124.json`)
- **File:** `knowledge/languages/go.md` (the single `Inconclusiva` ID in v2 audit).
- **Syntax Verification (`gofmt -e`):** **`exit 0`** (valid Go syntax).
- **Compilation (`go build .` offline):** **`exit 1`** — `no required module provides package golang.org/x/sync/errgroup` (external module unavailable offline; snippet also targets Go `1.27` vs VM Go `1.24.3`).
- **Classification:** **Syntax Verified only**; compilation/runtime remains **Inconclusive offline** (recorded honestly in `REMAINING-GAPS.csv` as `tooling_limitation`).

## 3. Technologies Explicitly NOT Executed in Original Runtime

The following examples remain **authoritative-doc/syntax/simulation verified only** and are NOT claimed as runtime-tested:
- GitHub Actions workflow execution (`A081`, `A160` CI YAML)
- OpenTofu / Terraform / Ansible execution (`A086`)
- Live Docker Compose daemon rollout/rollback (`A091`)
- Valkey / Redis atomic Lua GCRA (`A025`)
- Pino runtime log redaction (`A120`)
- k6 load runner exit codes (`A121`)
- `pg_restore --clean` against live backup archive (`A154`)
- Anchore Grype CLI scanner (`A160`)
- Electron sandboxed preload ESM behavior (`A096`)
