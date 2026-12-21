---
id: command.plan
title: "Command: /plan"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.plan
aliases:
  - "/plan"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.plan
  - skill.plan-critique
  - skill.task-split
  - role.critic
  - role.architect
  - workflow.new-project
  - workflow.existing-project
  - template.plan
tags:
  - planning
  - dag
  - approval-gate
---

# /plan

## Command & Aliases

- **Canonical Command**: `/plan`
- **Aliases**: None
- **Plain-English Invocation**: "Create an implementation plan", "Order foundations, dependencies, and checks", or "Prepare a reviewed plan for approval."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.plan`

## Preconditions & Scope Filter

- **Preconditions**: Confirmed scope, explicit exclusions, acceptance criteria (from `/grill-me` or existing-project delta), and chosen/candidate architecture options (from `/architect` when applicable).
- **Scope Filter**: For small, bounded edits with settled architecture, produce a concise scoped plan. For new products or major changes, draft the full revisioned plan covering foundations, contracts, risks, costs, roadmap, test strategy, and specialist assignments.

## Execution Steps

1. Announce `skill.plan` and inspect current `.agents/` state, local overrides, and active repository files.
2. Order technical foundations first (public interfaces, schemas, failure semantics, acceptance examples, versions) before splitting downstream implementation work.
3. Build a directed acyclic task graph (DAG) by specialty with non-overlapping write paths, Mermaid hierarchy/dependency diagrams, explicit test/verification checks, and resource/budget profile options if relevant.
4. Draft the revisioned plan using [Plan Template](../templates/PLAN.md), explicitly listing included scope, explicit exclusions, key trade-offs, and unresolved commitments.
5. Route the draft plan through the [Critic](../agents/critic.md) (`skill.plan-critique`) and an independent plan reviewer to surface contradictions, hidden assumptions, and simpler paths; resolve findings before requesting user sign-off.
6. Present the reviewed revision to the user for explicit affirmative approval, recording approval strictly against that revision number (silence stays `pending`).

## Approval Gates

- Invoking `/plan` **never grants host permissions** and **never authorizes implementation**.
- Explicit affirmative user approval of the reviewed plan revision is mandatory before initial implementation starts (see [Approvals](../core/approvals.md)).
- Material changes invalidate only dependent approvals rather than discarding unrelated settled choices.

## Exit Evidence

- **Reviewed Revision Awaiting Approval**: Persisted revisioned plan document with task DAG, exclusions, critique resolution log, independent-review status (or explicit single-session disclosure), and explicit approval request prompt.

## Fallback Behavior

- **No Independent Reviewer Available**: Disclose clearly that single-session self-critique was performed instead of independent review, and ask the user whether to proceed or wait for external review before approving implementation.
- **Unresolved Scope or Contradictions**: Pause plan finalization and route missing product commitments back to [/grill-me](./grill-me.md).
