---
id: skill.scope-filter
title: Discovery Scope Filter
kind: skill
status: active
version: 0.1.0
owner: role.product-manager
aliases: [skill-scope-filter, settled-question-filter]
tags: [discovery, scope, filtering, delta, efficiency]
depends_on: [core.grill-me-policy, core.memory-policy, role.product-manager]
related: [skill.grill-me, skill.question-filter, skill.feature, workflow.existing-project, workflow.new-feature]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Discovery Scope Filter

## Trigger and Exclusions

- **Trigger**: Before issuing any discovery or feature-refinement questions, during existing-project onboarding (`workflow.existing-project`), or during incremental feature scoping (`workflow.new-feature`).
- **Exclusions**:
  - Do NOT use to silence genuine conflicts, obsolete assumptions, or material new commitments; those must reopen explicitly.
  - Do NOT use to classify individual surviving questions into ask/infer/inspect/defer; pass surviving candidates to [skill.question-filter](../question-filter/SKILL.md).

## Read Only These Prerequisites

- [core/grill-me-policy.md](../../core/grill-me-policy.md)
- [core/memory-policy.md](../../core/memory-policy.md)
- Current `.agents/decisions/index.md`, `.agents/decisions/overrides.md`, and affected repository artifacts

## Inputs and Permissions

- **Required inputs**: Draft candidate question list (or change request), existing local decision records, and observed codebase state.
- **Host permissions needed**: `read-only` workspace inspection.

## Ordered Procedure and Decision Points

1. **Cross-check against settled sources**: For every candidate topic, check four authoritative sources in order:
   - Latest explicit user prompt
   - Approved `.agents/decisions/` and `.agents/decisions/overrides.md`
   - Current repository code, configs, schemas, and tests
   - Observed local runtime/tooling environment
2. **Quote settled evidence internally**: Whenever a topic is already answered, attach the exact source reference (file path, decision ID, or prompt quote) rather than relying on memory.
3. **Apply the reopen test**: Drop the question UNLESS at least one reopen condition holds:
   - Two authoritative sources conflict.
   - The recorded decision is invalidated by changed constraints or newer code.
   - The new request introduces material scope outside the prior decision's boundary.
4. **Strip trivial implementation details**: Remove questions about conventional internal implementation choices (such as internal helper naming, routine ORM selection when no portability/cost impact exists, or formatting preferences) that carry no user-visible, financial, architectural, or hard-to-reverse consequence.
5. **Isolate existing-system delta**: For existing projects, keep ONLY questions covering what must be preserved, what migrates, and what changed since the last approved decision.
6. **Emit the trimmed candidate set**: Pass the surviving delta topics to [skill.question-filter](../question-filter/SKILL.md) alongside a brief log of omitted settled decisions and their evidence references.

## Fallback When Tools Are Unavailable

- **Missing `.agents/` history**: Inspect repository documentation, manifests, and recent commits directly; clearly note that prior decision history was absent so only codebase-verifiable facts were filtered out.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Filtered delta topic list plus an internal omission trace mapping each dropped question to its observed source or triviality rationale (zero previously settled questions re-asked without a conflict/obsolescence trigger).
- **Failure / stagnation behavior**: If an apparent settled decision contradicts actual code on disk, do NOT drop it—flag the contradiction explicitly for [skill.grill-me](../grill-me/SKILL.md) or [skill.context-recovery](../context-recovery/SKILL.md).

## Local State Updates

- Read-only filter; no persistent state mutations required unless a conflict is logged into `.agents/state.md`.

## Related Knowledge and Sources

- Policies: [core/grill-me-policy.md](../../core/grill-me-policy.md), [core/memory-policy.md](../../core/memory-policy.md)
- Skills: [skill.grill-me](../grill-me/SKILL.md), [skill.question-filter](../question-filter/SKILL.md)
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`).
