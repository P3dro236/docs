<!-- Additive fragment for GAP-022 (A001: knowledge/ai/agents-and-harnesses.md) -->
<!-- Target heading: ### Objective Decision Criteria & File Structure -->

#### Reproducible Cost-and-Quality Benchmark Model: Fixed Workflow vs. Autonomous Loop vs. Routed Pair

- **Realistic constraint**: A backend service processes 10,000 structured customer-ticket triage and classification requests per day under a fixed monthly API budget and a mandatory `>= 95%` schema + routing-label accuracy SLO. Engineering must decide whether to run (a) a fixed 1–2 step structured workflow, (b) a routed weak/strong model pair, or (c) an autonomous multi-step tool-calling agent loop.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Fixed 1–2 step structured workflow (optionally with threshold-calibrated weak/strong model routing) (simplest adequate option)**: Executes a deterministic prompt + strict JSON Schema validation (plus an optional classifier routing easy inputs to an economy model and escalating uncertain/low-confidence cases to a frontier model). Published primary evidence from LMSYS **RouteLLM** (Ong et al., `arXiv:2406.18665v4`, ICLR 2025) demonstrated **>2x cost reduction** while recovering ~95% of GPT-4 quality against Mixtral-8x7B (roughly ~48% lower cost than random routing and >40% cheaper than commercial routers at matched quality)—while noting that realized savings depend strictly on the baseline chosen and the task difficulty distribution.
  2. **Autonomous multi-step agent loop**: Re-sends the growing conversation history (`P_0` base system prompt + tool definitions + cumulative turn outputs $\Delta$) on every step $t = 1 \dots N$. Total uncached input tokens grow quadratically with step count: $\sum_{t=0}^{N-1} (P_0 + t \cdot \Delta) = N \cdot P_0 + rac{N(N-1)}{2}\Delta$. In an empirical study of API-based coding harnesses (`arXiv:2607.12161v4`, Aug 2026), static harness base tokens (system prompt + tool definitions) represented ~71.6% of context and ~74.7% of billed cost even with prompt caching active—meaning unnecessary multi-turn loops multiply spend sharply unless every extra step is justified by dynamic tool feedback.
- **Failure that changes the answer**:
  - **Failed retries and silent quality regressions erase naive routing savings**: If an economy model fails JSON validation or domain invariants on 35% of inputs, triggering fallback retries to the frontier model plus extra latency, net cost can *exceed* calling a single calibrated model directly—or worse, silently drop task accuracy below SLO when bad responses pass syntax validation without semantic checks.
  - **Under-routing hard multi-step tasks**: Forcing open-ended debugging or multi-file investigation into a rigid 2-step workflow fails whenever intermediate tool output changes which files must be inspected next.
- **Cost of changing course**:
  - Adding a thin router or switching from an autonomous loop back to a fixed 2-step workflow behind a provider adapter takes hours; calibrating a learned preference router (RouteLLM-style threshold $lpha$) requires maintaining a held-out golden set (`>= 200` labeled workloads) re-evaluated on every model snapshot upgrade.

#### Reproducible Accounting Comparison (Identical Workload, Counting Retries and Regressions)

Evaluate every topology on the **exact same frozen dataset** (`N` representative tickets/tasks) using total effective cost per **accepted** output (explicitly penalizing retries and fallback calls):

$$	ext{Effective Cost per Valid Task} = rac{\sum (	ext{initial calls} + 	ext{router overhead} + 	ext{failed retry calls} + 	ext{frontier fallback calls})}{	ext{Count of tasks passing deterministic + semantic eval}}$$

| Topology Under Test | Measured Signals Required (Never Omit) | Typical Failure Signature |
|---|---|---|
| **Always-Frontier Fixed 2-Step** | Total billed input/cached/output USD, p95 latency, exact pass rate (`pass_baseline`) | Highest unit cost on trivial inputs, zero routing error |
| **Routed Weak -> Strong Fallback** | Router latency/cost, weak-tier pass rate, retry/escalation rate (`% escalated`), `PGR` (Performance Gap Recovered vs. frontier), total USD **including failed weak attempts** | Escalation rate too high (net cost >= baseline) or weak tier passes schema check with wrong semantics (`quality_regression > tolerance`) |
| **Unbounded / 6-Step Autonomous Agent** | Mean/p95 step count, total uncached + cached input tokens across all turns, thrashing abort rate, total USD | Quadratic input-token growth (`N * P_0 + N(N-1)/2 * Delta`) on tasks solvable in 1–2 deterministic steps |

- **Observable acceptance test**: Run all three topologies against an identical synthetic/frozen 200-task evaluation corpus logging `(initial_tokens, retry_tokens, fallback_tokens, total_usd, p95_ms, schema_pass_rate, semantic_pass_rate)`. Approve routing or an agent harness only if: (1) `semantic_pass_rate >= baseline - max_allowed_regression` (e.g., `<= 1–2%` drop), (2) `effective_cost_per_valid_task` (including all failed retries and escalations) is strictly lower than the simpler baseline, and (3) a negative injection test confirms malformed/low-confidence weak-tier outputs trigger fallback rather than silent acceptance.
