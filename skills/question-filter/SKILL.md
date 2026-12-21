---
id: skill.question-filter
title: Candidate Question Triage Filter
kind: skill
status: active
version: 0.1.0
owner: role.product-manager
aliases: [skill-question-filter, question-triage]
tags: [discovery, questions, triage, assumptions, grill-me]
depends_on: [core.grill-me-policy, role.product-manager]
related: [skill.grill-me, skill.scope-filter, skill.plan]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Candidate Question Triage Filter

## Trigger and Exclusions

- **Trigger**: Called inside [skill.grill-me](../grill-me/SKILL.md) or any scoping workflow whenever candidate questions survive [skill.scope-filter](../scope-filter/SKILL.md) and need classification before interrupting the user.
- **Exclusions**:
  - Do NOT use to bypass mandatory user approvals defined in [core/approvals.md](../../core/approvals.md); approvals are never classified as `infer`.
  - Do NOT use to guess high-consequence product, legal, budget, or data-handling commitments.

## Read Only These Prerequisites

- [core/grill-me-policy.md](../../core/grill-me-policy.md)
- [core/approvals.md](../../core/approvals.md)
- Output of [skill.scope-filter](../scope-filter/SKILL.md)

## Inputs and Permissions

- **Required inputs**: Candidate delta questions, available repository/environment context, and current decision tree dependencies.
- **Host permissions needed**: `read-only` workspace inspection for any item classified `inspect`.

## Ordered Procedure and Decision Points

1. **Classify each candidate into exactly one of four buckets**:
   - **`inspect`**: Answerable by reading code, config, schemas, Git history, or local environment right now. Execute the inspection immediately instead of asking the user.
   - **`infer`**: Conventional, low-risk, reversible implementation detail with no material impact on user-visible behavior, recurring cost, privacy/security, or architecture. Make the sensible default choice, record the assumption, and state the exact condition that would invalidate it.
   - **`ask`**: Plausible answers materially change user-visible commitments, recurring cost, data retention/privacy, architecture, acceptance criteria, or hard-to-reverse choices.
   - **`defer`**: Dependent on an unanswered blocking question or belongs to a later phase (for example, detailed micro-UI polish before product direction is locked). Hold until prerequisites resolve.
2. **Detect blocking dependencies**: Among `ask` items, identify any single root decision whose answer eliminates or reshapes multiple follow-up questions. Ask that blocking question alone first.
3. **Group independent `ask` items**: Batch remaining independent `ask` questions into a crisp adaptive group using stable IDs (`Q01`, `Q02`, ...). Do not arbitrarily cap valuable questions or pad with filler.
4. **Audit neutrality**: Verify each `ask` question presents neutral options without biasing the user via an automatic recommendation (keep architectural recommendations separate under [skill.architect](../architect/SKILL.md)).
5. **Emit classification ledger**: Record `inspect` results, `infer` assumptions + invalidation triggers, active `ask` IDs, and `defer` queue.

## Fallback When Tools Are Unavailable

- **Cannot inspect target artifact** (for example, external API or restricted environment): Reclassify the `inspect` item to `ask` with an explicit note explaining why direct inspection was unavailable.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Every candidate question assigned to one of `ask`, `infer`, `inspect`, or `defer` with explicit rationale, verified inspection findings for `inspect` items, and invalidation rules for every `infer` assumption.
- **Failure / stagnation behavior**: If an `infer` assumption is later contradicted by user feedback or code reality, immediately surface the invalidation and promote it to `ask` or a decision update.

## Local State Updates

- Assumptions produced by `infer` are recorded in the active interview or plan document under `.agents/decisions/`.

## Related Knowledge and Sources

- Policies: [core/grill-me-policy.md](../../core/grill-me-policy.md), [core/approvals.md](../../core/approvals.md)
- Skills: [skill.grill-me](../grill-me/SKILL.md), [skill.scope-filter](../scope-filter/SKILL.md)
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`).
