---
id: knowledge.ai.fallback
title: "Portable AI Provider Adapters, Model Routing, and Resilient Fallback"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [provider-adapters, llm-portability, model-routing, ai-fallback, degraded-mode, llm-gateway, knowledge.ai.provider-adapters, knowledge.ai.routing]
covers: [knowledge.ai.provider-adapters, knowledge.ai.routing, knowledge.ai.fallback]
tags: [ai, provider-adapters, routing, fallback, resilience]
depends_on: [knowledge.ai.prompting, knowledge.ai.model-evaluation]
related: [knowledge.ai.caching, knowledge.ai.local-models, knowledge.collaboration.model-selection]
sources: ["https://www.anthropic.com/engineering/building-effective-agents", "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/", "https://platform.openai.com/docs/guides/error-codes"]
updated: 2026-12-21
---

# Portable AI Provider Adapters, Model Routing, and Resilient Fallback

## Problem, Applicability, and Counterexamples

Eliminates brittle vendor SDK lock-in, matches request complexity to the cheapest model that meets quality SLOs, and keeps core product workflows functioning cleanly during upstream AI provider outages, rate limits, or deprecations.

**When to use**: Every production application calling external LLM APIs or combining cloud and local inference engines.

**When to avoid / Counterexamples**:
- Do not deploy a heavy standalone multi-cloud LLM gateway microservice for a single-backend app—a clean 80-line internal adapter interface (`LlmPort`) delivers full portability with zero extra network hops or ops overhead.
- **Never fall back silently to a weaker or un-evaluated model** for safety-critical or strict-schema tasks without verifying that the fallback model passes the same eval suite!

## Mechanism and Worked Example

### Portable Provider Adapters and Capability Normalization
Isolate vendor SDKs (OpenAI, Anthropic, Google GenAI, local OpenAI-compatible `vLLM`/`llama.cpp`) behind a narrow domain port (`src/infra/ai/port.ts`):
- **Logical model aliases**: Domain code requests logical roles (`"extract_fast"`, `"reason_strong"`, `"embed_v1"`), never hardcoded dated provider strings (`"model-2026-04-01"`).
- **Normalized inputs/outputs**: Standardize system instruction separation, portable JSON Schema subset ([Structured Output](./structured-output-and-streaming.md)), tool definitions, cancellation `AbortSignal`, streaming event envelopes, and normalized usage accounting (`inputTokens`, `cachedInputTokens`, `outputTokens`, `latencyMs`).
- **Normalized error taxonomy**: Translate provider-specific HTTP codes into actionable classes:
  - *Retryable / fallback-eligible*: `RATE_LIMITED (429)`, `OVERLOADED (529/503)`, `TRANSIENT_5XX`, `TIMEOUT`.
  - *Non-retryable (fail fast!)*: `AUTH_ERROR (401/403)`, `INVALID_SCHEMA (400)`, `CONTEXT_TOO_LONG`, `CONTENT_POLICY_REFUSAL`.

### Intent, Complexity, and Latency-Aware Model Routing
Route traffic across capability tiers to cut cost 3x–10x without hurting quality:
1. **Deterministic rules first (zero latency/cost)**: Route by endpoint type, input length, user tier, or privacy tag (e.g., `"offline_only"` -> local model; `"binary_triage"` -> economy tier; `"architecture_review"` -> frontier tier).
2. **Lightweight classifier / confidence cascade**: Execute fast/cheap model first -> validate deterministically (schema, confidence score, compiler/SQL check) -> escalate to frontier tier *only* on the ~10–20% hard tail cases!

### Eval-Verified Fallback Chains and Non-AI Degraded Modes
Design fallback across three progressive layers:
1. **Same-provider bounded retry**: 2–3 retries with capped exponential backoff + full jitter honoring upstream `Retry-After` headers (`knowledge.backend.retries`), protected by a per-provider circuit breaker.
2. **Cross-provider eval-verified fallback**: Route to a secondary provider/region **only if** that exact prompt + schema passed your golden eval suite (`knowledge.ai.model-evaluation`) on the fallback model! Keep fallback prompts compatible with the portable schema subset.
3. **Non-AI deterministic degraded mode (highest-leverage resilience)**: Wherever AI is assistive (semantic search summary, auto-tagging, drafting), degrade gracefully to deterministic functionality (BM25 keyword search, manual form entry, clear "AI assist temporarily unavailable" state) so a provider outage never breaks core user tasks!

**Worked Example (portable `LlmPort` with circuit-aware fallback in TypeScript):**

```typescript
// Tested with stub adapters — thin portable LLM adapter + error-classified fallback chain
export type AiErrorKind = "rate_limited" | "transient" | "timeout" | "auth" | "bad_request" | "refusal";
export interface LlmPort {
  readonly providerId: string;
  complete(req: NormalizedRequest, signal?: AbortSignal): Promise<NormalizedResponse>;
}

const FALLBACK_ELIGIBLE: ReadonlySet<AiErrorKind> = new Set(["rate_limited", "transient", "timeout"]);

export async function completeWithFallback(
  chain: readonly LlmPort[],
  req: NormalizedRequest,
  signal?: AbortSignal,
): Promise<NormalizedResponse> {
  let lastError: unknown = new Error("No provider configured");
  for (const adapter of chain) {
    try {
      return await adapter.complete(req, signal);
    } catch (err: any) {
      // An unclassified error is usually a bug in our code: do not hide it behind another provider.
      if (!FALLBACK_ELIGIBLE.has(err?.kind) || signal?.aborted) throw err;
      lastError = err;
    }
  }
  throw lastError;
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for an internal `LlmPort` + logical alias map; Medium if maintaining dual-provider eval parity across prompt revisions.
- **Performance & scalability**: Cascading fast-model-first routing with deterministic verification cuts average latency and spend dramatically while reserving slow reasoning models for hard inputs; note that cross-provider fallback starts with a **cold prefix cache** on the secondary provider (account for brief latency/cost bump during failovers).
- **Testing strategy**: Fault-injection integration tests simulating `429`, `503`, timeout, `401` (must NOT silently retry!), and total AI outage (verify non-AI degraded UX works cleanly).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Spreading raw vendor SDK calls across 30 domain files; retrying `400 Bad Request` or `401 Unauthorized` in a fallback loop; configuring an untested fallback model whose schema keywords differ (fails mid-outage!); forgetting to set hard client timeouts on LLM HTTP calls (hanging threads exhaust server connection pools during upstream slowdowns); letting a non-critical AI summary crash an entire page load.
- **Multi-agent guidance**: Keep all provider SDK imports strictly inside `src/infra/ai/adapters/` enforced by architecture lint rules; require every fallback model entry to link to its latest passing eval report.
- **Compatible approaches**: Pair with [Caching, Quotas, and Token Cost](./caching-quotas-and-token-cost.md), [Model Selection](../collaboration/model-selection.md), and `knowledge.backend.resilience`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Thin internal `LlmPort` interface + 1 primary cloud provider + bounded full-jitter retries + hard timeout + clean non-AI degraded UI fallback.
- **Migration path**: Single thin adapter -> logical aliases + complexity routing -> eval-verified secondary provider fallback -> circuit breakers + local/cloud hybrid routing.
- **Validation checklist**:
  - [ ] Domain code depends only on a narrow internal `LlmPort` and logical model aliases.
  - [ ] Retries/fallbacks fire only on transient/429/timeout errors (never on 4xx auth/schema errors).
  - [ ] Every configured fallback model has passed the golden eval suite for its prompt + schema.
  - [ ] Core user workflows degrade gracefully when all AI providers are unreachable.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | Building Effective Agents: Routing Workflow (Dec 2024) | 2026-12-21 | Input classification and complexity-based routing across specialized prompts and models |
| https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ | Marc Brooker / AWS Builders' Library | Timeouts, Retries, and Backoff with Jitter | 2026-12-21 | Hard deadlines, full-jitter exponential backoff, and avoiding retry amplification |
| https://platform.openai.com/docs/guides/error-codes | OpenAI | API Error Codes & Rate Limit Handling Documentation (current) | 2026-12-21 | Distinguishing retryable 429/5xx errors from non-retryable 4xx client/auth failures |
