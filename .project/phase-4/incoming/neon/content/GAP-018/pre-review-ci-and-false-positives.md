<!-- Additive fragment for GAP-018 (A148: knowledge/quality/code-review.md) -->
<!-- Target heading: ### Automation Boundary, Multi-Agent Guidance, and Validation Checklist -->

#### Pre-Review CI Automation: SAST, Dependency Scanning, and Differential Coverage

- **Realistic constraint**: A team receiving 15–30 pull requests per week wants automated CI checks to catch known vulnerable dependencies, high-confidence injection bugs, and untested new branches *before* human or agent reviewers spend attention on architecture and domain logic—without blocking merges on noisy static-analysis false positives.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Tiered pre-review CI (blocking high-confidence gates + advisory SAST/metrics) (simplest adequate option)**: Block merges strictly on deterministic checks (formatter, typecheck, unit/integration tests, `dependency-review-action` failing on `high`/`critical` newly introduced advisories, high-confidence SAST rules, and differential patch coverage on changed lines via `diff-cover`), while posting broader heuristic SAST queries as non-blocking PR annotations for human/agent review triage.
  2. **All-rules-blocking SAST + strict global repo coverage ceiling**: Blocks every PR on any SAST alert (including experimental/low-precision taint queries) and enforces a flat 90% whole-repo coverage threshold.
- **Failure that changes the answer**:
  - **False-positive fatigue**: When a broad SAST rule flags a safe parameterized query builder or an internal HTML sanitizer as SQLi/XSS and blocks the PR without a governed suppression path, developers either disable the entire rule globally or rubber-stamp `// nosemgrep` comments with zero review—eroding real security coverage.
  - **Global coverage masking new untested code**: A repository with 88% historical line coverage can merge a 200-line security-critical PR with 0% test coverage and still pass an 85% global coverage gate; **differential (patch) coverage** catches untested *changed* lines directly.
- **Cost of changing course**:
  - Adding `dependency-review-action`, CodeQL/Semgrep, and `diff-cover` to an existing GitHub Actions PR workflow takes half a day and runs in 1–4 minutes per PR. Tuning noisy SAST queries from blocking to advisory (or scoping custom rules) takes minutes, whereas recovering developer trust after weeks of false-positive merge blocks takes sprints.

#### Reproducible Pre-Review CI Workflow (SAST, Dependency Review, and Differential Coverage)

The following unexecuted GitHub Actions workflow runs least-privilege pre-review gates on pull requests: GitHub `dependency-review-action` (blocks newly introduced `high`/`critical` CVEs), `github/codeql-action` (SAST SARIF upload), and `diff-cover` (enforces `>= 80%` coverage on changed lines against the base branch). Replace `<40-CHAR-PINNED-SHA>` with verified release commit SHAs per `knowledge.security.supply-chain`.

```yaml
name: Pre-Review Quality and Security Gates
on:
  pull_request:
    branches: [staging, main]

permissions:
  contents: read

jobs:
  dependency-review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<40-CHAR-PINNED-SHA> # v4.x
      - uses: actions/dependency-review-action@<40-CHAR-PINNED-SHA> # v4.x
        with:
          fail-on-severity: high
          deny-licenses: GPL-3.0, AGPL-3.0

  sast-codeql:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@<40-CHAR-PINNED-SHA> # v4.x
      - uses: github/codeql-action/init@<40-CHAR-PINNED-SHA> # v3.x
        with:
          languages: javascript-typescript
          queries: security-extended
      - uses: github/codeql-action/analyze@<40-CHAR-PINNED-SHA> # v3.x

  differential-coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<40-CHAR-PINNED-SHA> # v4.x
        with:
          fetch-depth: 0
      - name: Run tests with Cobertura XML output
        run: npm ci && npm run test:coverage
      - name: Enforce patch coverage on changed lines only
        run: |
          pip install --quiet diff-cover==9.2.0
          diff-cover coverage/cobertura-coverage.xml             --compare-branch="origin/${GITHUB_BASE_REF}"             --fail-under=80
```

#### Governing a SAST False-Positive Case (Automated Blocking vs. Human Review Advice)

When a blocking SAST rule flags a **false positive** (for example, a query wrapper that enforces allowlisted column identifiers before building a static SQL template):
1. **Never disable the rule repository-wide** or silence it without justification.
2. **Verify locally with a negative test** proving an attacker-supplied column name is rejected (`400`) before reaching SQL construction.
3. **Add a line-scoped suppression** naming the exact rule ID and linking the invariant/test (e.g., `// codeql[js/sql-injection]: column validated against ALLOWLISTED_SORT_COLS; verified by sortAllowlist.test.ts`), and require an independent reviewer (`role.security-auditor` or code owner) to explicitly approve the suppression line in the PR diff.
4. Keep subjective style/naming advice strictly in **human/agent review comments prefixed with `Nit:`**, never as blocking CI failures.

- **Observable acceptance test**: Open two synthetic test PRs against a staging branch: (1) a PR adding 20 uncovered lines and a pinned vulnerable dependency version must fail both `differential-coverage` and `dependency-review` with non-zero exit codes before human review; (2) a PR containing an allowlist-validated helper triggering a known SAST false positive must pass only after adding the negative test and line-scoped suppression reviewed by an independent reviewer, while a `Nit:` naming comment remains non-blocking.
