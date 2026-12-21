# Next Audit Handoff — Phase 3 (`P3dro236/docs`)

## 1. Current State & Approval Gate

- **Original checkout (`/home/antigravity/P3dro236/docs`)**: Clean `main` (`82528c9de10477ff61af53c3af18615d9556f002`). **Not modified.**
- **Simulation baseline**: `staging` (`0b041e00882253f23a861bb32b64cae3a58a7331`, `VERSION 0.1.0`).
- **Release status**: **HOLD** — do not merge to `staging` as "complete" or promote to `main` until blockers below are closed and an independent reviewer re-audits the applied branches.

## 2. Blockers vs Improvements

| Priority | Item | Owner | Verification Test | Expected | Actual (Simulation) | Residual Risk |
|---|---|---|---|---|---|---|
| **Blocker** | `G-04` user-local triple-diff | User | Confirm no uncommitted local edits outside Git against `staging 0b041e00` | 0 overwritten local lines | Baseline proxy used (`main` only on VM) | Medium (only if local unpushed edits exist) |
| **Blocker** | `G-07` licensing & redistribution clearance | User / Legal | Review original sources & sign off no verbatim copyrighted redistribution | Signed clearance | Inconclusive | High if published publicly |
| **Blocker** | `G-03` independent SHA-256 for `docs-neon-batch-06b.zip` | User / Maintainer | Compare out-of-band download hash against `7d1f73a1...0ebee2a` | Exact match | Self-attested only in `AGY-RETURN.md` | Low–Medium |
| **Blocker** | Rubric mean `>= 85` & `<= 5%` below `75` | Gemini Neon + Reviewer | Re-run independent 162-article rubric after refinement | Mean `>= 85`, `<= 8` files `< 75` | Mean `84.32`, `18` files `< 75` | Medium |
| **Blocker** | `M-04`, `M-06`, `M-07`, `M-13` | Gemini Neon | Verify `REMAINING-GAPS.csv` closure (`69` rows) | `M-04 >= 31/32`, `M-06/M-07 >= 98%`, `M-13 >= 75%` | All 4 open | Medium |
| **Blocker** | `A157` legal review (LGPD/GDPR) | Qualified Legal Counsel | Review privacy article claims | Signed counsel memo | Technical disclaimer present only | High for regulatory reliance |
| **Improvement** | Finish 5 exact inline code edits (`A004, A025, A060, A081, A086`) | AGY (in approved fix branch) | Re-run `04_programmatic_audit_3c.py` + `04_synthetic_logic_tests.py` | Clean inline code & tests pass | Notes applied; inline hunks flagged `SKIPPED_NOT_FOUND` | Low |
| **Improvement** | Native `covers:` resolver & `audit.py --strict-release` | Maintainer (separate branch) | Implement `diffs/05-proposed-resolver-enhancement.md` + negative control | `audit.py --strict-release` exits `1` on `partial` | `audit.py` exits `0` on `partial` | Low–Medium |

## 3. Post-Approval Execution Sequence (Branches from `staging`)

1. Verify `git status` is clean and fetch latest `origin/staging` (`0b041e00882253f23a861bb32b64cae3a58a7331`).
2. Create single-purpose branch `docs/phase-3-import-content` from `staging`:
   - Copy 151 `add` files (verify 0 collisions).
   - Apply `diffs/03-extend-patches.patch` (11 additive `extend` merges).
3. Create `fix/phase-3-structural-metadata` from that branch (or merge sequentially into `staging`):
   - Apply `diffs/01-structural-metadata.patch` + `diffs/02-knowledge-index.patch`.
   - Run `python3 scripts/index.py --root . --strict --json` twice and confirm byte-identical `registry/*`.
   - Confirm `validate.py`, `duplicates.py`, `graph.py`, `doctor.py` all exit `0`.
4. Create `fix/phase-3-local-technical-corrections`:
   - Apply `diffs/04-technical-doc-fixes.patch` plus the 5 inline code hunks (`A004, A025, A060, A081, A086`).
   - Verify `A024` (`node.stripTypeScriptTypes` exit `0`) and `A094` (`gofmt -e` exit `0`).
5. **Independent Re-Audit** before promoting `staging` → `main`. Never merge into `main` without explicit user approval.

## 4. Rollback Procedure

- Each phase change lives on an isolated branch derived from `staging` (`0b041e00882253f23a861bb32b64cae3a58a7331`).
- To roll back any branch before merge: simply delete the branch or `git checkout staging`.
- To roll back after merge into `staging`: `git revert -m 1 <merge-commit-sha>` (never force-push shared branches).

## 5. Sign-Off Checklist

- [ ] `G-04` user-local uncommitted edits checked (or confirmed none exist)
- [ ] `G-03` external SHA-256 confirmed for `docs-neon-batch-06b.zip`
- [ ] `G-07` licensing/redistribution clearance signed
- [ ] `NEON-REFINEMENT-PROMPT.md` round returned and independently re-audited
- [ ] All 6 scripts green on `staging` (including `audit.py` with finalized coverage ledger)
- [ ] Explicit user approval granted for any merge into `main`
