---
id: skill.backup-check
title: Backup Integrity and Restore Drill Verification
kind: skill
status: active
version: 0.1.0
owner: role.operations
aliases: [skill-backup-check, restore-verification]
tags: [operations, backups, recovery, rpo, rto, migration, security]
depends_on: [core.security-policy, core.approvals, role.operations]
related: [workflow.migration, workflow.first-release, skill.migration-plan, skill.rollback-plan, skill.security, skill.release]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Backup Integrity and Restore Drill Verification

## Trigger and Exclusions

- **Trigger**: Before executing any real-data schema/storage migration (`workflow.migration`), during pre-production security/readiness audits (`workflow.first-release`, `skill.security`), or whenever verifying disaster-recovery posture for stateful systems.
- **Exclusions**:
  - Do NOT treat "backups are enabled in a dashboard" as proof of recoverability; an untested backup is `unverified`.
  - Do NOT run destructive restore drills against a live production database; always restore into an isolated, authorized non-production environment.
  - Do NOT commit raw database dumps, snapshots, or production PII into the repository or `.agents/`.

## Read Only These Prerequisites

- [core/security-policy.md](../../core/security-policy.md)
- [workflows/migration.md](../../workflows/migration.md)
- Data model / storage inventory, backup configuration scripts/docs, and target RPO/RTO expectations in `.agents/decisions/`

## Inputs and Permissions

- **Required inputs**: Stateful stores in scope (databases, object buckets, config/key stores), target Recovery Point Objective (RPO) and Recovery Time Objective (RTO), and authorized isolated test environment for restore verification.
- **Host permissions needed**: `read-only` to audit backup config and retention; authorized controlled-environment execution for isolated restore drills (never against production without explicit maintenance authorization).

## Ordered Procedure and Decision Points

1. **Inventory every persistent store and secret dependency**: List primary databases, binary/object storage, encryption keys/KMS dependencies (a backup is useless without its decryption key), and schema/migration state required to recover cleanly.
2. **Audit backup policy and isolation**: Verify backup cadence (vs. RPO), retention window, encryption at rest/in transit, off-host/cross-zone isolation, and access restrictions preventing compromised application credentials from deleting backups.
3. **Execute or verify an isolated restore drill**:
   - Restore a recent backup/snapshot into a database that the drill itself creates. Before the first write, compare the identity that the server reports with a trusted record. A variable or URL that says "isolated" is not evidence; if the identity is unclear, stop.
   - Verify checksum/integrity, critical business invariants (row counts alone are not enough), and application read/write boot against the restored copy.
   - Measure data loss against the last source commit recorded outside the backup, and the elapsed time until the application check passes. Compare them with the target RPO and RTO.
4. **Record sanitized restore evidence**: Document exact backup identifier/timestamp (sanitized), isolated restore target, elapsed time vs. RTO, verified integrity checks, and any discovered gaps (for example, missing migrations or missing object-store sync).
5. **Gate risky migrations and first release**: Mark backup verification `pass` ONLY with observed restore proof; if restore could not be executed, mark `unverified` (`pending` before destructive migrations or public production launch).

## Fallback When Tools Are Unavailable

- **No isolated staging/restore environment accessible**: Audit backup/encryption/retention configs statically, generate an exact runnable restore-drill runbook + integrity query list for the operator, and mark actual restore proof strictly as `unverified` (`pending`).

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Sanitized restore evidence record showing every stateful store, backup cadence vs. RPO, encryption/key availability, isolated restore execution timestamp, elapsed duration vs. RTO, integrity query pass results, and zero raw PII/dumps committed.
- **Failure / stagnation behavior**: If a restore fails, is corrupted, or misses critical dependent state, block the dependent migration or release immediately and log a `Critical`/`High` operational finding.

## Local State Updates

- Saves sanitized restore evidence summary under `.agents/audits/operations/backup-check-<date>.md` and links it in `.agents/state.md`.

## Related Knowledge and Sources

- Policy & Workflows: [core/security-policy.md](../../core/security-policy.md), [workflows/migration.md](../../workflows/migration.md), [workflows/first-release.md](../../workflows/first-release.md)
- Skills: [skill.migration-plan](../migration-plan/SKILL.md), [skill.rollback-plan](../rollback-plan/SKILL.md), [skill.release](../release/SKILL.md)
- Knowledge to load on demand: Backup, restore and retention: [backups-dr-and-incident-response](../../knowledge/security/backups-dr-and-incident-response.md), [postgres](../../knowledge/data/postgres.md), [retention-and-sync](../../knowledge/data/retention-and-sync.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`SECURITY-POLICY.md`, `WORKFLOWS-INVENTORY.md`, `SKILLS-INVENTORY.md`).
