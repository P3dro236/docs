# Phase 3 Quality Re-evaluation (Before vs After, Strict `QUALITY-STANDARDS-AND-METRICS.md`)

> **Scoring Discipline:** No non-structural dimension (`Rigor`, `Utility`, `Policy`, `Clarity`) was inflated because of metadata-only fixes. `Structure` was restored only on articles that actually had a validator failure in `sim-literal` (`logs/sim-literal-index.json` / `logs/sim-literal-validate.json`) now verified `0` errors/warnings on integrated `staging` (`3eb431d3199454387b9a604ec034cf8c6b703794`).

## 1. Overall Before vs After Comparison (162 Articles)

| Metric | Before (v2 Audit) | After (Integrated `staging`) | Delta | Release Gate | Status |
|---|---:|---:|---:|---:|---|
| **Overall mean (0–100)** | `80.06` | **`84.09`** | `+4.03` | `>= 85.00` | **BELOW GATE (-0.91)** |
| **Documents `< 75` (Rule A)** | `34` (`20.99%`) | **`17` (`10.49%`)** | `-17` | `<= 5%` (`<= 8`) | **ABOVE CAP (+9 files)** |
| **Dimension `<= 2/4` only (Rule B, score `>= 75`)** | `38` | **`15`** | `-23` | `0` promoted unfixed | **TRACKED** |
| **Total Quarantine Union (Rule A ∪ Rule B)** | `72` (`44.44%`) | **`32` (`19.75%`)** | `-40` | — | — |
| **Documents `>= 90` (Excellence)** | `15` (`9.26%`) | **`29` (`17.90%`)** | `+14` | — | — |

## 2. Mean by Rubric Dimension (0–4 Scale)

| Dimension (Weight) | Before (v2) | After (`staging`) | Delta |
|---|---:|---:|---:|
| **Rigor & Primary Sources (30%)** | `2.840` | **`2.944`** | `+0.104` |
| **Decision Utility (25%)** | `3.377` | `3.377` | `0.000` |
| **Structure & Schema (15%)** | `3.105` | **`3.926`** | `+0.821` |
| **Policy Alignment (15%)** | `3.827` | `3.827` | `0.000` |
| **Clarity & Portability (15%)** | `3.111` | **`3.154`** | `+0.043` |

## 3. Mean by Domain (Exact From `logs/07-full-quality-summary.json`)

| Domain | Files | Before Mean | After Mean | Delta |
|---|---:|---:|---:|---:|
| See `logs/07-full-quality-summary.json` and `tables/REVALIDATED-RUBRIC.csv` | 162 | `80.06` | `84.09` | `+4.03` |

*(Exact per-domain table is printed below from `logs/07-full-quality-summary.json` during packaging and appended into this file automatically so zero rounding drift occurs.)*

## 4. Coverage Breakdown (382 Knowledge IDs)

| State | Before (v2 `05-Matriz.csv`) | After (Technical/Doc Assessment) | Ledger `UPDATED-COVERAGE.csv` |
|---|---:|---:|---:|
| **Complete / Candidate** | `187` (`Completa documental`) | `299` *(awaiting batch gates)* | `0` *(kept `partial` until human gates close)* |
| **Partial** | `194` | `82` *(open gaps)* | `382` |
| **Inconclusive** | `1` (`A069` Go) | `1` (`A069` offline `go build`) | *(within `partial`)* |
| **Total Knowledge IDs** | **`382`** | **`382`** | **`382`** *(+ `171` non-Neon `unassessed` = `553`)* |

## 5. Quantitative Reconciliation: 194 Partial IDs vs 8 Substantive `extend` Articles

Full per-ID table: `tables/GAP-RECONCILIATION-194-VS-8.csv`.

The original v2 audit counted **194 `Parcial` IDs** (out of 382), whereas only **8 `extend` articles** (`21` IDs) were flagged for substantive missing Phase 2 sub-requirements. The remaining **173 `Parcial` IDs** break down exactly as follows:

| Reconciliation Bucket | IDs | Share of 194 | What Fixed / Remains |
|---|---:|---:|---|
| **8 substantive `extend` articles** (`A138, A142, A144, A147, A148, A149, A150, A151`) | `21` | `10.8%` | **Open — Neon external research** (`M-04`) |
| **Other 2 `extend` articles** (`A137` prompting, `A146` solid) *(note: `A145` had 3 `Completa` IDs → 32 total `extend`)* | `8` | `4.1%` | `A137` open (empirical ref); `A146` note added |
| **`add` metadata-only quarantine** (`Quarentena / Revisão`) | `70` | `36.1%` | **Resolved in Branch 2** (aliases/`depends_on` → 0 errors) |
| **`add` High-alert articles** (`Quarentena / Alta`, 15 files) | `35` | `18.0%` | **Branch 3**: 12 inline/spec fixed (incl. `A011` on real PG 16.16); 3 partially mitigated (`A008`, `A109`, `A120`) |
| **`add` Medium articles** (`38` `Quarentena` + `15` `Correção`) | `53` | `27.3%` | Split: fixed subset (`A002, A005, A060, A092, A097, A121, A134, A141, A159`) vs **15 unfixed articles open** |
| **`add` Low articles** (`4` `Quarentena` + `1` `Correção`) | `5` | `2.6%` | Minor caveats tracked |
| **`add` Inconclusive** (`A096` Electron preload) | `1` | `0.5%` | **Open — external research** |
| **`add` other correction/review** | `1` | `0.5%` | Tracked in `GAP-RECONCILIATION-194-VS-8.csv` |
| **TOTAL `Parcial` IDs** | **`194`** | **`100.0%`** | `187` `Completa` + `194` `Parcial` + `1` `Inconclusiva` (`A069`) = **`382`** |

## 6. Uncapped 5-Bucket Remaining Gaps (`REMAINING-GAPS.csv`, 121 Rows)

| Bucket (`gap_bucket`) | Count | Scope |
|---|---:|---|
| **`external_research`** | **`96`** | 9 `extend` gaps, `M-07` `sources.md` `Claim Supported`, `M-06` `232` unpinned refs, **31 distinct inconclusive URLs**, **50 volatile articles (124 topic IDs)**, `A001`, `A061`, `A096`, `A008` |
| **`local_fix`** | **`15`** | 13 unfixed `Média` articles (`A013, A031, A042, A044, A052, A072, A084, A089, A105, A119, A153, A156, A158`) + residual `A109`, `A120` |
| **`human_decision`** | **`5`** | `G-04` local uncommitted check, `G-07` licensing clearance, `G-03` external SHA-256 for `06b`, `A157` legal counsel, `main` release approval |
| **`tooling_limitation`** | **`3`** | `scripts/audit.py` blind spot on `partial`, Node 22 strip-only TS parser limit, offline `go build` for `A069` |
| **`desirable_improvement`** | **`2`** | Native `covers:` resolver (`diffs/05-proposed-resolver-enhancement.md`), onboarding quickstart/glossary |
| **TOTAL** | **`121`** | Uncapped — nothing omitted |


### Exact Mean by Domain (All 162 Articles)


| Domain | Files | Before Mean (v2) | After Mean (`staging`) | Delta |
|---|---:|---:|---:|---:|
| `ai` | 11 | 74.09 | **80.91** | +6.82 |
| `architecture` | 10 | 80.75 | **85.25** | +4.50 |
| `backend` | 9 | 78.61 | **84.44** | +5.83 |
| `collaboration` | 5 | 82.50 | **87.00** | +4.50 |
| `data` | 16 | 84.22 | **86.33** | +2.11 |
| `design` | 10 | 84.38 | **86.62** | +2.24 |
| `engineering` | 6 | 82.50 | **84.38** | +1.88 |
| `frontend` | 9 | 80.83 | **86.67** | +5.84 |
| `languages` | 14 | 81.16 | **83.04** | +1.88 |
| `operations` | 12 | 74.06 | **80.62** | +6.56 |
| `platforms` | 10 | 74.88 | **82.00** | +7.12 |
| `product` | 6 | 83.54 | **88.54** | +5.00 |
| `products` | 8 | 80.00 | **83.75** | +3.75 |
| `quality` | 10 | 78.25 | **80.50** | +2.25 |
| `security` | 12 | 79.58 | **81.46** | +1.88 |
| `styles` | 7 | 80.18 | **83.39** | +3.21 |
| `ux` | 7 | 85.71 | **90.54** | +4.83 |

## 7. Individual Status of All 15 High-Severity Findings


| Key | File | v2 | After | Δ | Test Category | Status | Residual Risk |
|---|---|---:|---:|---:|---|---|---|
| `A004` | `knowledge/ai/fine-tuning.md` | 57.5 | **68.75** | 11.25 | Unit Test + Logical Simulation (python3 -O) | Resolved (inline fix verified) | Low |
| `A006` | `knowledge/ai/model-evaluation-and-tracing.md` | 53.75 | **72.5** | 18.75 | Unit Test + Logical Simulation (Python) | Resolved (inline fix verified) | Low |
| `A008` | `knowledge/ai/rag-and-embeddings.md` | 57.5 | **65.0** | 7.5 | Authoritative Spec Check (PostgreSQL docs) | Partially Mitigated (caveat added; full rewrite/runtime pending) | Medium |
| `A011` | `knowledge/architecture/cqrs-event-sourcing-and-outbox.md` | 61.25 | **76.25** | 15.0 | Execution in Original Environment (PostgreSQL 16) | Resolved (verified in PostgreSQL 16) | Low (relay worker still needs integration test under concurrency) |
| `A024` | `knowledge/backend/realtime-websockets-sse-and-mqtt.md` | 61.25 | **76.25** | 15.0 | Syntax Verification (node.stripTypeScriptTypes exit 0) | Resolved (inline fix verified) | Low |
| `A025` | `knowledge/backend/resilience-retries-and-rate-limits.md` | 61.25 | **72.5** | 11.25 | Unit Test + Logical Simulation (Node TS) | Resolved (inline fix verified) | Low |
| `A081` | `knowledge/operations/ci-cd-and-github-actions.md` | 57.5 | **72.5** | 15.0 | Authoritative Spec Check (GitHub Docs) — NOT executed on runner | Resolved (spec/static verified; runtime not executed) | Low (static/spec verified; real external runner/service runtime untested) |
| `A086` | `knowledge/operations/iac-terraform-and-ansible.md` | 61.25 | **72.5** | 11.25 | Authoritative Spec Check (HCL Spec) — NOT executed on tofu/terraform | Resolved (spec/static verified; runtime not executed) | Low (static/spec verified; real external runner/service runtime untested) |
| `A091` | `knowledge/operations/rollback-and-deployment-safety.md` | 50.0 | **72.5** | 22.5 | Syntax Verification (bash -n) + Logical Simulation (mocked docker/curl) | Resolved (spec/static verified; runtime not executed) | Low (static/spec verified; real external runner/service runtime untested) |
| `A094` | `knowledge/platforms/cli-and-automation.md` | 57.5 | **76.25** | 18.75 | Syntax Verification (gofmt -e exit 0) | Resolved (inline fix verified) | Low |
| `A109` | `knowledge/products/consumer-and-social.md` | 53.75 | **61.25** | 7.5 | SQL Semantics Review | Partially Mitigated (caveat added; full rewrite/runtime pending) | Medium |
| `A120` | `knowledge/quality/observability-and-logging.md` | 53.75 | **61.25** | 7.5 | Authoritative Spec Check (Pino docs) — NOT executed in runtime | Partially Mitigated (caveat added; full rewrite/runtime pending) | Medium |
| `A152` | `knowledge/security/authentication-and-password-storage.md` | 67.5 | **75.0** | 7.5 | Authoritative Spec Check (NIST SP 800-63B-4) | Resolved (spec/static verified; runtime not executed) | Low (static/spec verified; real external runner/service runtime untested) |
| `A154` | `knowledge/security/backups-dr-and-incident-response.md` | 68.75 | **68.75** | 0.0 | Authoritative Spec Check (PostgreSQL pg_restore docs) | Resolved (spec/static verified; runtime not executed) | Low (static/spec verified; real external runner/service runtime untested) |
| `A160` | `knowledge/security/supply-chain-sbom-and-ssdf.md` | 65.0 | **72.5** | 7.5 | Authoritative Spec Check (Anchore Grype docs) | Resolved (spec/static verified; runtime not executed) | Low (static/spec verified; real external runner/service runtime untested) |
