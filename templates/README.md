---
id: area.templates
title: Reusable Templates Area
kind: area
status: active
version: 0.1.0
aliases: [templates, project-templates, authoring-templates]
tags: [area, templates, scaffolding, artifacts]
depends_on: []
related:
  - template.start-here
  - template.interview
  - template.adr
  - template.override
  - template.task
  - template.checkpoint
  - template.finding
  - template.plan
  - template.skill
  - template.knowledge
  - template.project-constitution
  - template.source
  - template.workflow
  - template.role
updated: 2026-12-21
---

# Reusable Templates

`templates/` provides canonical, user-data-free templates for project runtime records (stored in a target project's `.agents/` directory) and shared library authoring (skills, knowledge articles, workflows, roles, and source attribution records).

## Usage Rules

1. **Copy on demand**: Create project records only when meaningful; do not pre-populate empty placeholder files during minimal project initialization ([core/memory-policy.md](../core/memory-policy.md#minimal-project-initialization)).
2. **Keep templates clean**: Never commit project-specific data, personal profiles, secrets, or local filesystem paths into this directory.
3. **Strip template metadata when instantiating**: When copying a template into a target project's `.agents/` directory, replace the template frontmatter with project-local headers as needed; when authoring a new shared `docs` file (`SKILL`, `KNOWLEDGE`, `WORKFLOW`, `ROLE`), use the embedded frontmatter scaffold with a unique canonical `id`.

## Project Record Templates (`.agents/`)

| Template | Canonical ID | Purpose |
|---|---|---|
| [START-HERE.md](START-HERE.md) | `template.start-here` | Concise project entry pointer to active state, branch, overrides, and next action |
| [PROJECT-CONSTITUTION.md](PROJECT-CONSTITUTION.md) | `template.project-constitution` | Project-local operating boundaries, approved scope, and governance rules |
| [INTERVIEW.md](INTERVIEW.md) | `template.interview` | Resumable Grill Me log preserving verbatim answers and English interpretations |
| [ADR.md](ADR.md) | `template.adr` | Architecture Decision Record comparing options, trade-offs, and supersession links |
| [OVERRIDE.md](OVERRIDE.md) | `template.override` | Approved local project exception to a shared `docs` rule with revisit trigger |
| [PLAN.md](PLAN.md) | `template.plan` | Reviewed implementation plan with contracts, delivery map, tests, and revision approval |
| [TASK.md](TASK.md) | `template.task` | Single-owner execution card with write boundaries, attempts, and acceptance evidence |
| [CHECKPOINT.md](CHECKPOINT.md) | `template.checkpoint` | Portable session-boundary snapshot for safe resumption and handoff |
| [FINDING.md](FINDING.md) | `template.finding` | Traceable audit, quality, visual, or security finding with independent recheck and exception record |

## Shared Library Authoring Templates

| Template | Canonical ID | Purpose |
|---|---|---|
| [SKILL.md](SKILL.md) | `template.skill` | Repeatable procedure (`skills/<name>/SKILL.md`) with triggers, fallback, and evidence |
| [KNOWLEDGE.md](KNOWLEDGE.md) | `template.knowledge` | Domain reference article (`knowledge/<domain>/<topic>.md`) with counterexamples and primary sources |
| [WORKFLOW.md](WORKFLOW.md) | `template.workflow` | Ordered multi-step workflow (`workflows/<name>.md`) with approval gates and recovery |
| [ROLE.md](ROLE.md) | `template.role` | Specialist role card (`agents/<name>.md`) with authority boundaries and handoffs |
| [SOURCE.md](SOURCE.md) | `template.source` | Provenance, license, checksum, and wrapper tracking for third-party or vendored material |
