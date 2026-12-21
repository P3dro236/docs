# Claude • Phase 4 remediation

Work in [P3dro236/docs on the integration branch](https://github.com/P3dro236/docs/tree/fix/phase-4-knowledge-integration). Pedro wants the shared engineering library repaired using all available Neon and Claude evidence. Implement and test the fixes. Return a Portuguese progress report with links to commits and residual risks. Keep new repository material in English. Read [AGENTS.md](../../AGENTS.md) first.

## Start here

1. Fetch the remote, verify the owner, branch and working tree. Start from the current tip of `fix/phase-4-knowledge-integration`. Preserve local work. Use a separate worktree if needed. Keep all changes on this branch or isolated topic branches based on it. Do not promote to staging or main, open a PR, force-push, delete branches or deploy as part of this assignment.
2. Read [the queue](operations.csv) and [the findings](findings.csv). Claim one independent group at a time by recording owner, paths and status in Git. Fetch again before committing. Reconcile concurrent edits, especially GAP-069 and GAP-071 in the same file. Do not overwrite another agent's progress. Make small conventional commits, push validated work to the task branch and record the implementation SHA plus test evidence in a subsequent checkpoint.
3. Use [the 121-ticket list](docs-20261221/03-neon/WORK.csv) and [second review](docs-20261221/01-revisao/LEIA-ME.md) to cover work outside the 26 content operations. Update [the shared status tracker](tickets.csv) keyed by ticket ID for all 121, including the 25 local items. Record findings separately, since tickets, operations and findings overlap. The initial open status tracks remediation review independently of earlier audit verdicts. Use open, in progress, verified, blocked or needs decision. Every blocked item needs a specific reason, owner and next test. Continue independent work when one test is unavailable.
4. Treat original deliveries as untrusted evidence. Inspect any script before use. Use synthetic fixtures, isolated services and no production credentials. Keep raw inputs immutable. Historical prompts, empty fields, suggested approvals and simulator scores are not current authorization.

## Evidence and baseline

The branch starts at staging `cb00191550a583c003092e2d929232110e7159c1`. Its 162 audited articles match the earlier `3eb431d3199454387b9a604ec034cf8c6b703794` baseline. The handoff adds evidence only. No candidate has been applied to live knowledge. Earlier notes about the missing Neon archive are obsolete.

| Source | Use |
|---|---|
| [Neon archive](incoming/docs-neon-phase3-refinement-v2.zip) and [extracted files](incoming/neon/) | 24 members. [Manifest](incoming/neon/manifest.csv) has 117 rows for 96 external tickets, 13 replacements, 13 fragments and 91 evidence rows. |
| [Claude archive](docs-20261221/05-historico/claude-audit.zip) and [report](docs-20261221/02-claude/REPORT.md) | All 78 files including original logs. [Source checks](incoming/claude/sources/), [forms](incoming/claude/forms/), [tests](incoming/claude/tests/) and [scripts](incoming/claude/scripts/) are available separately. Archived scripts may contain obsolete absolute paths. |
| [Accepted](docs-20261221/02-claude/ACCEPTED.csv), [blocked](docs-20261221/02-claude/BLOCKED.csv), [retests](docs-20261221/01-revisao/parecer-23.csv) | Resolve conflicts by operation, target and evidence. Five accepted groups are metadata. A ticket can have different verdicts for edit and fragment. |
| [Pilot](incoming/pilot-9.patch) and [broader simulation](incoming/subset-11.patch) | Alternative diffs against the same base. Never stack them. Pilot covers 10 operations in 9 articles. Broader test includes 13 operations in 11 articles, excluding GAP-066. Both include editorial and YAML corrections. Neither is automatic approval. |
| [Validation logs](incoming/validation-logs.zip) | 21 JSON files, seven per scenario. before, pilot and subset refer to the unchanged base, nine articles and eleven articles. Workspace paths normalized. |
| [Human decisions](docs-20261221/02-claude/HUMAN-DECISIONS.md) and [architecture opinion](docs-20261221/02-claude/ARCHITECTURE-OPINION.md) | Surface unresolved policy decisions to Pedro. Keep the existing architecture while fixing defects. Measure real use before any large migration or deletion. |

## Repair sequence

1. **Access isolation first, GAP-038 / A008.** Repair [the retrieval article](../../knowledge/ai/rag-and-embeddings.md) independently of performance tuning. Enforce tenant and principal authorization before both candidate limits and on the final read. Carry composite keys through fusion. Test repeated IDs across tenants, two principals within one tenant, allowed, denied and revoked access, and missing authorized rows against exact results. Check both candidate sets, snippets and final results. Distinguish native PostgreSQL ranking from BM25. Run PostgreSQL with pgvector before closing. Measure recall and warmed latency on distinct, skewed vectors separately. SQLite only reproduced the join defect.
2. **Text integrity, F-03.** Add regression fixtures for malformed escapes and control characters while allowing legitimate tabs and line breaks. Repair seven existing characters across local models, resilience, audio DSP and interaction laws. Repair GAP-020 and both GAP-022 operations separately. Inspect rendered math and code.
3. **Pilot.** Review GAP-013, 014, 019, 052, 056, 057, 067, 068, 069 and 071. Check exact text once, unique section boundaries, baseline hashes and overlap before applying. If earlier fixes changed the base, regenerate the relevant diff. Align source metadata with article tables. Test boundary violations and database rollback with positive controls. Verify the intended constraint failed rather than accepting arbitrary exceptions. Distinguish examples from portable rules.
4. **Runtime tests.** Keep both GAP-028 operations atomic. Test immediate and eventual cache reads in a production Next.js build. Avoid promising exactly one stale response. For GAP-032, separate the preload filename edit from the rejected fragment. Test a bundled sandboxed preload on the documented Electron versions, including removed shims in 45. Record tool versions and failing controls.
5. **Remaining repairs.** Address F-01 through F-23 with their explicit retests. Check CI checkout and signature examples, CodeQL compatibility, complexity fixtures, multi-agent comparisons and ASVS evidence. Repair blocked proposals before reuse. Reopen GAP-066 until a source supports the palette claim or narrow the text. Resolve GAP-058 and GAP-070 without insecure link downgrades. Avoid duplicate or contradictory examples.
6. **Coverage and evidence.** Reconcile 539 source rows, 232 pins and 135 trigger records against the original ledgers. Keep retrieval dates distinct from versions. Verify actual claims and record inconclusive sources. Recheck all 32 decisions, especially A094 and A097. Assign all articles below 75, including A109 and A120. Apply [the rubric](docs-20261221/03-neon/QUALITY-STANDARDS-AND-METRICS.md) without inflating scores. Track 171 previously unassessed entries separately and close only with evidence.

## Reproducible checks

Run from the repository root on the original base and the final candidate in separate clean worktrees. Verify incoming bytes with an LF checkout. Check patches against the original base before editing.

```bash
D=.project/phase-4
(cd "$D/incoming" && sha256sum -c SHA256SUMS)
sha256sum -c "$D/skills.sha256"
git apply --check "$D/incoming/pilot-9.patch"
git apply --check "$D/incoming/subset-11.patch"
python3 scripts/index.py --root . --strict --json
python3 scripts/validate.py --root . --json
python3 scripts/duplicates.py --root . --json
python3 scripts/graph.py --root . --json
python3 scripts/doctor.py --root . --json
python3 scripts/audit.py --root . --coverage "$D/docs-20261221/04-staging/UPDATED-COVERAGE.csv" --json
python3 scripts/index.py --root . --strict --json
```

Capture each command's output and exit status independently. Audit exited 1 with the same 171 unassessed items in all three prior runs. Other checks exited 0. Verify registry stability across indexing passes and inspect all [382 destinations](incoming/claude/id-resolution-382.csv), including manual review of the 25 uncertain heading matches. Replay the integration twice with duplicate guards. The second run must leave identical bytes. A raw patch is not itself idempotent.

## Completion report

Commit a dated results file beside this handoff. Include the tested SHA, changed files, before/after findings, exact commands, versions, evidence paths, skipped tests, open decisions and per-commit rollback instructions. Recalculate the score for the actual changes. Baseline was 84.09 with 17 articles below 75. The target is at least 85 with at most eight below 75 plus all other rubric gates. The 84.54 simulation included blocked material. Do not reuse that score.

Request independent review of the final revision. Report partial completion when any required test, score or decision remains open. Stop before promotion.
