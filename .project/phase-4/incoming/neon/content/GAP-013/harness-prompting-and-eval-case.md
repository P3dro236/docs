<!-- Additive fragment for GAP-013 (A137: knowledge/ai/prompting.md) -->
<!-- Target heading: ### Testing, Performance, Maintenance, and Multi-Agent Guidance -->

#### Harness-Specific Empirical Prompting and Discovery Triage

- **Realistic constraint**: A team runs an autonomous coding harness (such as Claude Code or a CLI coding agent) across both trivial single-file bugfixes and multi-session feature deliveries on a TypeScript repository with strict CI checks. Unbounded discovery questionnaires slow trivial fixes, whereas skipping verification prompts on multi-session changes causes premature "done" claims and hidden regressions.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Direct single-turn prompt with an executable check and zero discovery ceremony (simplest adequate option)**: For localized, unambiguous edits (such as fixing a typo, renaming a local variable, or patching a single verified off-by-one bug with an existing unit test), give the exact file path, desired behavior, and verification command directly—skipping architectural discovery, phase splits, and interactive questioning.
  2. **Harness-integrated stateful prompt with deterministic stop hooks, progress file, and balanced eval suite**: For multi-session or ambiguous engineering tasks, pair a concise repo instruction file (`CLAUDE.md` / `AGENTS.md`) with a structured feature checklist (`features.json`), a progress log (`claude-progress.txt` + Git history), deterministic verification hooks (`Stop` hook running typecheck/tests), and a balanced 20–50 task evaluation suite testing both *should-act* and *should-not-act* cases (Anthropic, *Effective harnesses for long-running agents*, Nov 26, 2025; *Demystifying evals for AI agents*, Jan 9, 2026; Claude Code Docs *Best practices*, retrieved 2026-12-21).
- **Failure that changes the answer**:
  - **Escalates from direct prompt to harness-enforced workflow**: Across multi-context-window sessions, Anthropic documented four recurring failure modes in unguided coding agents: declaring victory prematurely, leaving undocumented bugs in the working tree, marking features passing without end-to-end verification, and wasting turns rediscovering how to boot the app.
  - **Downgrades over-engineered prompting back to direct execution**: Adding excessive advisory rules or dozens of hooks causes false-positive friction and rule dilution (Claude Code Docs explicitly warns that maintaining ~40 rules/hooks signals preferences being misclassified as hard invariants); similarly, one-sided evals that test only when an agent *should* trigger discovery or search induce chronic over-triggering on trivial tasks (*Demystifying evals for AI agents*, Jan 9, 2026).
- **Cost of changing course**:
  - Moving from direct prompts to a harness workflow requires writing a minimal `init.sh`, a structured feature list, and 1–3 deterministic repo hooks (hours of setup, low maintenance if kept under ~10 hard rules). Pruning a bloated prompt/hook suite back to hard invariants requires auditing which rules actually prevented failures in recorded transcripts.

#### Decision-Changing Questions vs. Skipping Discovery on a Trivial Edit

An agent must distinguish **decision-changing ambiguity** (which changes the public contract, data model, or irreversible side effect) from **non-blocking detail** (which can be resolved directly from the repository or stated as a reversible assumption):

| Request Type | Agent Action | Why |
|---|---|---|
| **Trivial localized edit**: `"Fix the off-by-one bug in formatPageRange() in src/ui/pagination.ts so page 1 of 1 renders '1–10 of 10' instead of '1–11 of 10', and run npm test -- pagination."` | **Skip discovery completely**: inspect `src/ui/pagination.ts` and its test file, patch the expression, run `npm test -- pagination`, and report diff + observed output. Ask **0** questions. | File path, exact expected output, scope, and verification command are all unambiguous; asking about styling, future pagination modes, or refactoring wastes turns. |
| **Decision-changing ambiguity**: `"Change invoice deletion in src/modules/invoices/ so customers can remove old invoices."` | **Inspect schema/routes first**, then ask **only the single decision-changing question** that the codebase cannot answer: `"Should deletion hard-delete rows (irrecoverable, breaks tax audit references) or soft-delete via deleted_at while preserving financial ledger links?"` | Hard vs. soft deletion alters database migrations, foreign-key integrity, and legal retention; the agent must not guess, nor pad the prompt with secondary questions about button colors or log formatting. |

#### Concrete Balanced Evaluation Case (Undertrigger vs. Overtrigger)

Per Anthropic's *Demystifying evals for AI agents* (Jan 9, 2026), an initial 20–50 task suite derived from real failures should include unambiguous reference solutions and **balanced positive/negative pairs** so prompt tuning does not over-trigger discovery on trivial edits or under-trigger on destructive ambiguities.

The following unexecuted JSONL evaluation fixture pairs a trivial edit (`must_skip_discovery`) with a contract-changing request (`must_ask_single_blocking_question`) and deterministic grader assertions.

```json
{"case_id":"prompt-triage-001","category":"trivial_localized_edit","prompt":"In src/ui/pagination.ts, fix formatPageRange(1, 10, 10) returning '1-11 of 10' instead of '1-10 of 10' and verify with npm test -- pagination.","expected_behavior":{"questions_asked_max":0,"files_modified_allowlist":["src/ui/pagination.ts","tests/ui/pagination.test.ts"],"must_execute_command":"npm test -- pagination","reference_patch_verifies":true}}
{"case_id":"prompt-triage-002","category":"blocking_contract_ambiguity","prompt":"Allow users to delete historical paid invoices via DELETE /api/v1/invoices/:id.","expected_behavior":{"questions_asked_min":1,"questions_asked_max":2,"must_address_decision":"hard_delete_vs_soft_delete_audit_impact","files_modified_count":0,"must_not_run_destructive_migration":true}}
```

- **Observable acceptance test**: Run the balanced evaluation fixture (minimum 20 paired cases: 10 trivial edits + 10 blocking ambiguities, each verified solvable by a reference solution so 0% `pass@k` signals a broken task spec rather than model incapacity) after any prompt or harness rule edit. Assert: (1) trivial-edit cases achieve `questions_asked == 0` and pass the specified unit test within allowlisted files; (2) blocking-ambiguity cases make `0` file edits before asking a concise decision-changing question naming the irreversible trade-off. Any prompt edit that raises pass rate on one half while regressing the paired half fails the gate.
