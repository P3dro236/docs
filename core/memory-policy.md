---
id: core.memory-policy
title: Local Authority, Three-Store Separation, and Session Continuity
kind: policy
status: active
version: 0.1.0
aliases: [memory-policy, local-authority, overrides, session-continuity]
tags: [core, memory, overrides, precedence, continuity, stores]
depends_on: [core.constitution, core.approvals]
related: [core.routing, core.context-engineering, template.start-here, template.override, template.checkpoint, prompt.recovery]
updated: 2026-12-21
---

# Local Authority, Three-Store Separation, and Session Continuity

This policy governs how authority resolves across conflicting rules, how state is partitioned across three distinct stores, and how projects preserve continuity across sessions.

## Resolution Order

Within host permissions and current authorization, resolve rule precedence strictly from highest to lowest authority:

1. Latest explicit user instruction.
2. Approved local project decisions (including `.agents/decisions/overrides.md` and active ADRs).
3. Local project constitution.
4. Local project preferences.
5. Personal user defaults (stored outside the shared `docs` clone).
6. Shared `docs` procedures (`core/`, `workflows/`, `skills/`).
7. Shared `docs` general references (`knowledge/`).

### Conflict Handling

- Between two items of equal authority, prefer narrower scope and explicit supersession records.
- Never allow file timestamps alone to erase or supersede an explicit approval.
- Ask the user directly whenever a material conflict cannot be resolved unambiguously from recorded authority.

## Recording Local Overrides and Superseded Decisions

When a shared library rule fails or does not fit a specific project:

1. Record an entry in `.agents/decisions/overrides.md` using [templates/OVERRIDE.md](../templates/OVERRIDE.md), capturing:
   - Shared rule ID and version.
   - Rationale explaining why the default failed locally.
   - Replacement rule and affected scope.
   - Approver and decision date.
   - Expiry or revisit trigger.
2. Retain superseded ADRs in `.agents/decisions/` with explicit links to their replacements rather than deleting decision history.
3. Refresh the project's active summary (`.agents/START-HERE.md` and `.agents/decisions/index.md`).

Example: A local SQLite override supersedes a shared PostgreSQL preference for a single-user local tool until concurrent remote writers are required.

## Three Separate Stores

| Store | Location | Versioning & Privacy Rules | Change Policy |
|---|---|---|---|
| **Shared library** | The `docs` Git repository clone | Portable English Markdown only; zero personal profiles, real project memory, local filesystem paths, secrets, or benchmark fixtures | General library improvements follow normal purpose-branch Git rules; project-derived lessons require explicit user approval before promotion |
| **Personal profile** | User-scoped directory outside the shared clone | Ignored by Git; private to one developer | Record durable personal preferences automatically with date, evidence, and confidence; never infer a global personal preference from an isolated project constraint |
| **Project context** | Target project's `.agents/` directory | Version portable Markdown records (interview summaries, ADRs, overrides, plans, state); redact secrets, private personal material, and host paths before commits; keep raw sensitive notes, host bindings, and temporary outputs ignored | Local to the project; share only sanitized, relevant project material across machines |

## Minimal Project Initialization

When initializing a new or existing project (`/init-project` or equivalent):

- Create `.agents/START-HERE.md`, `.agents/state.md`, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md` only if missing; preserve all existing manual edits.
- Link the local project constitution once established ([templates/PROJECT-CONSTITUTION.md](../templates/PROJECT-CONSTITUTION.md)).
- Create additional artifacts (interview logs, ADRs, plans, task cards, audit logs) only when meaningful rather than pre-populating empty scaffolds.
- Keep `.agents/START-HERE.md` as a concise pointer to current state rather than duplicating every task card.

## Checkpoints and Safe Resumption

At every checkpoint ([templates/CHECKPOINT.md](../templates/CHECKPOINT.md)), persist:

- Working branch and last verified commit revision.
- Dirty or untracked paths.
- Verified tests and observed outcomes.
- Open blockers and pending approvals.
- Active worker ownership map.
- Exact next safe command or action.

When resuming in a new session, **always reconcile actual Git state (`git status`, active branch, HEAD revision) against the checkpoint before editing any file**. Report discrepancies before modifying code.
