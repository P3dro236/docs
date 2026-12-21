---
id: root.readme
title: docs Shared Engineering Library
kind: root
status: active
version: 0.1.0
aliases: [readme, docs-home]
tags: [overview, installation, catalog, navigation]
depends_on: []
related: [root.agents, area.core, area.commands, area.registry, prompt.install-harness, integration.obsidian]
updated: 2026-12-21
---

# docs

`docs` is a portable, Git-versioned library of English Markdown instructions, policies, roles, commands, workflows, templates, and reference knowledge for software engineering agents.

It requires no running service, database, paid API, or dedicated UI. Any developer can clone this repository, point an AI coding harness at [prompts/INSTALL-HARNESS.md](prompts/INSTALL-HARNESS.md), and initialize a new or existing project while keeping personal preferences and project-specific decisions outside the shared clone.

## Quick Start

1. Clone this repository to a central location on your machine (or pin a specific release per project).
2. Open your AI coding harness (Antigravity, Codex, Claude Code, Gemini CLI, Cursor, Copilot, OpenCode, or any Markdown-capable client) and provide [prompts/INSTALL-HARNESS.md](prompts/INSTALL-HARNESS.md).
3. Verify the installation with `/help` and `/doctor` (or their plain-language equivalents documented in [commands/README.md](commands/README.md)).
4. Inside a target project workspace, run `/init-project` (or `"Run the docs project initialization workflow"`) to create or reconcile `.agents/` without overwriting manual edits.

For resuming work in a fresh session or handing off across agents, see [prompts/RECOVERY.md](prompts/RECOVERY.md).

## Key Entry Points

- [Phase 5 — agent benchmark](.project/phase-5/README.md) — Current work, pilot and execution guide.
- [Phase 4 retest](.project/phase-4/RETEST-RESULTS.md) — Historical results and unresolved release checks.
- [Phase 4 review](.project/phase-4/README.md) — Work queue, audit evidence, offline dashboard, and staging snapshot.

- [AGENTS.md](AGENTS.md) — Thin always-loaded bootstrap instructions for harnesses.
- [core/README.md](core/README.md) — Operating constitution, routing, approvals, language, memory, Git, quality, security, design, Grill Me, and multi-agent policies.
- [commands/README.md](commands/README.md) — User-facing commands, aliases, and plain-English fallbacks.
- [registry/README.md](registry/README.md) — Machine-generated catalog, aliases, and reverse links.
- [adapters/README.md](adapters/README.md) — Host capability map, managed-block rules, and verification status.
- [VERSION](VERSION) and [CHANGELOG.md](CHANGELOG.md) — Current semantic version (`0.1.0`) and release history.

## Directory Map

| Path | Responsibility | Entry Point |
|---|---|---|
| `core/` | Thin entry rules, precedence, routing, approvals, language, and operating policies | [core/README.md](core/README.md) |
| `knowledge/` | Canonical reference articles organized by engineering domain | [knowledge/README.md](knowledge/README.md) |
| `skills/` | Repeatable procedures (`SKILL.md` per folder) with evidence requirements | [skills/README.md](skills/README.md) |
| `workflows/` | Ordered execution paths with approval gates and fallback conditions | [workflows/README.md](workflows/README.md) |
| `agents/` | Role cards defining mission, authority boundaries, and deliverables | [agents/README.md](agents/README.md) |
| `commands/` | User-facing command mappings, aliases, and plain-language equivalents | [commands/README.md](commands/README.md) |
| `templates/` | Reusable project and authoring templates without user content | [templates/README.md](templates/README.md) |
| `registry/` | Canonical catalog, aliases, source attribution, and reverse links | [registry/README.md](registry/README.md) |
| `adapters/` | Verified host-specific entry points and capability matrix | [adapters/README.md](adapters/README.md) |
| `integrations/` | Optional tools, required access, and honest fallbacks | [integrations/README.md](integrations/README.md) |
| `scripts/` | Optional deterministic Python 3 stdlib helpers | [scripts/README.md](scripts/README.md) |
| `vendor/` | Intact licensed upstream originals and attribution notices | [vendor/README.md](vendor/README.md) |
| `prompts/` | Harness installation and session recovery prompts | [prompts/README.md](prompts/README.md) |
| `maintenance/` | Versioning, updates, migration, deprecation, and validation procedures | [maintenance/README.md](maintenance/README.md) |

## Optional Obsidian Navigation

You may open this repository as an Obsidian vault for graph exploration and backlink browsing, but Obsidian is strictly optional. All internal references use standard relative Markdown links (for example, [core/README.md](core/README.md)) so navigation works identically in Git hosts, editors, terminals, and plain Markdown harnesses. See [integrations/obsidian.md](integrations/obsidian.md).

## Operating Guarantees

- **Language separation**: Shared library files, code, comments, and commits are written in English; agents converse with the user in the user's language ([core/language.md](core/language.md)).
- **Authority separation**: Local project overrides take precedence over personal defaults and shared library rules ([core/memory-policy.md](core/memory-policy.md)).
- **Explicit approvals**: Initial implementation plans, architecture changes, paid commitments, deployments, `main` merges, pull request actions, and dead-code/unused-dependency removals require explicit user approval ([core/approvals.md](core/approvals.md)).
- **Honest verification**: Agents never claim unexecuted tests, missing approvals, or single-session independent reviews ([core/constitution.md](core/constitution.md)).
