---
id: adapter.claude-code
title: Claude Code Adapter
kind: adapter
status: active
version: 0.1.0
host: claude-code
verification_status: unverified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# Claude Code Adapter

Adapter specification for Anthropic Claude Code CLI and editor integrations.

## Host Metadata

| Property | Value |
|---|---|
| Host | Claude Code |
| Supported versions | Unverified locally; targets Claude Code releases reading `CLAUDE.md` and `.claude/` |
| Default managed entry file | `CLAUDE.md` (project scope) |
| Scope | Project (`CLAUDE.md`, `.claude/commands/`, `.claude/skills/`) and User (`~/.claude/CLAUDE.md`) |
| Verification status | `unverified` (CLI binary detected on PATH; live interactive runtime session not verified in Phase 1) |
| Last verified | Not live-verified (`0.1.0` baseline) |

## Discovery Paths

Confirm against current official Claude Code documentation during installation:

- **Project scope**:
  - `CLAUDE.md` at repository root (managed thin entry pointer).
  - `.claude/commands/` for optional project slash command wrappers.
  - `.claude/skills/` for optional skill references.
- **User scope**:
  - `~/.claude/CLAUDE.md` and `~/.claude/commands/` (personal scope; never commit).

## Managed-Block Entry Template

Use [CLAUDE.md.tmpl](CLAUDE.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter claude-code --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

## Command and Plain-Language Mapping

- **Important `/init` conflict**: Claude Code reserves `/init` as a built-in command to generate `CLAUDE.md`. Always bind `/init-project` (and keep alias `/initi-project`) or use plain text: `"Run the docs project initialization workflow"`.
- Other commands in `commands/` may be exposed as thin `.claude/commands/<name>.md` wrappers pointing to the canonical skill, or invoked in plain language.

## Capabilities and Limits

- **Available tools**: File editing, shell commands, search, optional MCP servers.
- **Delegation and parallelism**: Supports subagents where enabled; assign separate reviewer/verifier agents rather than self-reviewing.
- **Hooks**: Supports project/user hooks in `.claude/settings.json`; never overwrite existing hook configs without explicit user approval and backup.
- **Isolation**: Respect existing permission allowlists; never expand tool permissions automatically during docs installation.

## Manual Markdown Fallback

If Python is unavailable:

1. Back up `CLAUDE.md` outside the target repository.
2. Paste [CLAUDE.md.tmpl](CLAUDE.md.tmpl) into `CLAUDE.md`, replacing `<DOCS_ROOT>`.
3. Verify with `"Run the docs help guide"` and `"Run the docs environment check"`.

## Rollback

- Restore the backup reported by `scripts/install.py`, or remove only the delimited managed block from `CLAUDE.md`.
