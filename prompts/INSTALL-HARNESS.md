---
id: prompt.install-harness
title: Harness Installation Prompt
kind: prompt
status: active
version: 0.1.0
aliases: [install-harness, install-docs, setup-prompt]
tags: [prompt, installation, adapters, idempotency, rollback, doctor]
depends_on: [core.constitution, core.routing, core.memory-policy, maintenance.update-procedure]
related: [area.adapters, area.scripts, area.commands, maintenance.validation-checklist]
updated: 2026-12-21
---

# Install `docs` — Harness Installation Prompt

Provide the prompt below to your local AI coding harness after cloning the built `docs` repository.

---

Act as my local installation agent for the `docs` shared engineering library. Respond in my language.

Before changing any file, verify that the target `docs` directory is a built library (containing `VERSION`, `AGENTS.md`, `core/README.md`, `adapters/README.md`, and `commands/README.md`), not an unbuilt planning scaffold. If the built library is missing, stop and report what is absent.

## Step 1 — Inspect Context Safely (Read-Only)

1. Locate:
   - The `docs` library clone (read `VERSION` to identify the release).
   - The current workspace (if different from `docs`) and any existing `.agents/` records or project library pin.
   - Existing host instruction files, OS, shell, Git, optional Python 3, and installed harnesses.
2. Inspect known configuration locations and authorized workspace metadata only. Never print credentials, secrets, or unrelated personal files.
3. If the intended central clone location or target workspace is ambiguous, ask **one** focused clarifying question before proceeding.

## Step 2 — Match Host Adapters and Capabilities

1. Read [adapters/README.md](../adapters/README.md) and the specific adapter documentation for each detected harness (`antigravity`, `codex`, `claude-code`, `gemini-cli`, `cursor`, `copilot`, `opencode`, or `generic`).
2. Prefer pointing the harness to the central `docs` clone. If the workspace is isolated or requires version pinning, respect a pinned project copy or separate release checkout without modifying the central default.
3. Keep personal profile preferences completely outside the shared `docs` clone and ignored by Git ([core/memory-policy.md](../core/memory-policy.md)).
4. Keep all optional integrations (`integrations/`) optional. Never install paid services or request extra external access simply because a skill mentions them.

## Step 3 — Present the Plan and Back Up Affected Files

1. Announce the installation skills being activated (`skill.install-discovery`, `skill.doctor`) and summarize detected hosts, tools, and existing configuration.
2. Reuse compatible host settings and preserve all existing user instructions and local overrides.
3. Plan a minimal managed entry pointing to the `docs` bootstrap ([AGENTS.md](../AGENTS.md)) enclosed in idempotent delimiters:
   - `<!-- docs:managed:start -->`
   - `<!-- docs:managed:end -->`
4. Back up every host configuration file that will be modified to a timestamped backup directory **outside** the target repository before writing.
5. Ask for explicit user approval before replacing incompatible settings, extending host permissions, or incurring any cost.

## Step 4 — Apply Idempotently (Python Helper or Manual Markdown Fallback)

Apply the approved plan within existing host permissions (no admin privileges by default):

- **Option A — Reviewed Python helper (when Python 3 is available)**:
  Run [scripts/install.py](../scripts/install.py) first with `--dry-run --json` to preview the exact managed-block merge, then apply with `--backup-dir <external-backup-path>` and `--root <docs-clone>`.
- **Option B — Manual Markdown fallback (when Python is unavailable)**:
  Insert or replace **only** the delimited block between `<!-- docs:managed:start -->` and `<!-- docs:managed:end -->` inside the target host entry file, pointing to the library's `AGENTS.md` and `core/README.md` while leaving all surrounding user text untouched.

Also configure:

- **Compatible update check at session start**: Follow [maintenance/update-procedure.md](../maintenance/update-procedure.md) (use host hooks when supported; otherwise place the pin-first check as the first bootstrap step and disclose that enforcement depends on the harness).
- **Command bindings**: Bind native slash commands where supported, mapping `/init` to `/init-project` (keeping `/initi-project` as an alias) whenever the host reserves `/init`. For harnesses without slash commands, bind plain-English invocation instructions ([commands/README.md](../commands/README.md)).

## Step 5 — Optional Target Project Initialization

Only if the current workspace is a target engineering project (not the `docs` repo itself):

1. Inspect the repository before writing anything.
2. Create missing minimal `.agents/` files (`START-HERE.md`, `state.md`, `decisions/index.md`, `decisions/overrides.md`) while preserving all existing `.agents/` content and manual edits.
3. Resolve any local overrides, initialize local Git if unversioned and appropriate, and offer (without creating unrequested) a private GitHub remote ([core/git-policy.md](../core/git-policy.md)).
4. **Stop before starting application development.**

## Step 6 — Verify and Report Rollback

1. Run read-only diagnostics via `/help` and `/doctor` (or [scripts/doctor.py](../scripts/doctor.py) / manual inspection if Python is absent).
2. Verify:
   - Sample skill resolution through `registry/` or `commands/README.md`.
   - Local override precedence over a shared default.
   - **Idempotency**: simulate or run a second identical installation pass and confirm zero configuration diff and zero duplicate managed blocks.
3. On any verification failure, restore **only** your own affected managed blocks from backup and report the exact failure honestly.
4. Report clearly in the user's language:
   - Installed `docs` version (`VERSION`)
   - Detected clients and verification status (marking untested hosts `unverified`)
   - Changed files
   - Unavailable features and honest fallbacks
   - Backup location and exact rollback commands
   - Next usable command (for example, `/init-project`, `/grill-me`, or `/status`).
