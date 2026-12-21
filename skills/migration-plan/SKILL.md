---
id: skill.migration-plan
title: Safe Data and Schema Migration Planning
kind: skill
status: active
version: 0.1.0
owner: role.data
aliases: [skill-migration-plan, schema-migration-plan]
tags: [data, migrations, compatibility, rollback, zero-downtime]
depends_on: [core.approvals, core.security-policy, role.data, skill.impact-analysis, skill.data-model]
related: [workflow.migration, skill.backup-check, skill.rollback-plan, skill.test]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Safe Data and Schema Migration Planning

## Trigger and Exclusions

- **Trigger**: Any database schema change, data backfill, storage format upgrade, state/config format migration, or breaking persistence evolution (`workflow.migration`).
- **Exclusions**:
  - Do NOT run destructive DDL (`DROP TABLE`, `DROP COLUMN`, irreversible `TRUNCATE`, lossy type narrowing) against live or real user data without explicit user approval and verified restore evidence from [skill.backup-check](../backup-check/SKILL.md).
  - Do NOT execute production migrations inside this planning skill; produce the verified step-by-step plan and local dry-run test strategy only.

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [workflows/migration.md](../../workflows/migration.md)
- Current schema definitions, migration history, ORM/query files, and output from [skill.impact-analysis](../impact-analysis/SKILL.md)

## Inputs and Permissions

- **Required inputs**: Target schema/data delta, blast-radius analysis of queries/readers/writers, target database/storage engine, existing data volume/constraints, and downtime tolerance.
- **Host permissions needed**: `read-only` to inspect existing migrations and code; `workspace-write` to draft migration plan and reversible local migration scripts for test execution.

## Ordered Procedure and Decision Points

1. **Audit historical data compatibility**: Inspect existing constraints, nullable columns, legacy enum/string values, and migration history. Never assume clean legacy rows without verification queries.
2. **Sequence expand-and-contract phases** (whenever compatibility across code rollouts matters):
   - **Phase A (Expand)**: Add new nullable columns, tables, indexes (concurrently where supported), or dual-write hooks without breaking current readers/writers.
   - **Phase B (Backfill & Verify)**: Run idempotent, batched backfill scripts with progress checkpoints and row-count/checksum reconciliation.
   - **Phase C (Cutover)**: Switch readers/writers to the new structure and validate under realistic workload.
   - **Phase D (Contract — Separate Approval)**: Remove legacy columns/tables ONLY after rollback window closes and explicit approval is granted.
3. **Define locking, latency, and failure controls**: Estimate table lock risk, batch size, timeout guards, and idempotency behavior on partial failure or retry.
4. **Pair every step with verification and reversal**:
   - Require [skill.backup-check](../backup-check/SKILL.md) restore evidence before running against real data.
   - Specify exact pre-flight checks, post-migration integrity assertions, and concrete rollback SQL/procedure (including data-loss boundaries if a step is non-reversible).
5. **Gate destructive or user-data-impacting steps**: Pause and present exact migration plan, risks, backup requirements, and rollback path for explicit user approval before execution on non-ephemeral data.

## Fallback When Tools Are Unavailable

- **No local test database / staging snapshot**: Write explicit pre-flight integrity queries, dry-run validation checklist, and mark runtime migration timing/lock behavior as `unverified` until tested against a realistic copy.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Ordered migration plan documenting expand/backfill/cutover/contract phases, idempotency controls, lock/performance risks, pre/post integrity checks, rollback path, and explicit approval gates.
- **Failure / stagnation behavior**: Halt immediately if a dry-run migration fails, corrupts legacy records, or leaves unverified rollback paths; never patch forward blindly over a broken migration state.

## Local State Updates

- Saves migration plan under `.agents/plans/migration-<slug>.md` and links it in `.agents/state.md`.

## Related Knowledge and Sources

- Workflows & Skills: [workflows/migration.md](../../workflows/migration.md), [skill.backup-check](../backup-check/SKILL.md), [skill.rollback-plan](../rollback-plan/SKILL.md), [skill.data-model](../data-model/SKILL.md)
- Knowledge to load on demand: Lock behavior, expand-contract and rollback: [migrations-and-seeds](../../knowledge/data/migrations-and-seeds.md), [concurrency-locks-and-idempotency](../../knowledge/data/concurrency-locks-and-idempotency.md), [rollback-and-deployment-safety](../../knowledge/operations/rollback-and-deployment-safety.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`SKILLS-INVENTORY.md`, `WORKFLOWS-INVENTORY.md`, `SECURITY-POLICY.md`).
