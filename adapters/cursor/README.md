---
id: adapter.cursor
title: Cursor Editor Adapter
kind: adapter
status: active
version: 0.1.0
host: cursor
verification_status: unverified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# Cursor Editor Adapter

Adapter specification for Cursor IDE and Cursor Agent rules.

## Host Metadata

| Property | Value |
|---|---|
| Host | Cursor |
| Supported versions | Unverified locally; targets Cursor releases supporting `.cursor/rules/*.mdc` and `AGENTS.md` |
| Default managed entry file | `.cursor/rules/docs.mdc` (project scope) |
| Scope | Project (`.cursor/rules/*.mdc`, `AGENTS.md`) and User (Cursor User Rules in IDE settings) |
| Verification status | `unverified` (not installed on verification machine in Phase 1) |
| Last verified | Not live-verified (`0.1.0` baseline) |

## Discovery Paths

Confirm against current official Cursor documentation during installation:

- **Project scope**:
  - `.cursor/rules/docs.mdc` (thin rule file with `alwaysApply: true` pointing to `docs`).
  - `AGENTS.md` at repository root as portable cross-tool fallback.
- **User scope**:
  - Cursor IDE User Rules (kept strictly personal, outside version control).

## Managed-Block Entry Template

Use [docs.mdc.tmpl](docs.mdc.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter cursor --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

Note: Keep Cursor `.mdc` frontmatter intact above the managed block when merging into an existing `.cursor/rules/docs.mdc` file.

## Command and Plain-Language Mapping

- Do not assume custom slash commands work identically across Cursor modes (Chat, Composer, Background Agents).
- Always document plain-language equivalents: `"Run the docs project initialization workflow"`, `"Run the docs audit workflow"`, `"Run the docs help guide"`.
- If custom slash prompts are configured, bind `/init-project` and keep alias `/initi-project`.

## Capabilities and Limits

- **Available tools**: Editor file operations, terminal execution, codebase search, optional MCP servers.
- **Delegation and parallelism**: Background/parallel agents depend on plan and configuration; default to honest single-session reporting when independent subagents are unavailable.
- **Hooks**: No universal session-start shell hook is assumed; rely on the always-applied thin rule to check pins and report harness limitations.
- **Isolation**: Avoid syncing personal IDE settings or `.cursor` caches into shared Git repositories.

## Manual Markdown Fallback

If Python is unavailable:

1. Back up `.cursor/rules/docs.mdc` (if present) outside the target repository.
2. Create or update `.cursor/rules/docs.mdc` with the contents of [docs.mdc.tmpl](docs.mdc.tmpl), replacing `<DOCS_ROOT>`.
3. Optionally keep `AGENTS.md` updated using the generic adapter template for cross-client portability.
4. Verify routing by asking Cursor: `"Run the docs help guide"`.

## Rollback

- Restore the backup reported by `scripts/install.py`, or delete `.cursor/rules/docs.mdc` (if newly created) or remove only the `<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->` block.
