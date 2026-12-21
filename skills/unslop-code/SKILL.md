---
id: skill.unslop-code
title: Code Simplification and Speculative Abstraction Removal
kind: skill
status: active
version: 0.1.0
owner: role.code-reviewer
aliases: [skill-unslop-code, code-simplification]
tags: [code-review, kiss, yagni, simplification, refactoring]
depends_on: [core.quality-policy, core.approvals, role.code-reviewer, skill.reuse-review]
related: [workflow.refactoring, skill.review, skill.refactor, skill.unslop]
source_ids: [phase-0-spec, SRC-001, SRC-033]
updated: 2026-12-21
---

# Code Simplification and Speculative Abstraction Removal

## Trigger and Exclusions

- **Trigger**: Reviewing newly authored or AI-generated code for needless indirection, over-abstracted wrappers, pass-through factories, or boilerplate bloat (`skill.review`, `workflow.refactoring`), or simplifying an overly complex module while preserving exact behavior.
- **Exclusions**:
  - Do NOT use for visual/UI aesthetic slop; use [skill.unslop](../unslop/SKILL.md).
  - Do NOT remove legitimate abstraction boundaries that enforce real security boundaries, provider portability, testability at I/O seams, or public contracts.
  - Do NOT delete pre-existing dead code, unused files, or unused dependencies without explicit user approval per [core/approvals.md](../../core/approvals.md).

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/approvals.md](../../core/approvals.md)
- Target diff or module under inspection plus its test suite and callers

## Inputs and Permissions

- **Required inputs**: Target source files or local diff, approved architecture boundaries, and test suite verifying observable behavior.
- **Host permissions needed**: `read-only` when flagging simplifications in review; `workspace-write` + test execution when executing approved inline simplifications.

## Ordered Procedure and Decision Points

1. **Audit for classic speculative-abstraction smells**:
   - Single-implementation interfaces, factories, managers, or adapter wrappers with zero active polymorphism or I/O seam purpose.
   - Mirrored pass-through DTOs/mappers copying fields identically across artificial layers.
   - Deep boolean-flag helper pyramids trying to force unrelated flows through one over-generalized utility (cross-check with [skill.reuse-review](../reuse-review/SKILL.md)).
   - Long procedural `if/else` or `switch` dispatch chains that simplify cleanly into small declarative data tables/maps.
   - Verbose "what-the-code-does" comments, redundant defensive wrappers around already-validated internal types, or deep nesting solvable with guard clauses.
2. **Verify each candidate is genuinely needless**: Check ADRs, public API exports, external callers, and test mocks before recommending removal or inlining. Keep boundaries that carry real contractual or portability value.
3. **Apply the approval boundary**:
   - In-flight speculative bloat introduced inside the *current uncommitted task* may be simplified directly.
   - Pre-existing dead code, unused exports, or unused packages MUST be reported and gated behind explicit user approval before deletion.
4. **Simplify incrementally and prove equivalence**: Inline or collapse one needless layer at a time, running existing tests and type-checks after each simplification to prove observable behavior is unchanged.

## Fallback When Tools Are Unavailable

- **No automated test runner**: Restrict recommendations to read-only review findings citing exact `file:line` indirection paths and proposed simpler structures, marking runtime equivalence as `unverified`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Concrete before/after simplification summary showing reduced indirection/nesting, zero broken public contracts, zero unauthorized pre-existing deletions, and passing tests/type-checks proving behavioral equivalence.
- **Failure / stagnation behavior**: If removing an indirection breaks tests or exposes hidden dynamic callers, revert immediately and record why the boundary is required.

## Local State Updates

- Read-only findings attach to code review or refactoring notes; no extra `.agents/` files needed.

## Related Knowledge and Sources

- Policies: [core/quality-policy.md](../../core/quality-policy.md), [core/approvals.md](../../core/approvals.md)
- Skills: [skill.reuse-review](../reuse-review/SKILL.md), [skill.review](../review/SKILL.md), [skill.refactor](../refactor/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`) + normalized owned `SRC-001` (`CLEAN_CODE.md` KISS/YAGNI/data-driven) and `SRC-033`.
