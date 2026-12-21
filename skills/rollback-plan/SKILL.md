---
id: skill.rollback-plan
title: Release Rollback and Health-Criteria Planning
kind: skill
status: active
version: 0.1.0
owner: role.operations
aliases: [skill-rollback-plan, release-reversal-plan]
tags: [operations, rollback, release, reliability, observability]
depends_on: [core.security-policy, core.approvals, core.git-policy, role.operations]
related: [workflow.first-release, workflow.migration, skill.release, skill.backup-check, skill.migration-plan]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Release Rollback and Health-Criteria Planning

## Trigger and Exclusions

- **Trigger**: Preparing any production or staging release candidate (`workflow.first-release`, `skill.release`), planning a risky infrastructure/config/dependency update, or pairing a reversal procedure with [skill.migration-plan](../migration-plan/SKILL.md).
- **Exclusions**:
  - Do NOT treat `git revert` alone as a complete rollback plan when schema changes, config/env mutations, background queues, or cached assets are involved.
  - Do NOT execute live production rollbacks or deployments without explicit operational authorization.

## Read Only These Prerequisites

- [core/security-policy.md](../../core/security-policy.md)
- [core/git-policy.md](../../core/git-policy.md)
- Target release candidate diff, migration plan (if any), deployment topology/scripts, and observability/alerting configuration

## Inputs and Permissions

- **Required inputs**: Target release revision, previous known-good revision/artifact tag, included schema/config/dependency changes, and production health signals.
- **Host permissions needed**: `read-only` to inspect deployment/migration scripts; `workspace-write` to record the rollback runbook under `.agents/plans/` or release docs.

## Ordered Procedure and Decision Points

1. **Define explicit rollback triggers (objective health criteria)**:
   - Specify measurable post-release health checks (error-rate spikes, latency thresholds, failed health endpoints, auth/checkout failure alerts, crash loops, or data-integrity alarms) and the observation window after rollout.
2. **Map exact reversal mechanics per layer**:
   - **Application binary / image / bundle**: Exact previous known-good artifact tag/SHA and deployment revert command.
   - **Configuration & feature flags**: Exact env vars/flags to restore without exposing secret values.
   - **Database & persisted state**: Distinguish backward-compatible releases (safe code-only revert) from state-mutating releases requiring compensating migrations or restore via [skill.backup-check](../backup-check/SKILL.md). Explicitly document any point-of-no-return window or data-loss boundary.
   - **External integrations / queues / caches**: Note cache invalidation, webhook/API version compatibility, and in-flight job draining.
3. **Specify post-rollback verification steps**: List concrete smoke checks, log/metric checks, and data consistency queries proving the service returned to a healthy baseline.
4. **Verify dry-run or staging rehearsal status**: Note whether rollback steps were rehearsed in staging (`verified`) or only inspected statically (`unverified`).

## Fallback When Tools Are Unavailable

- **No staging deploy pipeline accessible**: Document exact platform commands and verification queries statically, explicitly flag rollback rehearsal as `unverified`, and highlight any non-reversible step prominently before release approval.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Actionable rollback runbook naming the exact previous known-good revision, objective trigger thresholds, layer-by-layer reversal steps, non-reversible data boundaries, post-rollback health checks, and rehearsal status.
- **Failure / stagnation behavior**: If a release contains an irreversible change with no viable rollback or verified backup restore path, block release readiness and escalate to the user before proceeding.

## Local State Updates

- Saves rollback runbook under `.agents/plans/rollback-<release-tag>.md` and links it in the release candidate packet.

## Related Knowledge and Sources

- Policies & Workflows: [core/security-policy.md](../../core/security-policy.md), [workflows/first-release.md](../../workflows/first-release.md)
- Skills: [skill.release](../release/SKILL.md), [skill.backup-check](../backup-check/SKILL.md), [skill.migration-plan](../migration-plan/SKILL.md)
- Provenance: `phase-0-spec` (`SECURITY-POLICY.md`, `WORKFLOWS-INVENTORY.md`, `SKILLS-INVENTORY.md`).
