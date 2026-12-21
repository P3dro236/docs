# Decisions only Pedro can take

1. **Partial experimental integration.** Approve or reject applying the 14 items in `ACCEPTED.csv` on a purpose branch while the 15 items in `BLOCKED.csv` wait for rework. Recommendation: approve.
2. **Additive-only rule.** The contract forbids replacing text, which leaves superseded examples next to their corrections and grows articles 35–60 %. Decide whether reviewed replace-in-place edits are allowed. Recommendation: allow them, with the old text quoted in the review record.
3. **What "pinned" means.** Decide whether a retrieval date on a rolling page counts as pinned (Neon's reading, 177 rows) or whether pins need a commit, version path or archived snapshot. Recommendation: the stricter reading for security standards; explicit "rolling" labels elsewhere.
4. **Acceptance target.** The formal target (mean ≥ 85, ≤ 5 % below 75) cannot be met by external research alone; 10 of the 12 remaining low articles are local. Decide whether to run a local remediation round before any promotion, or to promote only per-article candidates.
5. **Long-standing human tickets.** GAP-001 (local triple diff), GAP-002 (licensing), GAP-003 (provenance), GAP-004 (legal scope note), GAP-005 (release promotion) remain open and block repository-level approval regardless of this round.
6. **Direction of the project.** See `ARCHITECTURE-OPINION.md`: decide whether to keep expanding breadth or to consolidate the knowledge layer into shorter, tested decision cards.
