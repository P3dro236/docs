# AGY-RETURN — Final Phase 4 Neon Refinement Package (`docs-neon-phase3-refinement.zip`)

## Delivery Summary & Exact Counts
- **Archive**: `docs-neon-phase3-refinement.zip` (final ZIP SHA-256 published separately in the conversation response after closing the archive)
- **Baseline pinned**: `P3dro236/docs` @ `3eb431d3199454387b9a604ec034cf8c6b703794`
- **External research tickets reconciled in `manifest.csv`**: **`96 / 96`** unique IDs (`0` pending batches, `0` local tickets mixed in; `117` total manifest rows)
  - Batch A (`2`): `GAP-038` (`A008`), `GAP-021` (`A151`)
  - Batch B (`11` + `32/32` `DECISIONS.csv`): `GAP-013`..`GAP-020`, `GAP-022`, `GAP-028`, `GAP-032`
  - Batch C (`50`): `GAP-072`..`GAP-121` (`expiration-triggers.csv`: `124` distinct missing volatile topic IDs across `50` files + `11` preserved explicit signals = `135 / 135`)
  - Batch D (`31`): `GAP-041`..`GAP-071` (`url-verification.csv`: `31` distinct URLs / `34` occurrences; `9` broken/moved URLs fixed in `proposed-edits.csv`)
  - Batch E (`2`): `GAP-011` (`sources-supplement.csv`: `540` consolidated canonical sources + `source-map.csv`: `539 / 539` rows) and `GAP-012` (`pins.csv`: `232 / 232` rows, `2` baseline anomalies flagged honestly)
- **Total packaged members**: `24` text files (`13` additive fragments in `content/GAP-NNN/` + `11` root governance/data files)

## Mandatory 5-Gate Import & Merge Order for AGY

1. **Gate 1 — Quarantine & Integrity Inspection**:
   - Extract `docs-neon-phase3-refinement.zip` into an isolated quarantine directory.
   - Verify the archive SHA-256 against the digest published in the final response.
   - Confirm zero symlinks, zero executables, zero path traversal, zero BOMs, and verify all `117` SHA-256 hashes in `manifest.csv` against extracted member bytes.
2. **Gate 2 — Baseline & Reconciliation Check**:
   - Confirm local `staging` matches commit `3eb431d3199454387b9a604ec034cf8c6b703794` (`BASELINE.csv`).
   - Verify `96 / 96` unique external `gap_id`s in `manifest.csv`, `539 / 539` rows in `source-map.csv`, `232 / 232` rows in `pins.csv`, `31 / 31` URLs (`34` occurrences) in `url-verification.csv`, `124 / 124` missing triggers across `50` files in `expiration-triggers.csv`, and `32 / 32` rows in `decision-review.csv`.
3. **Gate 3 — Purpose Branch Application (Strict Merge Order)**:
   - Create a dedicated purpose branch from `staging` (never edit `main` directly).
   - **Step 3a (`proposed-edits.csv` — `13` non-overlapping edits)**: Apply `GAP-038` (`A008`), `GAP-022` (`A001`), `GAP-028` (`A061`), `GAP-032` (`A096`), plus the `9` Batch D broken/moved URL table fixes (`GAP-052`, `GAP-056`, `GAP-057`, `GAP-058`, `GAP-066`, `GAP-067`, `GAP-068`, `GAP-069`, `GAP-071`). Verify every `old_exact_text` occurs exactly once before replacing, and sync the corresponding YAML frontmatter `sources:` entries for the `9` Batch D URL fixes.
   - **Step 3b (`content/GAP-NNN/*.md` — `13` strictly additive fragments)**: Insert each fragment additively beneath its exact `target_heading` recorded in `manifest.csv`. Never overwrite full baseline files or drop normalized frontmatter (`id`, `aliases`, `covers`, `depends_on`, `related`).
   - **Step 3c (Metadata & Pin Integration)**: Review and apply `pins.csv` (`232` rows — prioritizing the `14` PostgreSQL `/docs/19/` pins, `2` Python `3.15.3` pins, `1` AsyncAPI `v3.1.0` pin, `7` Batch D replacements, and resolving the `2` flagged rows `A161` historical OWASP page & `A071` ES2027 draft drift), `expiration-triggers.csv` (`124` topic triggers while preserving the `11` existing explicit signals verbatim), and `sources-supplement.csv` / `source-map.csv`.
4. **Gate 4 — Local Structural, HTTP, and Runtime Revalidation**:
   - Run repository validators:
     - `python scripts/validate.py --root . --json`
     - `python scripts/index.py --root . --strict --json`
     - `python scripts/duplicates.py --root . --json`
     - `python scripts/graph.py --root . --json`
   - Run local HTTP/TLS probes for `url-verification.csv` items flagged in `unresolved.md` (`GAP-041`, `GAP-061`, `GAP-065`, `GAP-070`, and bot-blocked DOI hosts).
   - Execute all local runtime negative tests listed in `unresolved.md` (especially P1 residual high alerts `GAP-038`/`A008`, plus AGY-owned local residual high alerts `GAP-039`/`A109` and `GAP-040`/`A120`, and `GAP-021`/`A151`, `GAP-017`/`A147`, `GAP-018`/`A148`, `GAP-019`/`A149`, `GAP-028`/`A061`, `GAP-032`/`A096`).
5. **Gate 5 — Human Review & Git Approval (`core/approvals.md`, `core/git-policy.md`)**:
   - Do **not** merge into `main`, promote quarantined articles, or publish changes without independent local verification results and explicit human approval of the exact reviewed revision.

## Known Conflicts & Non-Overlapping Guarantees
- **Zero overlapping edits** in `proposed-edits.csv` (`A105` has two strictly disjoint single-line table edits on L98 and L99).
- **Zero overlap** between `expiration-triggers.csv` (`50` files) and the `4` files holding the `11` preserved explicit signals (`A137`, `A151`, `A155`, `A161`).
- **Zero local-ticket double counting**: All `25` `LOCAL` tickets in `WORK.csv` remain exclusively with AGY (`8` covered in `decision-review.csv` strictly as `observation_only_local_ticket`).
