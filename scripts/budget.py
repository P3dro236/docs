#!/usr/bin/env python3
"""Context budget estimator for the docs library (helper.budget).

Estimates character, word, line, and token sizes for selected files or the
default startup set (AGENTS.md + core/*.md). Always labels estimation
assumptions explicitly because real tokenizers vary by model.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Any

from _common import (
    EXIT_BLOCKED,
    EXIT_FAIL,
    EXIT_OK,
    PathSafetyError,
    configure_stdio,
    default_repo_root,
    emit_output,
    read_utf8_text,
    require_dir,
    resolve_within,
)


def _select_default_startup_files(root: Path) -> list[Path]:
    """Return default startup context set: AGENTS.md and core/*.md."""
    selected: list[Path] = []
    agents_md = root / "AGENTS.md"
    if agents_md.is_file():
        selected.append(agents_md)
    core_dir = root / "core"
    if core_dir.is_dir():
        for md in sorted(core_dir.glob("*.md"), key=lambda p: p.name):
            if md.is_file():
                selected.append(md)
    return selected


def run_budget(
    *,
    root: Path,
    files: list[str] | None = None,
    chars_per_token: float = 4.0,
    max_tokens: int | None = None,
) -> tuple[int, dict[str, Any]]:
    """Compute context size estimates for selected or startup files."""
    if chars_per_token <= 0:
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": f"--chars-per-token must be positive, got {chars_per_token}",
        }
    if max_tokens is not None and max_tokens <= 0:
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": f"--max-tokens must be positive, got {max_tokens}",
        }

    resolved_targets: list[Path] = []
    if files:
        for raw_spec in files:
            try:
                resolved = resolve_within(root, raw_spec)
            except PathSafetyError as exc:
                return EXIT_BLOCKED, {"status": "blocked", "error": str(exc)}
            if resolved.is_dir():
                for child in sorted(resolved.rglob("*.md"), key=lambda p: p.as_posix()):
                    if child.is_file():
                        resolved_targets.append(child)
            elif resolved.is_file():
                resolved_targets.append(resolved)
            else:
                return EXIT_BLOCKED, {
                    "status": "blocked",
                    "error": f"Selected path does not exist: {raw_spec}",
                }
        selection_mode = "explicit"
    else:
        resolved_targets = _select_default_startup_files(root)
        selection_mode = "startup_default (AGENTS.md + core/*.md)"

    # Deduplicate preserving deterministic sorted order
    unique_paths = sorted(set(resolved_targets), key=lambda p: p.relative_to(root).as_posix())

    per_file: list[dict[str, Any]] = []
    total_bytes = 0
    total_chars = 0
    total_words = 0
    total_lines = 0
    total_tokens_char = 0
    total_tokens_word = 0

    for path in unique_paths:
        text, read_err = read_utf8_text(path)
        if read_err is not None or text is None:
            return EXIT_BLOCKED, {
                "status": "blocked",
                "error": f"{path.relative_to(root).as_posix()}: {read_err}",
            }
        byte_len = len(text.encode("utf-8"))
        char_len = len(text)
        word_len = len(text.split())
        line_len = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        est_tokens_char = math.ceil(char_len / chars_per_token) if char_len else 0
        est_tokens_word = math.ceil(word_len * 1.33) if word_len else 0

        total_bytes += byte_len
        total_chars += char_len
        total_words += word_len
        total_lines += line_len
        total_tokens_char += est_tokens_char
        total_tokens_word += est_tokens_word

        per_file.append(
            {
                "path": path.relative_to(root).as_posix(),
                "bytes": byte_len,
                "chars": char_len,
                "words": word_len,
                "lines": line_len,
                "estimated_tokens_by_chars": est_tokens_char,
                "estimated_tokens_by_words": est_tokens_word,
            }
        )

    exceeded = max_tokens is not None and total_tokens_char > max_tokens
    exit_code = EXIT_FAIL if exceeded else EXIT_OK

    payload: dict[str, Any] = {
        "status": "failed" if exceeded else "ok",
        "root": root.as_posix(),
        "selection_mode": selection_mode,
        "assumptions": {
            "is_estimate": True,
            "chars_per_token": chars_per_token,
            "words_to_tokens_multiplier": 1.33,
            "note": (
                f"Heuristic estimate only (~{chars_per_token:g} chars/token and ~1.33 tokens/word). "
                "Actual token counts vary by model tokenizer."
            ),
        },
        "max_tokens": max_tokens,
        "within_budget": not exceeded,
        "totals": {
            "files": len(per_file),
            "bytes": total_bytes,
            "chars": total_chars,
            "words": total_words,
            "lines": total_lines,
            "estimated_tokens_by_chars": total_tokens_char,
            "estimated_tokens_by_words": total_tokens_word,
        },
        "files": per_file,
    }
    return exit_code, payload


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Estimate context token, word, and character budget for selected docs files."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        default=None,
        help="Optional relative file or directory paths inside --root (defaults to AGENTS.md + core/*.md).",
    )
    parser.add_argument(
        "--chars-per-token",
        type=float,
        default=4.0,
        help="Heuristic characters per token ratio (default: 4.0).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Optional estimated token budget threshold; exit 1 if exceeded.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary.",
    )
    args = parser.parse_args(argv)

    try:
        root = require_dir(args.root, "docs root")
    except PathSafetyError as exc:
        emit_output({"status": "blocked", "error": str(exc)}, args.json, [f"BLOCKED: {exc}"])
        return EXIT_BLOCKED

    code, payload = run_budget(
        root=root,
        files=args.files,
        chars_per_token=args.chars_per_token,
        max_tokens=args.max_tokens,
    )

    if code == EXIT_BLOCKED:
        lines = [f"BLOCKED: {payload.get('error')}"]
    else:
        totals = payload["totals"]
        lines = [
            f"budget: {payload['status']} ({totals['files']} file(s), "
            f"~{totals['estimated_tokens_by_chars']} est. tokens [chars/{args.chars_per_token:g}], "
            f"~{totals['estimated_tokens_by_words']} est. tokens [words*1.33])",
            f"  assumption: {payload['assumptions']['note']}",
        ]
        if args.max_tokens is not None:
            lines.append(
                f"  threshold:  max {args.max_tokens} tokens ({'OK' if payload['within_budget'] else 'EXCEEDED'})"
            )
        for item in payload["files"]:
            lines.append(
                f"  - {item['path']}: ~{item['estimated_tokens_by_chars']} tok "
                f"({item['chars']} chars, {item['words']} words)"
            )

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
