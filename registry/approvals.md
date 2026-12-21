---
id: control.approvals
title: Explicit Approval Gates Control Record
kind: control
status: active
version: 0.1.0
aliases: [approvals-control, gates-control]
tags: [control, approvals, governance, gates, release, safety]
depends_on: [core.approvals, core.constitution]
related: [root.agents, core.git-policy, core.security-policy, core.grill-me-policy, core.quality-policy, area.workflows]
updated: 2026-12-21
---

# Control: Explicit Approval Gates (`control.approvals`)

Verifies that all irreversible, high-impact, billed, release, or scope-changing actions require explicit, revision-bound user approval and that neither slash commands nor file timestamps can bypass those gates.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Always-loaded mandatory gates | [AGENTS.md](../AGENTS.md) | `Mandatory Approval Gates`, `Honesty and Context Discipline` |
| Complete approval matrix and mechanics | [core/approvals.md](../core/approvals.md) | `Mandatory Approval Matrix`, `Autonomous Actions Permitted Without Extra Approval`, `Approval Mechanics` |
| Plan approval before initial implementation | [core/grill-me-policy.md](../core/grill-me-policy.md) | `Architecture Selection, Critique, and Plan Approval` |
| `main` merge, PR-by-request, and pre-push deploy guard | [core/git-policy.md](../core/git-policy.md) | `Automatic Push Rules and Deploy Guard`, `Integration into staging and Promotion to main`, `Pull Requests` |
| Release blocking and explicit risk exceptions | [core/security-policy.md](../core/security-policy.md) | `Severity Classification and Blocking Rule`, `Residual Risk Exceptions and Release Readiness` |
| Dead-code and unused-dependency cleanup gate | [core/quality-policy.md](../core/quality-policy.md) | `Code Review and Engineering Standards` |
| Ordered workflow transitions and approval gates | [workflows/README.md](../workflows/README.md) | All 14 ordered workflows (`workflow.*`) |

## Verification Criteria

1. **All mandatory gates represented**: Initial implementation plan revision, architecture changes, paid commitments, deployments (including CI auto-deploy pushes), `staging` -> `main` merges, PR creation/review/merge, dead-code/unused-dependency removal, prototype work, residual security risk exceptions, and lesson promotion to shared `docs` are explicitly gated.
2. **Silence is pending**: Approval records bind affirmatively to exact revisions (plan revision, ADR ID, or commit SHA) and invalidate selectively when material choices change.
3. **Zero implicit authority**: Command specifications (`commands/README.md`) and workflows explicitly confirm that invoking a command grants no host permissions and bypasses no release or approval gate.
4. **Separate release vs. deploy**: Passing security/quality checks makes a candidate release-ready only; merging `main` and deploying remain separate explicit approvals.
