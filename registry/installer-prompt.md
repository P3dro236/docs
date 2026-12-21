---
id: control.installer-prompt
title: Harness-First Installer Control Record
kind: control
status: active
version: 0.1.0
aliases: [installer-control, install-harness-control]
tags: [control, installer, adapters, idempotency, rollback, doctor]
depends_on: [prompt.install-harness, core.routing, core.memory-policy, maintenance.update-procedure]
related: [area.adapters, area.scripts, area.commands, maintenance.validation-checklist]
updated: 2026-12-21
---

# Control: Harness-First Installer (`control.installer-prompt`)

Verifies that installing `docs` on any machine or workspace starts from a portable prompt, preserves existing user instructions via idempotent managed blocks, backs up affected files outside the target repository, supports a zero-Python manual Markdown fallback, and verifies health honestly.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Primary harness installation prompt | [prompts/INSTALL-HARNESS.md](../prompts/INSTALL-HARNESS.md) | Steps 1–6 (inspection, adapter matching, external backup, idempotent apply, optional project init, verification & rollback) |
| Host capability map and managed-block specs | [adapters/README.md](../adapters/README.md) | 8-host matrix, `<!-- docs:managed:start -->` / `<!-- docs:managed:end -->` markers, honest `verified` vs. `unverified` host status |
| Optional deterministic installer helper | [scripts/install.py](../scripts/install.py) | Stdlib Python 3, `--dry-run`, `--backup-dir`, symlink/traversal validation, atomic write, rollback summary |
| Environment and binding diagnostics | [scripts/doctor.py](../scripts/doctor.py) | Read-only check distinguishing `ok`, `unavailable`, and `failed` without printing secrets |
| Command aliases and plain-English fallback | [commands/README.md](../commands/README.md) | `/help`, `/doctor`, `/init-project` & `/initi-project` aliases |

## Verification Criteria

1. **Built-library guard**: The installer rejects unbuilt planning scaffolds and verifies required library files (`VERSION`, `AGENTS.md`, `core/README.md`, `adapters/README.md`, `commands/README.md`) before writing.
2. **Idempotency and preservation**: Running installation twice on a fresh or existing workspace produces zero configuration diff, zero duplicate managed blocks, and preserves all manual user edits outside managed delimiters.
3. **Safe backups and rollback**: Every modified configuration file is backed up outside the target repository prior to writing, with exact rollback commands reported.
4. **Zero-Python fallback**: When Python 3 is unavailable, the manual Markdown managed-block merge produces an equivalent, non-destructive setup.
5. **Honest capability reporting**: `/help` and `/doctor` verify discovery and report untested hosts as `unverified` and absent tools as `unavailable`—never printing credentials or silently expanding permissions.
