---
id: command.audit
title: "Command: /audit"
kind: command
status: active
version: 0.1.0
owner: role.qa
target_skill: skill.audit
aliases:
  - "/audit"
depends_on:
  - area.core
  - role.qa
related:
  - skill.audit
  - skill.finding-triage
  - skill.remediation
  - skill.independent-recheck
  - role.security-auditor
  - role.visual-reviewer
  - role.code-reviewer
  - role.remediation
  - role.verifier
  - workflow.audit-cycle
  - workflow.new-project
  - workflow.first-release
  - template.finding
tags:
  - audit
  - quality
  - cross-domain
  - verification
---

# /audit

## Command & Aliases

- **Canonical Command**: `/audit`
- **Aliases**: None
- **Plain-English Invocation**: "Run a multi-domain project audit", "Audit code, UX, security, and quality by risk", or "Start a bounded audit and remediation cycle."

## Primary Owner & Target Skill

- **Primary Owner**: [QA Engineer](../agents/qa.md) (`role.qa`)
- **Target Skill**: `skill.audit`

## Preconditions & Scope Filter

- **Preconditions**: Target revision to inspect, project scope/exposure profile, and approved acceptance criteria.
- **Scope Filter**: Select applicable review domains by actual project risk from the ten canonical domains in [Quality Policy](../core/quality-policy.md): `architecture`, `performance`, `frontend`, `accessibility`, `UX`, `databases`, `code`, `documentation`, `functional`, and `security`. Explicitly mark excluded domains `inapplicable` with a reason.

## Execution Steps

1. Announce `skill.audit` and determine the exact revision and applicable audit domains based on project architecture, exposure, and stage.
2. Assign distinct roles per domain: specialist reviewer(s) ([Code Reviewer](../agents/code-reviewer.md), [Visual Reviewer](../agents/visual-reviewer.md), [Security Auditor](../agents/security-auditor.md), [Architect](../agents/architect.md), [Data Engineer](../agents/data.md), [QA](../agents/qa.md)), correction owner ([Remediation Engineer](../agents/remediation.md)), and [Independent Verifier](../agents/verifier.md).
3. Collect evidence-backed findings (`skill.finding-triage`) using [Finding Template](../templates/FINDING.md) with stable IDs, severity, affected revision, expected behavior, and reproducible proof.
4. Keep functional verdicts strictly separate from visual/UX verdicts and security release verdicts.
5. Route confirmed findings into the bounded [Audit Cycle](../workflows/audit-cycle.md) (`remediation -> independent-recheck`), reopening failures and escalating any root cause after three stagnant attempts.
6. Produce the consolidated audit summary linking every finding to its final verified state (`verified-closed`, `excepted`, or `open-blocker`).

## Approval Gates

- Invoking `/audit` **never grants host permissions**, downgrades severities to pass, or authorizes release/deployment.
- Accepting residual risk for any unfixed confirmed finding requires explicit documented user approval (see [Approvals](../core/approvals.md)).

## Exit Evidence

- **Traceable Findings & Rechecks**: Domain selection matrix, stable finding records under `.agents/audits/`, remediation commit links, independent verification outcomes, separate functional/visual/security verdicts, and explicit list of any `unverified` or `blocked` checks.

## Fallback Behavior

- **Single-Session Host**: Execute domain checks sequentially, record findings honestly, explicitly disclose lack of independent reviewer/verifier separation, and queue independent sign-off before final release.
- **Missing Runtime/Tooling for a Domain**: Mark unexecuted checks `unverified` or `blocked` with exact missing prerequisites; never mark them `pass`.
