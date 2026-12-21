---
id: area.adapters
title: Host Adapters and Capability Map
kind: area
status: active
version: 0.1.0
depends_on: []
related:
  - area.core
  - area.commands
  - area.scripts
  - area.integrations
  - area.prompts
---

# Host Adapters and Capability Map

This directory defines verified host-specific entry points, capability limits, managed-block conventions, and manual Markdown fallbacks for the `docs` library.

The library uses **one canonical Markdown source of truth**. Adapters render only thin pointers or clearly delimited managed blocks so existing user instructions and local project overrides survive installation and updates.

## Capability Matrix

| Host | Adapter Doc | Discovery Mechanism (Project / User) | Native Slash Commands | Subagents / Parallelism | Default Managed Entry File | Fallback Mode | Verification Status |
|---|---|---|---|---|---|---|---|
| Antigravity | [antigravity](antigravity/README.md) | `AGENTS.md`, `.agents/`, `.gemini/` / `~/.gemini/` | Partial (custom skills & workflows; use `/init-project` if `/init` reserved) | Native subagents and swarm orchestration | `AGENTS.md` | Plain-language trigger + `core/routing.md` | `verified` (IDE/agent runtime; CLI sandbox-restricted) |
| Codex | [codex](codex/README.md) | `AGENTS.md`, `AGENTS.override.md` / `~/.codex/AGENTS.md` | Host-defined; plain-language always supported | Multi-agent / task delegation when enabled | `AGENTS.md` | Plain-language trigger + `core/routing.md` | `unverified` (binary detected locally; live runtime not tested) |
| Claude Code | [claude-code](claude-code/README.md) | `CLAUDE.md`, `.claude/commands/`, `.claude/skills/` / `~/.claude/` | Custom slash commands via `.claude/commands/` (`/init` is built-in -> use `/init-project`) | Subagent delegation via Task tool | `CLAUDE.md` | Plain-language trigger + `core/routing.md` | `unverified` (binary detected locally; live runtime not tested) |
| Gemini CLI | [gemini-cli](gemini-cli/README.md) | `GEMINI.md`, `.gemini/` / `~/.gemini/GEMINI.md` | Custom commands in `.gemini/commands/` | Limited / single-session default | `GEMINI.md` | Plain-language trigger + `core/routing.md` | `unverified` (not installed locally) |
| Cursor | [cursor](cursor/README.md) | `.cursor/rules/*.mdc`, `AGENTS.md` / user rules | Host-dependent; plain-language supported | Background / composer agents (plan-dependent) | `.cursor/rules/docs.mdc` | `AGENTS.md` + plain-language trigger | `unverified` (not installed locally) |
| GitHub Copilot | [copilot](copilot/README.md) | `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md` | Chat prompt files / slash prompts (host-dependent) | Coding agent / workspace tasks (plan-dependent) | `.github/copilot-instructions.md` | Plain-language trigger + `core/routing.md` | `unverified` (host extension not live-tested) |
| OpenCode | [opencode](opencode/README.md) | `AGENTS.md`, `opencode.json`, `.opencode/` / `~/.config/opencode/` | Custom commands in `.opencode/commands/` (`/init` may be reserved -> use `/init-project`) | Configurable agent profiles | `AGENTS.md` | Plain-language trigger + `core/routing.md` | `unverified` (binary detected locally; live runtime not tested) |
| Generic Markdown | [generic](generic/README.md) | `AGENTS.md` or explicit prompt reference | None required (plain-language invocation) | Single-session fallback (never claims independent review) | `AGENTS.md` | Direct Markdown reading (`AGENTS.md` -> `core/routing.md`) | `verified` (pure Markdown specification) |

## Verification Status Policy

- `verified`: Discovery paths, managed-block format, and fallback behavior were verified directly against the active runtime or pure Markdown contract during Phase 1.
- `unverified`: The host was either not installed on the verification machine or could not be executed in a live interactive test session. Do not treat `unverified` discovery paths as guaranteed without confirming against current official host documentation during installation.

## Managed-Block Protocol

Every automated or manual adapter insertion MUST be wrapped in exact delimiters:

```markdown
<!-- docs:managed:start -->
<!-- docs:adapter: <host> | docs:source-version: <version> | docs:content-sha256: <sha256> -->
...thin entry pointer to the docs library...
<!-- docs:managed:end -->
```

Rules:

1. **Preserve user content**: Never overwrite text outside `<!-- docs:managed:start -->` and `<!-- docs:managed:end -->`.
2. **Idempotency**: Running installation twice with identical inputs MUST produce zero diff and zero duplicate managed blocks.
3. **Revision and hash tracking**: Record the library version (`VERSION`) and SHA-256 of the managed block body so drift and updates can be audited deterministically.
4. **Atomic updates and backups**: When using `scripts/install.py`, back up affected files outside the target repository before writing atomically and report exact rollback commands.
5. **Thin entries only**: Never copy full skills, knowledge articles, or registry bodies into always-loaded host instruction files.

## Command and Alias Rules

- Every command in `commands/` maps 1:1 to a canonical skill and plain-language phrase.
- If a host reserves `/init` for its own built-in behavior, bind `/init-project` (and keep alias `/initi-project`) or instruct the user to say: `"Run the docs project initialization workflow"`.
- If a host does not support custom slash commands, invoke any workflow in ordinary language (for example, `"Run the docs audit workflow"`).
- Explicit commands never bypass approval gates, release gates, or permission boundaries.

## Manual Markdown Fallback

Python is strictly optional. If `scripts/install.py` is unavailable:

1. Back up the existing host instruction file outside the target repository.
2. Open the matching host template in `adapters/<host>/` and copy the managed block.
3. Paste the block at the end of the target entry file (or replace an existing `<!-- docs:managed:start -->` ... `<!-- docs:managed:end -->` block).
4. Replace `<DOCS_ROOT>` with the path to your local `docs` clone.
5. Verify discovery with `/help` and `/doctor` (or plain language: `"Run the docs help guide"` and `"Run the docs environment check"`).
