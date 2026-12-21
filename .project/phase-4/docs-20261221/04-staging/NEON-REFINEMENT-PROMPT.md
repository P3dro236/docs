# Self-Contained Refinement Prompt for Gemini Neon (Phase 3 Follow-Up)

> **Self-Contained Package:** You have **everything required** inside `neon-refinement-handoff.zip` — no GitHub or local computer access is needed.
> **Baseline:** Integrated `staging` commit `3eb431d3199454387b9a604ec034cf8c6b703794` (`P3dro236/docs`).
> **Do NOT regenerate** already-accepted content. **Do NOT overwrite** entire baseline files. Preserve all Phase 3 structural metadata (`id`, `aliases`, `covers`, `depends_on`, `related`) and verified inline fixes (`A004, A006, A011, A024, A025, A060, A081, A086, A091, A094, A152, A154, A159, A160`).

## Where Everything Lives Inside This ZIP

- `contract/QUALITY-STANDARDS-AND-METRICS.md` — hard gates (`G-01`..`G-08`), KPIs (`M-01`..`M-13`), rubric (`0–100`)
- `contract/DELIVERY-CONTRACT.md` — exact output format & packaging rules
- `policies/core/*.md` — repository governance, design, approvals, security, language, git policies
- `templates/` — canonical document & template conventions (`knowledge/README.md` included)
- `gaps/REMAINING-GAPS.csv` — complete uncapped 121-gap inventory (all 5 buckets)
- `gaps/NEON-EXTERNAL-GAPS-ONLY.csv` — **96 external research gaps** assigned to Neon
- `gaps/INCONCLUSIVE-URLS-31.csv` — all **31 distinct inconclusive URLs** (34 rows)
- `gaps/VOLATILE-TOPICS-135.csv` — all **135 volatile topic IDs** (`116` unverified + `8` indirect + `11` explicit)
- `gaps/UNPINNED-REFS.csv` — all **232 local reference rows** using `current`/`latest`/`living`
- `rubric/` — `REVALIDATED-RUBRIC.csv`, `REVALIDATED-MATRIX.csv`, `GAP-RECONCILIATION-194-VS-8.csv`, `HIGH-ALERTS-15-STATUS.csv`
- `sources/` — current bibliography & `17-Fontes.csv`
- `articles-needing-work/knowledge/...` — exact current Markdown files from `staging` (`3eb431d`) for every article requiring external research

## Your Scope (`96` External Research Gaps — NOT Artificially Capped)

If you uncover additional factual errors, broken standards references, or missing versioned primary sources while researching these items, **document and fix them explicitly** (do not restrict yourself artificially if a real defect is found).

1. **9 `extend` articles with open substantive sub-requirements (`M-04`):**
   - `A137` (`knowledge/ai/prompting.md`): harness-specific empirical reference + concrete evaluation case
   - `A138` (`knowledge/architecture/pragmatic-architecture-and-boundaries.md`): individualize *Clean Architecture* citation + compare ArchUnit / NetArchTest / dependency-cruiser
   - `A142` (`knowledge/collaboration/multi-agent-handoff-and-isolation.md`): empirical multi-agent coordination evidence & transition-cost metrics
   - `A144` (`knowledge/engineering/clean-code-principles.md`): multi-language complexity thresholds/static-analysis rules + CI cost benchmarks
   - `A147` (`knowledge/operations/git-workflow-and-worktrees.md`): reproducible **GPG/SSH signed-commit verification workflow**
   - `A148` (`knowledge/quality/code-review.md`): reproducible pre-review CI workflow snippets (SAST, dependency scanning, differential coverage)
   - `A149` (`knowledge/quality/regression-and-characterization-testing.md`): transactional-equivalence caveat for in-memory fakes vs real DBs
   - `A150` (`knowledge/quality/technical-debt-diagnosis.md`): complete quantitative technical-debt prioritization matrix (frequency × incident rate × remediation cost)
   - `A151` (`knowledge/security/appsec-audit-vectors.md`): concrete per-control OWASP ASVS / API Top 10 code examples + state-unchanged assertions
2. **4 additional articles requiring external verification/research:**
   - `A001` (`knowledge/ai/agents-and-harnesses.md`): reproducible scenario/benchmark for cost-saving claim
   - `A008` (`knowledge/ai/rag-and-embeddings.md`): verified BM25 alternative SQL example (or explicitly scoped extension) with `ORDER BY` before `LIMIT`
   - `A061` (`knowledge/frontend/nextjs.md`): replace deprecated 1-arg `revalidateTag` against pinned Next.js docs
   - `A096` (`knowledge/platforms/desktop-electron-and-tauri.md`): verify Electron sandboxed preload ESM constraint against pinned Electron version
3. **Citation schema (`M-07`):** Provide consolidated `sources-supplement.csv` preserving `Supported IDs` **AND** adding explicit `Claim Supported` column.
4. **Version pinning (`M-06`):** Replace `current`/`latest`/`living` across all **232 rows** in `gaps/UNPINNED-REFS.csv` with pinned versions/editions + publication date.
5. **31 inconclusive URLs:** Re-verify every URL in `gaps/INCONCLUSIVE-URLS-31.csv` (live official status or canonical replacement + retrieval date).
6. **Review/expiration triggers (`M-13`):** Provide `expiration-triggers.csv` (`file_path, topic_ids, target_baseline_version, review_trigger`) covering all **50 articles / 124 missing volatile topic IDs** in `gaps/VOLATILE-TOPICS-135.csv`.

## Required Output Package (`docs-neon-phase3-refinement.zip`)

Return a single ZIP containing:
- `manifest.csv` (`gap_id, operation, path, target_heading, sha256, status`)
- `content/` (strictly **additive** Markdown patches — no full-file overwrites)
- `sources-supplement.csv` (`URL, Author/Org, Version/Edition, Retrieved, Supported IDs, Claim Supported`)
- `expiration-triggers.csv`
- `url-verification.csv`
- `unresolved.md` (honestly declare anything that could not be verified externally)
- `AGY-RETURN.md` (with SHA-256 of the container and exact counts)
