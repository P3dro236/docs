---
id: core.git-policy
title: Git Lifecycle and Branching Policy
kind: policy
status: active
version: 0.1.0
aliases: [git-policy, branching-policy, commits]
tags: [core, git, branches, commits, staging, main, pull-requests]
depends_on: [core.constitution, core.approvals, core.language]
related: [core.orchestration-policy, core.quality-policy, integration.github, integration.ci-cd]
updated: 2026-12-21
---

# Git Lifecycle and Branching Policy

This policy defines local-first version control, branching from `staging`, atomic commit discipline, push safeguards, and release promotion rules.

## Repository Initialization and Remotes

- Initialize local Git in an unversioned project workspace when appropriate.
- Offer to configure a private GitHub remote, and create or connect a remote **only upon explicit user request**.
- Always respect existing Git history and verify the intended remote before pushing.
- Bootstrap a new repository with an initial local baseline, a `staging` integration branch, and single-purpose working branches.
- Never publish `main` to a remote without explicit approval.
- Avoid nested Git repositories inside a project tree and never reset or discard existing user work.

## Branching and Worktrees

- Create working branches from current `staging`.
- Use one clear purpose per branch with standard prefixes: `feature/`, `fix/`, `refactor/`, `docs/`, or `chore/`.
- Parallel workers may operate in isolated Git worktrees to avoid conflicting working-tree edits.

## Staging, Validation, and Atomic Commits

1. Stage **only** hunks owned by the current task; inspect the full staged diff for secrets, private user data, personal filesystem paths, or unrelated modifications.
2. Run relevant validation checks before committing.
3. Write atomic **English Conventional Commits** after each coherent working change (for example, `feat(auth): validate session expiration`, `fix(parser): reject circular depends_on links`).

## Automatic Push Rules and Deploy Guard

- After a commit is locally validated, push it automatically to its matching non-`main` branch **only when an authorized remote already exists**.
- **Pre-push CI/deploy check**: Before pushing, inspect CI/CD configuration to determine whether pushing to that branch triggers an automatic deployment. If pushing would trigger an unapproved deployment, **pause the push and request explicit deployment approval**.
- If the upstream branch has diverged, reconcile cleanly (fetch and rebase or merge as appropriate for project rules) without force-pushing or rewriting shared history.
- Report a push failure separately from local commit success so the user knows exact local vs. remote state.

## Integration into `staging` and Promotion to `main`

- Integrate validated purpose branches into `staging` in dependency order and rerun combined verification checks after integration.
- A failure on `staging` blocks promotion: preserve diagnostics, isolate the offending change, and apply a focused fix or an approved revert. Never delete unrelated work or rewrite shared history.
- Merge `staging` into `main` **only with explicit user approval for the exact verified revision**.
- Treat deployment as a separate authorization gate from merging into `main`.

## Pull Requests

- Create, review, or merge pull requests **only when explicitly requested by the user**.
- If branch protection rules on a remote host require a pull request to complete an approved merge, report that requirement and request authorization before opening or merging the PR.
