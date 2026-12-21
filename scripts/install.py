#!/usr/bin/env python3
"""Deterministic adapter installer for the docs library (helper.install).

Merges only delimited managed blocks (<!-- docs:managed:start --> ...
<!-- docs:managed:end -->) into target host instruction files without
overwriting existing user instructions. Backs up affected files outside the
target repository and writes atomically.
"""

from __future__ import annotations

import argparse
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
    ManagedBlockError,
    PathSafetyError,
    atomic_write_text,
    backup_file,
    configure_stdio,
    default_backup_dir,
    default_repo_root,
    emit_output,
    merge_managed_block,
    read_library_version,
    read_utf8_text,
    require_dir,
    resolve_within,
    sha256_text,
)

_FALLBACK_BODY_TEMPLATE = """## Engineering Documentation Library (`docs`)

- Library root: `{docs_root}`
- Entry bootstrap: read `{docs_root}/AGENTS.md` and `{docs_root}/core/routing.md` before non-trivial tasks.
- Precedence: local `.agents/` overrides take precedence over personal preferences and shared `docs` defaults.
- Session start: honor project pins (`.agents/docs-pin.json` or `.docs-pin`) before checking for compatible updates; preserve dirty or offline clones.
- Commands: use `/init-project` (alias `/initi-project`) or plain text `"Run the docs project initialization workflow"`. Use ordinary language for any unbound command.
- Verification: never claim independent review inside a single session.
"""


def _render_adapter_block(
    docs_root: Path,
    adapter: str,
    docs_root_label: str,
) -> tuple[str, str, str]:
    """Return (full_managed_block, optional_file_prefix, content_sha256)."""
    version = read_library_version(docs_root)
    spec = ADAPTER_SPECS[adapter]
    tmpl_path = docs_root / spec["template_rel"]

    prefix = ""
    if tmpl_path.is_file():
        raw_tmpl, tmpl_err = read_utf8_text(tmpl_path)
        if tmpl_err is not None or raw_tmpl is None:
            raise ManagedBlockError(f"Adapter template is not valid UTF-8 ({spec['template_rel']}): {tmpl_err}")
        raw_tmpl = raw_tmpl.replace("\r\n", "\n")
        if MANAGED_START in raw_tmpl and MANAGED_END in raw_tmpl:
            s_idx = raw_tmpl.index(MANAGED_START)
            e_idx = raw_tmpl.index(MANAGED_END) + len(MANAGED_END)
            prefix = raw_tmpl[:s_idx]
            inner_template = raw_tmpl[s_idx + len(MANAGED_START) : raw_tmpl.index(MANAGED_END)].strip("\n")
        else:
            inner_template = raw_tmpl.strip("\n")
    else:
        inner_template = (
            f"<!-- docs:adapter: {adapter} | docs:source-version: {{{{VERSION}}}} | docs:content-sha256: {{{{SHA256}}}} -->\n"
            + _FALLBACK_BODY_TEMPLATE.format(docs_root="{{DOCS_ROOT}}").strip("\n")
        )

    # Substitute DOCS_ROOT and VERSION first, compute deterministic SHA-256 on body lines
    body_lines = [
        line
        for line in inner_template.split("\n")
        if not line.strip().startswith("<!-- docs:adapter:")
    ]
    rendered_body = (
        "\n".join(body_lines)
        .replace("{{DOCS_ROOT}}", docs_root_label)
        .replace("{{VERSION}}", version)
    )
    digest = sha256_text(rendered_body)[:16]

    header = f"<!-- docs:adapter: {adapter} | docs:source-version: {version} | docs:content-sha256: {digest} -->"
    block = f"{MANAGED_START}\n{header}\n{rendered_body}\n{MANAGED_END}\n"
    return block, prefix, digest


def build_manual_fallback(adapter: str, dest_rel: str, docs_root_label: str) -> list[str]:
    """Return step-by-step manual Markdown fallback instructions."""
    spec = ADAPTER_SPECS[adapter]
    return [
        "Manual Markdown fallback (no Python required):",
        f"1. Back up `{dest_rel}` (if it already exists) to a folder outside the target repository.",
        f"2. Open `{docs_root_label}/{spec['template_rel']}` (or `adapters/{adapter}/README.md`).",
        f"3. Copy the block between `{MANAGED_START}` and `{MANAGED_END}` into `{dest_rel}`, replacing `{{{{DOCS_ROOT}}}}` with `{docs_root_label}`.",
        "4. Preserve all existing instructions outside the managed delimiters.",
        '5. Verify with `/help` and `/doctor`, or plain text: "Run the docs help guide".',
    ]


def run_install(
    *,
    docs_root: Path,
    target_root: Path,
    adapter: str,
    dest_file: str | None = None,
    backup_dir: Path | None = None,
    dry_run: bool = False,
) -> tuple[int, dict[str, Any]]:
    """Execute managed-block installation and return (exit_code, result_dict)."""
    if adapter not in ADAPTER_SPECS:
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": f"Unsupported adapter '{adapter}'. Allowed: {', '.join(sorted(ADAPTER_SPECS))}",
        }

    spec = ADAPTER_SPECS[adapter]
    rel_dest = dest_file if dest_file else spec["default_dest"]
    docs_root_label = docs_root.as_posix()
    manual_fallback = build_manual_fallback(adapter, rel_dest, docs_root_label)

    try:
        resolved_dest = resolve_within(target_root, rel_dest)
    except PathSafetyError as exc:
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": str(exc),
            "adapter": adapter,
            "destination": rel_dest,
            "manual_fallback": manual_fallback,
        }

    if resolved_dest.is_dir():
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": f"Destination is a directory, not a file: {rel_dest}",
            "manual_fallback": manual_fallback,
        }

    try:
        managed_block, file_prefix, content_hash = _render_adapter_block(
            docs_root, adapter, docs_root_label
        )
    except ManagedBlockError as exc:
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": str(exc),
            "adapter": adapter,
            "manual_fallback": manual_fallback,
        }

    existed = resolved_dest.exists()
    existing_text: str | None = None
    if existed:
        existing_text, read_err = read_utf8_text(resolved_dest)
        if read_err is not None:
            return EXIT_BLOCKED, {
                "status": "blocked",
                "error": f"Destination file is not valid UTF-8 ({rel_dest}): {read_err}",
                "destination": resolved_dest.as_posix(),
                "manual_fallback": manual_fallback,
            }

    try:
        merged, action = merge_managed_block(existing_text, managed_block)
    except ManagedBlockError as exc:
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": str(exc),
            "destination": resolved_dest.as_posix(),
            "manual_fallback": manual_fallback,
        }

    # For newly created files that require a host frontmatter prefix (e.g. Cursor .mdc)
    if not existed and file_prefix:
        merged = file_prefix + merged

    backup_path: Path | None = None
    rollback_steps: list[str] = []
    dest_rel_posix = resolved_dest.relative_to(target_root).as_posix()

    if action == "unchanged":
        rollback_steps = ["No changes required; file is already up to date."]
    elif dry_run:
        planned_backup = backup_dir or default_backup_dir("docs-install-backup")
        if existed:
            rollback_steps = [
                f"Dry run only. On apply, backup would be stored under: {planned_backup.as_posix()}",
                f"Rollback would restore `{dest_rel_posix}` from backup.",
            ]
        else:
            rollback_steps = [
                f"Dry run only. On apply, `{dest_rel_posix}` would be created.",
                f"Rollback would remove `{dest_rel_posix}`.",
            ]
    else:
        if existed:
            chosen_backup_dir = backup_dir or default_backup_dir("docs-install-backup")
            backup_path = backup_file(resolved_dest, chosen_backup_dir, dest_rel_posix)
            rollback_steps = [
                f'Restore original file: copy "{backup_path.as_posix()}" to "{resolved_dest.as_posix()}"',
                f"Or manually delete only the `{MANAGED_START}` ... `{MANAGED_END}` block.",
            ]
        else:
            rollback_steps = [
                f'Remove newly created entry file: delete "{resolved_dest.as_posix()}"',
            ]
        atomic_write_text(resolved_dest, merged)

    result: dict[str, Any] = {
        "status": "ok",
        "action": action,
        "dry_run": dry_run,
        "adapter": adapter,
        "docs_root": docs_root_label,
        "docs_version": read_library_version(docs_root),
        "content_sha256": content_hash,
        "target_root": target_root.as_posix(),
        "destination": resolved_dest.as_posix(),
        "destination_relative": dest_rel_posix,
        "changed": action != "unchanged",
        "backup_path": backup_path.as_posix() if backup_path else None,
        "rollback_steps": rollback_steps,
        "manual_fallback": manual_fallback,
    }
    return EXIT_OK, result


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Install or update a managed docs adapter block in a target project."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--target",
        required=True,
        help="Path to the target project workspace.",
    )
    parser.add_argument(
        "--adapter",
        default="generic",
        choices=sorted(ADAPTER_SPECS.keys()),
        help="Host adapter to install (default: generic).",
    )
    parser.add_argument(
        "--dest-file",
        default=None,
        help="Optional relative destination path inside --target overriding adapter default.",
    )
    parser.add_argument(
        "--backup-dir",
        default=None,
        help="Explicit backup directory for overwritten files (defaults to a temp folder outside --target).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned changes without writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary.",
    )
    args = parser.parse_args(argv)

    try:
        docs_root = require_dir(args.root, "docs root")
        target_root = require_dir(args.target, "target workspace")
    except PathSafetyError as exc:
        payload = {"status": "blocked", "error": str(exc)}
        emit_output(payload, args.json, [f"BLOCKED: {exc}"])
        return EXIT_BLOCKED

    backup_dir = Path(args.backup_dir).resolve(strict=False) if args.backup_dir else None
    code, payload = run_install(
        docs_root=docs_root,
        target_root=target_root,
        adapter=args.adapter,
        dest_file=args.dest_file,
        backup_dir=backup_dir,
        dry_run=args.dry_run,
    )

    if code == EXIT_OK:
        lines = [
            f"install: {payload['action']} ({'dry-run' if payload['dry_run'] else 'applied'})",
            f"  adapter:     {payload['adapter']}",
            f"  destination: {payload['destination_relative']}",
            f"  version:     {payload['docs_version']} (sha256: {payload['content_sha256']})",
        ]
        if payload["backup_path"]:
            lines.append(f"  backup:      {payload['backup_path']}")
        lines.append("Rollback:")
        for step in payload["rollback_steps"]:
            lines.append(f"  - {step}")
        lines.extend(payload["manual_fallback"])
    else:
        lines = [f"BLOCKED: {payload.get('error', 'Installation failed')}"]
        for line in payload.get("manual_fallback", []):
            lines.append(line)

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
