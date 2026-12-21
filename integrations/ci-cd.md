---
id: integration.ci-cd
title: CI/CD Pipelines and Auto-Deploy Safeguards
kind: integration
status: active
version: 0.1.0
aliases: [ci-cd, continuous-integration, deployment-guard]
tags: [integration, ci, cd, deploy, staging, safety, rollback]
depends_on: [core.git-policy, core.approvals, core.security-policy, core.quality-policy]
related: [integration.github, area.integrations, maintenance.validation-checklist]
updated: 2026-12-21
---

# CI/CD Pipelines and Auto-Deploy Safeguards

CI/CD systems (such as GitHub Actions, GitLab CI, Vercel, Cloudflare Pages, or self-hosted runners) automate build, test, security, and release verification. Because CI/CD workflows can also trigger live deployments automatically on push, strict pre-push safeguards apply.

## Required Access

- **Pipeline inspection**: Read-only access to repository CI/CD configuration files (such as workflow YAML or hosting config files) and optional read-only pipeline status logs.
- **Deployment authority**: Zero implicit deployment authority. Every deployment to any environment—whether triggered manually or via a Git push—requires explicit user approval ([core/approvals.md](../core/approvals.md)).

## Mandatory Pre-Push Auto-Deploy Check

Before pushing any validated commit to a remote branch ([core/git-policy.md](../core/git-policy.md#automatic-push-rules-and-deploy-guard)):

1. Inspect the repository's CI/CD workflow definitions and hosting configuration for triggers matching the target branch or tag.
2. Verify whether pushing will run **checks only** (lint, type-check, test, build) or **deploy automatically** (preview, staging, or production).
3. If pushing would trigger an unapproved deployment, **pause the push immediately** and request explicit deployment approval for that exact revision and target environment.

## Pipeline Failure Handling

- Treat a CI failure on `staging` as a hard release blocker.
- Inspect sanitized logs, isolate the failing commit or test, preserve diagnostics, and apply a focused fix or approved revert rather than bypassing checks or rewriting shared history.
- Verify rollback steps and recovery readiness before authorizing any production deployment ([core/security-policy.md](../core/security-policy.md)).

## Honest Fallback When Unavailable

When no CI/CD provider is configured, pipeline logs are inaccessible, or the workspace is offline:

1. Run the project's full local verification suite (tests, linter, type-check, build, and `scripts/validate.py` for `docs` itself) before integrating into `staging`.
2. Inspect hosting/workflow files statically for potential deploy triggers and report any unverified remote pipeline checks explicitly as `unverified`.
3. Never claim green CI checks that were not actually observed for the exact candidate commit SHA.
