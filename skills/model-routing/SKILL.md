---
id: skill.model-routing
title: Budget-Aware Specialist Model Routing
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-model-routing, worker-model-assignment]
tags: [orchestration, models, budget, routing, escalation]
depends_on: [core.orchestration-policy, core.context-engineering, role.tech-lead]
related: [skill.implement, skill.task-split, skill.provider-selection, workflow.parallel-delivery]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Budget-Aware Specialist Model Routing

## Trigger and Exclusions

- **Trigger**: Assigning AI models to specialist subagents or swarm workers during planning/dispatch (`skill.implement`, `workflow.parallel-delivery`), adjusting allocation when resource budget matters, or escalating to a stronger model after stagnation.
- **Exclusions**:
  - Do NOT use for choosing production application AI APIs/vendors; use [skill.provider-selection](../provider-selection/SKILL.md).
  - Do NOT switch models arbitrarily mid-task unless triggered by quota/capacity failure, stagnation escalation, or explicit user request.
  - Do NOT claim a host supports multi-model routing when only one fixed model is available.

## Read Only These Prerequisites

- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [core/context-engineering.md](../../core/context-engineering.md)
- Task list from [skill.task-split](../task-split/SKILL.md) and host-advertised available models (if multi-model routing is supported)

## Inputs and Permissions

- **Required inputs**: Subtask complexity/type profile, user's selected resource budget mode (`Economy`, `Balanced`, `Quality`, `Maximum`, or `Adaptive`), and actual models available in the current host.
- **Host permissions needed**: `read-only` (scheduling decision; actual worker dispatch uses host orchestration capabilities).

## Ordered Procedure and Decision Points

1. **Confirm resource budget when it materially matters**: If not already set, ask the user to choose among `Economy`, `Balanced`, `Quality`, `Maximum`, or `Adaptive` rather than burning premium quota silently on routine tasks.
2. **Match task profile to real model strengths**:
   - **High-reasoning models**: Architecture selection, adversarial plan critique, security/threat modeling, complex debugging, dispute arbitration, and subtle concurrency/migration design.
   - **Strong coding models**: Multi-file implementation, test authoring, and safe incremental refactoring.
   - **Long-context models**: Large codebase discovery, cross-file impact analysis, log forensics, and multi-source provenance synthesis.
   - **Economical fast models**: Routine documentation formatting, straightforward template scaffolding, and simple mechanical checks.
3. **Respect budget envelope and worker slots**: Maximize independent parallel throughput within the active budget ceiling while tracking active slots, parent owner, and remaining allowance.
4. **Apply progressive stagnation escalation**: When a worker hits 3 consecutive stagnant attempts on the same root cause, preserve diagnostics, rotate to fresh context, and progressively step up to a stronger available model or specialist role before declaring an unresolvable blocker.
5. **Keep model pinning transparent**: Record chosen model tier and rationale per task (or disclose single-model host operation) without leaking credentials or private account identifiers.

## Fallback When Tools Are Unavailable

- **Single-model host**: Keep all tasks on the active host model, compensate for fixed capacity by scoping worker packets tightly per [core/context-engineering.md](../../core/context-engineering.md), and disclose that tier-based model escalation is unavailable.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Routing assignment table mapping each task/role to selected model tier, active budget mode, and fallback/escalation rule.
- **Failure / stagnation behavior**: If a selected model hits quota exhaustion or host capacity failure, switch cleanly to the next capable available model keeping conversation/task state intact rather than discarding completed work, and report the reason concisely.

## Local State Updates

- Records active budget mode and model assignments in `.agents/state.md` or active task cards when relevant.

## Related Knowledge and Sources

- Policies: [core/orchestration-policy.md](../../core/orchestration-policy.md), [core/context-engineering.md](../../core/context-engineering.md)
- Skills: [skill.task-split](../task-split/SKILL.md), [skill.implement](../implement/SKILL.md), [skill.provider-selection](../provider-selection/SKILL.md)
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`).
