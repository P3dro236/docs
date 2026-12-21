---
id: area.agents
title: Specialist Role Cards
kind: area
status: active
version: 0.1.0
depends_on:
  - area.core
related:
  - area.commands
  - area.workflows
  - template.role
tags:
  - agents
  - roles
  - orchestration
---

# Specialist Role Cards

Role cards define the mission, decision authority, write boundaries, required inputs, completion evidence, and independence requirements for each engineering specialty in `docs`. Roles do not grant host permissions; every role operates strictly within host capabilities, repository rules, and [Core Policies](../core/README.md).

## Role Catalog

| Role ID | Title | Primary Focus | Accountable Output | Card |
|---|---|---|---|---|
| `role.tech-lead` | Tech Lead | Delivery leadership, scheduling, integration | Approved plan, assignments, integration, final verdict | [tech-lead.md](./tech-lead.md) |
| `role.product-manager` | Product Manager | Discovery, scope, acceptance | PRD, exclusions, acceptance criteria | [product-manager.md](./product-manager.md) |
| `role.architect` | Architect | System structure, contracts, ADRs | Alternatives, ADRs, module boundaries | [architect.md](./architect.md) |
| `role.critic` | Critic | Adversarial plan & assumption review | Counterexamples, hidden assumptions, simpler paths | [critic.md](./critic.md) |
| `role.arbiter` | Arbiter | Technical dispute resolution | Evidence-based resolution or user escalation | [arbiter.md](./arbiter.md) |
| `role.ux-designer` | UX Designer | Task-first flows, brand, design systems | Three directions, tokens, prototype | [ux-designer.md](./ux-designer.md) |
| `role.frontend` | Frontend Engineer | Accessible UI components and client state | Accessible component states and tests | [frontend.md](./frontend.md) |
| `role.backend` | Backend Engineer | Services, APIs, error contracts | Versioned interfaces and reliable behavior | [backend.md](./backend.md) |
| `role.data` | Data Engineer | Storage, schemas, migrations, recovery | Data model, migrations, recovery checks | [data.md](./data.md) |
| `role.platform` | Platform Engineer | Native, mobile, desktop, CLI, hardware | Native integration and device validation | [platform.md](./platform.md) |
| `role.ai-engineer` | AI Engineer | Model contracts, portability, fallbacks | Provider abstraction and fallback behavior | [ai-engineer.md](./ai-engineer.md) |
| `role.operations` | Operations Engineer | Infrastructure, releases, observability | Deployment plan, observability, rollback | [operations.md](./operations.md) |
| `role.qa` | QA Engineer | Risk-based testing, debugging, audit coordination | Coverage report, root causes, regressions | [qa.md](./qa.md) |
| `role.security-architect` | Security Architect | Threat modeling, defensive controls | Controls and risk register | [security-architect.md](./security-architect.md) |
| `role.security-auditor` | Security Auditor | Evidence-based security review | Findings, severities, release verdict | [security-auditor.md](./security-auditor.md) |
| `role.remediation` | Remediation Engineer | Defect and finding resolution | Fixes and regression checks | [remediation.md](./remediation.md) |
| `role.verifier` | Independent Verifier | Independent retesting and sign-off | Independent revalidation and reopened items | [verifier.md](./verifier.md) |
| `role.visual-reviewer` | Visual Reviewer | Task-first UX and visual polish review | UX verdict and polish issues | [visual-reviewer.md](./visual-reviewer.md) |
| `role.code-reviewer` | Code Reviewer | Code correctness, reuse, maintainability | Prioritized code review findings | [code-reviewer.md](./code-reviewer.md) |
| `role.maintainer` | Maintainer | Library catalog, docs, updates, health | Catalog, release notes, diagnostics | [maintainer.md](./maintainer.md) |

## Universal Role Rules

1. **Independence & Separation of Duties**:
   - The [Critic](./critic.md) challenges plans without building a competing implementation.
   - The [Security Auditor](./security-auditor.md), [Remediation Engineer](./remediation.md), and [Independent Verifier](./verifier.md) must be distinct actors whenever multi-agent execution is available.
   - The [Visual Reviewer](./visual-reviewer.md) renders an independent UX/visual verdict separate from functional QA.
   - The [Code Reviewer](./code-reviewer.md) inspects diffs produced by another author.
   - **Single-session honesty**: If only one worker session is available, execute roles sequentially, explicitly disclose self-review in the evidence record, and queue required independent sign-off for a separate session or human reviewer. Never claim independent verification from the same session that authored the change.
2. **File Ownership**: No two active workers may write to overlapping paths simultaneously. Shared manifests, lockfiles, schemas, and generated files have a single designated owner coordinated by the [Tech Lead](./tech-lead.md). See [Orchestration Policy](../core/orchestration-policy.md).
3. **Three-Attempt Escalation**: After three consecutive attempts without measurable progress on the same root cause, preserve diagnostics, stop looping, rotate context or escalate to a specialist/stronger model, and report exact blockers without closing the finding.
4. **Approval Boundaries**: No role may bypass explicit user approval gates defined in [Approvals](../core/approvals.md) (initial implementation plan, architecture shifts, paid commitments, deployments, merges to `main`, pull request operations, and removal of dead code or unused dependencies).

## Related Resources

- [Orchestration Policy](../core/orchestration-policy.md)
- [Approvals](../core/approvals.md)
- [Role Template](../templates/ROLE.md)
- [Command Registry](../commands/README.md)
- [Execution Workflows](../workflows/README.md)
