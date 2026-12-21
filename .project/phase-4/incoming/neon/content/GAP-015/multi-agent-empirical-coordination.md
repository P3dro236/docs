<!-- Additive fragment for GAP-015 (A142: knowledge/collaboration/multi-agent-handoff-and-isolation.md) -->
<!-- Target heading: ### Objective Parallelism Criteria & Structured Handoff Contract -->

#### Empirical Multi-Agent Coordination Evidence and Transition-Cost Trade-Offs

- **Realistic constraint**: An engineering team uses an LLM coding/research workflow under a fixed monthly API token budget and wall-clock latency SLA to implement a three-file backend change plus an independent code review.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Single-agent sequential workflow with compact checkpoints (simplest adequate option)**: One agent executes read -> edit -> test sequentially in a single context window (optionally handing off once to a separate read-only reviewer session for the final diff). Minimizes per-spawn context duplication and inter-agent misalignment.
  2. **Orchestrator-worker multi-agent fan-out with isolated worktrees and strict contracts**: A lead orchestrator decomposes parallelizable read-heavy or strictly disjoint write subtasks to 2–4 specialized subagents, each receiving explicit objectives, output schemas, tool allowlists, and `owned_paths`.
- **Published empirical evidence (do not extrapolate without local measurement)**:
  - **Token multiplication and overhead (Anthropic, *How we built our multi-agent research system*, Jun 13, 2025)**: In Anthropic's production research evaluation, a multi-agent orchestrator-worker architecture outperformed a single agent on breadth-first research tasks, but consumed roughly **4x more tokens than a single agent** and **~15x more tokens than standard chat** because every spawned subagent re-pays static system instructions, tool schemas, and handoff framing. Anthropic explicitly embedded effort-scaling bounds in prompts: **1 agent (3–10 tool calls)** for simple fact-finding, **2–4 subagents (10–15 calls each)** for direct comparisons, and **>10 subagents** only for complex wide-scope research. Improving flawed tool descriptions via a dedicated testing loop cut task completion time by **40%**.
  - **Structured failure taxonomy (Cemri et al., *Why Do Multi-Agent LLM Systems Fail?*, `arXiv:2503.13657v3`, Oct 26, 2025 — MAST)**: Across 200+ execution traces from popular multi-agent frameworks, failures clustered into three system-level categories rather than isolated model errors: **Specification / System Design Issues (41.8%)**, **Inter-Agent Misalignment (36.9%)** (e.g., information withholding, ignored peer input, reasoning-action mismatch), and **Task Verification Failures (21.3%)** (premature termination, missing or incorrect verification). Refining agent role specifications alone improved ChatDev task success rate by **+9.4%** using the exact same underlying model (GPT-4o).
- **Failure that changes the answer**:
  - **Triggers staying single-agent**: Subtasks share mutable files/types, require iterative root-cause discovery, or take less effort than the spawn + handoff + merge-conflict overhead—causing multi-agent fan-out to multiply token spend (~4x vs. single agent) while introducing `FC2` inter-agent misalignment and merge rework.
  - **Triggers orchestrator-worker multi-agent**: Work naturally decomposes into independent, verifiable read/search branches or strictly disjoint module implementations whose contracts are already frozen, and the quality/wall-clock gain justifies the ~4x token budget (mitigated by stable cacheable prefixes and passing condensed structured results instead of full transcripts).
- **Cost of changing course**:
  - Downgrading a multi-agent workflow to a single agent is low-cost (collapse worker prompts into a single phased checklist with one independent final reviewer). Upgrading a single-agent prompt into reliable multi-agent orchestration requires freezing interfaces, trimming per-role tool schemas, adding worktree isolation, and instrumenting per-subagent token/rework telemetry.

#### Transition-Cost Metrics to Instrument Before Scaling Fan-Out

Measure these four observable metrics locally before exceeding 2–4 concurrent workers:

| Metric | Definition | Operational Red Flag |
|---|---|---|
| **Spawn Overhead Ratio** | `(input tokens spent on system prompt + tool schemas + handoff framing across all subagents) / (total task tokens)` | Exceeds task execution tokens on short subtasks (indicates over-delegation or untrimmed MCP/tool catalogs) |
| **Token Multiplier vs. Single Agent** | `total_multi_agent_tokens / single_agent_baseline_tokens` on the same benchmark task | Approaches or exceeds ~4x without commensurate pass-rate or wall-clock improvement |
| **Inter-Agent Rework Rate** | `% of subagent handoffs rejected at integration gate due to contract drift, ignored input, or merge conflicts` | Rising rework rate signals MAST `FC1`/`FC2` specification or ownership boundary flaws |
| **End-to-End Wall-Clock Net Speedup** | `T_single_total / (T_orchestrator + max(T_workers) + T_integration_and_conflict_fix)` | Net speedup `<= 1.0` after counting worktree setup, diff review, and merge reconciliation |

- **Observable acceptance test**: Run a paired evaluation of 5 representative repository tasks (3 localized/coupled tasks + 2 genuinely disjoint multi-module tasks) in both single-agent mode and 2-worker orchestrator mode while logging per-role tokens, wall-clock duration (including merge and test verification), and test pass/fail outcomes. Assert that: (1) localized/coupled tasks remain routed to a single agent (`workers == 1`); (2) delegated tasks pass condensed YAML/JSON handoff artifacts (never raw full transcripts) and achieve lower wall-clock time or higher verification pass rate without merge conflicts on `owned_paths`.
