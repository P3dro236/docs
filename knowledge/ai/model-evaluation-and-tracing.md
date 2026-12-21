---
id: knowledge.ai.model-evaluation
title: "Empirical AI Model Evaluation Harnesses and OpenTelemetry GenAI Tracing"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [evals, model-evaluation, llm-as-a-judge, llm-tracing, otel-genai, genai-observability, knowledge.ai.tracing]
covers: [knowledge.ai.model-evaluation, knowledge.ai.tracing]
tags: [ai, model-evaluation, tracing, observability, quality]
depends_on: [core.quality-policy, knowledge.ai.prompting, knowledge.operations.monitoring]
related: [knowledge.ai.agents, knowledge.ai.rag, knowledge.ai.fallback, knowledge.security.privacy]
sources: ["https://opentelemetry.io/blog/2026/genai-observability/", "https://platform.openai.com/docs/guides/evals", "https://arxiv.org/abs/2306.05685"]
updated: 2026-12-21
---

# Empirical AI Model Evaluation Harnesses and OpenTelemetry GenAI Tracing

## Problem, Applicability, and Counterexamples

Replaces subjective "vibes-based" prompt editing with repeatable regression gates across prompts, models, chunkers, and tool definitions—and gives engineers full span-level visibility into why an agent call took 45 seconds or hallucinated.

**When to use**: Every AI feature moving past an exploratory spike—especially before upgrading model snapshots, switching providers/quantizations, modifying prompts/tools, or enabling fallback routing.

**When to avoid / Counterexamples**:
- **Never choose production models from generic public leaderboards alone** (Chatbot Arena, MMLU)—public scores correlate weakly with domain JSON adherence, private-corpus faithfulness, tool-calling precision, and latency under your real prompt distribution.
- Never deploy an LLM-as-a-judge grader without first calibrating it against human-labeled ground truth on your exact task.

## Mechanism and Worked Example

### Empirical Evaluation Harnesses, Golden Sets, and Calibrated Judges
Build a Git-versioned evaluation suite (`evals/`) starting with **30–100 real, edge-case, and adversarial examples** (and grow it continuously by turning every production bug into a permanent regression case!). Layer three evaluator tiers in strict order of determinism:
1. **Tier 1 — Deterministic Code Assertions (fast, zero-cost, 100% repeatable)**: JSON Schema validity, exact/normalized label match, citation ID membership in retrieved set, tool call name/arg schema match, SQL/code execution pass rate, latency p95, and token-cost ceilings.
2. **Tier 2 — Component-Specific Retrieval Metrics (RAG)**: Measure `Recall@k` and `MRR`/`nDCG` independently of the LLM generator so you know immediately whether a bad answer came from missing context or poor synthesis.
3. **Tier 3 — Calibrated LLM-as-a-Judge Rubrics (for open-ended synthesis)**:
   - Use **binary pass/fail criteria** (or narrow 3-point rubrics) with concrete pass/fail examples—avoid vague 1–5 Likert scales.
   - Mitigate known biases (Zheng et al., 2023): **position bias** (randomize A/B order in pairwise checks), **verbosity bias** (penalize filler explicitly), and **self-preference bias** (avoid grading a model exclusively with itself).
   - **Calibration invariant**: Measure judge agreement against >= 30–50 human-labeled examples (track precision, recall, and Cohen's kappa >= 0.7–0.8) before trusting automated judge scores in CI!

### End-to-End LLM Tracing with OpenTelemetry GenAI Semantic Conventions
Instrument every AI workflow using vendor-neutral **OpenTelemetry Semantic Conventions for GenAI** (verified May 2026 OTel GenAI blog & SIG conventions) exported via `OTLP` to any backend (Aspire Dashboard, Grafana Tempo/Jaeger, Phoenix, Langfuse, Datadog):
- **Canonical span hierarchy**: Top-level `invoke_agent` (or workflow span) -> child `chat` spans per LLM call + `execute_tool` spans per tool invocation + retrieval spans.
- **Standard span attributes**: `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.response.finish_reasons` (`stop`, `tool_calls`, `length`), plus custom version tags (`app.prompt_version`, `app.git_sha`, `app.eval_cohort`) so production regressions link directly to commits!
- **Standard metrics**: `gen_ai.client.operation.duration` (latency histogram by model) and `gen_ai.client.token.usage` (segmented by `gen_ai.token.type`: `input` vs. `output`).
- **Privacy-by-default content capture**: Per OpenTelemetry GenAI defaults, **raw prompt/completion/tool-argument content (`gen_ai.system_instructions`, `gen_ai.input.messages`, `gen_ai.output.messages`) is NOT captured by default**! Enable content recording selectively only after applying PII/secret redaction and bounded retention TTLs.

**Worked Example (unexecuted deterministic + citation eval runner with OTel span attributes in Python):**

```python
# Unexecuted example — deterministic eval scorer paired with OTel GenAI span tagging
def score_rag_case(case: dict, actual: dict, latency_ms: float) -> dict:
    citations = actual.get("citations", [])
    valid_citations = set(citations).issubset(set(case["retrieved_doc_ids"]))
    abstained = actual.get("answer_status") == "insufficient_evidence"
    expected_abstain = case["expect_abstention"]
    has_answer = bool(str(actual.get("answer", "")).strip())
    has_citation = len(citations) > 0
    content_ok = expected_abstain or (has_answer and has_citation)
    passed = content_ok and valid_citations and (abstained == expected_abstain) and (latency_ms <= case["max_ms"])
    return {
        "case_id": case["id"],
        "passed": passed,
        "content_ok": content_ok,
        "valid_citations": valid_citations,
        "abstention_ok": abstained == expected_abstain,
        "latency_ms": round(latency_ms, 1),
    }
```

**Decision: report abstention separately.** Suppose 80 of 100 cases are answerable and a broken model returns an empty string for every case. A scorer that only checks "no invalid citation" gives it 100%. Report the four outcomes, never one average:

| | Answered and correct | Answered and wrong | Abstained |
|---|---|---|---|
| Answerable (80) | Correct | Wrong answer | **False abstention** |
| Not answerable (20) | (not possible) | **Unsupported answer** | Correct abstention |

That model scores 0 of 80 correct, 80 of 80 false abstentions, and 20 of 20 correct abstentions, so it fails. Set a separate limit for false abstentions (usefulness) and unsupported answers (safety): tightening one usually worsens the other. The scorer above returns `content_ok` and `abstention_ok` separately so that a report can build this table.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for a JSONL golden suite + pytest/vitest runner + OTel GenAI metadata spans; Medium for continuous online error sampling and human-calibrated LLM judge pipelines.
- **Performance & scalability**: Run fast Tier-1 deterministic evals on every prompt/model PR; run full expensive multi-trial (`k=3` pass@k for stochastic stability) evals nightly or before model/release promotions. Note: trace content payloads can be huge—keep raw prompt capture disabled or tail-sampled + redacted in production!
- **Testing strategy**: Assert that OTel spans redact secrets/PII before export, and verify eval runner detects an intentionally broken prompt or swapped citation ID.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting evaluation examples, or other cases of the same customer or document, inside few-shot prompts or tuning data (data leakage invalidates scores; see the [split check](./fine-tuning.md)); running a single trial (`n=1`) on a noisy prompt and assuming a +2% swing is statistically real; shipping an uncalibrated LLM judge whose score correlates poorly with user satisfaction; logging unredacted customer PII/API keys into third-party tracing SaaS; omitting `app.prompt_version` tags (making post-deploy regression triage impossible).
- **Multi-agent guidance**: Never allow a coding agent to "improve" an eval score by weakening assertions or overfitting prompt rules to exact test-case IDs; treat `evals/` as a protected regression gate audited by `role.verifier`.
- **Compatible approaches**: Pair with [Monitoring and Health Checks](../operations/monitoring-and-health-checks.md), [Prompting](./prompting.md), and [Provider Adapters, Routing, and Fallback](./provider-adapters-routing-and-fallback.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Committed `evals/golden.jsonl` (30–50 cases) + CI script running deterministic schema/invariant checks + OTel GenAI metadata-only spans (`model`, `input_tokens`, `output_tokens`, `duration`, `prompt_version`).
- **Migration path**: Manual test checklist -> committed deterministic golden suite -> OTel GenAI tracing -> human-calibrated LLM-as-a-judge + continuous production failure mining back into `evals/`.
- **Validation checklist**:
  - [ ] Versioned golden dataset covers happy paths, abstentions, edge cases, and prompt-injection cases.
  - [ ] Deterministic assertions run before any LLM judge; LLM judges are calibrated against human labels.
  - [ ] Traces follow OpenTelemetry GenAI conventions (`invoke_agent` / `chat` / `execute_tool`) with `prompt_version` tagging.
  - [ ] Raw prompt/completion content capture is off by default or strictly PII-redacted with bounded retention.

> **Verification note (Stage 3C):** Evaluation harnesses must explicitly assert a **non-empty response** and **at least one valid citation** whenever `expect_abstention` is `False`; otherwise empty `{}` outputs satisfy vacuous subset checks and silently pass.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://opentelemetry.io/blog/2026/genai-observability/ | OpenTelemetry / James Newton-King | Inside the LLM Call: GenAI Observability with OpenTelemetry (May 14, 2026) | 2026-12-21 | OTel GenAI span tree (invoke_agent/chat/execute_tool), attributes, metrics, and privacy-by-default content capture |
| https://platform.openai.com/docs/guides/evals | OpenAI | Working with Evals Best Practices (current) | 2026-12-21 | Golden datasets, deterministic vs. model graders, and continuous regression testing |
| https://arxiv.org/abs/2306.05685 | Lianmin Zheng et al. | Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena, NeurIPS (2023) | 2026-12-21 | Position, verbosity, and self-enhancement biases in LLM judges and human agreement calibration |
