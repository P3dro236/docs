---
id: workflow.installation
title: Installation Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.maintainer
skills:
  - skill.install-discovery
  - skill.doctor
depends_on:
  - area.core
  - role.maintainer
  - role.tech-lead
  - command.doctor
  - command.help
related:
  - skill.install-discovery
  - skill.doctor
  - skill.init
  - workflow.new-project
  - workflow.existing-project
  - template.workflow
tags:
  - installation
  - onboarding
  - idempotence
  - adapters
---

# Installation Workflow

## Trigger & Scope

- **Trigger**: A developer clones `docs` and points a coding-agent harness at the installation prompt (or manually configures a host adapter) to attach `docs` to a new or existing workspace.
- **Expected Outcome**: Safe, non-destructive, idempotent host adapter integration that preserves all existing manual user instructions and verifies healthy bindings via `/doctor`.
- **Key Control**: Preserve existing context and prove idempotence (a second identical run produces zero diff and zero duplicate managed blocks).

## Entry Preconditions

- Read access to the local `docs` library clone and the target workspace (or user-level host configuration target).
- Target paths resolved safely after symlink inspection; no writes outside explicitly authorized destinations.
- **Blockers**: Conflicting unmanaged host files where user intent is unclear, or write-protected target paths without host permission.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.install-discovery` | [Maintainer](../agents/maintainer.md) | Discover active host harness, existing instruction files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, etc.), Python/Git availability, and safe managed-block target paths. |
| 2 | Managed-Block Installation | [Maintainer](../agents/maintainer.md) | Back up affected target files, insert or update only the delimited managed block (`<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->`) atomically using `scripts/install.py` or the manual Markdown fallback, preserving all surrounding manual instructions. |
| 3 | `skill.doctor` ([/doctor](../commands/doctor.md)) | [Maintainer](../agents/maintainer.md) | Verify adapters, registry integrity, bindings, absence of duplicate managed blocks, and rerun check proving idempotence. Provide [/help](../commands/help.md) host-specific invocation guide. |

## Explicit Approval Gates

- **Before Writing Outside Workspace**: Obtain explicit user approval before modifying user-global host configuration files or installing optional hooks.
- **Conflicting Existing Settings**: Pause and ask the user how to reconcile conflicting instructions rather than overwriting or deleting existing rules.
- **No Implicit Permissions**: Installation never elevates host permissions, installs third-party packages, or triggers automatic remote pushes.

## File Ownership & Parallelism Rules

- Single-owner sequential workflow executed by the [Maintainer](../agents/maintainer.md) (with [Tech Lead](../agents/tech-lead.md) taking over afterward for [/init](../commands/init.md)).
- Only the delimited managed block inside each target adapter file may be updated; user-authored lines outside managed delimiters remain untouched.

## Fallback Conditions

- **Python Unavailable**: Execute the documented manual Markdown fallback (copying the thin adapter managed block directly) and mark Python helpers `unavailable` rather than `failed`.
- **Unverified Host Adapter**: If the active host lacks a locally verified adapter, fall back to the generic portable Markdown adapter (`adapters/generic/README.md`) and plain-English command invocations, clearly reporting the host as `unverified`.
- **Offline Machine**: Complete local installation entirely offline without requiring network access.

## Exit Criteria & Evidence

- Backup paths and exact rollback instructions recorded for every modified file.
- Verified `/doctor` diagnostic output showing `ok` bindings, zero duplicate managed blocks, zero leaked secrets, and honest `unavailable`/`unverified` markers where applicable.
- Confirmed second-run idempotence check (zero diff on re-run) and handoff to [/init](../commands/init.md).

## Rollback & Recovery Path

- Restore affected adapter files from the recorded pre-install backup paths (or remove only the `<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->` block) without touching user-authored lines.
- If a partial write occurs, rely on atomic temp-file replacement or restore from backup before retrying.
