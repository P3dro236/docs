# Independent Audit — Phase 4 Neon Delivery (`docs-neon-phase3-refinement-v2.zip`)

- Auditor: Claude (Opus 5.5), independent of the ChatGPT, Gemini Neon and Antigravity rounds.
- Audit date: 2026-12-21 (UTC). Baseline: `P3dro236/docs@3eb431d3199454387b9a604ec034cf8c6b703794` as reconstructed from the kit.
- Object: the Neon package (24 members, SHA-256 `1784fc11f0d755157a8c943947a698ce9b7c83694597eccb6af7f01620c51cb6`). Reference kit SHA-256 `321c82684426fc9662761ebc46018311b4fc6f47fc072a7fa075a61559ae54cf`.
- Nothing in the real repository was changed. All execution happened in disposable folders under `/tmp` with synthetic data.

## 1. Verdicts

**Patches fit for experimental integration (purpose branch only):** partial acceptance. 14 items are safe now (see `ACCEPTED.csv`): the Next.js invalidation patch, the Electron `.cjs` edit, the prompting, architecture and transactional-equivalence fragments, eight URL-table edits, and the trigger/decision data as review metadata. 15 items are blocked (see `BLOCKED.csv`), two of them for high-risk factual or performance defects.

**Overall readiness of the collection:** not ready for promotion. Even if every Phase-4 correction is applied, the formal target (mean ≥ 85 and ≤ 5 % of articles below 75) is not met: projected mean 84.83, 12/162 articles (7.4 %) below 75, 10 of which are outside Neon's scope. No merge to `main` is authorised by this audit.

**Bottom line on Neon's work:** structurally excellent and largely honest about what it did not execute, but its self-validation (`validation.md`: "PASS" on every row) measures form, not truth. Independent checks found two high-risk defects, one systematic encoding defect that its own validation claimed was absent, and several overstated "verified verbatim" notes.

## 2. Scope, tools and limits

| Item | Value |
|---|---|
| Tools | Shell (Python 3.13, git 2.43, OpenSSH 9.6, PostgreSQL 16.15 + pgvector 0.6.0 from Ubuntu packages, ruff 0.17.8 from PyPI), web search and page fetch (stored copies; HTTP status codes not observable), package registries (npm, PyPI, Maven Central, NuGet) |
| Not available | PostgreSQL 17/19, pgvector 0.8, pg_search, Electron, Next.js runtime, .NET, Go toolchain, GitHub Actions, publisher pages behind bot protection (ACM, SAGE, APA) |
| Kit integrity | `CHECKSUMS.sha256` 526/526 OK |
| Zip safety (both packages) | 0 absolute or parent paths, 0 symlinks, 0 executable bits, 0 case/NFC collisions, CRC OK; Neon zip 24 entries / 691,359 bytes unpacked. No externally published hash was supplied, so authorship of the Neon zip is not proven. |
| Reading coverage | All 13 fragments, all 13 proposed edits, all 32 decision rows, all control files read in full. Baseline articles: only target sections and sections touched by findings. **No claim of semantic review of the 162 articles is made.** |

## 3. Contract reconciliation

- `WORK.csv` (121) = `REMAINING-GAPS.csv` (121); external subset 96 = `NEON-EXTERNAL-GAPS-ONLY.csv` (96); manifest IDs 96/96, 0 extra, 0 local mixed in; 117 manifest rows; 117/117 hashes match member bytes; orphan members are only the 4 control documents.
- All 13 `proposed-edits.csv` rows: baseline SHA-256 matches `BASELINE.csv`, `old_exact_text` occurs exactly once, declared heading is correct, no overlapping spans. All 13 fragment target headings occur exactly once.
- Instruction conflicts and interpretation:
  1. The Neon prompt calls version pinning "M-06"; the rubric defines M-06 as "≥ 2 primary sources per article". Interpreted GAP-012 against M-07's version field and the contract text, not against M-06 as defined.
  2. G-02 in the rubric demands 382/382 manifest rows; for an incremental round it was read as 96/96 external tickets, per `00-CLAUDE.md`.
  3. The contract asks for strictly additive content but forbids "contradictory guidance"; additive-only made two superseded examples coexist with their replacements (A151, A008). Reported as F-14 rather than as a contract breach.
- Ticket outcome (`forms/tickets.csv`): A 2 partial; B 4 complete, 6 partial, 1 conflicting; C 48 complete, 2 partial; D 19 complete, 10 inconclusive, 2 conflicting; E 2 partial; 25 LOCAL kept with their owners as context.

## 4. Independent review by batch

### A — GAP-038 and GAP-021
- **GAP-038 (A008).** Tested on synthetic data. The baseline example really leaked another tenant's rows (30 of 60 returned rows) because the final join used `id` only; Neon's composite `(tenant_id, id)` join removes the leak. However, Neon's semantic CTE now orders by `vec_dist, id`, which stops PostgreSQL from using the HNSW index (Seq Scan + Sort; 11.3 ms vs 0.27 ms at 50k rows, and linear in table size). A one-line restructuring keeps the index and the deterministic order (`tests/gap038-fix.sql`). The "ORDER BY before LIMIT" negative control is not discriminating on PostgreSQL 16: the unordered baseline returned the true top-30. The `pg_search` block uses the deprecated `USING bm25` alias (access method renamed `paradedb` in 0.25), pins the version three different ways, and justifies physical backups with a property that applies to every index. Prose elsewhere in the article still calls the default lexical path "BM25".
- **GAP-021 (A151).** ASVS 5.0.0 IDs and levels for chapters 8 and 15 match the published text. The table promises state-unchanged and tampered-signature checks for API2 that the code does not contain, and the earlier status-only example remains above the new one.

### B — 11 tickets and 32 decision cases
- Verified correct: GAP-028 (Next.js docs dated 2026-11-16), GAP-013 (three Anthropic sources), GAP-014 (all tool versions on their registries), GAP-019, the Sonar 10→15 history in GAP-016, Python 3.15.3 and PostgreSQL 19 pins.
- Defects: GAP-032 claims sandboxed preloads in Electron 45 still expose `events`/`timers`/`url`; Electron 45 removed them (release notes, 2026-10-21). GAP-015 misattributes Anthropic's 4× multiplier and omits the source's warning that coding tasks rarely suit multi-agent fan-out. GAP-016's acceptance test cannot fail (ruff measures complexity 5 for the described function). GAP-017's local fixture reproduces exactly, but its CI step fails on every pull request and its key-rotation advice is defeated by backdated commits (tested). GAP-018 pins a CodeQL Action major deprecated this month. GAP-020 and GAP-022 contain control characters that corrupt every formula.
- A138 and A137 tests requested by the brief: A138's two-scale comparison is genuinely decision-changing (team boundaries, PCI isolation, blast radius) and not generic. A137's trivial-edit vs blocking-ambiguity triage asks zero questions for a fully specified edit and one decision-changing question for deletion semantics; it fits the project's Grill Me policy.
- Decision overlay: 32/32 headings exist. Two "sufficient" verdicts (A094, A097) contradict Neon's own evidence text. Eleven missing decisions were identified but routed nowhere; they deserve local tickets.

### C — triggers
124/124 missing volatile IDs covered across 50 files, 0 overlap with the 11 explicit signals, every row has version, change event, affected assumption and retest; version tokens are anchored in baseline or patch text (118/126 in baseline, 8 in Neon's own patches). Two rows are wrong because their content is wrong (Electron, RAG). The triggers sit in a side CSV averaging 560 characters each; nothing says how they enter the articles.

### D — 31 URLs, 34 occurrences
All 31 re-checked by Claude (`sources/url-reverification.csv`). Nine Neon replacements confirmed; the freedesktop "replacement" is not the server's own redirect target; the Ross Bencina entry proposes an http downgrade and wrongly narrows a correct claim; JDK 27 details could not be confirmed; nine DOI targets are registered but their publisher pages block automated reading, so their claims stay inconclusive. Neon wrote "claim verified verbatim" for pages it never fetched.

### E — 539 source keys and 232 pins
Every key reconciles (`sources/source-map-review.csv`, `sources/pins-review.csv`). But "Claim Supported" is copied from the articles' own tables, all 540 rows show the same retrieval date, and 177 of 232 "pins" are the text "rolling docs snapshot retrieved 2026-12-21" with no archived copy. Fifteen OWASP Cheat Sheet rows could have been pinned to a commit. Sources Claude actually opened are listed in `sources/sources-opened-by-claude.csv`.

## 5. Integration simulation and verifier runs

- Two disposable trees rebuilt per `01-CONTEXTO.md`; 162/162 baseline hashes verified before changes.
- Plan per file, edits applied in reverse offset order, fragments inserted at the end of their unique target section with HTML header comments stripped. Result: 13 edits applied, 13 fragments inserted, 0 conflicts. Second application: 13 edits rejected (old text absent), 13 fragments skipped (already present), tree byte-identical (`logs/integrate-pass1.json`, `logs/integrate-pass2.json`). Neon's package itself provides no duplicate guard; AGY must implement one.
- Base verifiers only (Neon scripts were not run). Before and after: `index --strict` 351 entries / 1,659 aliases, exit 0, registry bytes stable across two runs; `validate` 0 errors; `duplicates` 0 exact groups; `graph` 4,616 edges; `doctor` ok; `audit` with `UPDATED-COVERAGE.csv` exit 1 with 171 unassessed, matching the reference. Full stdout/stderr/exit codes in `logs/before/` and `logs/after/`.
- The registry is byte-identical before and after adding about 75 KB of knowledge, and no verifier flags the control characters. Green scripts here say nothing about correctness.
- 382/382 knowledge IDs resolve to an existing path through the alias registry; 357 have a heading containing their keyword (heuristic, `logs/id-resolution-382.csv`).
- Test types used, kept distinct: inspection; parser/registry checks; simulation (integration); isolated execution (PostgreSQL SQL, git SSH signing, ruff). No unit or integration test of the real repository was run.

## 6. Volume and context cost

Patched articles grow by 35–60 % (e.g. `rag-and-embeddings.md` 9.8 → 15.7 KB, `appsec-audit-vectors.md` 15.0 → 23.6 KB); the 13 files add about 75 KB (≈ 19k tokens). Across the 162 articles, front matter is 8.8 % of bytes and reference tables 10.2 %; prose averages 8.4 exclamation marks per article, at odds with the project's own unslop policy. The gain per added token is high in GAP-013/014/019/028 and low where content duplicates or contradicts what stays in place.

## 7. Rubric

Weights: rigour 30, utility 25, structure 15, policies 15, clarity 15; score = Σ weight × level / 4. Inherited Phase-3 arithmetic re-checked: 0 mismatches.

| Set | Mean | < 75 | Dim ≤ 2 | Union (no double count) | ≥ 90 |
|---|---|---|---|---|---|
| 162 inherited (Phase 3) | 84.09 | 17 (10.5 %) | 32 | 32 | 29 |
| 162 with Neon patches as delivered | 84.54 | 12 (7.4 %) | 29 | 29 | 29 |
| 162 with recommended corrections | 84.83 | 12 (7.4 %) | 25 | 25 | 29 |
| 13 patched articles, before | 76.73 | 5 | 7 | 7 | 1 |
| 13 patched articles, as delivered | 82.31 | 0 | 4 | 4 | 1 |
| 13 patched articles, corrected | 85.96 | 0 | 0 | 0 | 1 |

Revised scores are limited to the 13 patched articles and justified one by one in `forms/scores.csv`; 8 URL-edited articles keep their score; the other 141 are inherited. Formal target (mean ≥ 85, ≤ 5 % below 75): **not met**. Desirable target (mean 90): far off.

## 8. Gates (G) and metrics (M) for this round

| ID | Scope / denominator | Result | Limitation |
|---|---|---|---|
| G-01 zip safety | 24 members | pass | no external hash for authorship |
| G-02 reconciliation | 96 external tickets | pass (96/96) | rubric text says 382 |
| G-03 hashes | 117 manifest rows | pass | — |
| G-04 preservation of partial articles | 11 extend files | pass in simulation (additive only) | no triple diff with local edits (GAP-001 is human) |
| G-05 validators | full replay tree | pass (0 errors/warnings) | blind to control characters and semantics |
| G-06 duplicates/graph | full replay tree | pass | Jaccard overlap list unchanged (9 pairs) |
| G-07 licensing | — | not assessed | human/legal ticket GAP-002 |
| G-08 AGY-RETURN | counts vs manifest | pass on counts | its merge order includes blocked items |
| M-04 extend sub-requirements | 9 extend tickets (GAP-013..021) | 3/9 complete (013, 014, 019), 6 partial | target 100 %, minimum 95 %: not met |
| M-06 (as defined) | not re-measured | — | label conflict |
| M-07 citation fields | 540 supplement rows | 100 % fields present | claim support not verified |
| M-09 example labelling | 13 fragments | 13/13 labelled in prose | baseline markers inside fences remain |
| M-12 cross-artifact consistency | Neon control files | counts consistent | `validation.md` "0 control chars" false |
| M-13 expiration signals | 135 volatile IDs | 135/135 present (side file) | 2 rows wrong; not in articles yet |
| M-01–M-03, M-05, M-08, M-10, M-11 | collection-level | not re-measured | outside this incremental round |

## 9. Findings

23 findings in `FINDINGS.csv`: 2 high (both blockers, both new), 14 medium, 6 low, 1 positive. New vs prior origin is recorded per row. Blockers: F-01 Electron 45 preload API, F-02 HNSW regression, F-03 control characters, F-04 signed-commit CI step.

## 10. Divergences from earlier assessments

- Phase 3 reported the LaTeX tab corruption as repaired (A002); four baseline files still contain corrupted formulas and Neon added two more.
- Neon's `validation.md` reports PASS on 10/10 checks; this audit confirms the 7 structural ones and rejects the claims about control characters, about verified claims, and about "verified for Electron 43–45".
- Neon classifies A094 and A097 as sufficient; this audit classifies them as missing decisions.
- A coordinator note said skills cite non-existent articles; in the reconstructed tree those IDs resolve through aliases (e.g. `knowledge.quality.unit` → `regression-and-characterization-testing.md`). The wording in `skills/test/SKILL.md` is stale, not broken.

## 11. Package contents

`REPORT.md`, `ARCHITECTURE-OPINION.md`, `FINDINGS.csv`, `ACCEPTED.csv`, `BLOCKED.csv`, `AGY-NEXT.md`, `NEON-REWORK.md`, `HUMAN-DECISIONS.md`, `RESUME.md`, `INVENTORY.csv`, `forms/` (tickets, decisions, scores), `sources/` (URL re-verification, source-map review, pins review, triggers review, sources opened), `tests/` (SQL), `logs/` (verifier runs, integration passes, test logs, rubric aggregates, ID resolution, zip scan), `scripts/` (the audit's own throwaway scripts, for reproducibility).
