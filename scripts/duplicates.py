#!/usr/bin/env python3
"""Duplicate and topic-overlap detector for the docs library (helper.duplicates).

Computes SHA-256 hashes of normalized Markdown bodies to group identical files
and calculates token/heading Jaccard similarity to suggest overlapping topics.
Read-only: never deletes or modifies any file.
"""

from __future__ import annotations

import argparse
import re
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
    iter_library_markdown,
    parse_frontmatter,
    read_utf8_text,
    require_dir,
    sha256_text,
    strip_code_blocks,
)

_STOPWORDS: frozenset[str] = frozenset(
    {
        "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
        "not", "but", "have", "has", "had", "will", "can", "may", "must", "should",
        "only", "when", "then", "than", "into", "over", "under", "all", "any", "each",
        "use", "used", "using", "its", "their", "your", "our", "you", "they", "more",
        "less", "also", "such", "other", "none", "file", "files", "docs", "markdown",
    }
)


def _normalize_body(body: str) -> str:
    """Normalize Markdown body text for exact duplicate hashing."""
    cleaned = body.replace("\r\n", "\n").replace("\r", "\n").strip().lower()
    return re.sub(r"\s+", " ", cleaned)


def _extract_topic_tokens(title: str, body: str) -> set[str]:
    """Extract informative tokens from title, headings, and prose body."""
    prose = strip_code_blocks(body)
    headings = " ".join(re.findall(r"^#{1,6}\s+(.+)$", prose, flags=re.MULTILINE))
    combined = f"{title} {headings} {prose}".lower()
    raw_tokens = re.findall(r"[a-z][a-z0-9_-]{2,}", combined)
    return {tok for tok in raw_tokens if tok not in _STOPWORDS}


def run_duplicates(
    *,
    root: Path,
    threshold: float = 0.45,
    fail_on_overlap: bool = False,
) -> tuple[int, dict[str, Any]]:
    """Detect exact duplicates and overlapping topics without modifying files."""
    if not (0.0 < threshold <= 1.0):
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": f"Threshold must be in (0.0, 1.0], got {threshold}",
        }

    md_files = iter_library_markdown(root, exclude_rel_paths={"registry/catalog.md"})
    by_hash: dict[str, list[str]] = {}
    doc_records: list[dict[str, Any]] = []

    for md_path in md_files:
        rel_posix = md_path.relative_to(root).as_posix()
        text, read_err = read_utf8_text(md_path)
        if read_err is not None or text is None:
            continue
        fm = parse_frontmatter(text)
        norm = _normalize_body(fm.body)
        if not norm:
            continue
        digest = sha256_text(norm)
        by_hash.setdefault(digest, []).append(rel_posix)

        title = str(fm.data.get("title") or md_path.stem)
        tokens = _extract_topic_tokens(title, fm.body)
        doc_records.append(
            {
                "path": rel_posix,
                "id": str(fm.data.get("id") or rel_posix),
                "sha256": digest,
                "tokens": tokens,
            }
        )

    exact_groups: list[dict[str, Any]] = []
    exact_pairs: set[tuple[str, str]] = set()
    for digest in sorted(by_hash.keys()):
        paths = sorted(by_hash[digest])
        if len(paths) > 1:
            exact_groups.append({"sha256": digest, "files": paths})
            for i in range(len(paths)):
                for j in range(i + 1, len(paths)):
                    exact_pairs.add((paths[i], paths[j]))

    overlaps: list[dict[str, Any]] = []
    for i in range(len(doc_records)):
        a = doc_records[i]
        tok_a: set[str] = a["tokens"]
        if len(tok_a) < 5:
            continue
        for j in range(i + 1, len(doc_records)):
            b = doc_records[j]
            pair_key = (min(a["path"], b["path"]), max(a["path"], b["path"]))
            if pair_key in exact_pairs:
                continue
            tok_b: set[str] = b["tokens"]
            if len(tok_b) < 5:
                continue
            union = tok_a | tok_b
            if not union:
                continue
            inter = tok_a & tok_b
            score = len(inter) / len(union)
            if score >= threshold:
                overlaps.append(
                    {
                        "file_a": pair_key[0],
                        "file_b": pair_key[1],
                        "jaccard": round(score, 4),
                        "shared_tokens": sorted(inter)[:12],
                    }
                )

    overlaps.sort(key=lambda item: (-item["jaccard"], item["file_a"], item["file_b"]))

    has_failure = bool(exact_groups) or (fail_on_overlap and bool(overlaps))
    exit_code = EXIT_FAIL if has_failure else EXIT_OK
    payload: dict[str, Any] = {
        "status": "ok" if exit_code == EXIT_OK else "failed",
        "root": root.as_posix(),
        "files_scanned": len(md_files),
        "threshold": threshold,
        "deleted_files": 0,
        "exact_duplicate_groups": exact_groups,
        "overlapping_topics": overlaps,
    }
    return exit_code, payload


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Detect exact duplicates and overlapping topics without deleting files."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.45,
        help="Jaccard similarity threshold in (0.0, 1.0] for overlap suggestions (default: 0.45).",
    )
    parser.add_argument(
        "--fail-on-overlap",
        action="store_true",
        help="Exit 1 if overlapping topic suggestions are found (in addition to exact duplicates).",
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

    code, payload = run_duplicates(
        root=root,
        threshold=args.threshold,
        fail_on_overlap=args.fail_on_overlap,
    )

    if code == EXIT_BLOCKED:
        lines = [f"BLOCKED: {payload.get('error')}"]
    else:
        lines = [
            f"duplicates: scanned {payload['files_scanned']} files; "
            f"{len(payload['exact_duplicate_groups'])} exact duplicate group(s), "
            f"{len(payload['overlapping_topics'])} overlap suggestion(s) (no files deleted)"
        ]
        for grp in payload["exact_duplicate_groups"]:
            lines.append(f"  - EXACT [{grp['sha256'][:12]}]: {', '.join(grp['files'])}")
        for ov in payload["overlapping_topics"]:
            lines.append(
                f"  - OVERLAP ({ov['jaccard']:.2f}): {ov['file_a']} <-> {ov['file_b']} "
                f"(shared: {', '.join(ov['shared_tokens'][:6])})"
            )

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
