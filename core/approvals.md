---
id: core.approvals
title: Explicit Approval Gates
kind: policy
status: active
version: 0.1.0
aliases: [approvals, approval-gates, authorization]
tags: [core, approvals, gates, governance, safety]
depends_on: [core.constitution]
related: [core.git-policy, core.security-policy, core.grill-me-policy, core.quality-policy, core.memory-policy]
updated: 2026-12-21
---

# Explicit Approval Gates

High autonomy (`8/10`) applies to routine technical execution inside an approved scope. Actions that alter commitments, architecture, production state, external spend, or shared history require explicit user authorization.

## Mandatory Approval Matrix

| Action | Approval Requirement | Scope of Approval |
|---|---|---|
| Initial implementation | Explicit affirmative approval of a reviewed plan revision before writing application code | Bound to the exact plan revision ID |
| Architectural change | Explicit approval before adopting or modifying approved system boundaries, core stacks, or breaking contracts | Bound to the specific ADR or revision |
| Paid commitments | Explicit approval before purchasing, subscribing, or provisioning any billed service, API tier, or infrastructure | Bound to stated budget and provider |
| Deployments | Separate explicit approval before deploying to any environment, including pushes that trigger automatic CI/CD deployment | Bound to exact revision and target environment |
| Merging `staging` to `main` | Explicit approval before merging `staging` into `main` or publishing `main` to a remote | Bound to exact verified revision |
| Pull request operations | Create, review, or merge pull requests only when explicitly requested by the user | Bound to the requested PR action |
| Dead code and unused dependency removal | Explicit approval before deleting unused code, unused imports, or unused packages | Bound to audited removal list |
| Prototype work | Explicit approval before building interactive or throwaway design prototypes | Bounded task separate from full implementation |
| Residual risk acceptance | Explicit written acceptance of a specific unavoidable security or release finding | Bound to finding ID, revision, mitigation, and expiry |
| Promoting project lessons to shared `docs` | Explicit approval before generalizing a project-derived lesson into the shared library | Bound to sanitized candidate change |
| Destructive cleanup outside disposable dev resources | Explicit approval before destroying persistent infrastructure, data, or shared Git history | Bound to exact target and verified backup |

## Autonomous Actions Permitted Without Extra Approval

Within an already-approved scope and existing host permissions, agents may autonomously:

- Inspect workspace files, Git status, logs, and local environment state.
- Make routine implementation choices, write tests, and update tests when a requested requirement changes (linking old and new expectations).
- Create purpose branches from `staging`, make atomic English Conventional Commits, and push validated commits to matching non-`main` branches when an authorized remote exists and pushing will not trigger an unapproved deployment.
- Destroy strictly disposable local development resources (such as temporary test fixtures or throwaway containers).
- Log unrelated technical debt and propose optional additions separately without adding them to the approved backlog.

## Approval Mechanics

1. **Silence is pending**: Absence of an objection is never approval. Record every affirmative approval with approver, date, and target revision.
2. **Revision binding**: Tie approvals to a specific plan revision, ADR ID, or commit SHA.
3. **Selective invalidation**: When a material requirement changes, invalidate and reopen only dependent approvals rather than discarding unrelated settled decisions.
4. **Commands grant no authority**: Invoking a slash command (such as `/release` or `/implement`) selects a procedure; it never bypasses an unsatisfied approval gate or host permission boundary.
5. **Timestamps never override approvals**: Newer files or notes never silently supersede an explicit user approval without documented supersession.
