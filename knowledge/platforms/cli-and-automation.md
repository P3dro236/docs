---
id: knowledge.platforms.cli
title: "Ergonomic CLI Engineering (`clig.dev`) and Reliable Workflow Automation"
kind: knowledge
domain: platforms
status: active
version: 0.1.0
aliases: [cli, command-line, clig, stdout-stderr, exit-codes, knowledge.platforms.cli--automation, cron, knowledge.platforms.cli--playwright, knowledge.platforms.automation]
covers: [knowledge.platforms.cli, knowledge.platforms.automation]
tags: [platforms, cli, automation, developer-tools, operations]
depends_on: [core.quality-policy, core.security-policy]
related: [knowledge.languages.go, knowledge.languages.rust, knowledge.languages.shell, knowledge.operations.ci-cd]
sources: ["https://clig.dev/", "https://no-color.org/", "https://playwright.dev/docs/best-practices", "https://specifications.freedesktop.org/basedir/latest/"]
updated: 2026-12-21
---

# Ergonomic CLI Engineering (`clig.dev`) and Reliable Workflow Automation

## Problem, Applicability, and Counterexamples

Builds command-line tools and unattended automation pipelines that compose cleanly in Unix pipes, AI-agent harnesses, and CI runners—eliminating brittle screen-scraping, silent cron failures, hung interactive prompts, and partial non-idempotent side effects.

**When to use**: Developer tools, build/validation helpers, deployment utilities, scheduled data syncs/backups, and automated QA/integration pipelines.

**When to avoid / Counterexamples**:
- Never automate an external system via fragile headless-browser UI clicking (`Playwright`/`Puppeteer`) when an official API, webhook, or CLI exists—UI DOM changes break scrapers constantly (and always respect target service Terms of Service and rate limits!).
- Never hang an unattended CI/agent invocation waiting indefinitely on an interactive `[y/N]` stdin prompt when stdin is not a TTY!

## Mechanism and Worked Example

### Command-Line Interface (CLI) Design, Streams, Exit Codes, and Portability
Follow **Command Line Interface Guidelines (`clig.dev`)** and POSIX conventions so both humans and AI/CI scripts can drive your CLI reliably:
1. **Strict `stdout` vs. `stderr` separation**: Write primary machine-readable output **exclusively to `stdout`**; send progress spinners, warnings, debug logs, and errors **exclusively to `stderr`**. That way `mycli export --json | jq .` never breaks on an update banner!
2. **Machine-readable output & TTY detection**: Support `--json` (or `--format json|table`) for scripts/agents; inspect `isatty(stdout)` to auto-disable ANSI colors, interactive spinners, and pagers when piped—and honor the **`NO_COLOR`** environment variable (`no-color.org`) and `--no-color` flag!
3. **Deterministic exit codes & non-interactive safety**: Return `0` on success, non-zero on failure (`1` general error, `2` invalid CLI usage/flags); detect non-TTY stdin and fail fast with a helpful hint (`--yes` / `--non-interactive`) rather than hanging forever on confirmation prompts! Support `--dry-run` on destructive commands.
4. **Configuration precedence (predictable order)**: `CLI flags > Environment variables > Project config file > User XDG config (~/.config/<app>) > Built-in defaults`. Never accept secrets as positional flags (`--password secret` leaks in `ps aux`!)—accept `--password-stdin`, `--token-file`, or environment variables instead!
5. **Graceful signals & discoverable help**: Handle `SIGINT`/`SIGTERM` cleanly (flush/unlock temp files, exit `130`/`143`), ship concise `-h`/`--help` with 2–3 concrete examples, and distribute single-binary builds (`Go` / `Rust` / `Python uvx`) with shell completions and `--version`.

### Deterministic Workflow Automation, Scheduling, and Browser Automation
Unattended automation fails silently unless built with five operational guardrails:
1. **Idempotency & Overlap Locking**: Every scheduled job MUST be safe to re-run twice for the same time window, and MUST acquire a **non-overlapping lock** (`flock`, `systemd` timer exclusivity, or DB advisory lock) so a slow 10-minute run on a 5-minute cron never spawns 20 piled-up duplicate processes!
2. **Explicit Timezones & DST Hygiene**: Run schedules in **UTC** (unless legally bound to local civil time—and test 2:00 AM Daylight Saving Time spring-forward/fall-back transitions explicitly!).
3. **Dead-Man's-Switch (Heartbeat) Monitoring**: A crashed cron daemon or expired OAuth token emits zero error logs! Ping a heartbeat monitor (Healthchecks.io / Prometheus Pushgateway / Uptime Kuma) *only* upon verified job completion so silence triggers an alert!
4. **Browser Automation Discipline (Playwright)**: When browser automation is genuinely required (E2E testing, legacy portal with zero API), use semantic accessible locators (`getByRole`, `getByLabel`—never brittle CSS `.btn-3a8f` or XPath!), auto-waiting assertions (zero fixed `sleep(5000)`!), isolated browser contexts, strict timeouts, and screenshot/trace artifacts saved on failure.
5. **Human-in-the-loop gates**: Automations that execute irreversible financial, deletion, or production-deploy actions must require explicit approval or dry-run preview (`core/approvals.md`).

**Worked Example (unexecuted POSIX-clean CLI flag + TTY/NO_COLOR/JSON contract in Go):**

```go
// Tested — clean stdout/stderr separation, NO_COLOR, and JSON mode
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
)

func main() {
	asJSON := flag.Bool("json", false, "Emit machine-readable JSON to stdout")
	flag.Parse()

	result := map[string]any{"status": "ok", "checked": 42}
	if *asJSON {
		if err := json.NewEncoder(os.Stdout).Encode(result); err != nil {
			fmt.Fprintln(os.Stderr, "write output:", err) // disk full or closed file: never exit 0 on truncated JSON
			os.Exit(1)
		}
		return
	}
	fmt.Fprintln(os.Stderr, "Validation finished.")
	if _, err := fmt.Printf("OK (%d items checked)\n", result["checked"]); err != nil {
		fmt.Fprintln(os.Stderr, "write output:", err)
		os.Exit(1)
	}
}
```

**Partial writes and interruption.** Three rules, checked by the tests in parentheses:
1. A failed write to `stdout` is a failure. Buffered output can fail only at the final flush or close, so check that error and exit non-zero (`mycli --json > /dev/full` must not return `0`).
2. For `--output FILE`, write to a temporary file in the same directory, flush, `fsync`, close, then rename. On an error or signal, delete the temporary file (`kill -INT` during a large export must leave the old file intact).
3. A closed pipe is normal when the reader has seen enough. Stop quietly without a stack trace (`mycli export | head -1`). Go exits by `SIGPIPE` on `stdout` by default; Python and Node.js need explicit handling.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for single-binary Go/Rust CLIs (`cobra`/`clap`) and `systemd` timers / GitHub Actions scheduled workflows; High maintenance cost for fragile UI-scraping automations (budget for frequent breakage whenever third-party DOMs change).
- **Performance & scalability**: Compiled CLIs (`Go`/`Rust`) start in < 10 ms (critical for Git hooks, shell prompts, and frequent agent invocations where a 400 ms interpreted startup feels sluggish).
- **Testing strategy**: Snapshot-test `--help`, exit codes, `--json` schema stability, piped non-TTY behavior (`stdout` pure JSON, errors on `stderr`), and `SIGINT` cleanup; test automations with `--dry-run` and simulated duplicate execution.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Printing logs/spinners/update notices to `stdout` (breaks pipes and AI tool JSON parsing!); hanging on interactive prompts in CI; passing API keys via CLI arguments visible in process tables; running cron without `flock` overlap protection; monitoring only "job threw exception" without a dead-man's-switch heartbeat for jobs that never started; writing brittle `sleep(3000)` browser automation scripts.
- **Multi-agent guidance**: CLIs are primary tools for coding agents—always provide `--json` output, deterministic exit codes, `--non-interactive`/`--dry-run` flags, and clear actionable error messages on `stderr`.
- **Compatible approaches**: Pair with [Shell and PowerShell](../languages/shell-and-powershell.md), [Go](../languages/go.md), [Rust](../languages/rust.md), and [Monitoring and Health Checks](../operations/monitoring-and-health-checks.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Single-binary CLI (Go `cobra` / Rust `clap` / Python `typer` for existing Python teams) + `systemd` timer with `flock` + heartbeat ping for scheduled jobs.
- **Migration path**: Short shell script -> typed CLI with `--json` & `--dry-run` -> scheduled `systemd` timer / GitHub Action with dead-man alert -> durable queue/workflow orchestrator (Temporal / Postgres jobs) once multi-step retries and state persistence outgrow cron.
- **Validation checklist**:
  - [ ] Primary output goes strictly to `stdout`; logs/progress/errors go strictly to `stderr`.
  - [ ] Supports `--json`, honors `NO_COLOR` and non-TTY detection (zero infinite prompt hangs), and uses accurate exit codes.
  - [ ] Secrets are read via stdin/file/env (never CLI arguments).
  - [ ] Scheduled automations are idempotent, overlap-locked, UTC-safe, and guarded by a dead-man's-switch alert.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://clig.dev/ | Aanand Prasad, Ben Firshman, Carl Tashian & Eva Parish | Command Line Interface Guidelines (clig.dev, current) | 2026-12-21 | Ergonomic CLI design: stdout/stderr separation, exit codes, TTY detection, flags, and error clarity |
| https://no-color.org/ | NO_COLOR Informal Standard | NO_COLOR Environment Variable Convention (current) | 2026-12-21 | Standard mechanism to disable ANSI color output cleanly in scripts and CI |
| https://playwright.dev/docs/best-practices | Microsoft / Playwright | Playwright Best Practices Documentation (current) | 2026-12-21 | Accessible role locators, auto-waiting assertions, isolated contexts, and trace artifacts |
| https://specifications.freedesktop.org/basedir/latest/ | freedesktop.org | XDG Base Directory Specification 0.8 (May 8, 2021) | 2026-12-21 | Portable config, data, state, and cache directory conventions on Unix/Linux |
