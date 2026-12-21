#!/usr/bin/env python3
"""Safe release pin and update resolver for the docs library (helper.update).

Resolves local library VERSION, project pin files (.agents/docs-pin.json or
.docs-pin), and Git working-tree/remote state without overwriting dirty or
offline clones. Runs in safe dry-run mode by default.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from _common import (
    EXIT_BLOCKED,
    EXIT_OK,
    PathSafetyError,
    configure_stdio,
    default_repo_root,
    emit_output,
    read_library_version,
    read_utf8_text,
    redact_url_credentials,
    require_dir,
    resolve_within,
)


def _run_git(cwd: Path, args: list[str]) -> tuple[int, str, str]:
    """Run a read-only git command safely without exposing credentials."""
    git_bin = shutil.which("git")
    if not git_bin:
        return -1, "", "git executable not found"
    try:
        proc = subprocess.run(
            [git_bin, *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, "", str(exc)


def _resolve_pin_file(search_roots: list[Path]) -> dict[str, Any] | None:
    """Resolve project pin from .agents/docs-pin.json or .docs-pin."""
    candidates = (".agents/docs-pin.json", ".docs-pin")
    for base in search_roots:
        for rel in candidates:
            try:
                p = resolve_within(base, rel)
            except PathSafetyError:
                continue
            if not p.is_file():
                continue
            raw_text, read_err = read_utf8_text(p)
            if read_err is not None or raw_text is None:
                return {
                    "source": p.as_posix(),
                    "version": None,
                    "error": f"Pin file is not valid UTF-8: {read_err}",
                }
            raw = raw_text.strip()
            if p.suffix == ".json":
                try:
                    obj = json.loads(raw)
                    if isinstance(obj, dict):
                        pin_val = str(obj.get("version") or obj.get("pin") or obj.get("revision") or "").strip()
                        return {
                            "source": p.as_posix(),
                            "version": pin_val or None,
                            "raw_keys": sorted(obj.keys()),
                        }
                except json.JSONDecodeError as exc:
                    return {
                        "source": p.as_posix(),
                        "version": None,
                        "error": f"Invalid JSON in pin file: {exc}",
                    }
            else:
                first_line = raw.splitlines()[0].strip() if raw else ""
                return {"source": p.as_posix(), "version": first_line or None}
    return None


def _inspect_git_state(root: Path) -> dict[str, Any]:
    """Inspect local git repo state strictly read-only."""
    if not shutil.which("git"):
        return {"available": False, "is_repo": False, "reason": "git unavailable"}

    rc, inside, _ = _run_git(root, ["rev-parse", "--is-inside-work-tree"])
    if rc != 0 or inside.lower() != "true":
        return {"available": True, "is_repo": False, "reason": "not a git working tree"}

    _, branch, _ = _run_git(root, ["rev-parse", "--abbrev-ref", "HEAD"])
    rc_head, head_sha, _ = _run_git(root, ["rev-parse", "HEAD"])
    if rc_head != 0:
        head_sha = ""
    _, porcelain, _ = _run_git(root, ["status", "--porcelain"])
    dirty_files = [line for line in porcelain.splitlines() if line.strip()]

    _, remotes_raw, _ = _run_git(root, ["remote", "-v"])
    remotes: list[str] = []
    for line in remotes_raw.splitlines():
        if line.strip():
            remotes.append(redact_url_credentials(line.strip()))

    _, tags_raw, _ = _run_git(root, ["tag", "--sort=-v:refname"])
    local_tags = [t.strip() for t in tags_raw.splitlines() if t.strip()][:10]

    return {
        "available": True,
        "is_repo": True,
        "branch": branch or None,
        "head": head_sha or None,
        "is_dirty": bool(dirty_files),
        "dirty_count": len(dirty_files),
        "has_remote": bool(remotes),
        "remotes": remotes,
        "local_tags": local_tags,
    }


def run_update(
    *,
    root: Path,
    project_root: Path | None = None,
    explicit_pin: str | None = None,
    dry_run: bool = True,
) -> tuple[int, dict[str, Any]]:
    """Resolve library version, pin precedence, and safe update plan."""
    local_version = read_library_version(root)
    search_roots = [project_root, root] if project_root is not None else [root]
    pin_info = _resolve_pin_file(search_roots)

    if pin_info and pin_info.get("error"):
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": pin_info["error"],
            "pin_source": pin_info["source"],
        }

    effective_pin = explicit_pin.strip() if explicit_pin else (pin_info.get("version") if pin_info else None)
    git_state = _inspect_git_state(root)

    # Determine safe action without ever destroying dirty or offline clones
    preserved_local_state = True
    rollback_steps: list[str] = []

    if effective_pin:
        state = "pinned"
        recommendation = (
            f"Project pin '{effective_pin}' takes precedence over automatic advancement. "
            f"Retain pinned release '{effective_pin}' (local VERSION={local_version}); "
            "use a separate checkout/cache if other projects advance."
        )
        rollback_steps = [
            "No files were modified; pin prevented automatic advancement.",
            f"To change release explicitly, update pin file ({pin_info['source'] if pin_info else 'CLI --pin'}) after review.",
        ]
        exit_code = EXIT_OK
    elif not git_state.get("available") or not git_state.get("is_repo"):
        state = "offline_preserved"
        recommendation = (
            f"Git repository unavailable ({git_state.get('reason')}). "
            f"Preserving last known good local library version {local_version}."
        )
        rollback_steps = ["No files modified; local clone preserved as-is."]
        exit_code = EXIT_OK
    elif git_state.get("is_dirty"):
        state = "dirty_preserved"
        recommendation = (
            f"Working tree has {git_state['dirty_count']} uncommitted change(s). "
            "Preserving local work without fetching or fast-forwarding."
        )
        rollback_steps = [
            "No files modified; dirty working tree was preserved untouched.",
            "Commit or stash local changes before attempting a fast-forward update.",
        ]
        exit_code = EXIT_OK if dry_run else EXIT_BLOCKED
    elif not git_state.get("has_remote"):
        state = "offline_preserved"
        recommendation = (
            f"No Git remote configured (offline/local clone). "
            f"Preserving last known good version {local_version}."
        )
        rollback_steps = ["No files modified; offline clone preserved."]
        exit_code = EXIT_OK
    else:
        state = "ready_for_checked_update"
        head_short = (git_state.get("head") or "HEAD")[:12]
        recommendation = (
            f"Clean clone at version {local_version} ({head_short}) with remote configured. "
            "To update safely: fetch from trusted remote without merging, inspect diff for "
            "executable hooks/scripts, validate in isolation, then fast-forward (--ff-only)."
        )
        rollback_steps = [
            f"Record current commit ({head_short}) before fast-forwarding.",
            f"Roll back to previous validated release with: git checkout {head_short}",
        ]
        exit_code = EXIT_OK

    payload: dict[str, Any] = {
        "status": "ok" if exit_code == EXIT_OK else "blocked",
        "dry_run": dry_run,
        "state": state,
        "root": root.as_posix(),
        "project_root": project_root.as_posix() if project_root else None,
        "local_version": local_version,
        "effective_pin": effective_pin,
        "pin_source": pin_info["source"] if pin_info else ("cli:--pin" if explicit_pin else None),
        "preserved_local_state": preserved_local_state,
        "git": git_state,
        "recommendation": recommendation,
        "rollback_steps": rollback_steps,
    }
    return exit_code, payload


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Resolve local docs version, project pin, and safe update state."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library clone root.",
    )
    parser.add_argument(
        "--project",
        default=None,
        help="Optional target project root to inspect for .agents/docs-pin.json or .docs-pin.",
    )
    parser.add_argument(
        "--pin",
        default=None,
        help="Optional explicit pin override string.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Inspect and report safe update action without modifying the clone (default).",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Request update check in apply mode (still blocks on dirty trees and respects pins).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary.",
    )
    args = parser.parse_args(argv)

    try:
        root = require_dir(args.root, "docs root")
        project_root = require_dir(args.project, "project root") if args.project else None
    except PathSafetyError as exc:
        emit_output({"status": "blocked", "error": str(exc)}, args.json, [f"BLOCKED: {exc}"])
        return EXIT_BLOCKED

    effective_dry_run = not args.apply
    code, payload = run_update(
        root=root,
        project_root=project_root,
        explicit_pin=args.pin,
        dry_run=effective_dry_run,
    )

    if code == EXIT_BLOCKED and "error" in payload:
        lines = [f"BLOCKED: {payload['error']}"]
    else:
        lines = [
            f"update: state={payload['state']} (local_version={payload['local_version']}, "
            f"pin={payload['effective_pin'] or 'none'}, dry_run={payload['dry_run']})",
            f"  action: {payload['recommendation']}",
            "Rollback:",
        ]
        for step in payload["rollback_steps"]:
            lines.append(f"  - {step}")

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
