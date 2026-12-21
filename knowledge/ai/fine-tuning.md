---
id: knowledge.ai.fine-tuning
title: "Fine-Tuning (SFT, LoRA/QLoRA, DPO/RL) vs. Prompting and RAG"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [fine-tuning, sft, lora, qlora, dpo, distillation, model-adaptation]
covers: [knowledge.ai.fine-tuning]
tags: [ai, fine-tuning, training, mlops, cost]
depends_on: [knowledge.ai.prompting, knowledge.ai.model-evaluation]
related: [knowledge.ai.rag, knowledge.ai.local-models, knowledge.ai.caching]
sources: ["https://arxiv.org/abs/2106.09685", "https://arxiv.org/abs/2305.18290", "https://csrc.nist.gov/pubs/sp/800/218/a/final", "https://platform.openai.com/docs/guides/fine-tuning"]
updated: 2026-12-21
---

# Fine-Tuning (SFT, LoRA/QLoRA, DPO/RL) vs. Prompting and RAG

## Problem, Applicability, and Counterexamples

Adapts model weights to achieve consistent specialized behavior, strict compact output formatting, or frontier-to-small model distillation when prompting and retrieval hit measurable quality, latency, or unit-cost ceilings.

**When to use**: High-volume narrow tasks (classification, domain extraction, routing, domain code/SQL generation, brand voice) where hundreds to thousands of verified high-signal examples exist and distilling a frontier model into a small fast model slashes latency and cost 5x–20x.

**When to avoid / Counterexamples**:
- **Never fine-tune to inject mutable factual knowledge** (product prices, inventory, company policies, current docs)—fine-tuning does not reliably update factual recall and cannot be selectively purged for GDPR/LGPD erasure; use [RAG and Embeddings](./rag-and-embeddings.md) instead!
- Never start a new project with fine-tuning before exhausting prompt engineering, few-shot examples, structured outputs, and RAG measured against a golden evaluation set.
- Do not fine-tune on fewer than ~50–100 clean, audited examples or on raw uncleaned production logs (garbage-in degrades general reasoning and amplifies hallucinations).

## Mechanism and Worked Example

### Decision Criteria, Dataset Curation, and Parameter-Efficient Adaptation

#### Objective Adoption Ladder
1. **Prompt + Strict Schema + Few-Shot**: Minutes to iterate; zero training ops.
2. **RAG + Hybrid Retrieval**: Solves private/fresh factual grounding cleanly.
3. **Supervised Fine-Tuning (SFT / LoRA / QLoRA)**: Justified when evals show (a) prompting cannot hit target style/format reliability, (b) prompt prefix tokens are bloated with 50+ few-shot examples on high-QPS traffic, or (c) **distillation**—generating verified outputs with a frontier model + deterministic validator, then fine-tuning a small/economy/local model (e.g., 3B–14B) to match accuracy at 10x lower latency and cost.
4. **Preference / Verifier Optimization (DPO / GRPO / RLVR)**: Apply *after* SFT only when binary verifiable rewards (passing unit tests, valid SQL execution, schema adherence) or ranked human preferences distinguish subtle quality tiers.

#### Engineering Discipline for Fine-Tuning Pipelines
- **Data quality dominates data quantity**: 500 meticulously audited, diverse, deduplicated examples beat 50,000 noisy scraped rows. Enforce strict **train / validation / held-out test splits** grouped by entity/user so zero near-duplicates leak into evaluation!
- **Privacy & provenance (NIST SP 800-218A)**: Strip PII/secrets from training sets before fine-tuning (weights cannot be easily unlearned upon a user's GDPR/LGPD deletion request!), record dataset hash + license provenance, and verify upstream provider Terms of Service before distilling outputs from commercial APIs into competing weights.
- **Parameter-Efficient Fine-Tuning (LoRA / QLoRA)**: Freeze base weights and train low-rank adapter matrices ($r = 8\text{–}64$, updating attention + MLP projections), reducing GPU VRAM by 3x–10x while letting one base model serve multiple lightweight adapters—watch for **catastrophic forgetting** by mixing a small percentage of general instruction-following data and tracking regression on non-target tasks.
- **Model lifecycle debt**: Fine-tuned weights are pinned to one base model snapshot. Whenever the base model deprecates (typically every 12–24 months), your curated dataset and automated eval harness—not the frozen checkpoint—are your durable asset!

**Worked Example (unexecuted JSONL chat-SFT training record + split hygiene validation in Python):**

```python
# Unexecuted example — validate fine-tuning JSONL dataset for schema and split leakage (run PII scrubbing separately)
import hashlib, json

def validate_sft_split(train_path: str, test_path: str) -> dict:
    def load_hashes(p: str) -> set[str]:
        hashes = set()
        with open(p, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                if "messages" not in rec or len(rec["messages"]) < 2:
                    raise ValueError("Invalid SFT record: 'messages' must contain at least 2 entries")
                canonical = json.dumps(
                    [{"role": m.get("role", ""), "content": str(m.get("content") or "").strip().lower()} for m in rec["messages"]],
                    sort_keys=True,
                    ensure_ascii=False,
                )
                hashes.add(hashlib.sha256(canonical.encode("utf-8")).hexdigest())
        return hashes

    train_h, test_h = load_hashes(train_path), load_hashes(test_path)
    overlap = train_h & test_h
    if overlap:
        raise ValueError(f"Data leakage detected: {len(overlap)} overlapping records!")
    return {"train_unique": len(train_h), "test_unique": len(test_h), "leakage": 0}
```

**Decision: did tuning beat retrieval?** Freeze the best prompt-plus-retrieval system first, then run both on the same held-out cases, split by customer or document so near-duplicates stay on one side. Compare them case by case, not by two percentages. Example with 200 cases: retrieval passes 168 and tuning passes 176. If tuning fixes 14 cases and breaks 6, the exact McNemar test gives p = 0.12: the 4-point gain is not evidence. If it fixes 24 and breaks 6, p = 0.001. Before the run, write down the smallest gain worth the cost of retraining, hosting, and a rollback path. Prefer retrieval when the facts change more often than you can retrain, or when answers need citations.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium–High (dataset curation, cleaning, versioning, training runs, regression evals, and serving either via provider fine-tune endpoints—which often carry higher per-token/hosting floors—or self-hosted GPU clusters).
- **Performance & scalability**: Distilling a 5,000-token few-shot frontier prompt into a fine-tuned small model frequently reduces latency by 3x–8x and unit token cost by 5x–20x at sustained high volume (hundreds of thousands+ calls/month).
- **Testing strategy**: Evaluate every fine-tuned candidate against (1) the untuned base model, (2) the prompted frontier baseline, and (3) a general safety/refusal regression suite to detect catastrophic forgetting or weakened safety guardrails.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Fine-tuning to teach changing business facts (immediate staleness); training on unverified raw user data containing PII or prompt injections (data poisoning / privacy breach); evaluating on training examples (data leakage -> illusory 99% score); ignoring fine-tuned model hosting minimums (idle dedicated GPU/endpoint costs exceeding API savings at low QPS); forgetting to re-test safety refusals after SFT (fine-tuning can weaken alignment!).
- **Multi-agent guidance**: Keep fine-tuning pipelines decoupled from application code—version training datasets, hyperparameters, and eval reports as reproducible artifacts, and require explicit cost/ROI approval (`core/approvals.md`) before committing paid training or dedicated serving GPUs.
- **Compatible approaches**: Pair with [Model Evaluation and Tracing](./model-evaluation-and-tracing.md), [Local Models and Hardware Acceleration](./local-models-and-hardware-acceleration.md), and [Supply Chain, SBOM, and NIST SSDF](../security/supply-chain-sbom-and-ssdf.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Prompt engineering + prefix-cached few-shot demonstrations + strict JSON Schema + RAG.
- **Migration path**: Prompting + golden eval set -> collect verified frontier traces -> curate clean deduplicated SFT dataset (500–2,000 rows) -> LoRA fine-tune a small model -> shadow-compare in production before cutover.
- **Validation checklist**:
  - [ ] Prompting + RAG baseline was measured on a golden eval set and proven insufficient on quality, latency, or unit cost.
  - [ ] Training data is PII-scrubbed, provenance-logged, deduplicated, and verified zero-leakage against the held-out test split.
  - [ ] Fine-tuned model beats baseline on target metrics without safety or general-capability regressions.
  - [ ] Dataset + eval pipeline is preserved in Git for painless re-training when base models rotate.

> **Verification note (Stage 3C):** Do not rely on Python `assert` for data-leakage gates; `python3 -O` strips assertions at runtime. Always use explicit conditional `raise ValueError(...)` checks and hash canonicalized full records rather than a single message index.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://arxiv.org/abs/2106.09685 | Edward J. Hu et al. | LoRA: Low-Rank Adaptation of Large Language Models, ICLR (2022) | 2026-12-21 | Low-rank adapter fine-tuning mechanics and VRAM efficiency |
| https://arxiv.org/abs/2305.18290 | Rafael Rafailov et al. | Direct Preference Optimization (DPO), NeurIPS (2023) | 2026-12-21 | Closed-form preference optimization without separate reward model training |
| https://csrc.nist.gov/pubs/sp/800/218/a/final | NIST | NIST SP 800-218A (Final, July 26, 2024) | 2026-12-21 | Dataset provenance, data-poisoning defenses, and model integrity controls |
| https://platform.openai.com/docs/guides/fine-tuning | OpenAI | Fine-Tuning Best Practices Documentation (current) | 2026-12-21 | When to fine-tune vs. prompt/RAG, dataset sizing, and iterative evaluation |
