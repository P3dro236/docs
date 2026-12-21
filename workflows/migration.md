---
id: workflow.migration
title: Data & Compatibility Migration Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.data
skills:
  - skill.impact-analysis
  - skill.migration-plan
  - skill.backup-check
  - skill.test
depends_on:
  - area.core
  - role.data
  - role.architect
  - role.operations
  - role.qa
  - command.test
related:
  - skill.impact-analysis
  - skill.migration-plan
  - skill.backup-check
  - skill.data-model
  - skill.rollback-plan
  - skill.test
  - workflow.first-release
  - template.adr
  - template.plan
tags:
  - migration
  - data
  - backup
  - rollback
  - compatibility
---

# Data & Compatibility Migration Workflow

## Trigger & Scope

- **Trigger**: Any database schema evolution, storage-engine transition, serialized file-format change, persisted state upgrade, or backward-incompatible contract migration affecting existing users or real data.
- **Expected Outcome**: Verified, reversible (or forward-recoverable) migration sequence proven on disposable fixtures with recorded backup restoration evidence before touching any real data.
- **Key Control**: Protect real user data and verify backup restoration and rollback BEFORE executing any production or real-data migration.

## Entry Preconditions

- Current schema/format specification, list of active consumers/versions, and target schema/format requirements.
- Disposable fixture environment available for testing forward and rollback transitions safely.
- **Blockers**: Unknown downstream consumers, missing backup/restore evidence, or unapproved destructive schema drop.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.impact-analysis` | [Architect](../agents/architect.md) | Map all downstream readers/writers, persisted formats, sync/offline clients, compatibility windows, and lock/downtime sensitivity. |
| 2 | `skill.migration-plan` | [Data Engineer](../agents/data.md) | Sequence safe expand-and-contract transitions (`expand -> dual-write/backfill -> verify -> contract`), idempotency guarantees, lock budgets, and explicit rollback/recovery steps. |
| 3 | `skill.backup-check` | [Operations Engineer](../agents/operations.md) | Create a verified backup procedure and execute an actual **restore drill** on a disposable target, recording concrete restore evidence and recovery-time observations. |
| 4 | **Approval Gate** | User, [Data Engineer](../agents/data.md) & [Operations Engineer](../agents/operations.md) | Present impact analysis, migration plan, verified backup/restore proof, and rollback steps for explicit user approval before running against any real or production data. |
| 5 | `skill.test` ([/test](../commands/test.md)) | [QA Engineer](../agents/qa.md) | Run forward-migration, idempotent re-run, rollback/restore, data-integrity, and compatibility tests on realistic sanitized disposable fixtures (zero real unredacted PII committed to Git). |

## Explicit Approval Gates

- **Real-Data Execution**: Running any migration against real user, staging-with-real-data, or production stores ALWAYS requires explicit user approval backed by verified restore evidence (see [Approvals](../core/approvals.md)).
- **Destructive Contraction / Data Deletion**: Dropping columns, tables, legacy formats, or user records requires separate explicit approval and privacy/retention verification (LGPD/GDPR where applicable).
- **Paid Storage/Infrastructure**: Any new managed database or backup storage with recurring cost requires explicit approval.

## File Ownership & Parallelism Rules

- [Data Engineer](../agents/data.md) exclusively owns migration scripts and schema version files during execution; pause concurrent schema edits from other workers until the new schema version is frozen.
- [Operations Engineer](../agents/operations.md) exclusively owns backup/restore validation artifacts and deployment/rollback runbooks.

## Fallback Conditions

- **Backup Restore Cannot Be Verified**: Hard-block real-data migration execution (`blocked`); never proceed on unverified assumptions that backups work.
- **Irreversible Transformation**: If exact backward rollback is mathematically impossible, explicitly document the forward-recovery + point-in-time backup restore path and require explicit user sign-off on the downtime/data window.
- **Offline / Local-First Client Data**: Ensure local client upgrades back up the user's local database file atomically before applying in-place schema upgrades.

## Exit Criteria & Evidence

- Downstream impact map and compatibility matrix.
- Versioned, idempotent migration scripts with documented rollback/recovery procedure.
- Recorded `skill.backup-check` restore-verification evidence on a disposable target.
- Passing forward, re-run, rollback, and integrity tests on sanitized fixtures.

## Rollback & Recovery Path

- On any verification anomaly during dry-run or execution, halt further contraction immediately, preserve sanitized logs and schema state, and execute the tested rollback script or restore from the verified pre-migration backup.
- Never run ad-hoc untested SQL drops or manual data edits against live stores to "patch" a failed migration.
