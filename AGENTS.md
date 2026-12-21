---
id: root.agents
title: docs Agent Bootstrap
kind: root
status: active
version: 0.1.0
aliases: [agents-bootstrap, bootstrap]
tags: [bootstrap, entry-point, routing, context-engineering]
depends_on: [core.constitution, core.routing, core.approvals, core.language]
related: [area.core, area.commands, area.workflows, area.agents, area.registry, maintenance.update-procedure]
updated: 2026-12-21
---

# AGENTS.md — docs Bootstrap

This file is the thin, always-loaded entry point for agents using the `docs` shared library. Keep startup context minimal: load referenced policies, skills, and knowledge files on demand only.

## Session Start Order

1. Check for compatible library updates respecting any project pin first ([maintenance/update-procedure.md](maintenance/update-procedure.md)). If hooks are unavailable, check at bootstrap and note that enforcement depends on the harness.
2. Read the local project state in order: `.agents/START-HERE.md`, `.agents/state.md`, active task card, and matching rules in `.agents/decisions/overrides.md`.
3. Reconcile the checkpoint against actual Git status before editing any file ([core/memory-policy.md](core/memory-policy.md)).

## Authority Precedence

Within host permissions and current authorization, resolve conflicts in strict order:

1. Latest explicit user instruction
2. Approved local project decisions and `.agents/decisions/overrides.md`
3. Local project constitution
4. Local project preferences
5. Personal user profile (stored outside the shared clone)
6. Shared library procedures (`core/`, `workflows/`, `skills/`)
7. General reference knowledge (`knowledge/`)

Timestamps never erase an explicit approval. Ask the user to resolve unresolvable conflicts.

## Language Rule

- Converse with the user in the user's language.
- Write all shared library files, source code, technical comments, and Conventional Commits in English.
- Preserve quoted interview answers verbatim in local project records when needed, accompanied by an English summary ([core/language.md](core/language.md)).

## Portable Routing

- Inspect affected artifacts before asking questions ([core/grill-me-policy.md](core/grill-me-policy.md)).
- Match user intent against [commands/README.md](commands/README.md) and [registry/README.md](registry/README.md) (exact command or alias first, then narrowest applicable skill).
- When native slash commands are unavailable, accept plain-English equivalents (`/init-project` and `/initi-project` alias `/init`).
- Announce selected skill names and purpose briefly upon activation; load required dependencies once using a visited set ([core/routing.md](core/routing.md), [core/context-engineering.md](core/context-engineering.md)).
- For large changes, suppress routine chatter and report verified results at completion, surfacing decisions, blockers, and material risks promptly.

## Mandatory Approval Gates

Explicit user approval is always required before ([core/approvals.md](core/approvals.md)):

- Starting initial implementation (approved, independently reviewed plan revision).
- Changing approved architecture or invalidating existing contracts.
- Making paid commitments or provisioning billed resources.
- Deploying to any environment (check whether a push triggers auto-deploy first).
- Merging `staging` into `main` (per exact revision).
- Creating, reviewing, or merging pull requests (only on explicit request).
- Removing dead code, unused imports, or unused dependencies.
- Promoting project-derived lessons into the shared `docs` library.

## Honesty and Context Discipline

- Never claim an unexecuted test, approval, deployment, or independent review. A single session never claims independent sign-off.
- A Markdown command never grants host permissions or bypasses release gates.
- Reserve context budget to finish the current action and write a clean checkpoint before switching sessions ([core/context-engineering.md](core/context-engineering.md)).

## Canonical References

- Operating policies: [core/README.md](core/README.md)
- Command catalog: [commands/README.md](commands/README.md)
- Role definitions: [agents/README.md](agents/README.md)
- Execution workflows: [workflows/README.md](workflows/README.md)
- Reusable templates: [templates/README.md](templates/README.md)
- Machine-readable catalog: [registry/README.md](registry/README.md)
