---
id: core.orchestration-policy
title: Multi-Agent Orchestration, Ownership, and Escalation Policy
kind: policy
status: active
version: 0.1.0
aliases: [orchestration-policy, multi-agent, scheduler, file-ownership]
tags: [core, orchestration, multi-agent, dag, ownership, arbitration, escalation]
depends_on: [core.constitution, core.approvals, core.context-engineering, core.quality-policy]
related: [core.git-policy, area.agents, template.task, template.checkpoint, template.plan]
updated: 2026-12-21
---

# Multi-Agent Orchestration, Ownership, and Escalation Policy

This policy defines how the Tech Lead organizes specialists, budgets concurrency, enforces exclusive file ownership, arbitrates disagreements, and degrades honestly in single-worker environments.

## Team Topology and Consumption Profiles

- The Tech Lead selects either a flat specialist team or hierarchical specialist leads based on task dependency depth.
- When compute cost or latency matters, confirm the user's preferred consumption profile: `Economy`, `Balanced`, `Quality`, `Maximum`, or `Adaptive`.
- Maximize independent parallel execution within the active budget. Any worker may delegate sub-tasks within the same total budget while tracking `parent`, `active_slots`, `remaining_allowance`, and `purpose`.
- **No duplicate solution contests**: Never launch competing agents to implement the same task redundantly. A critic or reviewer evaluates an artifact without authoring a rival implementation.

## Deterministic DAG Scheduler

Execute multi-task delivery in six ordered steps:

1. **Foundations first**: Publish public interfaces, data schemas, failure semantics, acceptance examples, and contract versions before fanning out parallel implementation.
2. **Specialty decomposition and exclusive write ownership**:
   - Decompose work into a directed acyclic graph (DAG) by specialty.
   - A task is `ready` only when all predecessor tasks have passed **and** its requested write paths do not overlap any active owner.
   - Treat shared manifests, lockfiles, registries, and generated files as explicitly owned resources.
   - Assign exactly **one** integration owner for shared surfaces.
3. **Capacity-aware dispatch and model routing**:
   - Dispatch all ready tasks within available worker slots, using isolated Git worktrees for parallel branches ([git-policy.md](git-policy.md)).
   - Route models by actual capability, context window, and cost: reasoning models for architecture and critique, coding models for implementation, long-context models for repository investigation, and economical models for routine documentation.
4. **Visible state and low-noise reporting**:
   - Persist task cards ([templates/TASK.md](../templates/TASK.md)) and maintain Mermaid diagrams tracking role hierarchy, task dependencies, delivery links, and status.
   - For large multi-agent changes, announce activated skills and deliver verified final results at completion unless a decision, approval gate, or blocker requires user intervention earlier.
5. **Ordered integration and arbitration**:
   - Integrate completed branches into `staging` in dependency order, revalidating contracts and running combined test suites after merges.
   - Resolve technical disagreements between two specialists through a third specialist acting as **arbiter** (`role.arbiter`) using evidence. Escalate user-visible product, budget, or risk commitments directly to the user.
6. **Stagnation and escalation** (detailed below).

## Contract Change Synchronization

When a shared contract or schema must change mid-delivery:

1. Pause dependent implementation tasks.
2. Have the single contract/integration owner publish the revised contract version and updated fixtures.
3. Resume dependent tasks against the new contract version.

Never merge two uncoordinated edits to a shared schema, manifest, or lockfile.

## Stagnation and Escalation

When a task or defect makes no measurable progress across **three consecutive attempts** on the same root cause:

1. Preserve all diagnostic evidence and attempted remedies in the task or finding record.
2. Replace the stuck worker with a fresh context window to clear accumulated bias.
3. Consult a relevant domain specialist and progressively try a stronger available model.
4. If the issue remains blocked after escalation, report the exact verified blocker and evidence to the user without closing the task or finding.

## Single-Worker Honest Fallback

When a host harness supports only one active worker or session:

- Execute required roles sequentially (authoring, self-checking, integration) using the same artifact contracts.
- Explicitly disclose that review was performed as **self-review**, never claiming independent verification.
- Queue any required independent sign-off (plan review, security verification, visual polish) for a separate session or independent reviewer.
