---
id: area.commands
title: Command Registry
kind: area
status: active
version: 0.1.0
depends_on:
  - area.core
  - area.agents
related:
  - area.workflows
  - area.skills
tags:
  - commands
  - routing
  - aliases
---

# Command Registry

User-facing commands provide a portable, predictable entry surface over canonical skills in `docs`. Exact command matches take precedence over contextual suggestions during routing (see [Routing](../core/routing.md)).

## Universal Command Rules

1. **Plain-English Portability**: Every slash command maps to a plain-English action phrase for hosts that lack native slash-command syntax.
2. **Aliases**: `/init-project` and `/initi-project` are canonical aliases for `/init` ([init.md](./init.md)).
3. **No Implicit Authority**: Invoking an explicit command NEVER grants host permissions, elevates filesystem/network access, or bypasses explicit user approval or release gates (see [Approvals](../core/approvals.md) and [Constitution](../core/constitution.md)).
4. **Skill Announcement**: When activating a command's target skill, announce the skill ID and brief purpose before execution.

## Command Catalog

| Command | Aliases | Primary Owner | Target Skill | Exit Evidence | Spec |
|---|---|---|---|---|---|
| `/init` | `/init-project`, `/initi-project` | [Tech Lead](../agents/tech-lead.md) | `skill.init` | Local entry point and next action | [init.md](./init.md) |
| `/grill-me` | — | [Product Manager](../agents/product-manager.md) | `skill.grill-me` | Decision log and pending issues | [grill-me.md](./grill-me.md) |
| `/plan` | — | [Tech Lead](../agents/tech-lead.md) | `skill.plan` | Reviewed revision awaiting approval | [plan.md](./plan.md) |
| `/architect` | — | [Architect](../agents/architect.md) | `skill.architect` | Choice with rationale and ADR | [architect.md](./architect.md) |
| `/design` | — | [UX Designer](../agents/ux-designer.md) | `skill.design` | Three distinct directions | [design.md](./design.md) |
| `/prototype` | — | [UX Designer](../agents/ux-designer.md) | `skill.prototype` | Switchable preview if undecided | [prototype.md](./prototype.md) |
| `/implement` | — | [Tech Lead](../agents/tech-lead.md) | `skill.implement` | Integrated tasks and evidence | [implement.md](./implement.md) |
| `/feature` | — | [Product Manager](../agents/product-manager.md) | `skill.feature` | Approved addition with tests | [feature.md](./feature.md) |
| `/fix` | — | [Remediation Engineer](../agents/remediation.md) | `skill.fix` | Reproduction and passing regression | [fix.md](./fix.md) |
| `/debug` | — | [QA Engineer](../agents/qa.md) | `skill.debug` | Supported root cause or next discriminating check | [debug.md](./debug.md) |
| `/refactor` | — | [Architect](../agents/architect.md) | `skill.refactor` | Equivalent behavior with verification | [refactor.md](./refactor.md) |
| `/review` | — | [Code Reviewer](../agents/code-reviewer.md) | `skill.review` | Prioritized findings | [review.md](./review.md) |
| `/audit` | — | [QA Engineer](../agents/qa.md) | `skill.audit` | Traceable findings and rechecks | [audit.md](./audit.md) |
| `/security` | — | [Security Auditor](../agents/security-auditor.md) | `skill.security` | Release verdict and outstanding risk | [security.md](./security.md) |
| `/unslop` | — | [Visual Reviewer](../agents/visual-reviewer.md) | `skill.unslop` | Focused design corrections | [unslop.md](./unslop.md) |
| `/polish` | — | [Visual Reviewer](../agents/visual-reviewer.md) | `skill.polish` | Final visual verdict | [polish.md](./polish.md) |
| `/test` | — | [QA Engineer](../agents/qa.md) | `skill.test` | Results and missing coverage | [test.md](./test.md) |
| `/docs` | — | [Maintainer](../agents/maintainer.md) | `skill.docs` | Current links and decisions | [docs.md](./docs.md) |
| `/status` | — | [Tech Lead](../agents/tech-lead.md) | `skill.status` | Current progress and blockers | [status.md](./status.md) |
| `/checkpoint` | — | [Tech Lead](../agents/tech-lead.md) | `skill.checkpoint` | Portable restart packet | [checkpoint.md](./checkpoint.md) |
| `/resume` | — | [Tech Lead](../agents/tech-lead.md) | `skill.resume` | Confirmed next task | [resume.md](./resume.md) |
| `/handoff` | — | [Tech Lead](../agents/tech-lead.md) | `skill.handoff` | Recipient packet and outstanding work | [handoff.md](./handoff.md) |
| `/learn` | — | [Maintainer](../agents/maintainer.md) | `skill.learn` | Local record with promotion status | [learn.md](./learn.md) |
| `/release` | — | [Operations Engineer](../agents/operations.md) | `skill.release` | Candidate only until authorized | [release.md](./release.md) |
| `/update` | — | [Maintainer](../agents/maintainer.md) | `skill.update` | Selected revision or fallback reason | [update.md](./update.md) |
| `/doctor` | — | [Maintainer](../agents/maintainer.md) | `skill.doctor` | Diagnostics without secrets | [doctor.md](./doctor.md) |
| `/help` | — | [Maintainer](../agents/maintainer.md) | `skill.help` | Host-specific invocation guide | [help.md](./help.md) |
| `/improve` | — | [Maintainer](../agents/maintainer.md) | `skill.improve` | Validated changes and remaining proposals | [improve.md](./improve.md) |

## Related Resources

- [Core Policies](../core/README.md)
- [Specialist Role Cards](../agents/README.md)
- [Execution Workflows](../workflows/README.md)
