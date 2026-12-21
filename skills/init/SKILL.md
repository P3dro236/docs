---
id: skill.init
title: Project Initialization and Context Discovery
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-init, project-initialization]
tags: [discovery, initialization, onboarding, project-memory]
depends_on: [core.constitution, core.memory-policy, core.git-policy, role.tech-lead, template.start-here]
related: [command.init, workflow.new-project, workflow.existing-project, skill.context-recovery, skill.grill-me, template.project-constitution]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Project Initialization and Context Discovery

## Trigger and Exclusions

- **Trigger**: Explicit `/init`, `/init-project`, `/initi-project`, or plain-English requests to initialize a workspace, bootstrap `.agents/` project memory, or onboard an existing repository into `docs`.
- **Exclusions**:
  - Do NOT use to resume an already initialized project with an active `.agents/state.md`; use [skill.resume](../resume/SKILL.md) or [skill.context-recovery](../context-recovery/SKILL.md).
  - Do NOT use to install or repair global host harness adapters; use [skill.install-discovery](../install-discovery/SKILL.md).
  - Do NOT use to start feature implementation or run a full product interview; hand off to [skill.grill-me](../grill-me/SKILL.md) or [skill.plan](../plan/SKILL.md) once initialization finishes.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- [core/git-policy.md](../../core/git-policy.md)
- [templates/START-HERE.md](../../templates/START-HERE.md)
- Existing repository root files (`README.md`, `AGENTS.md`, manifest files, and any pre-existing `.agents/` directory)

## Inputs and Permissions

- **Required inputs**: Target workspace root path and user intent (new project vs. existing codebase onboarding).
- **Host permissions needed**: `workspace-write` (to scaffold minimal `.agents/` files) and `local-git` (read-only status/branch inspection; `git init` only if user confirms). Markdown instructions never grant host permissions.

## Ordered Procedure and Decision Points

1. **Inspect workspace roots first**: Detect whether the directory is empty (new project) or contains an existing codebase, Git repository, package manifests, CI definitions, or prior agent instructions (`AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.agents/`).
2. **Check library pin and compatibility**: Inspect whether the project already pins a `docs` version in `.agents/state.md` and note update/check behavior per [maintenance/update-procedure.md](../../maintenance/update-procedure.md).
3. **Reconcile pre-existing context without clobbering**:
   - Never overwrite existing user files or custom `.agents/decisions/overrides.md`.
   - If existing project instructions contradict a shared default, record the conflict for user review instead of silently discarding local rules.
4. **Scaffold minimal `.agents/` structure**:
   - Create `.agents/START-HERE.md` from [templates/START-HERE.md](../../templates/START-HERE.md).
   - Create `.agents/state.md` recording detected workspace type, active Git branch/HEAD (or `no-git`), pinned `docs` version, and next recommended workflow (`workflow.new-project` or `workflow.existing-project`).
   - Create empty index placeholders only for `.agents/decisions/index.md` and `.agents/decisions/overrides.md` if absent. Avoid creating unused empty directories.
5. **Confirm Git baseline**: Report current branch, remote presence (redacting any URL credentials), and dirty files. Do not create remotes, push branches, or commit without explicit authorization if local policy restricts it.
6. **Route to next step**: Recommend [skill.grill-me](../grill-me/SKILL.md) for new/ambiguous projects or [skill.context-recovery](../context-recovery/SKILL.md) + [skill.scope-filter](../scope-filter/SKILL.md) for existing repositories.

## Fallback When Tools Are Unavailable

- **No Git CLI available**: Inspect visible files directly, record `git_status: unavailable` in `.agents/state.md`, and skip branch/revision queries honestly.
- **Read-only workspace**: Present the exact minimal `.agents/START-HERE.md` and `.agents/state.md` contents in the reply for manual creation rather than claiming initialization completed on disk.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Existing or newly created `.agents/START-HERE.md` and `.agents/state.md` verified on disk, accurate summary of discovered stack/Git state, zero overwritten user rules, and explicit next-step recommendation.
- **Failure / stagnation behavior**: If conflicting root instructions or missing write permissions block initialization, report the exact path and blocker without partial destructive writes. Escalate after 3 stagnant attempts.

## Local State Updates

- Creates or reconciles `.agents/START-HERE.md`, `.agents/state.md`, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md`.
- Never stores personal profile data or credentials inside `.agents/`.

## Related Knowledge and Sources

- Policies: [core/memory-policy.md](../../core/memory-policy.md), [core/git-policy.md](../../core/git-policy.md)
- Workflows: [workflows/new-project.md](../../workflows/new-project.md), [workflows/existing-project.md](../../workflows/existing-project.md)
- Provenance: `phase-0-spec` (`SKILLS-INVENTORY.md`, `MEMORY-POLICY.md`, `PROJECT-CONSTITUTION.md`).
