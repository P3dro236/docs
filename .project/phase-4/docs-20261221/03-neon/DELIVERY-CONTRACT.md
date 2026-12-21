# Neon Phase 3 Refinement Delivery Contract

Deliver `docs-neon-phase3-refinement.zip` containing:
1. `manifest.csv` — columns: `gap_id, operation, path, target_heading, sha256, status`
2. `content/` — strictly additive Markdown patches ONLY (never overwrite full baseline files)
3. `sources-supplement.csv` — columns: `URL, Author/Org, Version/Edition, Retrieved, Supported IDs, Claim Supported`
4. `expiration-triggers.csv` — columns: `file_path, topic_ids, target_baseline_version, review_trigger`
5. `url-verification.csv` — columns: `url, http_status, live_or_replacement_url, retrieved_date, note`
6. `unresolved.md` — honest list of anything that could not be verified externally
7. `AGY-RETURN.md` — exact counts, merge order, conflicts and revalidation instructions. Publish the final ZIP SHA-256 separately in the response after closing the archive

Safety & Schema Rules:
- Zero path traversal, symlinks, executables, or files outside allowed paths.
- Preserve all structural frontmatter (`id`, `aliases`, `covers`, `depends_on`, `related`) already normalized in `staging 3eb431d`.
- Label every unexecuted example in prose immediately before its fence, never inside the source.
- Never use `current`, `latest`, or `living` alone for critical standards.

## Traceability
- manifest.csv has one row per ticket and artifact pair. Use add_fragment, propose_edit, evidence or unresolved. Path means relative output member. SHA-256 covers final member bytes. Use empty artifact fields for unresolved-only records. Reconcile unique IDs against the external subset. Report partial work honestly.
- For additions use content/GAP-NNN/ with English fragments and exact baseline headings. For corrections use proposed-edits.csv with gap_id, baseline_path, baseline_sha256, heading, old_exact_text, replacement, reason. Old text must occur exactly once. Never append contradictory guidance. No full file rewrites. Flag overlapping edits and missing anchors. AGY applies only after review.
- Include decision-review.csv with article_key, heading, evidence, verdict, gap_id, counterexample, acceptance_test for every DECISIONS row. Record independent new issues in unresolved.md without inventing approved tickets.
- Add source-map.csv mapping every SOURCE-INDEX.csv batch and line to its supplement row or unresolved reason. Include pins.csv for each of 232 original path and line pairs with URL, version or edition, date if published, evidence and status. Never fabricate a publication date for rolling documentation. Use a dated snapshot or mark unresolved. Check the claim against primary text, including exact section. Preserve attribution and licensing.
- Record all 31 URL checks covering 34 occurrences. If HTTP status is unavailable say unknown. Keep retrieval date separate. Reconcile 124 distinct missing triggers to 50 files. Preserve the 11 existing explicit signals. State version, change event, affected assumption and retest.
- Include validation.md with actual counts, tests, errors and limits. No repository approval or grade promotion. Deliver only text files in safe relative paths. No secrets or executable assets.
