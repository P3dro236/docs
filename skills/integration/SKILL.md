---
id: skill.integration
title: Dependency-Ordered Branch Integration and Contract Revalidation
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-integration, contract-integration]
tags: [orchestration, integration, merge, contracts, verification]
depends_on: [core.orchestration-policy, core.git-policy, core.quality-policy, role.tech-lead, skill.contract-design, skill.file-ownership]
related: [workflow.parallel-delivery, skill.implement, skill.test, skill.review, skill.dispute-resolution]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Dependency-Ordered Branch Integration and Contract Revalidation

## Trigger and Exclusions

- **Trigger**: Integrating completed parallel specialist workstreams into `staging` (`workflow.parallel-delivery`), reconciling shared manifests/registries after disjoint tasks complete, or applying an approved mid-flight contract revision.
- **Exclusions**:
  - Do NOT merge `staging` into `main` inside this skill; merging to `main` requires separate explicit user approval per exact revision ([core/approvals.md](../../core/approvals.md)).
  - Do NOT allow multiple uncoordinated workers to merge shared manifests/lockfiles simultaneously; integration has ONE owner.
  - Do NOT resolve merge conflicts by blindly picking "ours" or "theirs" without validating semantics and running combined tests.

## Read Only These Prerequisites

- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [core/git-policy.md](../../core/git-policy.md)
- Ownership matrix, frozen contracts, and completion summaries from every completed worker branch

## Inputs and Permissions

- **Required inputs**: Completed task branch/worktree list, dependency order, frozen contract definitions/fixtures, and requested shared-manifest updates from workers.
- **Host permissions needed**: `workspace-write`, `local-git` (branch merges into `staging`), and combined test/build execution.

## Ordered Procedure and Decision Points

1. **Verify per-branch readiness first**: Confirm every candidate branch passed its own unit/contract checks, stayed within its assigned write paths, and contains zero leaked temporary files or secrets.
2. **Integrate strictly in topological dependency order**:
   - Merge foundation/contract/schema branches first, followed by producer branches, then consumer branches, and finally shared-manifest/registry/router glue owned exclusively by integration.
3. **Apply deferred shared-file updates cleanly**: Consolidate any requested dependency additions, lockfile updates, route registrations, or generated index runs (`scripts/index.py` in `docs`) in one coherent integration commit.
4. **Revalidate contracts and combined behavior**:
   - Run contract tests, cross-module integration tests, full build, linter, and type-check on the integrated `staging` revision via [skill.test](../test/SKILL.md).
   - Verify producer outputs still match every consumer's fixture expectations.
5. **Handle conflicts or contract drift**:
   - If a contract mismatch surfaces, pause affected consumers, publish the reconciled contract revision, update fixtures, and route concrete fixes back to the responsible owner (or invoke [skill.dispute-resolution](../dispute-resolution/SKILL.md) if specialists disagree).
6. **Clean up temporary worktrees/branches and record evidence**: Update task statuses, Mermaid delivery map, and integrated revision SHA in `.agents/state.md`.

## Fallback When Tools Are Unavailable

- **No automated integration test environment**: Perform structured static cross-boundary contract verification (types, schemas, imports, call signatures), run all available static checks, and explicitly mark runtime cross-module checks as `unverified`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Integrated `staging` revision SHA, dependency-ordered merge log, reconciled shared manifests/lockfiles, passing combined contract/integration/build test logs, and updated task graph.
- **Failure / stagnation behavior**: Never keep a broken merge on `staging`. Revert or isolate the failing integration commit immediately and escalate after 3 stagnant integration-fix cycles.

## Local State Updates

- Updates `.agents/state.md`, `.agents/tasks/` statuses to `integrated`, and the plan Mermaid delivery map.

## Related Knowledge and Sources

- Policies & Workflow: [core/orchestration-policy.md](../../core/orchestration-policy.md), [workflows/parallel-delivery.md](../../workflows/parallel-delivery.md)
- Skills: [skill.contract-design](../contract-design/SKILL.md), [skill.file-ownership](../file-ownership/SKILL.md), [skill.test](../test/SKILL.md), [skill.dispute-resolution](../dispute-resolution/SKILL.md)
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `GIT-POLICY.md`, `SKILLS-INVENTORY.md`).
