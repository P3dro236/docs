---
id: knowledge.operations.git
title: "Git Workflow, Conventional Commits, and Worktree Isolation"
kind: knowledge
domain: operations
status: partial
version: 0.1.0
covers:
  - knowledge.operations.git
  - knowledge.operations.conventional-commits
  - knowledge.operations.worktrees
aliases:
  - git-workflow
  - conventional-commits
  - worktrees
  - knowledge.operations.conventional-commits
  - knowledge.operations.worktrees
tags: [knowledge, operations, git, conventional-commits, worktrees, branching, isolation]
depends_on: [core.constitution, core.git-policy, core.approvals, core.language]
related:
  - area.knowledge
  - knowledge.collaboration.handoff
  - knowledge.quality.code-review
  - integration.github
  - integration.ci-cd
sources: [SRC-006, SRC-008]
provenance: "Normalized from user-owned local engineering rules SRC-006 and cross-tool concurrency protocol SRC-008; branch naming, English commits, staging flow, PR gates, and deploy-guarded push harmonized with core.git-policy and core.memory-policy."
updated: 2026-12-21
---

# Git Workflow, Conventional Commits, and Worktree Isolation

This canonical reference combines atomic Git discipline, English Conventional Commits, and Git worktree isolation for parallel development and multi-agent workflows. Shared defaults follow [core/git-policy.md](../../core/git-policy.md), while explicit project or session instructions (such as a local-only no-push constraint) override defaults via [core/memory-policy.md](../../core/memory-policy.md#resolution-order).

## Problem, Applicability, and Counterexamples

- **Problem solved**: Keeps commit history readable, atomic, and auditable; prevents secret or personal-path leaks; protects `main` and deployment pipelines from unapproved changes; and prevents concurrent agents or sessions from overwriting each other's working trees.
- **When it applies**: Every Git-versioned project, solo or multi-agent, especially when multiple features, refactorings, or harnesses run concurrently against the same repository.
- **Counterexamples (when NOT to over-complicate)**:
  - Do not create separate worktrees for a single linear solo change in one clean working directory.
  - Do not bypass repository hooks (`--no-verify`), force-push shared history, or open/merge pull requests automatically without explicit user authorization.

## Mechanism and Worked Example

### Git Branching and Safe Integration

Follow the local-first, staged integration lifecycle defined in [core/git-policy.md](../../core/git-policy.md):

1. **Purpose branches from `staging`**: Branch off current `staging` using one clear purpose per branch and standard prefixes: `feature/`, `fix/`, `refactor/`, `docs/`, or `chore/`.
2. **Scoped staging and secret inspection**: Stage **only** hunks owned by the current task. Inspect the full staged diff to ensure zero secrets, credentials, `.env` values, logs, temporary artifacts, personal filesystem paths, or unrelated modifications are included.
3. **Quality before commit**: Never commit code with failing lint, formatting, type-check, or relevant test suites. Respect configured hooks (`husky`, `lint-staged`, `commitlint`, `pre-commit`, `lefthook`) and never use `--no-verify` without explicit authorization.
4. **Validated push with pre-push deploy guard**: Under shared `docs` defaults, validated commits on non-`main` branches push to their matching branch only when an authorized remote exists **and** CI/CD inspection confirms pushing will not trigger an unapproved deployment. If a local project override or session instruction prohibits pushing, honor the override without pushing.
5. **Protected promotion and PRs**: Integrate verified purpose branches into `staging` in dependency order and rerun combined verification checks. Merge `staging` into `main` only with explicit user approval for the exact verified revision, and create, review, or merge pull requests **only on explicit request**.

### Conventional Commits

Every commit message in shared repositories must use English imperative **Conventional Commits** syntax ([core/language.md](../../core/language.md)):

```text
<type>(<optional-scope>): <concise imperative description>
```

- **Allowed types**: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `ci`, `build`, `perf`, `style`.
- **Breaking changes**: Indicate breaking changes with `!` immediately after `<type>` or `(<scope>)` and/or a `BREAKING CHANGE:` footer explaining the contract impact and migration requirement.
- **Atomicity**: Group only logically related changes in a single commit so reviews, bisects, and targeted reverts remain clean.

**Worked Example (Conventional Commit Messages):**

```text
feat(auth): enforce tenant ownership check on invoice lookup
fix(parser): reject circular depends_on references during validation
refactor(billing): extract pure tax calculator without changing API payloads
feat(api)!: replace numeric status codes with enum strings in webhook payloads

BREAKING CHANGE: Webhook consumers must parse string status values ("paid", "failed") instead of integer codes.
```

### Git Worktrees for Concurrent Isolation

When two harnesses, tools, or parallel workers operate on the same repository simultaneously, **never allow two writers to edit files inside the same working directory**:

1. Create an isolated Git worktree checked out to a dedicated purpose branch (`feature/...`, `refactor/...`, `fix/...`) for each concurrent writer.
2. Assign disjoint file ownership or disjoint directory scopes when parallel work proceeds simultaneously ([core/orchestration-policy.md](../../core/orchestration-policy.md)).
3. Run independent read-only code review or auditing against the branch diff (`git diff`) from a clean read-only session or separate harness.
4. Reconcile and integrate validated worktree branches back into `staging` sequentially in dependency order, running combined checks after integration before removing temporary worktrees.

**Worked Example (Creating and Cleaning Up an Isolated Worktree):**

```bash
# Create an isolated worktree branched from staging for a parallel refactoring task
git worktree add -b refactor/billing-boundary ../repo-wt-billing staging

# After validating commits and integrating refactor/billing-boundary into staging:
git worktree remove ../repo-wt-billing
```

## Implementation Cost and Maintenance

- **Initial setup cost**: Minimal—standard Git features built into every modern Git installation; optional commit/lint hooks require modest repository setup.
- **Ongoing maintenance**: Atomic commits and isolated worktrees slightly increase upfront staging discipline while drastically reducing merge conflicts, accidental reverts, and debugging time. *(Quantitative hook-latency and large-monorepo worktree storage costs are deferred to Phase 2.)*

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Staging everything blindly (`git add -A`) and accidentally committing temporary logs, secrets, or unrelated edits.
  - Using `--no-verify` to silence failing pre-commit hooks instead of fixing root causes.
  - Letting two AI harnesses edit the same working tree simultaneously, causing overwritten edits and mixed diffs.
  - Triggering an accidental production deploy by pushing to a branch wired to auto-deploy without checking CI/CD triggers first.
  - Rewriting shared remote history with destructive force-pushes or `git reset --hard`.
- **Compatible complementary approaches**:
  - Cross-tool and cross-session handoff ([../collaboration/multi-agent-handoff-and-isolation.md](../collaboration/multi-agent-handoff-and-isolation.md)).
  - Independent code review against scoped branch diffs ([../quality/code-review.md](../quality/code-review.md)).
  - CI/CD deploy-guard integration ([../../integrations/ci-cd.md](../../integrations/ci-cd.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: For single-session solo work, use a single working directory with `staging` plus short-lived purpose branches (`feature/`, `fix/`, `docs/`) and atomic English Conventional Commits.
- **Migration path**: Add isolated Git worktrees as soon as parallel workers or simultaneous harnesses must edit the same repository, and add pre-commit/CI lint and commit-format checks as contributor count grows.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standards `SRC-006`, `SRC-008` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Conventional Commit types, hook discipline, atomic commits, and multi-harness worktree concurrency isolation |
| [core/git-policy.md](../../core/git-policy.md) | `0.1.0` | 2026-12-21 | Canonical `docs` branching prefixes, `staging` integration, deploy-guarded push, and `main`/PR approval gates |
| [core/memory-policy.md](../../core/memory-policy.md) | `0.1.0` | 2026-12-21 | Precedence order allowing explicit local or session overrides (e.g., no-push constraints) |


<!-- Neon Phase 2 additive patch (## Versioned Primary References) -->

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.conventionalcommits.org/en/v1.0.0/ | Conventional Commits Community | Conventional Commits Specification v1.0.0 | 2026-12-21 | Normative commit message grammar and SemVer correlation |
| https://git-scm.com/docs/git-worktree | Git Project | Git Official Documentation: git-worktree (2.x) | 2026-12-21 | Linked worktree lifecycle, branch exclusivity, submodule caveats, and pruning |
| https://semver.org/spec/v2.0.0.html | Tom Preston-Werner | Semantic Versioning 2.0.0 | 2026-12-21 | MAJOR.MINOR.PATCH compatibility contract paired with Conventional Commits |

## Phase 2 Research Gaps

- Official primary specification references—**Conventional Commits 1.0.0** (`conventionalcommits.org`), official **Git `git-worktree` documentation** (including submodule caveats, bare-repo layouts, and lock/prune edge cases), and rebase-vs.-merge history trade-offs—require primary-source verification in Phase 2.
- Automated semantic-release/changelog generation tooling and signed commit (`GPG`/`SSH`) verification workflows remain to be expanded in Phase 2.

<!-- Neon Phase 2 additive patch (## Phase 2 Research Gaps) -->

### Conventional Commits 1.0.0 Normative Grammar & SemVer Correlation

Per **Conventional Commits 1.0.0**:
- Grammar: `<type>[optional (scope)][optional !]: <description>`, optional blank line + body, optional `Token: value` footers.
- SemVer mapping: `fix:` -> `PATCH`; `feat:` -> `MINOR`; `!` before `:` or `BREAKING CHANGE:` footer -> `MAJOR`.
- Enforcement: Validate commit headers in CI (`commitlint` or lightweight regex hook) so automated changelog/release tools (`git-cliff`, `release-please`) operate deterministically.

### Git Worktrees: Caveats, Bare Layouts, and Maintenance

Per official Git `git-worktree` documentation:
- **Branch exclusivity**: Two linked worktrees cannot check out the same branch concurrently; create a unique task branch per worktree (`git worktree add -b feat/<task> ...`).
- **Submodule caveat**: Linked worktrees in repositories with nested submodules have documented limitations around shared submodule metadata; verify `git submodule status` explicitly or use separate clones when submodules are actively modified.
- **Bare-repo + sibling worktrees**: `git clone --bare <url> .bare` with sibling directories (`staging/`, `feat-a/`, `feat-b/`) cleanly isolates concurrent branches without a privileged primary directory.
- **Pruning**: Always close tasks with `git worktree remove <path>` followed by `git worktree prune` so deleted directories do not leave orphaned branch locks in `.git/worktrees/`.

### Practical Implementation (Unexecuted Worktree Lifecycle)

```bash
# Unexecuted example — create isolated task worktree from staging
git fetch origin staging
git worktree add -b feat/api-rate-limit ../wt-api-rate-limit origin/staging
git worktree list --porcelain
# After verified integration into staging:
git worktree remove ../wt-api-rate-limit
git worktree prune
```

### Multi-Agent Guidance, Approvals, and Validation Checklist

- **Multi-agent guidance**: Give every parallel write agent its own branch and worktree; forbid running `git checkout` in a shared worktree or force-pushing shared branches.
- **Approval gate**: Per `core/git-policy.md` and `core/approvals.md`, merging into `main`, opening/merging PRs, tagging production releases, or executing destructive resets (`git reset --hard`, `git clean -fd`) requires explicit user approval.
- **Validation checklist**:
  - [ ] All commits follow English Conventional Commits 1.0.0.
  - [ ] Concurrent write agents operate on disjoint branches and worktrees.
  - [ ] Completed worktrees are removed and pruned cleanly.

