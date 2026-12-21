---
id: template.interview
title: Interview Log Template
kind: template
status: active
version: 0.1.0
aliases: [interview-template, grill-me-template]
tags: [template, interview, grill-me, discovery, requirements]
depends_on: []
related: [core.grill-me-policy, core.language, template.plan]
updated: 2026-12-21
---

# Interview Log Template

Instantiate this file inside a target project (for example, `.agents/discovery/interview.md`) during `/grill-me`. Preserve stable question IDs (`Q-001`, `Q-002`, ...) and never shift answers across IDs. Redact secrets or private data before committing.

---

```markdown
# Discovery Interview — <Project or Feature Name>

- **Session ID**: <session-id>
- **Scope**: <new-product | major-feature | architecture-change>
- **Log revision**: 1
- **Next question ID**: Q-002
- **User language**: <locale>

## Question and Answer Ledger

| ID | Topic | Original Question | Verbatim Answer (Redacted) | English Interpretation | Status | Affected Decisions |
|---|---|---|---|---|---|---|
| Q-001 | Outcome & Audience | <question text> | <exact user answer, redacted> | <normalized English summary> | pending | <PRD / ADR / Scope> |

Status values: `answered`, `pending`, `contradicted`, `skipped`, `reopened`.

## Recorded Assumptions

| Assumption ID | Assumption | Evidence / Source | Invalidation Trigger |
|---|---|---|---|
| A-001 | <routine default chosen> | <observed code or convention> | <condition requiring revisit> |

## Contradictions and Pending Resolutions

- **Conflict**: <IDs in conflict> — **Proposed resolution**: <options> — **Status**: pending

## Deferred Additions (Proposed Separately)

- <optional idea proposed by agent> — **User decision**: `pending` (`include` | `defer` | `reject`)

## Plan Approval Record

- **Plan revision**: <revision-id>
- **Explicit approval**: `pending`
- **Approver**: <user>
- **Date**: <YYYY-MM-DD>
```
