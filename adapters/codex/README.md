---
id: adapter.codex
title: Codex CLI and App Adapter
kind: adapter
status: active
version: 0.1.0
host: codex
verification_status: unverified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# Codex CLI and App Adapter

Adapter specification for OpenAI Codex CLI and Codex App.

## Host Metadata

| Property | Value |
|---|---|
| Host | Codex CLI / Codex App |
| Supported versions | Unverified locally; targets Codex releases reading `AGENTS.md` and `~/.codex/` |
| Default managed entry file | `AGENTS.md` (project scope) |
| Scope | Project (`AGENTS.md`, `AGENTS.override.md`) and User (`~/.codex/AGENTS.md`) |
| Verification status | `unverified` (CLI binary detected on PATH; live interactive runtime session not verified in Phase 1) |
| Last verified | Not live-verified (`0.1.0` baseline) |

## Discovery Paths

Confirm against current official Codex documentation before relying on user-scope paths:

- **Project scope**:
  - `AGENTS.md` at repository root (or nested directories for scoped overrides).
  - `AGENTS.override.md` when local overrides are needed without editing shared instructions.
- **User scope**:
  - `~/.codex/AGENTS.md` for global personal instructions (keep personal settings out of shared repos).

## Managed-Block Entry Template

Use [AGENTS.md.tmpl](AGENTS.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter codex --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

## Command and Plain-Language Mapping

- Do not assume custom slash commands are uniformly supported across Codex CLI and App versions.
- Prefer `/init-project` (alias `/initi-project`) if custom prompts are configured, and always support plain text: `"Run the docs project initialization workflow"`.
- All other commands in `commands/` map cleanly to plain-English requests referencing the skill name and purpose.

## Capabilities and Limits

- **Available tools**: Shell execution, patch/file editing, optional MCP servers depending on user config.
- **Delegation and parallelism**: Multi-agent or background task execution depends on client version and workspace sandbox configuration; if unavailable, run sequentially and never claim independent review from a single session.
- **Hooks**: If session-start hooks are unavailable, rely on the managed bootstrap instruction in `AGENTS.md` and report that enforcement is harness-dependent.
- **Isolation**: Sandbox network/filesystem policies vary by CLI flags (`read-only`, `workspace-write`, etc.); keep `docs` helpers runnable offline with Python stdlib only.

## Manual Markdown Fallback

If Python is unavailable:

1. Back up `AGENTS.md` outside the target repository.
2. Append or replace the delimited block from [AGENTS.md.tmpl](AGENTS.md.tmpl) in `AGENTS.md`, substituting `<DOCS_ROOT>`.
3. Verify routing by asking the agent: `"Run the docs help guide"`.

## Rollback

- Restore the backup file reported by `scripts/install.py`, or remove only the `<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->` block from `AGENTS.md`.
