---
id: skill.help
title: Host-Specific Command and Routing Guide
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-help, command-help]
tags: [help, commands, routing, aliases, onboarding]
depends_on: [core.routing, core.language, role.maintainer, area.commands]
related: [command.help, area.skills, area.workflows, area.adapters]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Host-Specific Command and Routing Guide

## Trigger and Exclusions

- **Trigger**: Explicit `/help`, user asks what commands/skills/workflows `docs` supports, asks how to invoke a command on their current harness, or asks what aliases exist.
- **Exclusions**:
  - Strictly read-only informational response: NEVER trigger side-effecting commands, mutate files, or dump the entire repository into chat.
  - Keep guidance tailored to the user's question and current host capabilities rather than listing unverified features.

## Read Only These Prerequisites

- [commands/README.md](../../commands/README.md)
- [core/routing.md](../../core/routing.md)
- Relevant `adapters/<host>/README.md` (only if the user asks about a specific host harness)

## Inputs and Permissions

- **Required inputs**: Optional topic/command filter or target host harness name.
- **Host permissions needed**: Strictly `read-only`.

## Ordered Procedure and Decision Points

1. **Detect question scope**:
   - *General overview*: Group the 28 canonical commands concisely by phase (Discovery/Planning, Design, Delivery/Debug/Refactor, Review/Audit/Security/Release, Continuity/Maintenance) with their primary purpose.
   - *Specific command or alias*: Explain exact command, aliases (notably `/init-project` and `/initi-project` -> `/init`), plain-English invocation phrase, primary owner role, target skill, mandatory approval gates, and expected exit evidence.
   - *Host-specific invocation*: Explain whether the user's harness supports native slash commands or uses plain-English equivalents per [core/routing.md](../../core/routing.md) and the matching `adapters/` guide.
2. **State universal safety boundaries briefly**: Remind the user that Markdown commands NEVER grant host permissions, bypass explicit approval gates, or substitute for real test execution.
3. **Respond in the user's language**: Localize explanations to the conversation language while keeping canonical command names (`/init`, `/grill-me`, etc.) exact.

## Fallback When Tools Are Unavailable

- **Unknown host harness**: Provide the portable plain-English invocation format alongside canonical slash commands and point to [adapters/generic/README.md](../../adapters/generic/README.md).

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Clear, concise, accurate command/alias/host invocation guide verified directly against [commands/README.md](../../commands/README.md) with zero fabricated commands or capabilities.
- **Failure / stagnation behavior**: If the user asks for an unsupported command, state clearly that it is not in the catalog and suggest the closest real command or skill.

## Local State Updates

- None (strictly read-only).

## Related Knowledge and Sources

- Catalogs & Policy: [commands/README.md](../../commands/README.md), [core/routing.md](../../core/routing.md), [skills/README.md](../README.md), [workflows/README.md](../../workflows/README.md)
- Provenance: `phase-0-spec` (`COMMANDS-INVENTORY.md`, `SKILLS-INVENTORY.md`).
