---
id: skill.reuse-review
title: Shared Logic and Reuse Review
kind: skill
status: active
version: 0.1.0
owner: role.code-reviewer
aliases: [skill-reuse-review, dry-boundary-review]
tags: [code-review, dry, reuse, coupling, refactoring]
depends_on: [core.quality-policy, role.code-reviewer]
related: [workflow.refactoring, skill.review, skill.refactor, skill.unslop-code]
source_ids: [phase-0-spec, SRC-001, SRC-002]
updated: 2026-12-21
---

# Shared Logic and Reuse Review

## Trigger and Exclusions

- **Trigger**: Before introducing new utility/helper code, during `workflow.refactoring` before extracting shared modules, or during [skill.review](../review/SKILL.md) when evaluating apparent duplication vs. premature abstraction.
- **Exclusions**:
  - Do NOT blindly merge two code blocks merely because their syntax looks similar today.
  - Do NOT delete existing duplicated or unused utilities without explicit user approval per [core/approvals.md](../../core/approvals.md).

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- Target files being added or refactored plus existing shared utilities/modules in the repository

## Inputs and Permissions

- **Required inputs**: Candidate duplicated code blocks, proposed shared abstraction, or new helper about to be authored.
- **Host permissions needed**: Strictly `read-only` (review and recommendation).

## Ordered Procedure and Decision Points

1. **Search for existing canonical implementations first**: Before authorizing new logic, inspect existing domain modules, shared utilities, and standard-library/native capabilities to verify whether the rule already exists in the codebase.
2. **Apply the "Reason to Change" test (Genuine Rule vs. Accidental Similarity)**:
   - **Extract / Reuse** when two call sites enforce the *same business rule, invariant, or protocol contract* and MUST change together if that rule changes (for example, tax calculation, auth token validation, canonical ID normalization).
   - **Keep Separate** when two blocks merely look similar structurally today but belong to independent domains or UI flows that are likely to diverge (for example, two unrelated forms or two API adapters whose payloads happen to share fields now).
3. **Evaluate abstraction cost**: Verify that any proposed shared helper reduces total cognitive load without forcing boolean flag proliferation, awkward generic type gymnastics, or hidden cross-layer coupling.
4. **Check native vs. third-party dependency threshold**: Prefer existing codebase utilities or native platform APIs; justify any new external dependency only when native/existing options impose real complexity or reliability/security risks, checking license and maintenance health.
5. **Emit reuse verdict**: Recommend `reuse-existing`, `extract-shared-rule`, `keep-decoupled`, or `inline-premature-abstraction` (handing unnecessary wrappers to [skill.unslop-code](../unslop-code/SKILL.md)).

## Fallback When Tools Are Unavailable

- **No static duplicate-code analyzer**: Inspect target modules and search key domain symbols directly; record scope inspected clearly.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Concrete reuse verdict for each reviewed construct citing exact file/symbol locations, reason-to-change analysis, coupling impact, and explicit recommendation.
- **Failure / stagnation behavior**: If extracting a shared helper would create a circular dependency between modules, reject the extraction and propose inverting or isolating the shared contract instead.

## Local State Updates

- Read-only; findings feed into the active refactoring plan or code review report.

## Related Knowledge and Sources

- Policies: [core/quality-policy.md](../../core/quality-policy.md)
- Skills: [skill.review](../review/SKILL.md), [skill.unslop-code](../unslop-code/SKILL.md), [skill.refactor](../refactor/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`) + normalized owned `SRC-001` (`CLEAN_CODE.md` pragmatic DRY) and `SRC-002` (`SOLID.md` cohesion/coupling).
