---
id: command.debug
title: "Command: /debug"
kind: command
status: active
version: 0.1.0
owner: role.qa
target_skill: skill.debug
aliases:
  - "/debug"
depends_on:
  - area.core
  - role.qa
related:
  - skill.debug
  - skill.fix
  - role.remediation
  - workflow.bug-fix
  - template.finding
tags:
  - debugging
  - root-cause
  - diagnosis
---

# /debug

## Command & Aliases

- **Canonical Command**: `/debug`
- **Aliases**: None
- **Plain-English Invocation**: "Debug this failure", "Isolate the root cause", or "Investigate and reproduce this bug."

## Primary Owner & Target Skill

- **Primary Owner**: [QA Engineer](../agents/qa.md) (`role.qa`)
- **Target Skill**: `skill.debug`

## Preconditions & Scope Filter

- **Preconditions**: Observed symptom, error output, failing test, or unexpected behavior report, plus read access to the affected repository revision.
- **Scope Filter**: Focus strictly on evidence-based hypothesis elimination and reproduction. Do not apply speculative production patches during diagnosis.

## Execution Steps

1. Announce `skill.debug` and record the exact observed symptom, expected behavior, revision/branch, environment details, and sanitized logs.
2. Reproduce the failure deterministically in the smallest isolated test case or command invocation possible.
3. Form falsifiable hypotheses ranked by likelihood and test the highest-leverage discriminating check first (inspecting state, inputs, recent diffs, contracts, or boundary conditions).
4. Separate environment/tooling failures (`blocked`/`unverified`) from genuine product defects (`fail`).
5. Once the root cause is supported by concrete evidence, document the minimal reproduction, affected files/lines, and failure mechanism.
6. Hand off the verified diagnostic packet to [/fix](./fix.md) ([Remediation Engineer](../agents/remediation.md)).

## Approval Gates

- Invoking `/debug` **never grants host permissions**, authorizes destructive environment resets, or allows accessing unauthorized external systems or unredacted secrets.
- Any temporary diagnostic instrumentation must be reverted before committing a fix.

## Exit Evidence

- **Supported Root Cause or Next Discriminating Check**: Reproducible test case or command, evidence-backed root cause explanation (or single sharpest next check if environment-blocked), sanitized logs, and exact affected revision.

## Fallback Behavior

- **Intermittent or Environment-Specific Bug**: Capture deterministic state snapshots, propose targeted non-invasive logging or a minimal discriminating check for the user to run in the target environment, and mark unexecuted checks `unverified`.
- **Three Stagnant Diagnostic Hypotheses**: Preserve all eliminated hypotheses and evidence, rotate context, and escalate to a domain specialist via [Tech Lead](../agents/tech-lead.md).
