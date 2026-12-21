---
id: command.handoff
title: "Command: /handoff"
kind: command
status: active
version: 0.1.0
owner: role.tech-lead
target_skill: skill.handoff
aliases:
  - "/handoff"
depends_on:
  - area.core
  - role.tech-lead
related:
  - skill.handoff
  - skill.checkpoint
  - skill.resume
  - workflow.continuation
  - template.checkpoint
  - template.task
tags:
  - handoff
  - ownership
  - continuity
---

# /handoff

## Command & Aliases

- **Canonical Command**: `/handoff`
- **Aliases**: None
- **Plain-English Invocation**: "Prepare a handoff packet", "Transfer task ownership and exclusions to another agent or person", or "Hand off remaining work cleanly."

## Primary Owner & Target Skill

- **Primary Owner**: [Tech Lead](../agents/tech-lead.md) (`role.tech-lead`)
- **Target Skill**: `skill.handoff`

## Preconditions & Scope Filter

- **Preconditions**: Active or partially completed task/session being transferred to another specialist, a fresh session, or a human collaborator.
- **Scope Filter**: Pass ONLY the scoped task packet, explicit exclusions, applicable local overrides, frozen contract versions, exact evidence paths, and current Git state—never dump full chat transcripts, unrelated projects, or private material (see [Context Engineering](../core/context-engineering.md)).

## Execution Steps

1. Announce `skill.handoff` and ensure any pending interview answers, decisions, or dirty-file diagnostics are persisted first (running [/checkpoint](./checkpoint.md) if state has not been frozen).
2. Inspect live Git branch, commit revision, dirty/untracked files, and executed check results so the handoff packet reflects ground truth.
3. Explicitly specify:
   - What the recipient owns (exact write paths and deliverables).
   - What is explicitly excluded (files/modules not to touch and deferred features).
   - Applicable contract versions, local overrides, pending approvals, and open findings/blockers.
   - Required independent verification or review gates still pending.
4. Save the sanitized handoff packet under `.agents/handoffs/` (and link from `.agents/START-HERE.md`), stripping any secrets or local personal paths.
5. Present the concise recipient packet and confirm the sender relinquishes write ownership of the transferred paths.

## Approval Gates

- Invoking `/handoff` **never grants host permissions**, transfers unapproved authority to deploy/merge, or waives pending independent review gates.

## Exit Evidence

- **Recipient Packet & Outstanding Work**: Persisted, sanitized handoff packet detailing exact ownership, exclusions, Git state, contract versions, executed evidence, open blockers, and next command (`/resume`).

## Fallback Behavior

- **Recipient Uses a Different Harness**: Format the packet as self-contained portable Markdown referencing only relative repository paths so any harness can execute `/resume` without host-specific bindings.
- **Uncommitted Breaking Work**: Document exact broken invariants and failing tests openly in the handoff packet rather than hiding partial work.
