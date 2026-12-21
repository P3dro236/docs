---
id: knowledge.ai.caching
title: "AI Prompt Caching, Quotas, Rate Limits, and Token Cost Engineering"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [prompt-caching, kv-cache, semantic-cache, ai-quotas, token-cost, llm-finops, knowledge.ai.quotas, knowledge.ai.token-cost]
covers: [knowledge.ai.caching, knowledge.ai.quotas, knowledge.ai.token-cost]
tags: [ai, caching, quotas, token-cost, cost-optimization]
depends_on: [core.approvals, knowledge.ai.prompting, knowledge.operations.cloud]
related: [knowledge.ai.context, knowledge.ai.fallback, knowledge.data.caching]
sources: ["https://platform.claude.com/docs/en/build-with-claude/prompt-caching", "https://aistudio.google.com/docs/caching", "https://platform.openai.com/docs/guides/prompt-caching", "https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/"]
updated: 2026-12-21
---

# AI Prompt Caching, Quotas, Rate Limits, and Token Cost Engineering

## Problem, Applicability, and Counterexamples

Prevents surprise four-figure LLM bills from uncached prompt prefixes, runaway agent loops, or abusive users—while giving engineering and product teams an exact mathematical model of per-request unit economics before launch.

**When to use**: Every production AI feature, multi-agent harness, or batch processing job incurring variable token charges.

**When to avoid / Counterexamples**:
- **Do NOT blindly enable paid-write prompt caching on low-traffic endpoints** (< 2 identical-prefix requests per TTL window): paying a `1.25x` (5-min TTL) or `2.0x` (1-hour TTL) cache-write premium with zero subsequent reads costs *more* than uncached input!
- Never deploy a **shared cross-tenant semantic cache** where Tenant A's cached answer could be returned to Tenant B on a fuzzy vector match (severe data-leakage vulnerability!).

## Mechanism and Worked Example

### Prefix KV Caching and Tenant-Safe Response Caching
Layer two distinct caching mechanisms:
1. **Provider Prompt / Prefix KV Caching (highest ROI — 50% to 95% input discount + faster TTFT)**:
   - Place byte-identical static blocks first (`system_instruction` -> `tools` -> `output_schema` -> shared reference docs) and volatile content strictly last (never inject `Date.now()` or request UUIDs into the top system prefix!).
   - **Verified late-2026 provider economics** *(always verify live rate cards before budgeting!)*:
     - **Anthropic Claude**: Top-level automatic `cache_control` or up to 4 explicit breakpoints (20-block lookback window). **5-minute TTL** bills `1.25x` write / `0.1x` read (breaks even on the **2nd call**); **1-hour TTL** bills `2.0x` write / `0.1x` read (breaks even on the **3rd call**). Wait for the first response to start before fanning out parallel workers on the same prefix so workers hit the warm cache!
     - **Google Gemini**: Implicit prefix caching is on by default for Gemini 2.5–4 (`0.05x` / 95% read discount on Gemini 4; up to 90% on Gemini 3/2.5; starting **Jan 12, 2027**, Gemini 4 cache writes incur `1.25x` with default 5-min TTL, opt-out available via `cache_control`; Batch API retains free implicit caching). Keep `system_instruction`, `tools`, `thinking_level`, and file order identical across calls.
     - **OpenAI**: Automatic prefix caching for static prefixes exceeding the model token floor (e.g., >= 1,024 tokens).
2. **Application-Layer Exact / Semantic Response Caching**:
   - Use **exact-hash caching** (`SHA-256(tenant_id + model_id + prompt_version + canonical_input)`) for deterministic extraction/classification/embeddings—zero semantic false positives.
   - **Answers built from access-controlled documents**: a tenant key is not enough, because users of one tenant can read different documents and grants change. Store the source document IDs with the answer and check the caller's current grants on **all** of them before each reuse, or do not cache the answer ([RAG access checks](./rag-and-embeddings.md)).
   - Use **semantic similarity caching** ONLY for public, non-personalized FAQ/documentation queries with strict similarity thresholds (`>= 0.96`) and strict `tenant_id` partitioning.

### Quotas, Rate Limits, and Spend Circuit Breakers
Enforce defense-in-depth limits across four layers (OWASP `LLM10:2025` Unbounded Consumption):
1. **Per-request hard caps**: Always set `max_output_tokens`, `max_steps` (agents), and input character/token truncation *before* calling the provider.
2. **Per-user & per-tenant token/dollar quotas**: Track actual `input + output` token spend in Redis/PostgreSQL (sliding daily/monthly budgets) and enforce dual RPM (requests/min) + TPM (tokens/min) rate limits.
3. **Provider-side hard billing caps & alerts**: Set hard monthly spend ceilings and 50%/80%/100% anomaly alerts in every provider console (`core/approvals.md` before raising paid tiers!).
4. **Offline Batch APIs**: Route non-interactive workloads (bulk extraction, nightly classification, evals, summarization) to provider **Batch APIs** (typically **~50% flat discount** and separate higher rate limits).

### Token Economics, Unit Forecasting, and Output Budgeting
Model unit cost explicitly before shipping:
$$\text{Cost}_{\text{task}} = \sum_{\text{step}} \left( T_{\text{in,uncached}} \cdot P_{\text{in}} + T_{\text{in,write}} \cdot P_{\text{write}} + T_{\text{in,read}} \cdot P_{\text{read}} + T_{\text{out}} \cdot P_{\text{out}} \right) \times R_{\text{retry}}$$
Because **output tokens typically cost 3x–10x more than input tokens** (and reasoning/thinking tokens often bill at output rates!), the biggest cost levers in practice are: (1) bounding `max_output_tokens` and eliminating verbose prose/chain-of-thought bloat when concise JSON suffices, (2) capping agent loop steps, (3) maximizing prefix cache hit rate (`cache_read / total_input`), (4) routing routine tasks to fast/economy tiers, and (5) offloading offline jobs to Batch APIs.

**Worked Example (unexecuted unit-cost & cache break-even check in TypeScript):**

```typescript
// Unexecuted example — verify whether paid-write prompt caching lowers cost for a workload
export function shouldEnablePaidPrefixCache(opts: {
  expectedCallsPerTtlWindow: number;
  writeMultiplier: number; // e.g., 1.25 for 5m TTL, 2.0 for 1h TTL
  readMultiplier: number;  // e.g., 0.10 (90% off) or 0.05 (95% off)
}): { profitable: boolean; savingsPct: number } {
  const n = Math.max(1, opts.expectedCallsPerTtlWindow);
  const cachedCost = opts.writeMultiplier + (n - 1) * opts.readMultiplier;
  const uncachedCost = n * 1.0;
  return {
    profitable: cachedCost < uncachedCost,
    savingsPct: Math.round(((uncachedCost - cachedCost) / uncachedCost) * 1000) / 10,
  };
}
```

**When to disable paid-write caching.** The number of calls per window ignores evictions and prefix changes. Measure the hit share instead: `h = cache_read_tokens / (cache_read_tokens + cache_write_tokens)` for the cacheable prefix. With an uncached price of 1, write price `w`, and read price `r`, the average prefix price is `h*r + (1-h)*w`, so caching pays only when `h > (w - 1) / (w - r)`.

| Schedule | Break-even hit share | Prefix price at h = 10% / 50% / 90% |
|---|---|---|
| 5-minute TTL (`w` 1.25, `r` 0.1) | 21.7% | 1.14 / 0.68 / 0.22 |
| 1-hour TTL (`w` 2.0, `r` 0.1) | 52.6% | 1.81 / 1.05 / 0.29 |

Measure `h` for each prompt template over a week. Disable paid writes where it stays below break-even, first checking whether a timestamp, request ID, or unstable tool order is changing the prefix. This compares price only; caching can still be worth paying for when time to first token matters.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (prefix ordering + `max_output_tokens` + usage logging take hours and routinely slash monthly AI spend 40%–80%).
- **Performance & scalability**: Prefix KV caching also lowers Time-to-First-Token (TTFT) significantly on large system/document contexts because prefill compute is skipped on cache hits.
- **Testing strategy**: Log `cache_hit_ratio = cached_input_tokens / total_input_tokens` per endpoint in staging/production (alert if a supposedly cached workflow drops to `0%` hit rate—usually caused by an accidental dynamic value in the system prompt!) and test quota exhaustion `429` handling.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting timestamps, session IDs, or dynamic user names at the top of the system prompt (0% prefix cache hit rate!); paying `1.25x–2x` cache-write premiums on cold cron jobs running every 20 minutes under a 5-min TTL; omitting `max_output_tokens` (runaway repetitive loops burn max context); sharing semantic caches across tenants (data leak); using real-time synchronous endpoints for overnight batch jobs (paying 2x unnecessarily).
- **Multi-agent guidance**: Always track cumulative `spentUsd` inside the orchestrator harness across all spawned subagents, and require explicit user approval (`core/approvals.md`) before raising spend caps or switching to higher-cost reasoning tiers.
- **Compatible approaches**: Pair with [Context and Memory](./context-and-memory.md), [Cloud Strategy and Cost Optimization](../operations/cloud-and-cost-optimization.md), and [Model Evaluation and Tracing](./model-evaluation-and-tracing.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Static-first prompt ordering + `max_output_tokens` + per-user rate limit + provider billing cap + Batch API for offline jobs.
- **Migration path**: Basic caps + usage logging -> prefix-cache hit monitoring -> per-tenant token quota ledger -> complexity routing + exact-hash response cache.
- **Validation checklist**:
  - [ ] Every LLM call specifies explicit `max_output_tokens` and input size bounds.
  - [ ] Prefix cache hit rate is logged and verified > break-even threshold (no volatile fields in static prefix).
  - [ ] Per-user/tenant quotas and provider hard billing alerts are active.
  - [ ] Non-interactive bulk jobs use Batch APIs; response caches are strictly tenant-scoped.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://platform.claude.com/docs/en/build-with-claude/prompt-caching | Anthropic | Claude Prompt Caching Documentation (2026) | 2026-12-21 | Automatic vs. explicit cache_control breakpoints, 20-block lookback, 5-min (1.25x) vs. 1-hr (2x) write and 0.1x read multipliers |
| https://aistudio.google.com/docs/caching | Google AI Studio / Gemini API | Context Caching Documentation (Dec 2026) | 2026-12-21 | Gemini implicit prefix caching (95% Gemini 4 read discount, Jan 12, 2027 1.25x write pricing change, opt-out control) |
| https://platform.openai.com/docs/guides/prompt-caching | OpenAI | Prompt Caching Guide (current) | 2026-12-21 | Automatic static-prefix KV caching and token floor requirements |
| https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/ | OWASP GenAI Security Project | OWASP Top 10 for LLM Applications 2025 (LLM10 Unbounded Consumption) | 2026-12-21 | Token quotas, rate limits, and spend circuit breakers against resource-exhaustion attacks |
