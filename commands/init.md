---
id: command.init
title: "Command: /init"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.init
aliases:
  - "/init"
  - "/init-project"
  - "/initi-project"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.init
  - skill.context-recovery
  - workflow.new-project
  - workflow.existing-project
  - template.start-here
  - template.override
tags:
  - init
  - bootstrap
  - onboarding
---

# /init

## Command & Aliases

- **Canonical Command**: `/init`
- **Aliases**: `/init-project`, `/initi-project`
- **Plain-English Invocation**: "Initialize this project with docs", "Bootstrap local .agents state", or "Discover roots and reconcile existing project context."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.init`

## Preconditions & Scope Filter

- **Preconditions**: An active workspace directory (new or existing repository) readable by the host harness.
- **Scope Filter**: Always inspect existing files, Git state, local instructions, and any existing `.agents/` records before writing. Do not overwrite manual user instructions, existing local overrides, or Git history.

## Execution Steps

1. Announce `skill.init` and inspect the workspace root, Git status (checking for nested repositories), existing instruction files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, etc.), and existing `.agents/` records.
2. Determine whether the workspace is a fresh project or an existing project with prior context/code.
3. For an unversioned project, initialize local Git safely per [Git Policy](../core/git-policy.md) without creating a remote unless requested.
4. Create minimal portable local memory files only if missing (per [Memory Policy](../core/memory-policy.md)): `.agents/START-HERE.md` ([Start Here Template](../templates/START-HERE.md)), `.agents/state.md`, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md` ([Override Template](../templates/OVERRIDE.md)).
5. Reconcile any existing project constitution or local decisions into `.agents/START-HERE.md` without duplicating full task histories.
6. Verify idempotence: running `/init` a second time must preserve manual edits and produce zero duplicate managed blocks.
7. Recommend the next appropriate workflow ([New Project](../workflows/new-project.md) or [Existing Project](../workflows/existing-project.md)) and next command (typically `/grill-me` or `/plan`).

## Approval Gates

- Invoking `/init` (or `/init-project` / `/initi-project`) **never grants host permissions** or bypasses approval/release gates (see [Approvals](../core/approvals.md)).
- Creating a GitHub remote, publishing `main`, or overwriting conflicting local files requires explicit user confirmation.

## Exit Evidence

- **Local Entry Point & Next Action**: Verified `.agents/START-HERE.md`, `.agents/state.md`, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md` paths, detected repository/Git status, summary of preserved local context, and confirmed next action.

## Fallback Behavior

- **Missing Git Binary or Read-Only Host**: Report the unavailable capability honestly, create only the permitted Markdown state files (or provide exact copy-paste snippets if write access is unavailable), and note what could not be initialized.
- **Conflicting Existing Instructions**: Preserve existing files untouched, record the conflict, and ask the user how to reconcile rather than overwriting.
