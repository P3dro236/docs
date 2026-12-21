---
id: adapter.generic
title: Generic Markdown Harness Adapter
kind: adapter
status: active
version: 0.1.0
host: generic
verification_status: verified
depends_on:
  - area.adapters
related:
  - area.core
  - area.commands
  - area.scripts
---

# Generic Markdown Harness Adapter

Portable, zero-dependency adapter for any AI coding assistant, chat harness, or Markdown-only workflow.

## Host Metadata

| Property | Value |
|---|---|
| Host | Generic Markdown Harness (any LLM or IDE assistant) |
| Supported versions | Universal (requires only reading local Markdown files) |
| Default managed entry file | `AGENTS.md` (project scope) |
| Scope | Project (`AGENTS.md`, `.agents/`) |
| Verification status | `verified` (pure Markdown contract verified in Phase 1; requires no host binary) |
| Last verified | Phase 1 build (`0.1.0`) |

## Discovery Paths

- **Project scope**:
  - `AGENTS.md` at repository root (thin managed pointer to `docs`).
  - `.agents/` for project-local overrides, state, plans, checkpoints, and audit evidence.
- **Direct prompt fallback**:
  - If the host does not auto-read `AGENTS.md`, point the session directly at `<DOCS_ROOT>/prompts/INSTALL-HARNESS.md` or `<DOCS_ROOT>/AGENTS.md`.

## Managed-Block Entry Template

Use [AGENTS.md.tmpl](AGENTS.md.tmpl) or run:

```bash
python scripts/install.py --root <DOCS_ROOT> --target <PROJECT_ROOT> --adapter generic --dry-run
```

Managed delimiters:

- Start: `<!-- docs:managed:start -->`
- End: `<!-- docs:managed:end -->`

## Command and Plain-Language Mapping

- Assumes **no** custom slash-command support.
- Every command in `commands/` is invoked in ordinary language:
  - Initialization: `"Run the docs project initialization workflow"` (aliases `/init-project`, `/initi-project`).
  - Discovery interview: `"Run the docs grill-me interview workflow"`.
  - Planning: `"Run the docs planning workflow"`.
  - Audit / diagnostics: `"Run the docs environment check"` or `"Run the docs help guide"`.

## Capabilities and Limits

- **Available tools**: Assumes minimal file read/write capability; Python, Git, MCP servers, and browser tools are all optional.
- **Delegation and parallelism**: Defaults to single-session execution. Never claim independent review in a single session; explicitly instruct the user to open a separate review session when independence is required.
- **Hooks**: None assumed; session-start pin and update checks are stated in the managed entry block, and enforcement depends on the harness/user.
- **Isolation**: Keep `.agents/` local project state clean and never commit secrets or personal preferences.

## Manual Markdown Fallback

Because this adapter is itself the pure Markdown fallback:

1. Back up any existing `AGENTS.md` outside the target repository.
2. Copy the managed block from [AGENTS.md.tmpl](AGENTS.md.tmpl) into `AGENTS.md` and replace `<DOCS_ROOT>`.
3. Keep all existing user instructions untouched outside the managed delimiters.
4. Start a session and say `"Run the docs help guide"` to confirm the harness reads `AGENTS.md` and `core/routing.md`.

## Rollback

- Restore the external backup of `AGENTS.md`, or delete only the block between `<!-- docs:managed:start -->` and `<!-- docs:managed:end -->` inclusive.
