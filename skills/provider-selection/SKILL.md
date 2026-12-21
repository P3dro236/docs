---
id: skill.provider-selection
title: AI Model and Provider Selection
kind: skill
status: active
version: 0.1.0
owner: role.ai-engineer
aliases: [skill-provider-selection, ai-provider-selection]
tags: [ai, models, providers, portability, fallback, evaluation]
depends_on: [core.approvals, core.grill-me-policy, core.security-policy, role.ai-engineer]
related: [skill.architect, skill.cost-estimate, skill.model-routing, skill.prompt-engineering, skill.plan]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# AI Model and Provider Selection

## Trigger and Exclusions

- **Trigger**: Choosing hosted or local AI models/providers for an application feature, evaluating provider portability/fallbacks, or validating whether AI inference is justified over deterministic logic.
- **Exclusions**:
  - Do NOT use for choosing which internal agent worker runs a coding task inside a multi-agent workflow; use [skill.model-routing](../model-routing/SKILL.md).
  - Do NOT export private user data or secrets into external research queries or evaluation prompts.
  - Do NOT commit paid provider subscriptions or API billing without explicit user approval.

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [core/grill-me-policy.md](../../core/grill-me-policy.md)
- [core/security-policy.md](../../core/security-policy.md)
- Product AI requirements in `.agents/decisions/` (use case, latency, budget, privacy/offline rules)

## Inputs and Permissions

- **Required inputs**: Target AI task definition, representative evaluation examples (sanitized), latency/throughput targets, privacy/data-residency constraints, budget ceiling, and fallback expectations.
- **Host permissions needed**: `read-only` (optional network lookup only if authorized to confirm current model specs/pricing).

## Ordered Procedure and Decision Points

1. **Challenge whether inference is truly necessary**: Confirm that deterministic rules, search/indexing, or simpler heuristics cannot solve the problem more reliably and cheaply.
2. **Define the model contract first**: Specify required capabilities (structured JSON/schema adherence, tool calling, context window, vision/audio, streaming), acceptable latency, failure tolerance, and sanitized evaluation examples before picking vendors.
3. **Evaluate candidate providers across five axes**:
   - **Capability fit**: Observed performance on task requirements (not marketing claims).
   - **Cost under load**: Input/output/cached token cost at baseline and growth via [skill.cost-estimate](../cost-estimate/SKILL.md).
   - **Latency and availability**: Time-to-first-token, rate limits, regional availability, and outage behavior.
   - **Privacy and compliance**: Zero-data-retention terms, local/on-device vs. hosted requirements, and jurisdiction constraints (LGPD/GDPR).
   - **Portability and lock-in**: Thin provider-adapter boundary so prompts, schemas, and evaluation suites survive model deprecation or vendor swaps.
4. **Design explicit degradation and fallback paths**: Specify concrete behavior on timeout, rate limit, malformed output, safety refusal, or spend-cap breach (retry with backoff, secondary model fallback, deterministic fallback, or clear user-facing error—never silent fabrication).
5. **Document selection and approval gate**: Record the chosen primary/fallback providers, adapter boundary, evaluation criteria, and cost ceiling; require explicit approval before provisioning paid API keys.

## Fallback When Tools Are Unavailable

- **Cannot benchmark live APIs or look up latest model catalogs**: Define the provider-agnostic adapter contract, evaluation rubric, and selection matrix with `[verify current model/pricing]` markers rather than citing stale training-cutoff specs as current truth.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Model contract, sanitized evaluation criteria, multi-axis provider comparison, explicit fallback/spend-cap design, and adapter boundary specification.
- **Failure / stagnation behavior**: If hosted inference violates a project's offline/privacy policy, stop and present local inference vs. explicit policy override options to the user.

## Local State Updates

- Saves provider comparison and model contract in `.agents/plans/` or an ADR under `.agents/decisions/`.

## Related Knowledge and Sources

- Policies: [core/grill-me-policy.md](../../core/grill-me-policy.md), [core/security-policy.md](../../core/security-policy.md)
- Skills: [skill.cost-estimate](../cost-estimate/SKILL.md), [skill.model-routing](../model-routing/SKILL.md), [skill.prompt-engineering](../prompt-engineering/SKILL.md)
- Knowledge to load on demand: Adapters, evaluation and cost: [provider-adapters-routing-and-fallback](../../knowledge/ai/provider-adapters-routing-and-fallback.md), [model-evaluation-and-tracing](../../knowledge/ai/model-evaluation-and-tracing.md), [caching-quotas-and-token-cost](../../knowledge/ai/caching-quotas-and-token-cost.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`).
