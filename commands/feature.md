---
id: command.feature
title: "Command: /feature"
kind: command
status: active
version: 0.1.0
owner: role.product-manager
target_skill: skill.feature
aliases:
  - "/feature"
depends_on:
  - area.core
  - role.product-manager
related:
  - skill.feature
  - skill.scope-filter
  - skill.contract-design
  - role.tech-lead
  - role.architect
  - workflow.new-feature
  - template.plan
tags:
  - feature
  - scope-delta
  - delivery
---

# /feature

## Command & Aliases

- **Canonical Command**: `/feature`
- **Aliases**: None
- **Plain-English Invocation**: "Add a new feature", "Scope and implement a feature delta", or "Define acceptance criteria for an addition."

## Primary Owner & Target Skill

- **Primary Owner**: [Product Manager](../agents/product-manager.md) (`role.product-manager`)
- **Target Skill**: `skill.feature`

## Preconditions & Scope Filter

- **Preconditions**: Existing project context (initialized `.agents/` state or inspected repository) and a clear description of the requested capability.
- **Scope Filter**: Run `skill.scope-filter` to ask only about the **scope delta**—never repeat settled questions from prior interviews. Challenge whether a smaller local workflow suffices before expanding system surface area.

## Execution Steps

1. Announce `skill.feature` and inspect existing `.agents/` decisions, overrides, architecture, and affected code paths.
2. Identify the exact scope delta: user outcome, affected actors/permissions, explicit exclusions, compatibility with existing behaviors, and edge states (`loading`, `empty`, `denied`, `error`, `offline`).
3. Define testable acceptance criteria and verify whether existing project policies (such as no-network constraints or budget ceilings) conflict with the feature.
4. Obtain explicit approval for the scope delta (and any architecture/contract changes via [Architect](../agents/architect.md) `skill.contract-design`).
5. Branch from `staging` on a dedicated `feature/<slug>` branch, hand off to [Tech Lead](../agents/tech-lead.md) for implementation (`skill.implement`), run risk-selected tests ([/test](./test.md)), and complete independent review ([/review](./review.md)).

## Approval Gates

- Invoking `/feature` **never grants host permissions**, bypasses scope-delta approval, or authorizes unapproved architectural, paid-service, merge-to-main, or deploy actions (see [Approvals](../core/approvals.md)).
- Any policy conflict (e.g., hosted inference in an offline-only project) pauses only the conflicting feature until resolved by the user.

## Exit Evidence

- **Approved Addition with Tests**: Recorded scope delta and exclusions, frozen contract updates (if any), implemented feature on a `feature/` branch, passing acceptance/regression tests, and independent code/visual review verdict.

## Fallback Behavior

- **Feature Requires Breaking Architecture Shift**: Pause feature coding and escalate through [/architect](./architect.md) and [/plan](./plan.md) before modifying production modules.
- **Ambiguous Delta**: Ask only the minimum blocking questions via `skill.question-filter` and record answers in `.agents/`.
