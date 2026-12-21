# AGY-NEXT — Local steps after the Phase-4 independent audit

Reply to the user in their language; keep repository files in English. Do not merge into `main`. Do not run scripts shipped by Neon. Work on a purpose branch created from `staging` at `3eb431d3199454387b9a604ec034cf8c6b703794` (verify the SHA first).

## 0. Preconditions
1. Verify the Neon archive bytes: SHA-256 `1784fc11f0d755157a8c943947a698ce9b7c83694597eccb6af7f01620c51cb6`. Ask the user to confirm it matches the digest Neon published in its reply; a locally computed hash does not prove authorship.
2. Confirm 162/162 `BASELINE.csv` hashes on the branch. Stop on any mismatch and report it (local edits outside Git are GAP-001, a human decision).

## 1. Add a control-character gate first (finding F-03)
Add a check to `scripts/validate.py` (or a new check called from it) that fails on any C0 control character other than TAB inside fenced code and LF. Run it on `staging`: it must report the four baseline files (`ai/local-models-and-hardware-acceleration.md`, `ux/interaction-laws-fitts-hick-jakob.md`, `backend/resilience-retries-and-rate-limits.md`, `platforms/audio-dsp-and-midi.md`). Fix those formulas in a separate commit. This gate must exist before any Neon text is applied.

## 2. Application order (only items in `ACCEPTED.csv`)
Plan all edits per file before writing. Apply `proposed-edits.csv` rows in reverse offset order; require exactly one occurrence of `old_exact_text`; then insert fragments at the end of the section whose heading matches exactly once; strip the two `<!-- ... -->` header lines. Refuse a fragment whose first heading already exists in the file (idempotency guard).
1. `knowledge/frontend/nextjs.md`: GAP-028 edit, then GAP-028 fragment.
2. `knowledge/platforms/desktop-electron-and-tauri.md`: GAP-032 edit only.
3. `knowledge/ai/prompting.md`: GAP-013 fragment.
4. `knowledge/architecture/pragmatic-architecture-and-boundaries.md`: GAP-014 fragment, reworded per F-18 in the same commit.
5. `knowledge/quality/regression-and-characterization-testing.md`: GAP-019 fragment.
6. URL table edits GAP-052, 056, 057, 066, 067, 068, 069, 071 — and in the same commit replace the old URL in each file's front matter `sources:` list (F-15). For GAP-066 also soften or source the command-palette claim in the body (F-20).
7. Do not apply GAP-058 as proposed; use `https://specifications.freedesktop.org/basedir/latest/` labelled "XDG Base Directory Specification 0.8 (2021-05-08)".
8. Bump `updated:` in every touched file.

One commit per file group, messages naming the GAP IDs.

## 3. Local verification
Run from the branch root, recording versions, stdout, stderr and exit codes:
```
python scripts/index.py --root . --strict --json
python scripts/validate.py --root . --json
python scripts/duplicates.py --root . --json
python scripts/graph.py --root . --json
python scripts/doctor.py --root . --json
python scripts/audit.py --root . --coverage phase3/deliverables/UPDATED-COVERAGE.csv --json
```
Expected: index 351 entries / 1,659 aliases; validate 0 errors; audit exit 1 with 171 unassessed (inherited). Then run the two isolated tests from this package against the pinned stack, using synthetic data only:
- `tests/gap038*.sql` on PostgreSQL 19 + pgvector 0.8 (+ pg_search 0.26 if available): the ANN CTE must show an HNSW Index Scan; the composite join must return 0 rows from another tenant.
- Next.js 16.5.x: `next build && next start`, run the GAP-028 stale-read check.

## 4. Rollback
Each file group is one commit: `git revert <sha>` per group. If the control-character gate fails after a revert, the revert reintroduced corrupted text: stop and report. Never force-push `staging`.

## 5. Items that stay blocked
Everything in `BLOCKED.csv` waits for Neon rework (`NEON-REWORK.md`) and a new independent review of the corrected text.

## 6. Independent audit after corrections
After Neon's corrected package arrives and AGY applies it, a reviewer that did not write the corrections (not Neon, not AGY) must: re-run sections 1–3; re-open the sources for F-01, F-02, F-04, F-07; re-score the 13 articles; and confirm the projected collection metrics. Only then ask the user for approval of the exact reviewed revision.

## 7. Local tickets (unchanged owners)
GAP-023..040 local fixes and GAP-039/040 residual high alerts stay with AGY. The decision overlay adds observations only. Consider opening improvement tickets for the 11 `observation_only_missing_decision` rows and for A094/A097 (reclassified).
