---
id: knowledge.languages.shell
title: "Automation & Ops Scripting: POSIX Shell / Bash and PowerShell 7.6 LTS"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [shell, bash, posix-sh, shellcheck, powershell, pwsh, powershell-7-6-lts, automation, knowledge.languages.powershell]
covers: [knowledge.languages.shell, knowledge.languages.powershell]
tags: [languages, shell, bash, powershell, operations, scripting]
depends_on: [core.quality-policy, core.security-policy]
related: [knowledge.operations.linux, knowledge.operations.ci-cd, knowledge.languages.python]
sources: ["https://www.shellcheck.net/wiki/", "https://pubs.opengroup.org/onlinepubs/9799919799/", "https://learn.microsoft.com/en-us/lifecycle/products/powershell", "https://learn.microsoft.com/en-us/powershell/scripting/learn/deep-dives/everything-about-exceptions"]
updated: 2026-12-21
---

# Automation & Ops Scripting: POSIX Shell / Bash and PowerShell 7.6 LTS

## Problem, Applicability, and Counterexamples

Automates CI/CD steps, container entrypoints, server maintenance, backup verification, and Windows/Linux administration reliably—preventing word-splitting disasters, silent command failures, and OS-command injection in ops scripts.

**When to use**: Glue scripts invoking CLI tools (`git`, `docker`, `psql`, `rsync`, `curl`), container entrypoints, CI steps, and Windows/Active Directory/Azure administration (PowerShell).

**When to avoid / Counterexamples**:
- **Hard complexity ceiling (~100–150 lines)**: The moment a Bash script needs complex JSON parsing, nested data structures, retry logic, HTTP API clients, or cross-platform Windows/Linux portability, **stop writing shell and rewrite it in [Python](./python.md) or [Go](./go.md)**!
- Never parse untrusted JSON/XML/HTML with fragile `grep`/`awk`/`sed` regexes—use `jq` in shell or native structured objects in PowerShell/Python.

## Mechanism and Worked Example

### POSIX Shell (`sh`) and Bash: Defensive Scripting and ShellCheck
Choose `#!/usr/bin/env bash` when Bash arrays and extended test conditionals are needed on Linux/macOS dev/CI hosts, or strict `#!/bin/sh` for minimal Alpine/distroless container scripts (never use Bashisms like extended double-bracket tests or `pipefail` inside a `#!/bin/sh` script!).

#### Mandatory Defensive Bash Header & Invariants
1. **Strict fail-fast mode**: Start every Bash script with **`set -Eeuo pipefail`** (`-e` exit on error, `-u` error on unset variables, `-o pipefail` fail if *any* stage of a pipeline fails, `-E` inherit `ERR` traps). Note `set -e` caveats (ignored inside `if cmd; then`, `cmd || true`, and subshells inside command substitutions in older patterns)—check critical exit statuses explicitly!
2. **Quote EVERY variable expansion**: Always write **`"$var"`** and `"${array[@]}"`—unquoted variables split on spaces/newlines and expand globs (`rm -rf $DIR/*` when `$DIR` is empty deletes `/`!). Prefix path operands after `--` (`rm -- "$file"`) so filenames starting with `-` cannot act as flags!
3. **Safe temporary files & cleanup**: Create temp paths via `tmp_dir="$(mktemp -d)"` and clean up reliably via `trap 'rm -rf -- "$tmp_dir"' EXIT`.
4. **Zero `eval` & safe `find` loops**: Never pass untrusted input to `eval` or `sh -c`; iterate filenames safely with `find ... -print0 | while IFS= read -r -d '' f; do ... done` (handles spaces and newlines in filenames!).
5. **Mandatory CI linting**: Gate every `.sh` script on **`shellcheck -S warning`** and **`shfmt -d`** in CI!

### PowerShell (7.6 LTS): Structured Object Pipelines and Cross-Platform Ops
**Verified lifecycle baseline (Dec 2026)**: **PowerShell 7.6 LTS** (`7.6.6`, released March 18, 2026; supported through **November 15, 2028**). **Critical EOL alert**: both **PowerShell 7.4 LTS** and **PowerShell 7.5** reached End of Support on **November 11, 2026**—upgrade all automation runners to `pwsh 7.6 LTS`! (Legacy Windows PowerShell `5.1` is Windows-only maintenance mode—target cross-platform `pwsh 7.6` for all new scripts.)
- **Core strength**: Pipelines pass **typed .NET objects** (`Get-Process | Where-Object CPU -gt 10 | Select-Object Name, Id`) rather than fragile text lines, with native JSON/CSV/REST (`Invoke-RestMethod`), cross-platform Linux/macOS/Windows execution, and first-class Windows/Azure/Entra administration.
- **Mandatory Defensive PowerShell Invariants**:
  1. Start scripts with **`Set-StrictMode -Version Latest`** and **`$ErrorActionPreference = 'Stop'`** (PowerShell defaults to `'Continue'`, silently marching past non-terminating errors unless set to `'Stop'`!).
  2. Always check **`$LASTEXITCODE -ne 0`** after invoking native external executables (`git`, `docker`, `az`)—or enable `$PSNativeCommandUseErrorActionPreference = $true` (default in PowerShell 7.4+!).
  3. Support **`[CmdletBinding(SupportsShouldProcess)]`** for mutating admin scripts so operators can preview changes safely via `-WhatIf` and `-Confirm`.
  4. Never invoke `Invoke-Expression` (`iex`) on untrusted strings (equivalent to `eval` RCE!), and lint scripts in CI with **`PSScriptAnalyzer`** + unit tests via **`Pester`**.

**Worked Example (unexecuted hardened Bash + PowerShell 7.6 LTS templates):**

```bash
#!/usr/bin/env bash
# Unexecuted example — defensive Bash template (passes ShellCheck cleanly)
set -Eeuo pipefail
tmp_dir="$(mktemp -d)"
trap 'rm -rf -- "$tmp_dir"' EXIT

target_file="${1:?Usage: $0 <input-file>}"
sha256sum -- "$target_file" > "$tmp_dir/checksum.txt"
cat -- "$tmp_dir/checksum.txt"
```

```powershell
# Unexecuted example — defensive PowerShell 7.6 LTS script with -WhatIf support
[CmdletBinding(SupportsShouldProcess)]
param([Parameter(Mandatory)][string]$TargetDir)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

if ($PSCmdlet.ShouldProcess($TargetDir, 'Create archive staging folder')) {
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Near-zero for short ops glue (< 100 lines); maintenance cost explodes rapidly if large multi-module business logic is stuffed into untyped shell scripts instead of Python/Go.
- **Performance & scalability**: Spawning thousands of subshells (`awk`/`sed`/`cut`) inside a Bash `while` loop is orders of magnitude slower than one Python/Go pass or native PowerShell `.NET` collection pipeline.
- **Testing strategy**: Run **`shellcheck`** + **`bats-core`** (Bash Automated Testing System) for shell scripts, and **`PSScriptAnalyzer`** + **`Pester`** for PowerShell modules in CI.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Unquoted `$VAR` expansions (`rm -rf $BUILD_DIR/*`); running `curl https://... | sh` unpinned in CI/prod; omitting `set -euo pipefail` (Bash) or `$ErrorActionPreference = 'Stop'` (PowerShell); parsing `ls` output in loops; using `eval` or `Invoke-Expression` on external strings; staying on EOL PowerShell `7.4`/`7.5` (EOL Nov 11, 2026); embedding secrets on command-line flags (visible globally in `ps aux`—pass secrets via stdin, env vars, or `0600` temp files!).
- **Multi-agent guidance**: Gate every agent-authored shell script on `shellcheck` (zero warnings) and every PowerShell script on `Set-StrictMode -Version Latest` + `$ErrorActionPreference = 'Stop'`; instruct agents to switch to Python/Go once a script exceeds ~100 lines or parses non-trivial JSON/HTTP APIs.
- **Compatible approaches**: Pair with [Linux, VPS, and Home Server](../operations/linux-vps-and-home-server.md), [CI/CD and GitHub Actions](../operations/ci-cd-and-github-actions.md), and [Python](./python.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Short ShellCheck-clean Bash (`<= 100` lines) for Linux/CI glue; **PowerShell 7.6 LTS** for Windows/mixed-OS admin automation; **Python 3.15** or **Go 1.27** for anything larger or API-heavy.
- **Migration path**: Ad-hoc shell snippets -> strict `set -Eeuo pipefail` + `shellcheck` / `pwsh 7.6` + `PSScriptAnalyzer` -> migrate complex >150-line scripts into typed Python (`uv`) or single-binary Go CLIs.
- **Validation checklist**:
  - [ ] Bash scripts set `set -Eeuo pipefail`, quote all expansions, clean temp dirs via `trap`, and pass `shellcheck`.
  - [ ] PowerShell scripts target **7.6 LTS**, set `Set-StrictMode -Version Latest` + `$ErrorActionPreference = 'Stop'`, and pass `PSScriptAnalyzer`.
  - [ ] Zero `eval`, `Invoke-Expression`, unpinned `curl | sh`, or secrets passed as CLI arguments.
  - [ ] Scripts exceeding ~100–150 lines or complex JSON/API logic are elevated to Python or Go.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.shellcheck.net/wiki/ | ShellCheck Project (Vidar Holen) | ShellCheck Wiki & Static Analysis Rules (current) | 2026-12-21 | Quoting, word-splitting, set -e caveats, and POSIX vs. Bash safety rules |
| https://pubs.opengroup.org/onlinepubs/9799919799/ | The Open Group / IEEE | POSIX.1-2024 (Shell Command Language) | 2026-12-21 | Portable /bin/sh syntax and utility contracts across Unix systems |
| https://learn.microsoft.com/en-us/lifecycle/products/powershell | Microsoft Learn | PowerShell Support Lifecycle — 7.6 LTS (Mar 2026–Nov 2028; 7.4/7.5 EOL Nov 11, 2026) | 2026-12-21 | Current PowerShell 7.6 LTS release and end-of-support dates for 7.4 and 7.5 |
| https://learn.microsoft.com/en-us/powershell/scripting/learn/deep-dives/everything-about-exceptions | Microsoft Learn | PowerShell Error Handling & StrictMode Documentation (7.6) | 2026-12-21 | Set-StrictMode, ErrorActionPreference, and native command exit code handling |
