---
id: command.help
title: "Command: /help"
kind: command
status: active
version: 0.1.0
owner: role.maintainer
target_skill: skill.help
aliases:
  - "/help"
depends_on:
  - area.core
  - role.maintainer
related:
  - skill.help
  - area.commands
  - workflow.installation
tags:
  - help
  - discovery
  - commands
  - guide
---

# /help

## Command & Aliases

- **Canonical Command**: `/help`
- **Aliases**: None
- **Plain-English Invocation**: "Show available docs commands and aliases", "How do I invoke docs commands in this host?", or "List supported workflows and entry points."

## Primary Owner & Target Skill

- **Primary Owner**: [Maintainer](../agents/maintainer.md) (`role.maintainer`)
- **Target Skill**: `skill.help`

## Preconditions & Scope Filter

- **Preconditions**: Read access to `commands/README.md` (and `registry/` / `adapters/` when present).
- **Scope Filter**: Strictly read-only informational command. Adapt invocation examples to the active host harness (native slash commands if supported, plain-English action phrases if not).

## Execution Steps

1. Announce `skill.help` and identify the active host harness capabilities (whether native slash commands, subagents, or hooks are supported, or if operating in plain-Markdown mode).
2. Read the canonical command registry ([Command Registry](./README.md)) and alias mappings (including `/init-project` and `/initi-project` -> `/init`).
3. Present a clear, grouped guide covering:
   - Setup & Continuity (`/init`, `/status`, `/checkpoint`, `/resume`, `/handoff`, `/doctor`, `/update`)
   - Discovery, Planning & Design (`/grill-me`, `/architect`, `/plan`, `/design`, `/prototype`)
   - Delivery & Maintenance (`/implement`, `/feature`, `/fix`, `/debug`, `/refactor`, `/docs`, `/learn`, `/improve`)
   - Verification & Release (`/test`, `/review`, `/audit`, `/security`, `/unslop`, `/polish`, `/release`)
4. Remind the user in one line that commands select procedures without granting host permissions or bypassing approval gates.
5. If a specific command or topic was requested (e.g., `/help security`), display its exact owner, preconditions, approval gates, and exit evidence.

## Approval Gates

- Invoking `/help` **never grants host permissions** or modifies workspace files.

## Exit Evidence

- **Host-Specific Invocation Guide**: Accurate list of supported commands, canonical aliases, plain-English equivalents for the active harness, and pointer to the matching command spec or workflow.

## Fallback Behavior

- **Unknown Command or Typo**: Check alias mappings first, suggest the closest canonical commands from [Command Registry](./README.md), and never fabricate unsupported commands.
- **Unknown Host Harness**: Default to portable plain-English invocation instructions using the generic Markdown adapter.
