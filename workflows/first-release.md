---
id: workflow.first-release
title: First Release & Publication Readiness Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.operations
skills:
  - skill.security
  - skill.audit
  - skill.rollback-plan
  - skill.release
depends_on:
  - area.core
  - role.operations
  - role.security-auditor
  - role.qa
  - role.tech-lead
  - command.security
  - command.audit
  - command.release
related:
  - skill.security
  - skill.audit
  - skill.rollback-plan
  - skill.backup-check
  - skill.release
  - workflow.audit-cycle
  - workflow.migration
  - template.finding
tags:
  - release
  - security-gate
  - rollback
  - deployment
---

# First Release & Publication Readiness Workflow

## Trigger & Scope

- **Trigger**: Preparing a project for its first publication to real users, exposing a connected personal application, or promoting a major release candidate from `staging` toward `main` and deployment.
- **Expected Outcome**: A fully audited, security-cleared, rollback-ready release candidate awaiting separate explicit user approvals for `main` merge and deployment.
- **Key Control**: Zero unexcepted confirmed findings, complete required control evidence, verified rollback plan, and **strictly separate explicit approvals** for merging `staging -> main` and for deploying.
- **Recorded Skips**: Purely local, non-connected tools skip the full publication security audit cycle by default (while preserving baseline privacy, permission, and credential hygiene)—record the exposure rationale explicitly.

## Entry Preconditions

- Feature-complete candidate revision on `staging` with passing combined build, lint, type-check, and automated test suites.
- Clear exposure classification (public web/API, connected personal, or purely local) and known release approver(s).
- **Blockers**: Any failing staging check, unverified backup/restore for real-data migrations, or unexcepted open finding.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.security` ([/security](../commands/security.md)) | [Security Auditor](../agents/security-auditor.md) | Inventory components, trust boundaries, data classes, and applicable controls (OWASP ASVS, NIST SSDF, MASVS, LGPD/GDPR where relevant); map exact revision evidence; route any findings through [Audit Cycle](./audit-cycle.md) (`auditor != remediator != verifier`); retain reports in `.agents/audits/security/`. |
| 2 | `skill.audit` ([/audit](../commands/audit.md)) | [QA Engineer](../agents/qa.md) | Confirm all applicable quality domains (functional, accessibility, visual via [Visual Reviewer](../agents/visual-reviewer.md), performance, documentation, database) have verified passing evidence and zero unexcepted blockers. |
| 3 | `skill.rollback-plan` | [Operations Engineer](../agents/operations.md) | Document and verify reversal steps, health-check criteria, observability/sanitized logging checks, backup restoration proof (`skill.backup-check` if persistent data exists), and CI auto-deploy triggers. |
| 4 | `skill.release` ([/release](../commands/release.md)) | [Operations Engineer](../agents/operations.md) | Assemble the Release Candidate Packet citing exact revision, semantic version, changelog, separate functional/visual/security verdicts, open excepted residual risks (if any), and rollback runbook. |
| 5 | **Approval Gate A — Merge to `main`** | User & [Tech Lead](../agents/tech-lead.md) | Request explicit user approval for merging the exact `staging` revision into `main` (and separate explicit request for any PR creation/review/merge). Pause before pushing if CI would auto-deploy. |
| 6 | **Approval Gate B — Deployment** | User & [Operations Engineer](../agents/operations.md) | Request separate explicit authorization before executing any deployment or paid hosting activation. |

## Explicit Approval Gates

- **Residual-Risk Exceptions**: Any unfixed confirmed finding requires an explicit recorded exception (owner, rationale, mitigation, revision, expiry/review trigger, user approval) before readiness can pass.
- **Gate A (`staging -> main`)**: Explicit user approval required for the exact revision (see [Git Policy](../core/git-policy.md) and [Approvals](../core/approvals.md)).
- **Gate B (Deployment)**: Always requires separate explicit authorization—passing security/audit readiness and invoking `/release` NEVER grant deployment permission.
- **Auto-Deploy Safeguard**: Inspect CI workflows before pushing; pause immediately if a push would trigger an unapproved deployment.

## File Ownership & Parallelism Rules

- [Security Auditor](../agents/security-auditor.md), [QA Engineer](../agents/qa.md), and [Visual Reviewer](../agents/visual-reviewer.md) operate read-only against code and write only their respective `.agents/audits/` artifacts.
- [Operations Engineer](../agents/operations.md) owns `.agents/releases/`, rollback runbooks, and release-candidate verification.
- Freeze feature merges into `staging` during release-candidate verification so evidence stays pinned to one exact revision.

## Fallback Conditions

- **Missing Control Coverage or Untested Environment**: Keep missing items marked `pending` / `unverified` and keep release readiness `BLOCKED` until covered or explicitly decided by the user.
- **Single-Session Host**: Explicitly disclose that independent auditor/fixer/verifier separation was unavailable in one session and recommend independent human/second-session sign-off before public launch.
- **Legal/Privacy Uncertainty**: Flag LGPD/GDPR or contractual compliance questions explicitly for qualified legal judgment.

## Exit Criteria & Evidence

- Archived sanitized security report in `.agents/audits/security/` with consulted standard versions/control IDs and zero unexcepted findings.
- Passing separate functional, visual (if UI), and security verdicts against the exact candidate revision.
- Verified rollback plan, health criteria, backup-restore evidence (where relevant), and CI auto-deploy check.
- Release Candidate Packet explicitly marked `CANDIDATE — AWAITING MERGE AND DEPLOY AUTHORIZATION` until both gates are recorded.

## Rollback & Recovery Path

- **Pre-Merge Failure**: Any staging, audit, or security failure blocks promotion; fix on a dedicated `fix/` branch, re-integrate to `staging`, and re-verify the new revision.
- **Post-Deploy Incident (After Authorized Deploy)**: Execute the documented `skill.rollback-plan` reversal steps immediately, verify health checks recover, preserve sanitized incident diagnostics, and open a post-incident audit finding.
