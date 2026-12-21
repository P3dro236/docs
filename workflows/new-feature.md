---
id: workflow.new-feature
title: New Feature Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.product-manager
skills:
  - skill.feature
  - skill.scope-filter
  - skill.contract-design
  - skill.implement
  - skill.test
  - skill.review
depends_on:
  - area.core
  - role.product-manager
  - role.architect
  - role.tech-lead
  - role.qa
  - role.code-reviewer
  - command.feature
  - command.implement
  - command.test
  - command.review
related:
  - skill.feature
  - skill.scope-filter
  - skill.contract-design
  - skill.implement
  - skill.test
  - skill.review
  - workflow.visual-design
  - workflow.parallel-delivery
  - workflow.migration
  - template.task
  - template.plan
tags:
  - feature
  - delivery
  - scope-delta
---

# New Feature Workflow

## Trigger & Scope

- **Trigger**: Request to add a new user-facing capability, endpoint, integration, or workflow to an existing project.
- **Expected Outcome**: An approved, backward-compatible feature implemented on a `feature/` purpose branch with frozen contract updates, passing risk-selected tests, and independent code (and visual, if UI) review.
- **Key Control**: Approve the exact scope delta (including exclusions and compatibility impact) before coding.
- **Recorded Skips**: Skip `skill.contract-design` only when the feature touches no shared interface, schema, API, or cross-module contract—record why.

## Entry Preconditions

- Existing project state is known (via `.agents/` or inspected repository).
- No unresolved staging blocker prevents branching cleanly from current `staging`.
- **Blockers**: Unresolved conflict between the requested feature and an established project constraint (e.g., offline-only rule vs. hosted API) or unapproved scope delta.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.feature` ([/feature](../commands/feature.md)) | [Product Manager](../agents/product-manager.md) | Define user outcome, affected actors/permissions, explicit exclusions, edge states, and testable acceptance criteria. |
| 2 | `skill.scope-filter` | [Product Manager](../agents/product-manager.md) | Omit settled questions; confirm only the delta, backward-compatibility guarantees, and whether a smaller local workflow suffices. |
| 3 | **Approval Gate** | User & [Product Manager](../agents/product-manager.md) | Obtain explicit approval for the scope delta (and any paid commitment or policy exception). |
| 4 | `skill.contract-design` | [Architect](../agents/architect.md) | Freeze public interface, API, schema, failure semantics, and shared fixture updates before implementation (triggering [Migration](./migration.md) if persisted schemas change and [Visual Design](./visual-design.md) if substantial new UI is added). |
| 5 | `skill.implement` ([/implement](../commands/implement.md)) | [Tech Lead](../agents/tech-lead.md) | Branch `feature/<slug>` from `staging`, assign non-overlapping specialist tasks (using TDD for critical rules), and integrate slices cleanly. |
| 6 | `skill.test` ([/test](../commands/test.md)) | [QA Engineer](../agents/qa.md) | Execute unit, contract, integration, regression, and relevant edge-state checks mapped directly to acceptance criteria. |
| 7 | `skill.review` ([/review](../commands/review.md)) | [Code Reviewer](../agents/code-reviewer.md) | Independently inspect the local diff against approved scope, contracts, reuse rules, dependency hygiene, and security basics (plus [Visual Reviewer](../agents/visual-reviewer.md) for UI changes). |

## Explicit Approval Gates

- **Scope Delta Approval**: Mandatory before implementation when the feature alters user-visible commitments, data handling, architecture, or recurring cost (see [Approvals](../core/approvals.md)).
- **Adjacent Suggestions**: Any extra enhancements noticed during scoping or coding are proposed separately and never silently bundled.
- **Promotion Gates**: Integration into `staging` follows green review and combined tests; merging to `main` and deploying require separate explicit approvals.

## File Ownership & Parallelism Rules

- Create a dedicated `feature/<slug>` branch per coherent feature.
- If multiple specialists work concurrently (e.g., [Backend](../agents/backend.md) and [Frontend](../agents/frontend.md)), apply [Parallel Delivery](./parallel-delivery.md) with frozen fixtures and strictly disjoint write paths.

## Fallback Conditions

- **Feature Conflicts with Local Policy**: Pause only the conflicting feature, present compliant alternatives vs. an explicit policy change, and keep unrelated work unaffected.
- **Single-Session Host**: Execute roles sequentially, disclose self-review explicitly, and mark independent code/visual review as pending external sign-off.
- **Missing External Sandbox/Device**: Verify contract/unit logic locally and explicitly mark unrunnable end-to-end checks `unverified`.

## Exit Criteria & Evidence

- Recorded scope delta, exclusions, and acceptance criteria.
- Frozen contract/ADR updates (if applicable) and clean Conventional Commits on `feature/<slug>`.
- Acceptance-to-test evidence matrix with passing automated tests and zero unresolved `Critical`/`High` review findings (plus separate visual sign-off when UI changed).

## Rollback & Recovery Path

- If tests or review fail, route fixes on the same `feature/<slug>` branch without polluting `staging`; after three stagnant attempts on one cause, rotate context or escalate to the [Tech Lead](../agents/tech-lead.md).
- If `staging` breaks after integration, isolate and revert or patch cleanly per [Git Policy](../core/git-policy.md).
