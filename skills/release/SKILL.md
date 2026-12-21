---
id: skill.release
title: Release Candidate Readiness and Approval Packaging
kind: skill
status: active
version: 0.1.0
owner: role.operations
aliases: [skill-release, release-candidate-packaging]
tags: [operations, release, approvals, staging, main, deploy-gate]
depends_on: [core.approvals, core.git-policy, core.security-policy, core.quality-policy, role.operations, skill.rollback-plan]
related: [command.release, workflow.first-release, skill.security, skill.audit, skill.backup-check, skill.docs]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Release Candidate Readiness and Approval Packaging

## Trigger and Exclusions

- **Trigger**: Explicit `/release`, assembling a release candidate on `staging` for first publication (`workflow.first-release`) or subsequent versioned releases.
- **Exclusions**:
  - Invoking `/release` or passing every readiness check NEVER grants permission to merge `staging -> main` OR deploy to any environment; both require separate explicit user approvals tied to the exact revision per [core/approvals.md](../../core/approvals.md).
  - Never trigger auto-deploy pushes silently—always check whether a push to a branch/tag triggers automated deployment BEFORE pushing.
  - Never release with unexcepted blocking security/quality findings or missing required evidence.

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [core/git-policy.md](../../core/git-policy.md)
- [core/security-policy.md](../../core/security-policy.md)
- Latest audit verdicts (`.agents/audits/`), [skill.rollback-plan](../rollback-plan/SKILL.md) runbook, [skill.backup-check](../backup-check/SKILL.md) evidence (if stateful), `CHANGELOG.md`, and exact `staging` revision

## Inputs and Permissions

- **Required inputs**: Target release revision SHA on `staging`, target semantic version, audit/security/visual/test verdicts, rollback runbook, and deployment environment auto-deploy topology.
- **Host permissions needed**: `read-only` to assemble and verify candidate evidence; `local-git` / deployment execution ONLY after explicit separate user approvals for `main` merge and deploy.

## Ordered Procedure and Decision Points

1. **Verify exact candidate revision and clean working tree**: Confirm target commit SHA on `staging`, zero uncommitted dirty files, zero secret/`.env` artifacts, and updated release notes/`CHANGELOG.md`.
2. **Audit every required readiness gate**:
   - **Functional & Test Verdict**: Passing risk-selected test/build/lint suite mapped to acceptance criteria on the exact candidate SHA.
   - **Visual / UX Verdict** (for user-facing UI): Separate independent visual verdict from [skill.polish](../polish/SKILL.md).
   - **Security Verdict**: Zero unexcepted findings (`Critical`–`Low`) from [skill.security](../security/SKILL.md), with any explicitly user-accepted residual risks listed separately (owner, mitigation, expiry, exact revision).
   - **Operations Readiness**: Verified [skill.rollback-plan](../rollback-plan/SKILL.md), [skill.backup-check](../backup-check/SKILL.md) restore evidence (when stateful), and auto-deploy trigger check on remotes/CI.
3. **Verify zero `pending` blockers**: Any missing required check stays `pending` and blocks candidate readiness—never substitute assumptions for missing evidence.
4. **Package Release Candidate Dossier**: Present exact candidate SHA, semantic version, changelog summary, Functional/Visual/Security/Ops gate statuses, separate open accepted-risk list, auto-deploy warning (if applicable), and rollback pointer.
5. **Request two strictly separate explicit approvals**:
   - **Approval 1**: Explicit approval to merge `staging` commit `<exact-sha>` into `main` (and tag if applicable).
   - **Approval 2**: Explicit approval to deploy `<exact-sha>` to `<target-environment>`.
   - Remain strictly in `candidate-ready` state until explicit approval is recorded.

## Fallback When Tools Are Unavailable

- **No CI/deploy CLI access**: Complete the release candidate dossier with all locally verifiable evidence, mark remote pipeline/environment checks as `unverified`, and deliver exact commands for authorized human execution after approval.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Release candidate packet tied to exact SHA showing all four gate verdicts (`Functional`, `Visual`, `Security`, `Operations`), separate accepted residual risks, auto-deploy guard check, rollback link, and explicit two-stage approval prompt (`main` merge vs. deploy).
- **Failure / stagnation behavior**: Halt immediately if any blocking finding is open, any required evidence is `pending`, or a push would trigger an unapproved deploy.

## Local State Updates

- Saves release candidate summary in `.agents/plans/release-<version>.md` and records `candidate-ready` / approval revisions in `.agents/state.md` and `.agents/decisions/index.md`.

## Related Knowledge and Sources

- Policies & Workflow: [core/approvals.md](../../core/approvals.md), [core/git-policy.md](../../core/git-policy.md), [core/security-policy.md](../../core/security-policy.md), [workflows/first-release.md](../../workflows/first-release.md)
- Skills: [skill.security](../security/SKILL.md), [skill.audit](../audit/SKILL.md), [skill.rollback-plan](../rollback-plan/SKILL.md), [skill.backup-check](../backup-check/SKILL.md)
- Provenance: `phase-0-spec` (`SECURITY-POLICY.md`, `GIT-POLICY.md`, `WORKFLOWS-INVENTORY.md`, `SKILLS-INVENTORY.md`).
