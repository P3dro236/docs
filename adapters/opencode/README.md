---
id: adapter.opencode
title: OpenCode Adapter
kind: adapter
status: active
version: 0.1.0
host: opencode
verification_status: unverified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# OpenCode Adapter

Adapter specification for OpenCode CLI and editor clients.

## Host Metadata

| Property | Value |
|---|---|
| Host | OpenCode |
| Supported versions | Unverified locally; targets OpenCode releases reading `AGENTS.md` and `.opencode/` |
| Default managed entry file | `AGENTS.md` (project scope) |
| Scope | Project (`AGENTS.md`, `opencode.json`, `.opencode/commands/`) and User (`~/.config/opencode/`) |
| Verification status | `unverified` (CLI binary detected on PATH; live interactive runtime session not verified in Phase 1) |
| Last verified | Not live-verified (`0.1.0` baseline) |

## Discovery Paths

Confirm against current official OpenCode documentation during installation:

- **Project scope**:
  - `AGENTS.md` at repository root (thin managed pointer to `docs`).
  - `opencode.json` for optional project configuration (preserve existing user settings).
  - `.opencode/commands/` for optional custom command definitions.
- **User scope**:
  - `~/.config/opencode/` for personal configuration and agent profiles (never commit).

## Managed-Block Entry Template

Use [AGENTS.md.tmpl](AGENTS.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter opencode --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

## Command and Plain-Language Mapping

- OpenCode may reserve `/init` for generating `AGENTS.md`; always bind `/init-project` (alias `/initi-project`) or use plain text: `"Run the docs project initialization workflow"`.
- Any command in `commands/` can be invoked in plain language regardless of `.opencode/commands/` configuration.

## Capabilities and Limits

- **Available tools**: File editing, shell commands, search, optional MCP servers configured in `opencode.json`.
- **Delegation and parallelism**: Supports configurable agent profiles/subagents where enabled; if running in a single agent session, report that independent review requires a separate reviewer session.
- **Hooks**: Rely on the bootstrap instruction in `AGENTS.md` when automatic session-start hooks are not configured.
- **Isolation**: Do not modify provider credentials or API keys in `~/.config/opencode/` or `opencode.json`.

## Manual Markdown Fallback

If Python is unavailable:

1. Back up `AGENTS.md` outside the target repository.
2. Paste [AGENTS.md.tmpl](AGENTS.md.tmpl) into `AGENTS.md`, replacing `<DOCS_ROOT>`.
3. Verify routing by running `"Run the docs help guide"`.

## Rollback

- Restore the backup reported by `scripts/install.py`, or remove only the `<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->` block from `AGENTS.md`.
