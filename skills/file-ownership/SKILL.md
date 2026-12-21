---
id: skill.file-ownership
title: Exclusive Write-Path and Shared-File Ownership Assignment
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-file-ownership, write-path-partitioning]
tags: [orchestration, ownership, concurrency, worktrees, isolation]
depends_on: [core.orchestration-policy, core.git-policy, role.tech-lead]
related: [workflow.parallel-delivery, skill.task-split, skill.implement, skill.integration, skill.handoff]
source_ids: [phase-0-spec, SRC-008]
updated: 2026-12-21
---

# Exclusive Write-Path and Shared-File Ownership Assignment

## Trigger and Exclusions

- **Trigger**: Before launching two or more concurrent workers, branches, or external coding tools on the same repository (`workflow.parallel-delivery`, `skill.implement`, `skill.handoff`).
- **Exclusions**:
  - Never allow two active workers to edit overlapping files or shared manifests simultaneously in the same working tree.
  - Do NOT treat generated files, lockfiles, barrel indexes, or schema registries as "unowned".

## Read Only These Prerequisites

- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [core/git-policy.md](../../core/git-policy.md)
- Task list from [skill.task-split](../task-split/SKILL.md) and repository directory layout

## Inputs and Permissions

- **Required inputs**: Candidate concurrent tasks, their intended modified/created file paths, and list of shared repository files (`package.json`, lockfiles, `tsconfig.json`, schemas, barrel exports, generated registries).
- **Host permissions needed**: `read-only` for conflict check; `workspace-write` to record ownership matrix in task cards and `.agents/state.md`.

## Ordered Procedure and Decision Points

1. **Enumerate requested write paths per task**: Require every candidate parallel task to declare exact directories/files it may create or modify, plus explicit out-of-bounds paths.
2. **Identify all shared and generated choke points**: Explicitly tag package manifests, lockfiles, shared schema/contract files, top-level routers/barrel exports, CI configs, and generated catalogs/registries.
3. **Assign exclusive ownership**:
   - Partition regular source directories so active workers have strictly disjoint write scopes (`A ∩ B = ∅`).
   - Assign every shared manifest, schema, or generated file to ONE designated single owner (typically the `integration` owner or a dedicated foundation task—never two concurrent feature workers).
   - If two tasks genuinely must modify the same file, serialize them in the DAG instead of running them concurrently.
4. **Select Git isolation mechanism**:
   - Assign separate Git worktrees and dedicated branches (`feature/<slug>`, `refactor/<slug>`) when parallel tools or workers operate simultaneously (generalized from `SRC-008` cross-tool isolation).
   - Require workers needing a shared-file addition (such as a new package or route entry) to document the requested edit in their handoff note for the single integration owner rather than touching the shared file directly.
5. **Publish the ownership table**: Record `Worker / Task -> Exclusive Write Paths -> Forbidden Shared Files -> Branch / Worktree` before dispatching execution.

## Fallback When Tools Are Unavailable

- **Host lacks Git worktree or multi-branch support**: Enforce strict disjoint directory partitions or downgrade to sequential single-worker execution so no concurrent overwrites occur.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Verified write-ownership matrix with zero overlapping paths across active tasks, explicit single owners for every shared/generated file, and branch/worktree mapping recorded in `.agents/`.
- **Failure / stagnation behavior**: If a worker unexpectedly modifies an unowned shared file, pause integration, inspect `git diff`, reconcile cleanly through the designated integration owner, and re-verify downstream contracts before merging.

## Local State Updates

- Records write-ownership table inside `.agents/tasks/` cards and `.agents/state.md`.

## Related Knowledge and Sources

- Policies: [core/orchestration-policy.md](../../core/orchestration-policy.md), [core/git-policy.md](../../core/git-policy.md)
- Skills: [skill.task-split](../task-split/SKILL.md), [skill.integration](../integration/SKILL.md), [skill.handoff](../handoff/SKILL.md)
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`) + generalized cross-tool concurrency isolation from owned `SRC-008`.
