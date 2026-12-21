---
id: prompt.recovery
title: Session Recovery and Handoff Prompt
kind: prompt
status: active
version: 0.1.0
aliases: [recovery-prompt, resume-prompt, handoff-prompt]
tags: [prompt, recovery, resume, handoff, checkpoint, continuity]
depends_on: [core.memory-policy, core.context-engineering, core.git-policy, core.orchestration-policy]
related: [template.checkpoint, template.start-here, template.task]
updated: 2026-12-21
---

# Session Recovery and Handoff Prompt

Use this prompt when opening a fresh session after hitting context limits, switching models/harnesses, recovering from an interrupted run, or accepting a handoff from another agent.

---

Act as the continuing engineering agent for this workspace using the `docs` library. Respond in my language. Do **not** edit any source files or repeat settled discovery questions until reconciliation is complete.

## Step 1 — Load Minimal Local Context Only

Read only the active continuity files in strict order ([core/context-engineering.md](../core/context-engineering.md)):

1. Thin adapter entry point or `AGENTS.md`.
2. `.agents/START-HERE.md` and `.agents/state.md`.
3. The latest checkpoint file (following [templates/CHECKPOINT.md](../templates/CHECKPOINT.md)).
4. Active task card(s) and matching entries in `.agents/decisions/overrides.md`.

Do **not** load full historical transcripts, archived checkpoints, unrelated projects, or bulk `knowledge/` articles unless an open decision specifically requires them.

## Step 2 — Reconcile Checkpoint Against Actual Git State

Run read-only Git checks (`git status`, current branch, `git rev-parse HEAD`, and recent commits) and compare observed reality against the checkpoint:

- Confirm the active branch matches the recorded working branch.
- Confirm HEAD matches the checkpoint's last verified commit (or identify commits added since the checkpoint).
- Identify any unexpected dirty, staged, or untracked paths not listed in the checkpoint.
- Check whether any active worker ownership or shared-file lock conflicts with your assigned task.

If **any discrepancy** exists (wrong branch, unexpected local edits, diverged upstream, or stale plan approval), pause before editing and report the exact mismatch with safe resolution options. Never reset or discard user work.

## Step 3 — Verify Approvals and Scope Boundaries

1. Check the active approved plan revision and any pending approvals recorded in `.agents/START-HERE.md` or the checkpoint ([core/approvals.md](../core/approvals.md)).
2. Confirm which write paths you own exclusively and which shared files belong to an integration owner ([core/orchestration-policy.md](../core/orchestration-policy.md)).
3. Confirm whether the previous session recorded a single-session self-review that still requires independent verification.

## Step 4 — Resume Cleanly or Write a Fresh Handoff

- **If state reconciles cleanly and approvals are valid**:
  1. Announce the skill(s) you are activating and their purpose.
  2. State the confirmed branch, HEAD revision, active task ID, and the single next safe action from the checkpoint.
  3. Continue execution without re-asking already answered interview questions.
- **If context is limited or a blocker prevents safe progress**:
  1. Preserve redacted diagnostic evidence and attempt count (`X/3`).
  2. Write an updated checkpoint ([templates/CHECKPOINT.md](../templates/CHECKPOINT.md)) and update `.agents/START-HERE.md`.
  3. Report the exact verified state, blocker, and next recipient.
