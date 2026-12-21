---
id: skill.cost-estimate
title: Post-Credit and Growth Cost Estimation
kind: skill
status: active
version: 0.1.0
owner: role.operations
aliases: [skill-cost-estimate, operating-cost-model]
tags: [operations, cost, finops, scaling, planning]
depends_on: [core.approvals, core.grill-me-policy, role.operations]
related: [skill.plan, skill.architect, skill.provider-selection, skill.release]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Post-Credit and Growth Cost Estimation

## Trigger and Exclusions

- **Trigger**: Planning any architecture or feature that introduces hosted infrastructure, managed databases, storage/egress, third-party APIs, or paid AI model inference, or before requesting approval for any paid commitment.
- **Exclusions**:
  - Do NOT provision paid resources, upgrade billing plans, or commit spend; every paid commitment requires explicit user approval per [core/approvals.md](../../core/approvals.md).
  - Do NOT quote fabricated provider prices from memory; verify current official pricing or mark unverified figures explicitly as estimates/placeholders.

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [core/grill-me-policy.md](../../core/grill-me-policy.md)
- Active architecture options, scale assumptions, and budget constraints in `.agents/decisions/`

## Inputs and Permissions

- **Required inputs**: Candidate infrastructure/API/AI providers, expected traffic/storage/token volume across scenarios, user budget ceiling, and any temporary free-tier or promotional credits.
- **Host permissions needed**: `read-only` (plus optional network lookup only if authorized to verify current official vendor pricing).

## Ordered Procedure and Decision Points

1. **Inventory every cost driver**: List compute, database/storage, bandwidth/egress, backups/snapshots, observability/logging, CI/CD minutes, third-party SaaS APIs, and AI inference tokens/requests.
2. **Model three explicit tiers**:
   - **Baseline / Launch**: Initial expected load with free tiers noted separately.
   - **Post-Credit Steady State**: True recurring monthly cost once startup credits, trials, or introductory free tiers expire.
   - **Plausible Growth (5x–10x)**: Cost curve under realistic usage growth, highlighting non-linear cliffs (egress fees, per-seat licensing, connection-pool tiers, token volume spikes).
3. **Separate verified pricing from assumptions**: Cite pricing source/date for verified unit rates; mark any unverified unit price or traffic assumption explicitly with sensitivity bounds.
4. **Identify cost-control guardrails**: Specify concrete levers (rate limits, caching, model tiering, budget alerts, hard spend caps, lifecycle retention policies, or local/self-hosted alternatives) that protect against runaway bills.
5. **Flag approval gates**: Highlight any item crossing zero-cost or user budget boundaries so explicit user approval is captured before provisioning.

## Fallback When Tools Are Unavailable

- **Offline / no current pricing lookup**: Build the parametric usage formula (units x rate) with clearly marked `[verify current vendor rate]` fields rather than inventing outdated pricing numbers.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Cost model table showing Baseline, Post-Credit, and Growth tiers, explicit usage assumptions, non-linear cost cliffs, concrete spend guardrails, and clear verified vs. estimated labels.
- **Failure / stagnation behavior**: If projected post-credit cost exceeds the user's stated budget, halt architecture sign-off and present lower-cost architectural alternatives to the user.

## Local State Updates

- Appends or links the cost model inside `.agents/plans/` and flags paid-commitment gates in `.agents/decisions/index.md`.

## Related Knowledge and Sources

- Policies: [core/approvals.md](../../core/approvals.md), [core/grill-me-policy.md](../../core/grill-me-policy.md)
- Skills: [skill.plan](../plan/SKILL.md), [skill.provider-selection](../provider-selection/SKILL.md)
- Knowledge to load on demand: Cost drivers and provider limits (confirm prices on the provider page; articles hold no current price list): [cloud-and-cost-optimization](../../knowledge/operations/cloud-and-cost-optimization.md), [cloud-providers-aws-gcp-azure-vercel](../../knowledge/operations/cloud-providers-aws-gcp-azure-vercel.md), [caching-quotas-and-token-cost](../../knowledge/ai/caching-quotas-and-token-cost.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`).
