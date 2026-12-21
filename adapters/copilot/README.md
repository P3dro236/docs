---
id: adapter.copilot
title: GitHub Copilot Adapter
kind: adapter
status: active
version: 0.1.0
host: copilot
verification_status: unverified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# GitHub Copilot Adapter

Adapter specification for GitHub Copilot (VS Code, IDE chat, and coding agent).

## Host Metadata

| Property | Value |
|---|---|
| Host | GitHub Copilot |
| Supported versions | Unverified locally; targets Copilot instruction files `.github/copilot-instructions.md` and `.github/instructions/*.instructions.md` |
| Default managed entry file | `.github/copilot-instructions.md` (project scope) |
| Scope | Project (`.github/copilot-instructions.md`, `.github/instructions/`, `.github/prompts/`) |
| Verification status | `unverified` (VS Code present, Copilot extension/runtime not live-tested in Phase 1) |
| Last verified | Not live-verified (`0.1.0` baseline) |

## Discovery Paths

Confirm against current official GitHub Copilot documentation during installation:

- **Project scope**:
  - `.github/copilot-instructions.md` for repository-wide custom instructions.
  - `.github/instructions/*.instructions.md` for path-scoped instructions.
  - `.github/prompts/*.prompt.md` for optional reusable prompt files.
- **User scope**:
  - IDE/user profile settings (kept outside shared repositories).

## Managed-Block Entry Template

Use [copilot-instructions.md.tmpl](copilot-instructions.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter copilot --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

## Command and Plain-Language Mapping

- Copilot chat uses built-in slash commands (`/explain`, `/fix`, `/tests`, etc.) that can collide with `docs` command names.
- Prefer plain-language triggers (`"Run the docs project initialization workflow"`, `"Run the docs review workflow"`) or dedicated `.github/prompts/` files named with a `docs-` prefix or `/init-project` (alias `/initi-project`).

## Capabilities and Limits

- **Available tools**: Workspace read/edit, optional terminal/MCP tools depending on IDE and Copilot mode.
- **Delegation and parallelism**: Multi-agent review requires separate sessions or external review workflows; single-session Copilot chat must not claim independent review.
- **Hooks**: No local shell hook runs automatically on chat start; rely on the managed bootstrap guidance and report harness limits honestly.
- **Isolation**: Keep personal tokens and GitHub authentication outside repository files; never install paid integrations automatically.

## Manual Markdown Fallback

If Python is unavailable:

1. Back up `.github/copilot-instructions.md` (if present) outside the target repository.
2. Paste [copilot-instructions.md.tmpl](copilot-instructions.md.tmpl) into `.github/copilot-instructions.md`, replacing `<DOCS_ROOT>`.
3. Verify routing by asking Copilot Chat: `"Run the docs help guide"`.

## Rollback

- Restore the backup reported by `scripts/install.py`, or remove only the `<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->` block from `.github/copilot-instructions.md`.
