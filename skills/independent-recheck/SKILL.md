---
id: skill.independent-recheck
title: Independent Verification and Regression Recheck
kind: skill
status: active
version: 0.1.0
owner: role.verifier
aliases: [skill-independent-recheck, independent-verification]
tags: [verification, audit-loop, regression, independence, sign-off]
depends_on: [core.quality-policy, core.security-policy, core.orchestration-policy, role.verifier, template.finding]
related: [workflow.audit-cycle, workflow.refactoring, skill.remediation, skill.finding-triage, skill.audit, skill.security, skill.review]
source_ids: [phase-0-spec, SRC-011, SRC-016]
updated: 2026-12-21
---

# Independent Verification and Regression Recheck

## Trigger and Exclusions

- **Trigger**: After `role.remediation` or a specialist marks an audit, security, UX, or refactoring finding `ready-for-recheck` (`workflow.audit-cycle`), or whenever independent post-fix sign-off is required.
- **Exclusions**:
  - The Verifier MUST be strictly independent from the actor who wrote the fix AND operate strictly read-only on production source code.
  - A single session that authored a fix MUST NEVER claim independent sign-off; disclose self-recheck honestly and queue external verification.
  - Do NOT accept verbal claims or stale pre-edit test logs as proof; verify against the exact latest revision.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/security-policy.md](../../core/security-policy.md)
- Original triaged finding record (`.agents/audits/`), remediation diff/commit SHA, and regression test suite

## Inputs and Permissions

- **Required inputs**: Finding ID(s) marked `ready-for-recheck`, original reproduction/evidence, exact post-fix revision hash, changed files, and remediation test claims.
- **Host permissions needed**: Strictly `read-only` on repository source code plus read-only execution of tests/validators/probes against the exact post-fix revision.

## Ordered Procedure and Decision Points

1. **Verify exact revision and independence**: Confirm the inspected commit/working tree matches the claimed remediation revision and confirm `verifier != fixer`.
2. **Independently retest the original defect**:
   - Inspect the actual fix diff (not just the summary) to verify the root cause—not merely a narrow symptom—was resolved.
   - Re-run the original reproduction case and new regression tests directly (confirming tests were neither skipped, mocked hollowly, nor weakened).
3. **Probe adjacent regressions and new findings**:
   - Test neighboring code paths, edge states (`empty`, `null`, `denied`, `error`, `retry`, `concurrent`), backward compatibility, and shared callers for unintended side effects.
   - Log any newly introduced defect under a fresh stable finding ID rather than burying it.
4. **Render explicit per-finding disposition**:
   - **`verified-closed`**: Root cause eliminated, regression test verified on the exact revision, zero adjacent regressions observed.
   - **`reopened`**: Original issue persists, fix is incomplete/brittle, assertions were weakened, or an adjacent regression appeared -> route back to `role.remediation` with exact failure evidence.
   - **`unverified` / `blocked`**: Required runtime environment or check is unavailable -> remains open/pending for release gates.
5. **Enforce 3-attempt escalation rule**: Track consecutive recheck failures per finding ID; after 3 stagnant rounds on the same root cause, preserve all evidence, stop looping, and escalate to Tech Lead and user without closing or lowering severity.

## Fallback When Tools Are Unavailable

- **Single-session host (same author)**: Perform a structured adversarial recheck pass, label status `self-rechecked (independent verification pending)`, and never transition a release-blocking finding to independently signed off.
- **Runtime execution unavailable**: Inspect diff and test code statically, mark runtime execution `unverified`, and keep release gates pending until executed.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Updated finding ledger recording verifier identity/independence, exact checked revision SHA, literal re-executed test/check outputs, adjacent regression notes, newly opened finding IDs (if any), and explicit `verified-closed` vs. `reopened` verdict.
- **Failure / stagnation behavior**: Immediately reopen failed fixes with concrete reproduction evidence; escalate cleanly after 3 stagnant attempts.

## Local State Updates

- Updates finding statuses and verification evidence in `.agents/audits/` and refreshes open blocking counts in `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Role: [core/quality-policy.md](../../core/quality-policy.md), [core/security-policy.md](../../core/security-policy.md), [agents/verifier.md](../../agents/verifier.md)
- Skills: [skill.remediation](../remediation/SKILL.md), [skill.finding-triage](../finding-triage/SKILL.md), [skill.audit](../audit/SKILL.md)
- Provenance: `phase-0-spec` (`QUALITY-POLICY.md`, `SECURITY-POLICY.md`, `SKILLS-INVENTORY.md`) + owned `SRC-011`, `SRC-016`.
