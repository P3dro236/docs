---
id: command.release
title: "Command: /release"
kind: command
status: active
version: 0.1.0
owner: role.operations
target_skill: skill.release
aliases:
  - "/release"
depends_on:
  - area.core
  - role.operations
related:
  - skill.release
  - skill.rollback-plan
  - skill.backup-check
  - role.security-auditor
  - role.qa
  - role.tech-lead
  - workflow.first-release
tags:
  - release
  - deployment
  - rollback
  - approval-gate
---

# /release

## Command & Aliases

- **Canonical Command**: `/release`
- **Aliases**: None
- **Plain-English Invocation**: "Prepare a release candidate", "Verify release readiness, approvals, and rollback plan", or "Check all release gates before merging or deploying."

## Primary Owner & Target Skill

- **Primary Owner**: [Operations Engineer](../agents/operations.md) (`role.operations`)
- **Target Skill**: `skill.release`

## Preconditions & Scope Filter

- **Preconditions**: Candidate revision on `staging` with passing combined checks, completed applicable audits ([/audit](./audit.md) and [/security](./security.md) for first publication or exposed releases), documented rollback plan (`skill.rollback-plan`), and verified backup/restore evidence (`skill.backup-check`) where persistent data is affected.
- **Scope Filter**: `/release` prepares and verifies a **release candidate**. It separates release-readiness verification, `staging -> main` merge approval, and deployment authorization into distinct explicit gates.

## Execution Steps

1. Announce `skill.release` and identify the exact candidate Git revision, target semantic version, and changelog/release notes.
2. Verify all mandatory gates against concrete evidence:
   - Combined build, lint, type-check, and risk-selected tests passing on `staging`.
   - Separate functional, visual (if UI exists), and security release verdicts passing with zero unexcepted confirmed findings (and any explicitly accepted residual risks listed separately).
   - Verified rollback procedure, health checks, observability hooks, and backup restoration evidence where relevant.
   - CI auto-deploy inspection: confirm whether pushing or merging to `main` would trigger an automatic deployment.
3. Assemble the Release Candidate Packet under `.agents/releases/` recording revision, version, evidence links, open excepted risks, rollback steps, and pending approval slots.
4. Present the candidate to the user requesting separate explicit approvals for: (a) merging `staging` into `main` (and PR actions if requested), and (b) executing deployment.

## Approval Gates

- Invoking `/release` **never grants host permissions**, **never merges into `main`**, and **never authorizes deployment** (see [Approvals](../core/approvals.md), [Git Policy](../core/git-policy.md), and [Security Policy](../core/security-policy.md)).
- Merging `staging` to `main` requires explicit approval for the exact revision.
- Deployment requires separate explicit authorization. If CI would deploy automatically upon push/merge, pause and report the trigger before pushing.
- Pull request creation/review/merge occurs only on explicit request.

## Exit Evidence

- **Candidate Only Until Authorized**: Verified release-candidate checklist citing exact revision, green staging evidence, zero unexcepted findings, rollback/health-check readiness, CI auto-deploy check, and explicit status `CANDIDATE — AWAITING MERGE AND DEPLOY AUTHORIZATION`.

## Fallback Behavior

- **Any Gate Unmet or Missing Evidence**: Mark the release candidate `BLOCKED`, list every missing check or open unexcepted finding verbatim, and refuse to recommend promotion until resolved or explicitly excepted.
- **Unauthorized Deployment Environment**: Never attempt direct deployment without host access and explicit user authorization; provide the exact verified runbook for human execution if requested.
