---
id: integration.github
title: GitHub Optional Integration
kind: integration
status: active
version: 0.1.0
aliases: [github, github-integration]
tags: [integration, github, git, pull-requests, remotes]
depends_on: [core.git-policy, core.approvals, core.security-policy]
related: [integration.ci-cd, area.integrations]
updated: 2026-12-21
---

# GitHub Integration (Optional)

GitHub (via Git remotes, `gh` CLI, or authorized MCP/API tooling) provides optional remote hosting, repository metadata inspection, branch protection verification, and user-requested pull request operations.

## Required Access and Least Privilege

- **Inspection**: Read-only repository metadata, branch protection status, and CI workflow definitions when inspecting an existing remote.
- **Remote push**: Push access to non-`main` purpose branches (`feature/`, `fix/`, `refactor/`, `docs/`, `chore/`) and `staging` **only** when an authorized remote is already configured and pushing does not trigger an unapproved deployment ([core/git-policy.md](../core/git-policy.md)).
- **Explicit user-request-only actions**:
  - Creating a new private repository or connecting a remote (offer, create only on request).
  - Creating, reviewing, or merging pull requests (only on explicit request).
  - Merging or pushing to `main` (requires explicit approval for the exact verified revision).
- **Credential safety**: Never print tokens, SSH keys, or authentication headers in logs, checkpoints, or commits.

## Branch Protection and PR Dependencies

- Before pushing or integrating, check whether remote branch protection requires a pull request or specific status checks.
- If protection blocks a direct merge to an approved target branch, report the branch protection requirement and ask the user whether to open a pull request instead of attempting workarounds.
- Never force-push or rewrite shared remote history.

## Honest Fallback When Unavailable

When GitHub CLI/MCP is absent, unauthenticated, or the session is offline:

1. Continue all development using local Git branches, local `staging` integration, and atomic English Conventional Commits.
2. Report local commit success separately from remote sync status.
3. Record pending remote actions (push branch, create private remote, open PR) in `.agents/state.md` or the session checkpoint so the user can execute them when connectivity or credentials are available.
