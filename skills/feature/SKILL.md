---
id: skill.feature
title: Incremental Feature Scoping and Acceptance Definition
kind: skill
status: active
version: 0.1.0
owner: role.product-manager
aliases: [skill-feature, feature-delta-scoping]
tags: [product, feature, scope, acceptance, delta]
depends_on: [core.grill-me-policy, core.approvals, core.quality-policy, role.product-manager, skill.scope-filter]
related: [command.feature, workflow.new-feature, skill.contract-design, skill.impact-analysis, skill.implement, skill.test]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Incremental Feature Scoping and Acceptance Definition

## Trigger and Exclusions

- **Trigger**: Explicit `/feature` or adding a bounded new capability to an existing codebase (`workflow.new-feature`).
- **Exclusions**:
  - Do NOT use for greenfield product discovery; use [skill.init](../init/SKILL.md) + [skill.grill-me](../grill-me/SKILL.md).
  - Do NOT use for structural refactoring without behavior changes ([skill.refactor](../refactor/SKILL.md)) or defect correction ([skill.fix](../fix/SKILL.md)).
  - Do NOT bundle speculative extra features into the delta without explicit user opt-in.

## Read Only These Prerequisites

- [core/grill-me-policy.md](../../core/grill-me-policy.md)
- [core/quality-policy.md](../../core/quality-policy.md)
- Existing `.agents/state.md`, `.agents/decisions/index.md`, `.agents/decisions/overrides.md`, and affected repository modules

## Inputs and Permissions

- **Required inputs**: Feature request description, target repository state, and any existing product/architecture constraints.
- **Host permissions needed**: `read-only` for codebase inspection; `workspace-write` to record the feature spec/task card in `.agents/`.

## Ordered Procedure and Decision Points

1. **Inspect existing behavior first**: Read the affected routes, components, services, schemas, and tests to establish the exact baseline before asking questions.
2. **Isolate the scope delta**:
   - Run [skill.scope-filter](../scope-filter/SKILL.md) to drop already settled product and technical choices.
   - Define clearly what changes, what MUST remain backward-compatible, and what is explicitly excluded from this feature.
   - Surface any conflict with existing policies, budgets, or architecture immediately (pausing only the conflicting part).
3. **Define concrete acceptance criteria and edge states**:
   - Write testable acceptance scenarios covering happy path plus applicable edge states (`loading`, `empty`, `partial`, `denied`, `error`, `retry`, `concurrent`, `offline`).
   - Identify required test updates where requested behavior intentionally supersedes older behavior (linking old and new expectations so unrelated assertions stay intact).
4. **Check downstream and contract impact**: Trigger [skill.contract-design](../contract-design/SKILL.md) if public APIs/schemas/shared types change, and [skill.impact-analysis](../impact-analysis/SKILL.md) if existing consumers are affected.
5. **Confirm scope delta approval**: Present the concise delta, explicit exclusions, acceptance scenarios, and any optional proposed follow-ups separately; proceed to `feature/<slug>` implementation only once scope delta is confirmed.

## Fallback When Tools Are Unavailable

- **No existing `.agents/` decision history**: Infer baseline constraints strictly from repository code, manifests, and tests, marking unrecorded product assumptions explicitly for confirmation.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Written feature delta card listing exact scope inclusions/exclusions, preserved compatibility boundaries, testable acceptance + edge-state scenarios, contract impact, and user confirmation on scope delta.
- **Failure / stagnation behavior**: If the requested feature actually requires a major architectural change or paid service commitment, halt feature scoping and escalate through [skill.architect](../architect/SKILL.md) / [skill.cost-estimate](../cost-estimate/SKILL.md) for explicit approval.

## Local State Updates

- Creates feature task card in `.agents/tasks/` and updates `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Workflow: [core/grill-me-policy.md](../../core/grill-me-policy.md), [workflows/new-feature.md](../../workflows/new-feature.md)
- Skills: [skill.scope-filter](../scope-filter/SKILL.md), [skill.contract-design](../contract-design/SKILL.md), [skill.implement](../implement/SKILL.md)
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`).
