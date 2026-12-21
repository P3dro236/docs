---
id: skill.install-discovery
title: Harness Installation Discovery
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-install-discovery, harness-discovery]
tags: [installation, adapters, harnesses, managed-blocks, safety]
depends_on: [core.constitution, core.routing, role.maintainer, prompt.install-harness]
related: [workflow.installation, skill.doctor, skill.update, area.adapters, area.scripts]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Harness Installation Discovery

## Trigger and Exclusions

- **Trigger**: First-time installation of `docs` into a host harness or project workspace (`workflow.installation`), or verifying safe adapter targets before modifying harness instruction files.
- **Exclusions**:
  - Do NOT use to diagnose an already installed broken configuration alone; run [skill.doctor](../doctor/SKILL.md) after discovery or on existing setups.
  - Do NOT overwrite user-authored instruction files outside managed blocks (`<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->`), and NEVER read or modify secret files (`.env`, OAuth tokens, credentials).

## Read Only These Prerequisites

- [prompts/INSTALL-HARNESS.md](../../prompts/INSTALL-HARNESS.md)
- [adapters/README.md](../../adapters/README.md)
- [scripts/README.md](../../scripts/README.md)

## Inputs and Permissions

- **Required inputs**: Target installation scope (single project vs. user-level harness adapter) and preferred host harness(es) if specified.
- **Host permissions needed**: `read-only` during discovery; `workspace-write` (and user confirmation before touching user-level global config files outside the repo) before applying `scripts/install.py`. Markdown never grants host access.

## Ordered Procedure and Decision Points

1. **Detect available harnesses and runtimes**:
   - Check which supported harnesses are present (`antigravity`, `codex`, `claude-code`, `opencode`, `copilot`, `gemini-cli`, `cursor`, or `generic` fallback) and whether Python 3 and Git are available.
   - Mark undetected harnesses honestly as `not-detected` / `unverified` rather than guessing.
2. **Inspect existing target files**:
   - Locate candidate entry files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/docs.mdc`, `.github/copilot-instructions.md`).
   - Check whether each target already exists, contains custom user instructions, contains malformed managed blocks, or is a symlink escaping the allowed root.
3. **Select safe target and mode**:
   - Prefer managed-block insertion preserving 100% of existing surrounding user text.
   - Always preview with `python scripts/install.py --dry-run` (when Python is available) before writing.
   - Verify backup directory path is outside the target repository so no stray backup artifacts pollute Git status.
4. **Apply and verify idempotency**:
   - After user confirmation for the selected scope, run `scripts/install.py` (or perform exact manual managed-block placement per the chosen adapter README).
   - Re-run in dry-run or second pass to prove idempotency (`unchanged`) and immediately hand off to [skill.doctor](../doctor/SKILL.md).

## Fallback When Tools Are Unavailable

- **Python unavailable**: Perform manual discovery by inspecting files directly, follow the target host's `adapters/<host>/README.md` manual managed-block guide, and record that automated `scripts/install.py` checks were unavailable.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Discovery report listing detected harnesses, inspected target files, planned/applied managed-block diffs, external backup location (if any file was updated), idempotency confirmation, and rollback steps.
- **Failure / stagnation behavior**: If malformed managed-block delimiters or unsafe symlinks are detected, halt immediately (`blocked`) without modifying the file and report exact remediation instructions.

## Local State Updates

- Updates target adapter entry file(s) ONLY inside managed blocks after confirmation; optionally records installation status in `.agents/state.md`.

## Related Knowledge and Sources

- Prompt & Adapters: [prompts/INSTALL-HARNESS.md](../../prompts/INSTALL-HARNESS.md), [adapters/README.md](../../adapters/README.md)
- Workflow: [workflows/installation.md](../../workflows/installation.md)
- Provenance: `phase-0-spec` (`SKILLS-INVENTORY.md`, `INSTALLATION.md`).
