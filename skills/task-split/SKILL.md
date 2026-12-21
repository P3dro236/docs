---
id: skill.task-split
title: Specialist Task Decomposition and DAG Scheduling
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-task-split, dag-task-decomposition]
tags: [orchestration, scheduling, dag, parallelism, tasks]
depends_on: [core.orchestration-policy, role.tech-lead, template.task]
related: [workflow.parallel-delivery, skill.plan, skill.contract-design, skill.file-ownership, skill.implement, skill.integration]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Specialist Task Decomposition and DAG Scheduling

## Trigger and Exclusions

- **Trigger**: Breaking an approved delivery plan into parallelizable specialist workstreams (`workflow.parallel-delivery`, `skill.implement`), or deciding whether a flat team vs. specialist leads fits the work's dependency depth.
- **Exclusions**:
  - Do NOT split trivial single-module edits artificially just to spawn multiple agents.
  - Do NOT dispatch dependent tasks before technical foundations and frozen contracts ([skill.contract-design](../contract-design/SKILL.md)) exist.
  - Do NOT create competing implementations of the same deliverable.

## Read Only These Prerequisites

- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [templates/TASK.md](../../templates/TASK.md)
- Approved plan revision and frozen contract specifications in `.agents/`

## Inputs and Permissions

- **Required inputs**: Approved plan scope, dependency graph, available specialist roles, and concurrency/resource budget.
- **Host permissions needed**: `read-only` to inspect repository structure; `workspace-write` to create task cards under `.agents/tasks/` and update the plan Mermaid DAG.

## Ordered Procedure and Decision Points

1. **Choose flat team vs. specialist leads**: Use a flat worker roster for shallow, cleanly partitioned work; introduce specialist leads only when deep intra-domain dependencies warrant sub-coordination.
2. **Sequence foundations first**: Place schemas, shared types, public interfaces, error contracts, and baseline test harnesses in Wave 1 with zero parallel contention.
3. **Partition remaining work by specialty into a strict DAG**:
   - Assign every task card (using [templates/TASK.md](../../templates/TASK.md)) an explicit owner role, predecessor IDs, frozen input contracts, expected output/exit evidence, and single-purpose scope.
   - Verify the task graph is strictly acyclic—resolve any circular task dependency by extracting a shared foundation task first.
4. **Enforce readiness criteria**: Mark a task `ready` ONLY when (a) all predecessor tasks passed verification, and (b) its requested write paths do not overlap any currently active worker (checked via [skill.file-ownership](../file-ownership/SKILL.md)).
5. **Track budget and delivery map**: Record parent task, active worker slots, remaining budget allowance, and task status (`blocked`, `ready`, `in-progress`, `in-review`, `done`) in a Mermaid delivery diagram so blockers are immediately visible.

## Fallback When Tools Are Unavailable

- **Single-worker host**: Still decompose multi-layer work into ordered topological steps so each unit stays small, coherent, and commit-bounded, executing one task at a time sequentially.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Acyclic task DAG with foundation-first ordering, persisted `.agents/tasks/` cards with clear predecessors and acceptance checks, Mermaid status map, and zero duplicate competing tasks.
- **Failure / stagnation behavior**: If a mid-flight contract change invalidates downstream tasks, immediately pause affected tasks, publish the revised contract + fixtures, and re-verify readiness before resuming.

## Local State Updates

- Creates task cards in `.agents/tasks/` and updates the Mermaid DAG in `.agents/plans/` and `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Templates: [core/orchestration-policy.md](../../core/orchestration-policy.md), [templates/TASK.md](../../templates/TASK.md)
- Skills: [skill.file-ownership](../file-ownership/SKILL.md), [skill.contract-design](../contract-design/SKILL.md), [skill.model-routing](../model-routing/SKILL.md), [skill.integration](../integration/SKILL.md)
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`).
