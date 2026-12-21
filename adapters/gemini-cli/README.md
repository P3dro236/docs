---
id: adapter.gemini-cli
title: Gemini CLI Adapter
kind: adapter
status: active
version: 0.1.0
host: gemini-cli
verification_status: unverified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# Gemini CLI Adapter

Adapter specification for Google Gemini CLI (`gemini`).

## Host Metadata

| Property | Value |
|---|---|
| Host | Gemini CLI |
| Supported versions | Unverified locally; targets Gemini CLI releases reading `GEMINI.md` and `.gemini/` |
| Default managed entry file | `GEMINI.md` (project scope) |
| Scope | Project (`GEMINI.md`, `.gemini/commands/`) and User (`~/.gemini/GEMINI.md`) |
| Verification status | `unverified` (not installed on verification machine in Phase 1) |
| Last verified | Not live-verified (`0.1.0` baseline) |

## Discovery Paths

Confirm against current official Gemini CLI documentation during installation:

- **Project scope**:
  - `GEMINI.md` at repository root (thin managed pointer to `docs`).
  - `.gemini/commands/` for optional custom command definitions.
- **User scope**:
  - `~/.gemini/GEMINI.md` (personal scope; keep personal preferences outside shared clones).

## Managed-Block Entry Template

Use [GEMINI.md.tmpl](GEMINI.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter gemini-cli --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

## Command and Plain-Language Mapping

- Gemini CLI supports custom commands via `.gemini/commands/`, and plain-language triggers always work.
- If `/init` is reserved or ambiguous, use `/init-project` (alias `/initi-project`) or plain text: `"Run the docs project initialization workflow"`.

## Capabilities and Limits

- **Available tools**: File operations, shell execution, search, optional MCP servers.
- **Delegation and parallelism**: Primarily single-session unless multi-agent extensions are enabled; never claim independent review inside a single session.
- **Hooks**: Rely on the bootstrap instruction in `GEMINI.md` when native session-start hooks are unavailable, and report that enforcement depends on the harness.
- **Isolation**: Respect workspace sandboxing and never install paid services or external MCP tools automatically.

## Manual Markdown Fallback

If Python is unavailable:

1. Back up `GEMINI.md` outside the target repository.
2. Paste [GEMINI.md.tmpl](GEMINI.md.tmpl) into `GEMINI.md`, replacing `<DOCS_ROOT>`.
3. Verify routing with `"Run the docs help guide"`.

## Rollback

- Restore the backup reported by `scripts/install.py`, or remove only the delimited managed block from `GEMINI.md`.
