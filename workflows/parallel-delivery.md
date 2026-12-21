---
id: workflow.parallel-delivery
title: Parallel Multi-Agent Delivery Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.tech-lead
skills:
  - skill.task-split
  - skill.contract-design
  - skill.file-ownership
  - skill.implement
  - skill.integration
  - skill.test
depends_on:
  - area.core
  - role.tech-lead
  - role.architect
  - role.qa
  - command.implement
  - command.test
related:
  - skill.task-split
  - skill.contract-design
  - skill.file-ownership
  - skill.implement
  - skill.integration
  - skill.test
  - skill.model-routing
  - skill.dispute-resolution
  - role.arbiter
  - workflow.new-project
  - workflow.new-feature
  - template.task
tags:
  - parallelism
  - multi-agent
  - ownership
  - dag
  - integration
---

# Parallel Multi-Agent Delivery Workflow

## Trigger & Scope

- **Trigger**: A multi-component implementation plan or feature with independent workstreams across specialties (e.g., frontend editor + hardware/USB adapter, backend API + data migrations + docs) where parallel execution within budget accelerates delivery safely.
- **Expected Outcome**: Coordinated, conflict-free specialist execution across isolated branches/worktrees integrated in dependency order with revalidated contracts and combined green tests.
- **Key Control**: Strictly **one owner per shared write path**; never allow two active workers to edit overlapping files or uncoordinated shared manifests/schemas, and never launch competing rival implementations of one task.

## Entry Preconditions

- Explicitly approved implementation plan or scope delta.
- Agreed resource/budget profile (`Economy`, `Balanced`, `Quality`, `Maximum`, or `Adaptive`) when resource selection matters.
- **Blockers**: Unfrozen shared contracts/schemas, overlapping file write paths between active tasks, or exhausted concurrency budget.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.task-split` | [Tech Lead](../agents/tech-lead.md) | Decompose approved scope by specialty into a directed acyclic task graph (DAG), persisting task cards ([Task Template](../templates/TASK.md)) and Mermaid hierarchy/dependency/status diagrams. |
| 2 | `skill.contract-design` | [Architect](../agents/architect.md) | Establish technical foundations first: freeze public interfaces, schemas, error semantics, acceptance examples, versions, and shared test fixtures BEFORE dispatching dependent workers. |
| 3 | `skill.file-ownership` | [Tech Lead](../agents/tech-lead.md) | Assign strictly disjoint write paths per task, treating shared manifests, lockfiles, schemas, and generated files as single-owner assets. Designate ONE integration owner. |
| 4 | `skill.implement` ([/implement](../commands/implement.md)) | [Tech Lead](../agents/tech-lead.md) & Specialists | Dispatch all ready tasks (predecessors passed, zero overlapping active write paths) within budget using `skill.model-routing` and isolated Git worktrees where supported. Pass each worker ONLY its task packet, applicable overrides, contract versions, and evidence paths. |
| 5 | `skill.integration` | [Tech Lead](../agents/tech-lead.md) | Merge validated slices into `staging` strictly in dependency order, reconcile any shared manifest updates under single ownership, and revalidate frozen contract compliance. |
| 6 | `skill.test` ([/test](../commands/test.md)) | [QA Engineer](../agents/qa.md) | Execute combined integration, contract, and regression test suites on the integrated `staging` revision, verifying all cross-module boundaries. |

## Explicit Approval Gates

- **Scope / Budget Escalation**: Expanding resource profile beyond budget, changing approved architecture, or adding paid services requires explicit user approval (see [Approvals](../core/approvals.md)).
- **Shared Contract Changes**: Any mid-flight schema or contract revision requires pausing dependent workers, publishing a revised contract version and updated fixtures via the [Architect](../agents/architect.md), and resuming cleanly.
- **Technical Disagreements**: Route specialist disputes to the [Arbiter](../agents/arbiter.md) (`skill.dispute-resolution`); escalate user-visible trade-offs to the user.

## File Ownership & Parallelism Rules

- **Strict Write Disjointness**: A task is dispatchable ONLY when all predecessor tasks have passed AND its requested write paths have zero intersection with any currently active worker.
- **Shared Assets**: Package manifests, lockfiles, shared schemas, generated registries, and integration branches have one designated owner at any time—never merge two uncoordinated edits to a shared manifest.
- **No Rival Contests**: Never spawn two workers to implement competing solutions to the same task.
- **Budget Tracking**: Any sub-delegation shares the same total budget; track parent, active slots, remaining allowance, and purpose (see [Orchestration Policy](../core/orchestration-policy.md)).

## Fallback Conditions

- **Single-Worker / Sequential Host**: Collapse the DAG into topological sequential execution, preserving exact task cards and contract-first ordering, and disclose single-session review limitations honestly.
- **No Git Worktree Support**: Sequence tasks that touch the same repository checkout or isolate strictly disjoint subdirectories with explicit file-lock rules.
- **Context Limit on Any Worker**: Checkpoint the worker cleanly at a task boundary and spawn a fresh worker with only the scoped packet.

## Exit Criteria & Evidence

- Complete DAG task cards showing `done` status and verified ownership boundaries.
- Updated Mermaid dependency/status diagram and atomic commits integrated into `staging` in dependency order.
- Passing combined contract, integration, and regression test evidence on `staging`.

## Rollback & Recovery Path

- **Mid-Flight Contract Drift**: Pause dependent tasks immediately, publish revised contract version + fixtures, update affected tasks, and re-verify before resuming.
- **Integration Failure on `staging`**: Block promotion, preserve diagnostics, isolate the offending slice, and dispatch a focused fix or approved revert without touching unrelated work.
- **Three Stagnant Attempts**: Preserve diagnostics, replace the stalled worker with fresh context, consult a specialist, and try a stronger available model progressively; if still blocked, report the exact blocker without closing the task.
