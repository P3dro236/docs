#!/usr/bin/env python3
"""Environment and library diagnostics for docs (helper.doctor).

Inspects Python, Git, adapters, registry presence, target managed-block
bindings, and validation health. Explicitly distinguishes 'unavailable'
optional tools from 'failed' checks and never prints secrets.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from _common import (
    ADAPTER_SPECS,
    EXIT_BLOCKED,
    EXIT_FAIL,
    EXIT_OK,
    MANAGED_END,
    MANAGED_START,
    PathSafetyError,
    configure_stdio,
    default_repo_root,
    emit_output,
    read_library_version,
    read_utf8_text,
    require_dir,
)
from validate import run_validate


def _check_git() -> dict[str, Any]:
    git_bin = shutil.which("git")
    if not git_bin:
        return {
            "name": "git",
            "status": "unavailable",
            "detail": "git executable not found on PATH (optional for Markdown-only usage).",
        }
    try:
        proc = subprocess.run(
            [git_bin, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            return {"name": "git", "status": "ok", "detail": proc.stdout.strip()}
        return {"name": "git", "status": "unavailable", "detail": "git returned non-zero for --version"}
    except (OSError, subprocess.TimeoutExpired):
        return {"name": "git", "status": "unavailable", "detail": "git execution unavailable in current shell"}


def _check_adapters(root: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    adapters_dir = root / "adapters"
    missing_docs: list[str] = []
    if not (adapters_dir / "README.md").is_file():
        missing_docs.append("adapters/README.md")
    for host in sorted(ADAPTER_SPECS.keys()):
        if not (adapters_dir / host / "README.md").is_file():
            missing_docs.append(f"adapters/{host}/README.md")

    if missing_docs:
        adapter_check = {
            "name": "adapters",
            "status": "failed",
            "detail": f"Missing adapter docs: {', '.join(missing_docs)}",
        }
    else:
        adapter_check = {
            "name": "adapters",
            "status": "ok",
            "detail": f"All {len(ADAPTER_SPECS)} host adapter docs present.",
        }

    host_cli_checks: list[dict[str, Any]] = []
    for host in sorted(ADAPTER_SPECS.keys()):
        cli_names: list[str] = ADAPTER_SPECS[host]["cli_names"]
        if not cli_names:
            host_cli_checks.append(
                {
                    "name": f"host_cli.{host}",
                    "status": "ok",
                    "detail": "Pure Markdown adapter; no host binary required.",
                }
            )
            continue
        detected: str | None = None
        for cname in cli_names:
            try:
                if shutil.which(cname):
                    detected = cname
                    break
            except OSError:
                continue
        if detected:
            host_cli_checks.append(
                {
                    "name": f"host_cli.{host}",
                    "status": "ok",
                    "detail": f"CLI binary '{detected}' detected on PATH (read-only check).",
                }
            )
        else:
            host_cli_checks.append(
                {
                    "name": f"host_cli.{host}",
                    "status": "unavailable",
                    "detail": f"Optional host CLI ({', '.join(cli_names)}) not available on PATH.",
                }
            )
    return adapter_check, host_cli_checks


def _check_registry(root: Path) -> dict[str, Any]:
    reg_dir = root / "registry"
    expected_json = ("catalog.json", "aliases.json", "backlinks.json")
    expected_all = (*expected_json, "catalog.md")

    if not reg_dir.is_dir():
        return {
            "name": "registry",
            "status": "unavailable",
            "detail": "registry/ directory not yet generated. Run scripts/index.py.",
        }

    missing = [f for f in expected_all if not (reg_dir / f).is_file()]
    if len(missing) == len(expected_all):
        return {
            "name": "registry",
            "status": "unavailable",
            "detail": "Generated registry files absent. Run scripts/index.py to generate them.",
        }
    if missing:
        return {
            "name": "registry",
            "status": "failed",
            "detail": f"Incomplete registry; missing: {', '.join(missing)}",
        }

    for jf in expected_json:
        raw_json, read_err = read_utf8_text(reg_dir / jf)
        if read_err is not None or raw_json is None:
            return {
                "name": "registry",
                "status": "failed",
                "detail": f"Unreadable or non-UTF-8 JSON in registry/{jf}: {read_err}",
            }
        try:
            json.loads(raw_json)
        except json.JSONDecodeError as exc:
            return {
                "name": "registry",
                "status": "failed",
                "detail": f"Corrupt JSON in registry/{jf}: {exc}",
            }

    return {
        "name": "registry",
        "status": "ok",
        "detail": "All 4 registry artifacts present and valid JSON.",
    }


def _check_bindings(target_root: Path | None) -> dict[str, Any]:
    if target_root is None:
        return {
            "name": "bindings",
            "status": "unavailable",
            "detail": "No --target workspace provided; skipped managed-block binding check.",
        }

    candidate_files = sorted({spec["default_dest"] for spec in ADAPTER_SPECS.values()})
    found_valid: list[str] = []
    malformed: list[str] = []

    for rel in candidate_files:
        p = target_root / rel
        if not p.is_file():
            continue
        text, read_err = read_utf8_text(p)
        if read_err is not None or text is None:
            malformed.append(f"{rel} ({read_err})")
            continue
        starts = text.count(MANAGED_START)
        ends = text.count(MANAGED_END)
        if starts == 0 and ends == 0:
            continue
        if starts == 1 and ends == 1 and text.index(MANAGED_START) < text.index(MANAGED_END):
            found_valid.append(rel)
        else:
            malformed.append(f"{rel} (starts={starts}, ends={ends})")

    if malformed:
        return {
            "name": "bindings",
            "status": "failed",
            "detail": f"Malformed or duplicate managed blocks in: {', '.join(malformed)}",
        }
    if not found_valid:
        return {
            "name": "bindings",
            "status": "unavailable",
            "detail": "No managed docs blocks found in target workspace yet. Run scripts/install.py or manual fallback.",
        }
    return {
        "name": "bindings",
        "status": "ok",
        "detail": f"Valid managed blocks found in: {', '.join(found_valid)}",
    }


def run_doctor(
    *,
    root: Path,
    target_root: Path | None = None,
    skip_validate: bool = False,
) -> tuple[int, dict[str, Any]]:
    """Run all diagnostic checks and classify each as ok, unavailable, or failed."""
    checks: list[dict[str, Any]] = [
        {
            "name": "python",
            "status": "ok",
            "detail": f"Python {platform.python_version()} ({platform.system()})",
        },
        _check_git(),
    ]

    adapter_check, host_cli_checks = _check_adapters(root)
    checks.append(adapter_check)
    checks.append(_check_registry(root))
    checks.append(_check_bindings(target_root))

    if skip_validate:
        checks.append(
            {
                "name": "validation",
                "status": "unavailable",
                "detail": "Skipped via --skip-validate.",
            }
        )
    else:
        val_code, val_payload = run_validate(root=root)
        checks.append(
            {
                "name": "validation",
                "status": "ok" if val_code == EXIT_OK else "failed",
                "detail": (
                    f"Checked {val_payload['files_checked']} files, "
                    f"{val_payload['error_count']} error(s), {val_payload['warning_count']} warning(s)."
                ),
            }
        )

    checks.extend(host_cli_checks)

    counts = {
        "ok": sum(1 for c in checks if c["status"] == "ok"),
        "unavailable": sum(1 for c in checks if c["status"] == "unavailable"),
        "failed": sum(1 for c in checks if c["status"] == "failed"),
    }
    exit_code = EXIT_FAIL if counts["failed"] > 0 else EXIT_OK

    payload: dict[str, Any] = {
        "status": "ok" if exit_code == EXIT_OK else "failed",
        "root": root.as_posix(),
        "library_version": read_library_version(root),
        "target_root": target_root.as_posix() if target_root else None,
        "summary": counts,
        "checks": checks,
    }
    return exit_code, payload


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Run read-only diagnostics for docs environment, adapters, registry, and bindings."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--target",
        default=None,
        help="Optional target project root to inspect for managed-block bindings.",
    )
    parser.add_argument(
        "--skip-validate",
        action="store_true",
        help="Skip running validate.py check inside doctor.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary.",
    )
    args = parser.parse_args(argv)

    try:
        root = require_dir(args.root, "docs root")
        target_root = require_dir(args.target, "target workspace") if args.target else None
    except PathSafetyError as exc:
        emit_output({"status": "blocked", "error": str(exc)}, args.json, [f"BLOCKED: {exc}"])
        return EXIT_BLOCKED

    code, payload = run_doctor(
        root=root,
        target_root=target_root,
        skip_validate=args.skip_validate,
    )

    s = payload["summary"]
    lines = [
        f"doctor: {payload['status']} (version={payload['library_version']}, "
        f"ok={s['ok']}, unavailable={s['unavailable']}, failed={s['failed']})"
    ]
    for chk in payload["checks"]:
        lines.append(f"  - [{chk['status'].upper():11s}] {chk['name']}: {chk['detail']}")

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
