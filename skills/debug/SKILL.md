---
id: skill.debug
title: Systematic Symptom Isolation and Root-Cause Debugging
kind: skill
status: active
version: 0.1.0
owner: role.qa
aliases: [skill-debug, root-cause-isolation]
tags: [debugging, qa, diagnostics, reproduction, root-cause]
depends_on: [core.quality-policy, core.orchestration-policy, role.qa]
related: [command.debug, workflow.bug-fix, skill.fix, skill.test, skill.dispute-resolution]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Systematic Symptom Isolation and Root-Cause Debugging

## Trigger and Exclusions

- **Trigger**: Explicit `/debug`, investigating an unexplained failure, flaky test, runtime crash, unexpected output, or performance regression before modifying production code (`workflow.bug-fix`).
- **Exclusions**:
  - Do NOT apply speculative production edits while root cause is still unconfirmed; keep diagnostic probes reversible and clean up temporary instrumentation before handoff.
  - Do NOT fabricate root causes from intuition without observed log, trace, state, or minimal-repro evidence.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- Error stack traces, failing command/test output, recent Git history (`git log`, `git diff`), and affected source/config files

## Inputs and Permissions

- **Required inputs**: Observed symptom, expected behavior, environment/revision context, and available logs or reproduction steps.
- **Host permissions needed**: `read-only` plus local diagnostic command execution (tests, log inspection, `git bisect` read-only checks). Temporary instrumentation requires `workspace-write` and must be reverted before concluding.

## Ordered Procedure and Decision Points

1. **Freeze the exact failure signal**: Capture literal error messages, exit codes, stack traces, input payload, environment versions, and exact Git revision. Distinguish deterministic failures from timing/concurrency/environment-dependent flakiness.
2. **Build the smallest reliable reproduction**: Reduce inputs, state, and execution path until the failure triggers quickly and deterministically (ideally as an isolated test or CLI command).
3. **Form competing, falsifiable hypotheses**: List 2–4 plausible causes across boundaries (input/data shape, state/order/concurrency, config/environment, recent regression commit, external dependency). Never anchor blindly on the first guess.
4. **Run discriminating checks**:
   - Design each check specifically to rule IN or rule OUT a hypothesis (inspecting exact state at the divergence boundary, checking `git log`/`git bisect` if a regression, isolating I/O or mocks).
   - Record every check's literal observation so hypotheses are eliminated on evidence, not memory.
5. **Pinpoint causal mechanism and hand off**:
   - Separate the *triggering symptom* from the *underlying root cause* and note any sibling code paths vulnerable to the same defect.
   - Clean up any temporary debug logs/probes and hand the evidence packet to [skill.fix](../fix/SKILL.md).

## Fallback When Tools Are Unavailable

- **Cannot run live code or debugger**: Perform static control-flow/data-flow tracing across the exact revision, list the ranked hypotheses, and provide the exact single next discriminating check (log point, command, or input test) for the user or runtime environment to execute.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Minimal reproduction command/case, evidence-backed root cause pointing to exact file/line/state transition (OR the exact next discriminating check if blocked by missing runtime access), eliminated hypotheses log, and clean working tree with zero leftover debug clutter.
- **Failure / stagnation behavior**: After 3 investigative iterations without narrowing the cause, halt, summarize all tested hypotheses and literal evidence collected, rotate to fresh context or consult a domain specialist, and escalate without guessing a patch.

## Local State Updates

- Records diagnostic summary and root-cause link on the active task/bug card in `.agents/`.

## Related Knowledge and Sources

- Policies & Workflow: [core/quality-policy.md](../../core/quality-policy.md), [workflows/bug-fix.md](../../workflows/bug-fix.md)
- Skills: [skill.fix](../fix/SKILL.md), [skill.test](../test/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`).
