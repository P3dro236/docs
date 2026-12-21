<!-- Additive fragment for GAP-016 (A144: knowledge/engineering/clean-code-principles.md) -->
<!-- Target heading: ### Cyclomatic vs. Cognitive Complexity: Verified Thresholds -->

#### Multi-Language Complexity Thresholds, Static-Analysis Rule Mappings, and CI Cost Benchmarks

- **Realistic constraint**: A polyglot engineering organization maintains TypeScript, Python, Java, C#, and Go services in CI on a tight PR feedback budget (< 60 seconds for pre-merge static checks). Teams need consistent complexity guardrails that catch genuinely tangled control flow without drowning pull requests in false positives or burning CI runner minutes.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Native/fast local-first linters in CI (simplest adequate option)**: Run lightweight Rust/Go/compiler-native complexity checks directly in pre-commit and PR jobs—**Ruff** (`C901`), **Biome** or **ESLint+SonarJS**, **Checkstyle**/**PMD 7.x**, **Roslyn `CA1502`**, and **`golangci-lint`** (`cyclop`/`gocognit`)—with zero external server infrastructure and sub-second to single-digit-second incremental execution.
  2. **Centralized static-analysis platform (SonarQube Server / Cloud using rule `S3776`)**: Adds unified cross-language Cognitive Complexity scoring (`S3776`), historical trend tracking, and Quality Gate governance across repositories, at the cost of extra CI scanner runtime, JVM/server memory, and connected-mode IDE configuration.
- **Failure that changes the answer**:
  - **Triggers tightening or adding cognitive complexity (`S3776` / PMD / `gocognit`)**: Teams using only high cyclomatic defaults (such as Roslyn `CA1502` at `25` or `gocognit` at `30`) ship deeply nested boolean pyramids that pass CI while causing repeated defect regressions; conversely, applying a rigid threshold of `10` without exemptions on generated parsers or flat state-dispatch `switch` blocks triggers mass rule suppressions (SonarSource's G. Ann Campbell documented empirically raising `S3776` from `10` to `15` across Java/C#/Python/TS—and `25` for C/C++/Obj-C—specifically because `10` proved too noisy across open-source codebases, Oct 2, 2024).
  - **Triggers switching from Python/JS-runtime linters to Rust-native tooling in CI**: On large monorepos, legacy interpreted linters/formatters add tens of seconds per PR job and slow local save-hooks, prompting developers to bypass hooks (`--no-verify`).
- **Cost of changing course**:
  - Swapping Ruff for Flake8 or tightening `CodeMetricsConfig.txt` / `.golangci.yml` thresholds takes under an hour on new code (using diff-only enforcement or baseline freezing for legacy files). Migrating an entire organization onto or off a centralized SonarQube quality-gate server involves CI pipeline templates, credential management, and developer IDE binding updates (days to weeks).

#### Verified Cross-Language Rule Mapping and Default Thresholds

| Language | Primary Tool / Analyzer | Rule ID | Metric Type | Tool Default Threshold | Recommended Pragmatic PR Gate |
|---|---|---|---|---:|---|
| **Python** | Astral **Ruff** (`docs.astral.sh/ruff`) | `C901` (`complex-structure`) | McCabe Cyclomatic | `10` (`lint.mccabe.max-complexity`) | `<= 10` warn / `15` error (pair with `PLR0912` branch limit where needed) |
| **JS / TS** | **ESLint** + `eslint-plugin-sonarjs` / **Biome** | `complexity`, `sonarjs/cognitive-complexity` | Cyclomatic / Cognitive | `20` (ESLint `complexity`), `15` (SonarJS `S3776`) | `<= 10` cyclomatic warn; `<= 15` cognitive error |
| **Java** | **Checkstyle** (published Nov 6, 2026) / **PMD 7.x** / SonarJava | `CyclomaticComplexity` / `CognitiveComplexity` / `java:S3776` | Cyclomatic (Checkstyle) / Cognitive (PMD, Sonar) | `10` (Checkstyle & PMD Cyclomatic), `15` (PMD Cognitive & Sonar `S3776`) | Checkstyle `10–15` (enable `switchBlockAsSingleDecisionPoint` for flat switches); PMD/Sonar cognitive `<= 15` |
| **C# / .NET** | Microsoft **Roslyn** (`NetAnalyzers`) / SonarAnalyzer.CSharp | `CA1502` / `csharpsquid:S3776` | Cyclomatic (`CA1502`) / Cognitive (`S3776`) | `25` (`CA1502`, disabled by default in .NET 10) / `15` (`S3776`) | Override `CA1502: 12`–`15` via `CodeMetricsConfig.txt` (`AdditionalFiles`) or enforce `S3776` at `15` |
| **Go** | **`golangci-lint`** (v1.20+ / v1.37+ / v2.x) | `cyclop`, `gocognit` | Cyclomatic (`cyclop`) / Cognitive (`gocognit`) | `10` (`cyclop`), `30` (`gocognit`; docs recommend `10–20`) | `cyclop: max-complexity: 10–12`; `gocognit: min-complexity: 15` |

#### Documented CI Execution-Cost Benchmarks (Primary Vendor Measurements)

- **Python (`Ruff` vs. `Flake8` / `pyflakes` / `pycodestyle`)**: In Astral's published benchmark on the CPython 3.10 codebase (`docs.astral.sh/ruff/contributing/`, 10-run hyperfine harness), Ruff completed in **291.1–302.8 ms**, compared with **12.26 s ± 0.32 s** for `flake8`, **15.79 s ± 0.14 s** for `pyflakes`, and **46.92 s ± 0.51 s** for `pycodestyle` (consistent with Astral's documented **10–100x** speedup range).
- **JS/TS (`Biome` vs. `Prettier`)**: Biome's official tool-comparison documentation (`biomejs.dev/introduction/comparison-with-other-tools/`) reports formatting roughly **25x faster than Prettier** while combining formatting and linting in a single Rust binary (note trade-off: Prettier still retains broader ecosystem support for HTML template dialects such as Vue/Angular and third-party ESLint plugin rules like custom architectural or framework checks).
- **Operational caveat**: Never cite third-party benchmark ratios as guaranteed CI savings without measuring your own repository's cold-cache vs. warm-cache runner time, including dependency installation and type-checked rules (such as TypeScript `tsc` or Roslyn full builds), which often dominate total PR duration.

The following unexecuted multi-language configuration examples pin complexity checks for Python (`pyproject.toml` for Ruff) and Go (`.golangci.yml` for `golangci-lint`).

```toml
# pyproject.toml (Ruff complexity gate)
[tool.ruff.lint]
select = ["E", "F", "C901"]

[tool.ruff.lint.mccabe]
max-complexity = 12
```

```yaml
# .golangci.yml (golangci-lint v2 complexity gate)
version: "2"
linters:
  enable:
    - cyclop
    - gocognit
  settings:
    cyclop:
      max-complexity: 12
    gocognit:
      min-complexity: 15
```

- **Observable acceptance test**: Add a synthetic fixture function with cognitive complexity `16` (four nested `if`/`for` blocks) and a flat 6-branch dispatch map with complexity `2` in each active repository language. Run the configured CI linter command and verify: (1) the nested function fails with exit code non-zero citing the exact rule (`C901`, `CA1502`, `gocognit`, `CognitiveComplexity`, or `sonarjs/cognitive-complexity`), (2) the refactored dispatch-table function passes with exit code `0`, and (3) total linter wall-clock time stays within the repository's PR latency budget.
