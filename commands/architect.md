---
id: command.architect
title: "Command: /architect"
kind: command
status: active
version: 0.1.0
owner: role.architect
target_skill: skill.architect
aliases:
  - "/architect"
depends_on:
  - area.core
  - role.architect
related:
  - skill.architect
  - skill.contract-design
  - role.critic
  - role.security-architect
  - workflow.new-project
  - template.adr
  - template.override
tags:
  - architecture
  - adr
  - tradeoffs
---

# /architect

## Command & Aliases

- **Canonical Command**: `/architect`
- **Aliases**: None
- **Plain-English Invocation**: "Compare architecture options", "Design module boundaries and ADRs", or "Rank viable technical architectures with migration effort."

## Primary Owner & Target Skill

- **Primary Owner**: [Architect](../agents/architect.md) (`role.architect`)
- **Target Skill**: `skill.architect`

## Preconditions & Scope Filter

- **Preconditions**: Confirmed product outcome, maturity stage, relevant scale dimension, constraints, and any existing codebase or local overrides.
- **Scope Filter**: Favor simple, evolvable foundations with minimal dependencies. Do not propose distributed complexity when a local-first or modular-monolith architecture meets the actual scale dimension.

## Execution Steps

1. Announce `skill.architect` and inspect existing architecture, dependencies, local ADRs, and `.agents/decisions/overrides.md`.
2. Identify up to three credible, materially viable architectural options tailored to the project's maturity stage (`prototype`, `MVP`, `personal`, `production`, `enterprise`).
3. Evaluate each option objectively on fit, drawbacks, operational and recurring cost after credits, vendor lock-in trade-offs, multi-agent parallelism friendliness, compatibility impact, and migration effort.
4. Present the comparison neutrally first, then state the recommended choice and concise rationale separately—allowing the user to retain their original plan if preferred.
5. Define module boundaries, versioned public interface contracts (`skill.contract-design`), and trust boundaries with the [Security Architect](../agents/security-architect.md).
6. Draft the resulting ADR using [ADR Template](../templates/ADR.md) (retaining any superseded ADRs with links to replacements) and record any local override to shared guidance in `.agents/decisions/overrides.md`.

## Approval Gates

- Invoking `/architect` **never grants host permissions** or approves an architectural shift automatically.
- Adopting a new architecture, breaking compatibility for published users, or committing to paid infrastructure/services requires explicit user approval (see [Approvals](../core/approvals.md)).

## Exit Evidence

- **Choice with Rationale & ADR**: Ranked comparison of up to three options, explicit recommendation with migration effort, draft or approved ADR, and defined module/contract boundaries.

## Fallback Behavior

- **Missing Scale or Budget Constraints**: Pause option ranking and request only the missing constraint via [/grill-me](./grill-me.md) rather than inventing enterprise or zero-budget assumptions.
- **Technical Dispute Over Options**: Route competing specialist assessments to the [Arbiter](../agents/arbiter.md) (`skill.dispute-resolution`) before presenting final user options.
