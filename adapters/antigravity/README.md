---
id: adapter.antigravity
title: Antigravity IDE and CLI Adapter
kind: adapter
status: active
version: 0.1.0
host: antigravity
verification_status: verified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# Antigravity IDE and CLI Adapter

Adapter specification for Google Antigravity IDE/App and `agy` CLI.

## Host Metadata

| Property | Value |
|---|---|
| Host | Antigravity IDE / App and `agy` CLI |
| Supported versions | Antigravity current releases supporting workspace `AGENTS.md`, `.agents/`, and `~/.gemini/` skills |
| Default managed entry file | `AGENTS.md` (project scope) |
| Scope | Project (`AGENTS.md`, `.agents/`) and User (`~/.gemini/GEMINI.md`, `~/.gemini/config/skills/`) |
| Verification status | `verified` (IDE/agent runtime verified in active session; `agy` CLI binary check was sandbox-restricted) |
| Last verified | Phase 1 build (`0.1.0`) |

## Discovery Paths

- **Project scope (preferred for shared repositories)**:
  - `AGENTS.md` at the workspace root (thin managed pointer to `docs`).
  - `.agents/` for project-local overrides, state, plans, checkpoints, and audit evidence.
- **User scope (personal preferences only; never commit to shared clones)**:
  - `~/.gemini/GEMINI.md` for global user rules.
  - `~/.gemini/config/skills/` or `~/.gemini/skills/` for user-installed skills.

## Managed-Block Entry Template

Use [entry.md.tmpl](entry.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter antigravity --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

The installer embeds source revision (`VERSION`) and managed content SHA-256 directly inside the block to guarantee idempotency and traceability.

## Command and Plain-Language Mapping

- Antigravity supports custom skills and slash-style invocations, plus natural-language routing.
- If `/init` conflicts with host behavior, use `/init-project`, alias `/initi-project`, or plain text: `"Run the docs project initialization workflow"`.
- Any command in `commands/` can be invoked in plain language (e.g., `"Run the docs architecture selection workflow"`).

## Capabilities and Limits

- **Available tools**: File read/write/edit, sandboxed terminal commands, web search, optional MCP servers.
- **Delegation and parallelism**: Native subagents and swarm workers with isolated or shared workspaces. Separate author and independent reviewer/verifier roles are supported.
- **Hooks**: Session-start update checks should be triggered from the bootstrap rule when native hooks are not configured; report clearly that enforcement depends on the harness.
- **Isolation**: Respects sandbox boundaries by default; never request elevated permissions merely to read reference docs.
- **Capability limits**: `agy` CLI binary invocation may be restricted inside sandboxed shells; fall back to IDE/agent tooling or pure Markdown reading.

## Manual Markdown Fallback

If Python is unavailable or blocked:

1. Copy the existing `AGENTS.md` (if present) to a backup location outside the repository.
2. Paste the contents of [entry.md.tmpl](entry.md.tmpl) into `AGENTS.md`, replacing `<DOCS_ROOT>` with your local `docs` clone path.
3. Preserve all existing instructions outside the managed delimiters.
4. Run `"Run the docs help guide"` and `"Run the docs environment check"` to verify routing.

## Rollback

- If `scripts/install.py` modified `AGENTS.md`, restore the timestamped backup file reported by the installer (stored outside the target repository).
- If installed manually, delete only the block between `<!-- docs:managed:start -->` and `<!-- docs:managed:end -->` inclusive.
