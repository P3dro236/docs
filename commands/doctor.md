---
id: command.doctor
title: "Command: /doctor"
kind: command
status: active
version: 0.1.0
owner: role.maintainer
target_skill: skill.doctor
aliases:
  - "/doctor"
depends_on:
  - area.core
  - role.maintainer
related:
  - skill.doctor
  - skill.install-discovery
  - workflow.installation
  - workflow.maintenance
tags:
  - diagnostics
  - doctor
  - health-check
---

# /doctor

## Command & Aliases

- **Canonical Command**: `/doctor`
- **Aliases**: None
- **Plain-English Invocation**: "Run docs health diagnostics", "Check adapters, registry, and bindings", or "Verify installation integrity without printing secrets."

## Primary Owner & Target Skill

- **Primary Owner**: [Maintainer](../agents/maintainer.md) (`role.maintainer`)
- **Target Skill**: `skill.doctor`

## Preconditions & Scope Filter

- **Preconditions**: Read access to the `docs` library root and (optionally) the active project workspace.
- **Scope Filter**: Strictly read-only diagnostic command. Distinguish `ok`, `unavailable` (optional tool/host missing), and `failed` (broken contract, dangling link, or invalid binding). NEVER print environment secrets, tokens, keys, or private credentials.

## Execution Steps

1. Announce `skill.doctor` and inspect the `docs` library root, `VERSION`, `registry/` indices, `adapters/`, and local workspace bindings (`.agents/START-HERE.md`, managed adapter blocks).
2. Check available local runtimes/tools (Python 3, Git, detected host harnesses) read-only, clearly separating optional missing tools (`unavailable`) from broken required assets (`failed`).
3. If Python is available, run `scripts/doctor.py` and `scripts/validate.py` against the explicit library root; otherwise perform the equivalent manual Markdown inspection across required directories, frontmatter keys, relative links, and managed blocks.
4. Check for duplicate managed blocks in host adapter files, missing registry entries, broken relative links, dependency cycles, or leaked local paths/secrets.
5. Output a concise, sanitized diagnostic summary with concrete remediation steps for every `failed` item and honest notes for every `unavailable` capability.

## Approval Gates

- Invoking `/doctor` **never grants host permissions**, modifies repository files, or installs missing runtimes automatically.

## Exit Evidence

- **Diagnostics Without Secrets**: Structured health report classifying adapters, registry, bindings, validation checks, and optional tools as `ok`, `unavailable`, or `failed`, with exact offending file/field references and zero leaked secrets.

## Fallback Behavior

- **Python Unavailable**: Run the manual Markdown diagnostic checklist (verifying core entrypoints, adapter managed blocks, and local `.agents/` files) and explicitly report Python helpers as `unavailable`, not `failed`.
- **Unverified Host Adapter**: Report hosts that cannot be tested on the local machine honestly as `unverified` rather than claiming verified compatibility.
