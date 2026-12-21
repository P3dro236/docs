# Independent opinion on the architecture of `docs`

Scope: what I observed in the reconstructed tree (replay + 162 knowledge articles), the Phase 0–4 history in the kit, and this round's evidence. It is an opinion, separate from the contract verdicts in `REPORT.md`.

## What is worth keeping
- **The governance layer** (`core/`, approvals, Grill Me, git policy, orchestration and memory policies) is the project's real differentiator: it encodes how *this* user wants agents to behave. Agents cannot get it from training data.
- **Skills, commands, workflows and host adapters** as thin, portable entry points, with aliases resolving to canonical IDs (382/382 IDs resolve).
- **The decision format** the later rounds converged on: realistic constraint, simplest adequate option, the failure that changes the answer, cost of reversal, observable acceptance test. When filled with verified facts (GAP-013, GAP-014, GAP-028) it is useful to an agent.
- **Deterministic scripts and the isolation discipline** (quarantine, hashes, purpose branches).

## What is not working
1. **Breadth outruns verification.** 162 articles, 1.56 MB (~390k tokens), 17 domains, 135 volatile topics, 539 citations, mostly pinned to December 2026 snapshots. Each research round adds text and control tables faster than anything verifies it. This round: 96 tickets, 11 control files, ~600 KB of CSV, to change ~75 KB of knowledge, and still two high-risk errors slipped through a validation that reported PASS everywhere.
2. **Verification is mostly structural or self-reported.** Validators check front matter, links and graphs; they did not notice corrupted formulas in six files or an identical registry after content changed. "Verified" in LLM-produced notes often meant "found in a search index".
3. **Additive-only patching accumulates contradictions.** Superseded examples stay beside their corrections; articles grow 35–60 % per round; "Phase 2 Research Gaps" sections remain inside 11 articles.
4. **Perishable facts are mixed into prose.** Version numbers, prices, deprecations and release dates sit inside long paragraphs and tables in every article, so each upstream release forces hand edits across many files; the 232-row pin exercise showed the cost.
5. **Much of the content restates public documentation an agent can already read.** Generic "best practices" on React, Kubernetes or visual styles add retrieval cost with little decision value; the high-value part is narrower: verified gotchas, decision thresholds, and project policy.
6. **No outcome measurement.** Behavioural tests of agents are deferred to a future phase, so nobody can yet show that loading an article changes an agent's decision for the better. Every quality metric so far measures documents, not outcomes.
7. **Process overhead.** Four model families, five phases, multi-level CSV reconciliations (194 vs 8 vs 121 gaps, M-06 meaning two things) make the project harder to steer than the knowledge it produces.

## What I would do differently

1. **Freeze breadth; build a tested core.** Pick the ~40 topics that matter for most of Pedro's projects (security boundaries, data/transactions, testing, git/CI, AI harness/cost, architecture proportionality, frontend framework in use). Make those excellent before adding anything.
2. **Turn articles into decision cards (≤ 1.5k tokens).** Sections: when it applies, default choice, the failure that changes the choice, verified gotchas (each with version and source), acceptance test. Link official docs instead of paraphrasing them. Long examples go to `examples/` and load on demand.
3. **Move volatile facts into a facts registry** (`registry/facts.yaml`: claim, version, source URL or commit permalink, verified_on, review_after, trigger). Generate the version tables in articles from it, and let a scheduled script compare it with npm/PyPI/Maven/release feeds to raise expiry tickets automatically. This replaces the hand-maintained trigger and pin CSVs.
4. **Make examples executable by default.** Each SQL, YAML, config or code example lives as a file with a test (Testcontainers for SQL, `actionlint` for workflows, linters on their own configs, `tsc` for TypeScript). An unexecuted example needs a reason. This would have caught F-02, F-04, F-05 and F-06 mechanically.
5. **Allow reviewed replace-in-place edits** with a size budget per card, and add content hashes plus `updated` to the registry so changes are visible.
6. **Measure agent outcomes early.** A small eval set (20–50 real tasks from Pedro's projects, positive and negative cases) run with and without the library, tracking decision quality, questions asked and tokens spent. Use it to decide which cards earn their context cost and which domains to drop.
7. **Simplify the research loop.** One researcher model drafts; one different model verifies against primary sources it actually opened, recording the method; deterministic CI checks format and examples; Pedro approves. Fewer control tables, one ticket list.
8. **Trim low-value domains.** `styles/` and much of `products/` are taste and marketing guidance with little effect on code; keep short cards that point to the design policy, or move them out of the default retrieval set.

## Discard or rebuild?
Do not discard the repository. Keep the governance, skills, adapters, scripts and the verified decision content. **Rebuild the knowledge layer's format** (decision cards plus a facts registry plus tested examples) and migrate topic by topic, starting with the core 40; archive the rest as "unverified reference" outside default retrieval until an article is migrated. Stop running breadth-oriented research rounds until the eval harness exists.
