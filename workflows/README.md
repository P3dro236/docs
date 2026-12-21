---
id: area.workflows
title: Execution Workflows
kind: area
status: active
version: 0.1.0
depends_on:
  - area.core
  - area.agents
  - area.commands
related:
  - area.skills
  - template.workflow
tags:
  - workflows
  - execution
  - gates
  - lifecycle
---

# Execution Workflows

Workflows define ordered, repeatable execution paths that connect specialist [Roles](../agents/README.md), user-facing [Commands](../commands/README.md), canonical skills, explicit [Approval Gates](../core/approvals.md), and honest fallback paths.

## Universal Workflow Rules

1. **Ordered Transitions with Recorded Skips**: Execute stages in order. Skip genuinely inapplicable stages ONLY with a brief recorded reason in project state or the exit report.
2. **Failure Routing**: Route execution failures to the applicable correction loop (e.g., [Bug Fix](./bug-fix.md) or [Audit Cycle](./audit-cycle.md)). After three consecutive attempts without progress on the same root cause, preserve diagnostics, stop looping, rotate context/specialist/model, and escalate without closing the blocker.
3. **Explicit Approval Gates**: No workflow transition or slash command may bypass user approvals for initial implementation plans, architectural changes, paid commitments, merges to `main`, deployments, PR operations, or removal of dead code/unused dependencies.
4. **Honest Fallbacks**: When optional scripts, integrations, target hardware, live browser inspection, or independent multi-agent reviewers are unavailable, mark affected checks `unavailable` or `unverified` and disclose single-session self-review honestly.

## Workflow Catalog

| Workflow ID | Ordered Skills | Primary Owner | Key Control | Spec |
|---|---|---|---|---|
| `workflow.installation` | `install-discovery -> doctor` | [Maintainer](../agents/maintainer.md) | Preserve existing context and prove idempotence | [installation.md](./installation.md) |
| `workflow.new-project` | `init -> grill-me -> architect -> plan -> plan-critique -> implement -> audit` | [Tech Lead](../agents/tech-lead.md) | Approval before initial implementation | [new-project.md](./new-project.md) |
| `workflow.existing-project` | `init -> context-recovery -> scope-filter -> plan` | [Tech Lead](../agents/tech-lead.md) | Preserve local overrides and existing architecture | [existing-project.md](./existing-project.md) |
| `workflow.new-feature` | `feature -> scope-filter -> contract-design -> implement -> test -> review` | [Product Manager](../agents/product-manager.md) | Approve scope delta | [new-feature.md](./new-feature.md) |
| `workflow.bug-fix` | `debug -> fix -> test -> review` | [QA Engineer](../agents/qa.md) | Verify original failure and regression | [bug-fix.md](./bug-fix.md) |
| `workflow.refactoring` | `refactor -> reuse-review -> test -> review` | [Architect](../agents/architect.md) | Approve architectural or cleanup changes | [refactoring.md](./refactoring.md) |
| `workflow.migration` | `impact-analysis -> migration-plan -> backup-check -> test` | [Data Engineer](../agents/data.md) | Protect real data and verify rollback | [migration.md](./migration.md) |
| `workflow.visual-design` | `design -> prototype -> design-system -> unslop -> ux-audit -> polish` | [UX Designer](../agents/ux-designer.md) | Approve direction and separate visual verdict | [visual-design.md](./visual-design.md) |
| `workflow.parallel-delivery` | `task-split -> contract-design -> file-ownership -> implement -> integration -> test` | [Tech Lead](../agents/tech-lead.md) | One owner per shared write | [parallel-delivery.md](./parallel-delivery.md) |
| `workflow.audit-cycle` | `audit -> finding-triage -> remediation -> independent-recheck` | [QA Engineer](../agents/qa.md) | Repeat until resolved or explicitly blocked | [audit-cycle.md](./audit-cycle.md) |
| `workflow.first-release` | `security -> audit -> rollback-plan -> release` | [Operations Engineer](../agents/operations.md) | Separate main and deploy approvals | [first-release.md](./first-release.md) |
| `workflow.continuation` | `checkpoint -> handoff -> resume` | [Tech Lead](../agents/tech-lead.md) | Reconcile branch and dirty work | [continuation.md](./continuation.md) |
| `workflow.maintenance` | `update -> doctor -> improve -> docs` | [Maintainer](../agents/maintainer.md) | Honor pins and original licenses | [maintenance.md](./maintenance.md) |
| `workflow.research-import` | `gap-analysis -> source-review -> import-validation -> docs` | [Maintainer](../agents/maintainer.md) | Accept verified items only | [research-import.md](./research-import.md) |

## Related Resources

- [Core Policies](../core/README.md)
- [Specialist Role Cards](../agents/README.md)
- [Command Registry](../commands/README.md)
- [Workflow Template](../templates/WORKFLOW.md)
