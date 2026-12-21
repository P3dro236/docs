---
id: workflow.new-project
title: New Project Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.tech-lead
skills:
  - skill.init
  - skill.grill-me
  - skill.architect
  - skill.plan
  - skill.plan-critique
  - skill.implement
  - skill.audit
depends_on:
  - area.core
  - role.tech-lead
  - role.product-manager
  - role.architect
  - role.critic
  - role.qa
  - command.init
  - command.grill-me
  - command.architect
  - command.plan
  - command.implement
  - command.audit
related:
  - skill.init
  - skill.grill-me
  - skill.architect
  - skill.plan
  - skill.plan-critique
  - skill.implement
  - skill.audit
  - workflow.visual-design
  - workflow.parallel-delivery
  - workflow.audit-cycle
  - workflow.first-release
  - template.start-here
  - template.interview
  - template.adr
  - template.plan
tags:
  - new-project
  - greenfield
  - lifecycle
  - planning-gate
---

# New Project Workflow

## Trigger & Scope

- **Trigger**: Starting a greenfield software product, tool, library, or service from scratch.
- **Expected Outcome**: An initialized, versioned repository with confirmed product scope, reviewed and explicitly approved implementation plan, integrated foundation-first implementation, and completed risk-based audit evidence.
- **Key Control**: Explicit user approval of a critiqued, reviewed plan revision is mandatory **before initial implementation begins**.
- **Recorded Skips**: Skip UI design branches when the project has no user interface; skip multi-worker parallelism if the project is small or the host is single-session—record the reason in `.agents/state.md`.

## Entry Preconditions

- Workspace directory exists (or is initialized cleanly without nested Git repositories).
- User has provided an initial goal or problem statement.
- **Blockers**: Missing user confirmation on audience, languages, maturity stage, budget, or explicit exclusions prevents finalizing `/plan`.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.init` ([/init](../commands/init.md)) | [Tech Lead](../agents/tech-lead.md) | Initialize local Git baseline (`staging` branch, no unapproved `main` publish or remote), create `.agents/START-HERE.md`, `state.md`, `decisions/index.md`, and `decisions/overrides.md`. |
| 2 | `skill.grill-me` ([/grill-me](../commands/grill-me.md)) | [Product Manager](../agents/product-manager.md) | Run adaptive, filtered discovery covering outcome, audience, languages, maturity stage, platforms, budget, actors, data, AI, and UX constraints; persist verbatim answers + English summary and explicit exclusions. |
| 3 | `skill.architect` ([/architect](../commands/architect.md)) | [Architect](../agents/architect.md) | Compare up to three credible architectures (with [Security Architect](../agents/security-architect.md) and [Data Engineer](../agents/data.md) as needed), draft ADRs, and define module boundaries and versioned contracts. |
| 4 | `skill.plan` ([/plan](../commands/plan.md)) | [Tech Lead](../agents/tech-lead.md) | Draft revisioned implementation plan ([Plan Template](../templates/PLAN.md)): foundations first, task DAG, Mermaid diagrams, test strategy, cost/risk summary, and specialist assignments. |
| 5 | `skill.plan-critique` | [Critic](../agents/critic.md) | Challenge hidden assumptions, contradictions, and over-engineering without building a rival solution; resolve critique items before presenting the plan to the user. |
| 6 | **Approval Gate** | User & [Tech Lead](../agents/tech-lead.md) | Present scope, exclusions, plan revision, key trade-offs, and unresolved commitments; record affirmative approval against that exact revision (silence remains `pending`). |
| 7 | `skill.implement` ([/implement](../commands/implement.md)) | [Tech Lead](../agents/tech-lead.md) | Freeze contracts, dispatch specialists ([Frontend](../agents/frontend.md), [Backend](../agents/backend.md), [Data](../agents/data.md), [Platform](../agents/platform.md), [AI Engineer](../agents/ai-engineer.md), [Operations](../agents/operations.md)) on purpose branches (invoking [Visual Design](./visual-design.md) and [Parallel Delivery](./parallel-delivery.md) when applicable), integrate in dependency order into `staging`. |
| 8 | `skill.audit` ([/audit](../commands/audit.md)) | [QA Engineer](../agents/qa.md) | Run risk-selected cross-domain audit and bounded [Audit Cycle](./audit-cycle.md), keeping functional, visual, and security verdicts separate. |

## Explicit Approval Gates

- **Gate 1 — Architecture & Cost Commitments**: Explicit user approval for chosen architecture, recurring paid services, or external data sharing.
- **Gate 2 — Initial Implementation Plan (Mandatory)**: Explicit affirmative approval of the critiqued plan revision before writing production code (see [Approvals](../core/approvals.md)).
- **Gate 3 — Prototype vs. Production UI (If UI)**: Separate approval for bounded prototype work and final selection of one visual direction.
- **Gate 4 — Release / Main Merge / Deploy**: Hand off to [First Release](./first-release.md); `main` merge and deployment always require separate explicit approvals.

## File Ownership & Parallelism Rules

- Establish frozen interface contracts and shared fixtures before dispatching parallel implementation workers.
- Enforce strict non-overlapping file ownership (`skill.file-ownership`) using separate Git worktrees where supported; assign one owner to shared manifests, lockfiles, and integration merges into `staging`.

## Fallback Conditions

- **Single-Session Host**: Execute specialist roles sequentially (`Product Manager -> Architect -> Tech Lead -> Critic -> Implementer -> QA`), disclose self-critique and self-review explicitly, and queue independent review sign-off for a separate session or human reviewer.
- **Context Limit Approached**: Trigger [Continuation](./continuation.md) (`/checkpoint`) at a clean stage boundary rather than rushing partial work.
- **Policy Conflict (e.g., Network vs. Hosted AI)**: Pause only the conflicting feature, present compliant alternatives vs. an explicit policy change, and continue unblocked foundations.

## Exit Criteria & Evidence

- Initialized `.agents/` records with reconciled interview log, approved ADRs, and approved plan revision.
- Integrated codebase on `staging` with atomic English Conventional Commits and passing build/lint/type/test checks mapped to acceptance criteria.
- Completed audit evidence separating functional, visual, and security verdicts, ready for [First Release](./first-release.md) when publication is desired.

## Rollback & Recovery Path

- If plan critique reveals major flaws, revise the plan and increment revision number before requesting approval.
- If `staging` integration fails, block promotion, preserve diagnostics, isolate the offending change, and apply a focused fix or approved revert per [Git Policy](../core/git-policy.md).
- After three stagnant attempts on any task or finding, preserve evidence, rotate worker/context/specialist, or escalate exact blockers to the user.
