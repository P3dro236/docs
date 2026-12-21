---
id: knowledge.operations.ci-cd
title: "CI/CD Pipeline Architecture and Hardened GitHub Actions"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [knowledge.operations.ci-cd--ci-cd, knowledge.operations.ci-cd--continuous-integration, continuous-delivery, github-actions, oidc-deploy, pipelines, knowledge.operations.github-actions]
covers: [knowledge.operations.ci-cd, knowledge.operations.github-actions]
tags: [operations, ci-cd, github-actions, automation, supply-chain]
depends_on: [core.approvals, core.git-policy, knowledge.operations.git, knowledge.security.supply-chain]
related: [knowledge.operations.staging, knowledge.operations.rollback, knowledge.operations.docker]
sources: ["https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions", "https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect", "https://vercel.com/docs/oidc", "https://martinfowler.com/bliki/DeploymentPipeline.html"]
updated: 2026-12-21
---

# CI/CD Pipeline Architecture and Hardened GitHub Actions

## Problem, Applicability, and Counterexamples

Automates deterministic verification, immutable artifact construction, security scanning, and gated delivery from commit to production—eliminating "works on my machine" drift and manual deployment errors.

**When to use**: Every shared repository or deployed service from its very first milestone.

**When to avoid / Counterexamples**:
- Do not build complex multi-stage deployment pipelines before an application has a working local test command and build script—CI should invoke the exact same deterministic scripts developers run locally (`Makefile` / `package.json` / `justfile`), never hide bespoke shell logic exclusively inside CI YAML.
- Never wire `git push` on `main` to auto-deploy production without explicit environment approval gates (`core/approvals.md`), health verification, and a tested rollback path.

## Mechanism and Worked Example

### CI/CD Pipeline Design and Build-Once Promotion
Enforce four non-negotiable pipeline invariants:
1. **Fast-fail ordered stages**: Run cheapest checks first (lint + format + typecheck + secret scan < 60s -> unit tests -> build immutable artifact -> integration/contract tests + SCA/SBOM -> staging deploy + smoke tests -> approval-gated production deploy).
2. **Build once, promote everywhere**: Build and sign a single immutable artifact (Docker image pinned by `@sha256:` digest or versioned tarball) from commit `SHA`. Promote that *exact* digest from `preview` -> `staging` -> `production`—never rebuild from source separately per environment (rebuilds silently pull drifted dependencies!).
3. **Hermetic, deterministic installs**: Always install via locked manifests (`npm ci`, `uv sync --frozen`, `cargo build --locked`, `go test ./...`) and keep CI scripts runnable locally.
4. **Concurrency & idempotency**: Cancel superseded PR runs (`cancel-in-progress: true`), but **never** cancel in-flight production deployments (`cancel-in-progress: false`) so partial rollouts never leave infrastructure half-applied.

### GitHub Actions Security, OIDC, and Performance
GitHub Actions is an execution plane holding deployment credentials—harden every workflow strictly:
- **Zero static cloud keys**: Use short-lived **OIDC federation** (`id-token: write`) to authenticate directly to AWS IAM, GCP Workload Identity, Azure Federated Credentials, and Vercel OIDC—zero long-lived access keys stored in repository secrets!
- **Minimal `permissions:`**: Set top-level `permissions: {}` (or `contents: read`) and grant write scopes only on the exact job that needs them.
- **Immutable SHA pinning**: Pin every third-party action (`uses: actions/checkout@<40-char-sha> # v4.x`)—never `@main` or mutable version tags.
- **Expression-injection defense**: Never interpolate untrusted PR titles, branch names, commit messages, or issue bodies (`${{ github.event.pull_request.title }}`) directly inside `run:` shell commands—pass them through `env:` variables and quote them safely (`"$PR_TITLE"`).
- **Protected Environments**: Bind production credentials exclusively to a GitHub **Environment** (`production`) configured with required human reviewers and branch restrictions (`main` only), aligning directly with `core/approvals.md`.
- **Caching & Matrix hygiene**: Cache package stores keyed on lockfile hashes (`hashFiles('**/package-lock.json')`) and Docker BuildKit layers (`type=gha`), and split slow E2E suites cleanly from fast PR checks.

**Worked Example (hardened GitHub Actions CI + OIDC gated CD workflow):**

```yaml
# .github/workflows/ci-cd.yml — least privilege, OIDC, build once (checked with actionlint, not run)
# PIN_FULL_COMMIT_SHA is a placeholder and fails on purpose: replace it with the 40-character commit of the release.
name: CI/CD
on:
  pull_request:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: ci-${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  verify:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@PIN_FULL_COMMIT_SHA
      - run: npm ci --ignore-scripts
      - run: npm run lint && npm run typecheck && npm test

  build:
    needs: verify
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    permissions:
      contents: read
      packages: write
    outputs:
      digest: ${{ steps.push.outputs.digest }}
    steps:
      - uses: actions/checkout@PIN_FULL_COMMIT_SHA
      - uses: docker/setup-buildx-action@PIN_FULL_COMMIT_SHA
      - uses: docker/login-action@PIN_FULL_COMMIT_SHA
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - id: push
        uses: docker/build-push-action@PIN_FULL_COMMIT_SHA
        with:
          push: true
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }}

  deploy-production:
    needs: build
    runs-on: ubuntu-24.04
    environment: production # required reviewers are configured in the repository settings; YAML does not create them
    permissions:
      contents: read
      id-token: write       # OIDC short-lived cloud auth (no static secrets)
    concurrency:
      group: deploy-production
      cancel-in-progress: false
    steps:
      - env:
          IMAGE_DIGEST: ${{ needs.build.outputs.digest }} # the exact image that was built and tested, never a rebuild
        run: echo "Promote ${IMAGE_DIGEST:?missing digest} with a health-check gate" # replace with the deploy command
```

**When the promotion fails.** The deploy command must return a non-zero code unless the **new** digest is serving: compare the running digest with `IMAGE_DIGEST`, then check readiness. The job then stays red and the environment records a failed deployment. Restore the previous digest inside the same command ([Rollback and Deployment Safety](./rollback-and-deployment-safety.md)), not in a later step that a cancelled or lost runner never reaches. A restored service is still a failed release: do not make the job green because the rollback worked. To redeploy an older version, run the workflow with its recorded digest; do not rebuild the old commit, because the result can differ.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (1–2 hours to establish a clean CI workflow); watch GitHub Actions runner minutes on private repos (macOS runners cost ~10x Linux runners—reserve macOS strictly for iOS/macOS builds!).
- **Performance & scalability**: Keep PR CI feedback under 5–8 minutes via lockfile caching, affected-workspace filtering in monorepos, and parallel test sharding; slow CI (> 20 min) encourages engineers to batch giant risky PRs.
- **Testing strategy**: Lint workflows automatically with **`actionlint`** and security-audit with **`zizmor`** in CI so injection flaws and unpinned actions fail before merge.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using `pull_request_target` with checkout of untrusted fork PR code (critical repository takeover vulnerability!); omitting top-level `permissions: read-all` / `{}`; storing permanent AWS/SSH keys as org secrets instead of OIDC; rebuilding containers from scratch on prod deploy; cancelling an active deploy job mid-apply; allowing CI to push directly to `main` bypassing branch protection.
- **Multi-agent guidance**: Per `core/git-policy.md` and `core/approvals.md`, agents must check CI/CD deploy triggers *before* pushing to any branch, must never weaken or bypass required CI checks, and must pin any newly added GitHub Action to a verified 40-char commit SHA.
- **Compatible approaches**: Pair with [Isolated Environments and Promotion](./environments-and-promotion.md), [Rollback and Deployment Safety](./rollback-and-deployment-safety.md), and [Supply Chain, SBOM, and NIST SSDF](../security/supply-chain-sbom-and-ssdf.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Single GitHub Actions workflow running `lint + typecheck + test + secret scan` on every PR and push to `staging`, plus manual approval-gated deploy via OIDC.
- **Migration path**: Basic PR verification -> immutable digest builds + SBOM/CVE gate -> OIDC staging deploy + smoke tests -> approval-gated production promotion with automated rollback.
- **Validation checklist**:
  - [ ] Top-level workflow `permissions` follow least privilege (`contents: read` or `{}`).
  - [ ] All third-party actions are pinned to 40-character commit SHAs and audited via `actionlint`/`zizmor`.
  - [ ] Cloud/PaaS deployments authenticate via short-lived OIDC tokens (zero static deploy keys).
  - [ ] Immutable artifact digest is built once and promoted unchanged across environments.
  - [ ] Production deploys require explicit human approval and never cancel in-flight runs.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions | GitHub | GitHub Actions Security Hardening Guide (current) | 2026-12-21 | SHA pinning, minimal permissions, pull_request_target hazards, and script-injection defense |
| https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect | GitHub | GitHub Actions OIDC Federation Documentation (current) | 2026-12-21 | Short-lived OIDC tokens replacing static cloud credentials |
| https://vercel.com/docs/oidc | Vercel | Vercel OIDC Federation Documentation (Dec 2026) | 2026-12-21 | Passwordless CI-to-platform authentication using OIDC claims |
| https://martinfowler.com/bliki/DeploymentPipeline.html | Martin Fowler & Jez Humble | Deployment Pipeline / Continuous Delivery (enduring reference) | 2026-12-21 | Build-once immutable artifact promotion across progressive verification stages |
