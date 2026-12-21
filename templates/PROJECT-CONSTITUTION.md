---
id: template.project-constitution
title: Project Constitution Template
kind: template
status: active
version: 0.1.0
aliases: [project-constitution-template, local-constitution-template]
tags: [template, constitution, governance, project-rules]
depends_on: []
related: [core.constitution, core.memory-policy, core.approvals, template.override]
updated: 2026-12-21
---

# Project Constitution Template

Instantiate this file at `.agents/constitution.md` inside a target project once discovery settles core constraints. A project constitution sits below approved local overrides and explicit user instructions, and above personal defaults and shared `docs` rules ([core/memory-policy.md](../core/memory-policy.md#resolution-order)).

---

```markdown
# Project Constitution — <Project Name>

- **Mission**: <why this project exists>
- **Product stage**: <prototype | experiment | MVP | personal | production | enterprise>
- **Primary actors**: <end users, operators, integrations>
- **Supported locales**: <launch languages and formatting rules>

## Approved Scope and Prohibited Changes

- **Core deliverables**: <in-scope capabilities>
- **Explicitly prohibited changes**: <behaviors, compatibility guarantees, or areas that must not be altered without explicit approval>

## Architectural Boundaries and Contracts

- **Core stack & LTS versions**: <languages, frameworks, runtimes>
- **Module boundaries & dependency rules**: <allowed directions of dependency>
- **Public contracts & compatibility commitments**: <APIs, file formats, CLI flags, schemas>

## Local Overrides and Authority

- **Override ledger**: `.agents/decisions/overrides.md`
- **Authority rule**: Active entries in `overrides.md` supersede shared `docs` defaults within their declared scope; no local rule may weaken host permission boundaries or fabricate verification evidence.

## Branch, Release, Privacy, and Spending Rules

- **Branch & remote policy**: <staging/main flow, remote policy, PR rules>
- **Deployment gate**: <who may authorize deploys and required pre-release checks>
- **Privacy & data handling**: <jurisdictions, redaction rules, retention>
- **Budget & spending cap**: <zero-cost default or approved cap; all paid commitments require explicit approval>

## Acceptance Criteria and Change Approval

- **Definition of done**: <required tests, visual/accessibility verdict, security checks>
- **Change approval**: <which changes require reopening ADRs or plan approval>
```
