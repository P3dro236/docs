---
id: area.prompts
title: Harness Prompts Area
kind: area
status: active
version: 0.1.0
aliases: [prompts, harness-prompts]
tags: [area, prompts, installation, recovery, handoff]
depends_on: []
related: [prompt.install-harness, prompt.recovery, area.adapters, area.scripts]
updated: 2026-12-21
---

# Harness Prompts

`prompts/` contains standalone operational prompts that users can paste directly into any AI coding harness to install the `docs` library on a machine or recover an in-progress session cleanly.

## Available Prompts

| Prompt | Canonical ID | When to Use |
|---|---|---|
| [INSTALL-HARNESS.md](INSTALL-HARNESS.md) | `prompt.install-harness` | Install or reconnect `docs` in Antigravity, Codex, Claude Code, Gemini CLI, Cursor, Copilot, OpenCode, or a generic Markdown harness |
| [RECOVERY.md](RECOVERY.md) | `prompt.recovery` | Resume work in a fresh session or hand off an active task across agents after reconciling Git state and checkpoints |

## Usage Notes

- Both prompts operate safely without Python, hooks, or slash commands: optional helpers in [scripts/README.md](../scripts/README.md) are used only when present and authorized, with a manual Markdown fallback always documented.
- Prompts never expand host permissions, print credentials, or bypass [core/approvals.md](../core/approvals.md).
