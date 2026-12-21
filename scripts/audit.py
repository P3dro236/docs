#!/usr/bin/env python3
"""Coverage, staleness, and consistency auditor for the docs library (helper.audit).

Checks:
- Coverage against a coverage CSV (--coverage)
- Stale or obsolete references (Phase 0 planning notes, SCOPE.md, TODO/TBD)
- Conflicting frontmatter, duplicate IDs, deprecated targets still referenced
- Missing vendor license/attribution notices
Reports concrete evidence for every finding.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from _common import (
    EXIT_BLOCKED,
    EXIT_FAIL,
    EXIT_OK,
    PathSafetyError,
    as_string_list,
    configure_stdio,
    default_repo_root,
    emit_output,
    iter_library_markdown,
    parse_frontmatter,
    read_utf8_text,
    require_dir,
    strip_code_blocks,
)

STALE_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    (
        "audit.stale_phase0_ref",
        re.compile(r"\b(?:docs-phase-0|proposed-structure|SCOPE\.md)\b"),
        "Reference to Phase 0 planning scaffold inside shared library file",
    ),
    (
        "audit.placeholder_text",
        re.compile(r"\b(?:TODO|FIXME|TBD|Replace me|Planning note only)\b"),
        "Unresolved placeholder or stub marker found in prose",
    ),
]

VENDOR_NOTICE_PREFIXES: tuple[str, ...] = (
    "license",
    "notice",
    "attribution",
    "copying",
    "provenance",
)


@dataclass
class AuditFinding:
    """Single audit finding with explicit evidence."""

    category: str
    rule: str
    location: str
    evidence: str
    message: str


def _audit_coverage_csv(
    root: Path,
    coverage_path: Path,
    indexed_ids: dict[str, str],
    findings: list[AuditFinding],
    strict_release: bool = False,
) -> dict[str, int]:
    """Check coverage CSV rows against files and indexed IDs in root."""
    stats = {"total_rows": 0, "covered_files_found": 0, "missing_files": 0, "unassessed": 0}
    with coverage_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row_num, row in enumerate(reader, start=2):
            cid = (row.get("id") or "").strip()
            if not cid:
                continue
            stats["total_rows"] += 1
            status = (row.get("status") or "").strip().lower()
            canonical = (row.get("canonical_path") or "").strip()
            suggested = (row.get("suggested_path") or "").strip()
            target_rel = canonical or suggested

            if status in ("inapplicable", "blocked"):
                continue

            file_exists = bool(target_rel) and (root / target_rel).is_file()
            id_indexed = cid in indexed_ids

            if status == "unassessed" or not status:
                stats["unassessed"] += 1
                findings.append(
                    AuditFinding(
                        category="coverage",
                        rule="audit.coverage_unassessed",
                        location=f"{coverage_path.name}:row {row_num}",
                        evidence=f"id={cid}, status='{status or 'empty'}', target='{target_rel}'",
                        message=f"Coverage row '{cid}' is still unassessed.",
                    )
                )

            if strict_release and status == "partial":
                findings.append(
                    AuditFinding(
                        category="release",
                        rule="audit.coverage_partial",
                        location=f"{coverage_path.name}:row {row_num}",
                        evidence=f"id={cid}, status='{status}', gap='{(row.get('gap') or '').strip()}'",
                        message=f"Coverage row '{cid}' is still partial.",
                    )
                )

            if not file_exists and not id_indexed:
                stats["missing_files"] += 1
                findings.append(
                    AuditFinding(
                        category="coverage",
                        rule="audit.coverage_gap",
                        location=f"{coverage_path.name}:row {row_num}",
                        evidence=f"id={cid}, expected_path='{target_rel}' not found and id not indexed",
                        message=f"Coverage item '{cid}' has no backing file in library.",
                    )
                )
            else:
                stats["covered_files_found"] += 1
    return stats


def run_audit(
    *,
    root: Path,
    coverage_csv: Path | None = None,
    strict_release: bool = False,
) -> tuple[int, dict[str, Any]]:
    """Run library audit and return (exit_code, payload)."""
    if coverage_csv is not None and not coverage_csv.is_file():
        return EXIT_BLOCKED, {
            "status": "blocked",
            "error": f"Coverage CSV does not exist: {coverage_csv}",
        }

    findings: list[AuditFinding] = []
    md_files = iter_library_markdown(root, exclude_rel_paths={"registry/catalog.md"})

    indexed_ids: dict[str, str] = {}
    status_by_id: dict[str, str] = {}
    references_by_file: dict[str, list[str]] = {}

    for md_path in md_files:
        rel_posix = md_path.relative_to(root).as_posix()
        text, read_err = read_utf8_text(md_path)
        if read_err is not None or text is None:
            findings.append(
                AuditFinding(
                    category="encoding",
                    rule="audit.invalid_utf8",
                    location=rel_posix,
                    evidence=read_err or "UnicodeDecodeError",
                    message="File is not valid UTF-8.",
                )
            )
            continue
        fm = parse_frontmatter(text)

        cid = str(fm.data.get("id") or "").strip()
        status = str(fm.data.get("status") or "").strip().lower()

        if cid:
            if cid in indexed_ids:
                findings.append(
                    AuditFinding(
                        category="conflict",
                        rule="audit.duplicate_id",
                        location=rel_posix,
                        evidence=f"id='{cid}' conflicts with {indexed_ids[cid]}",
                        message=f"Conflicting duplicate canonical ID '{cid}'.",
                    )
                )
            else:
                indexed_ids[cid] = rel_posix
                status_by_id[cid] = status

        if strict_release and status == "partial":
            findings.append(
                AuditFinding(
                    category="release",
                    rule="audit.partial_status",
                    location=f"{rel_posix}:{fm.field_lines.get('status', 1)}",
                    evidence=f"status: {status}",
                    message="File still has status 'partial'; a release needs it completed or accepted.",
                )
            )

        if status == "draft" and not rel_posix.startswith("templates/"):
            findings.append(
                AuditFinding(
                    category="conflict",
                    rule="audit.draft_status",
                    location=f"{rel_posix}:{fm.field_lines.get('status', 1)}",
                    evidence=f"status: {status}",
                    message="Library file still has status 'draft'.",
                )
            )

        refs = as_string_list(fm.data.get("depends_on")) + as_string_list(fm.data.get("requires")) + as_string_list(fm.data.get("related"))
        references_by_file[rel_posix] = refs

        # Scan prose (outside code blocks) for stale or placeholder markers
        prose = strip_code_blocks(fm.body)
        # Skip template files when checking placeholder markers
        if not rel_posix.startswith("templates/"):
            for offset, line in enumerate(prose.split("\n")):
                line_no = fm.body_start_line + offset
                for rule, pattern, msg in STALE_PATTERNS:
                    m = pattern.search(line)
                    if m:
                        findings.append(
                            AuditFinding(
                                category="staleness",
                                rule=rule,
                                location=f"{rel_posix}:{line_no}",
                                evidence=f"matched '{m.group(0)}' on line {line_no}",
                                message=msg,
                            )
                        )

    # Flag active files referencing deprecated IDs
    for rel_posix, refs in sorted(references_by_file.items()):
        for ref in refs:
            if status_by_id.get(ref) == "deprecated":
                findings.append(
                    AuditFinding(
                        category="conflict",
                        rule="audit.deprecated_reference",
                        location=rel_posix,
                        evidence=f"references deprecated id '{ref}' ({indexed_ids.get(ref, 'unknown')})",
                        message=f"File references deprecated ID '{ref}'.",
                    )
                )

    # Check vendor/ attribution notices
    vendor_dir = root / "vendor"
    if vendor_dir.is_dir():
        for child in sorted(vendor_dir.iterdir(), key=lambda p: p.name):
            if child.name.startswith(".") or not child.is_dir():
                continue
            files = [p for p in child.rglob("*") if p.is_file()]
            has_notice = any(p.name.lower().startswith(VENDOR_NOTICE_PREFIXES) for p in files)
            if not has_notice:
                rel_vendor = child.relative_to(root).as_posix()
                findings.append(
                    AuditFinding(
                        category="vendor",
                        rule="audit.vendor_missing_notice",
                        location=rel_vendor,
                        evidence=f"files={sorted(p.name for p in files[:5])}",
                        message="Vendor subdirectory has no LICENSE/NOTICE/ATTRIBUTION file.",
                    )
                )

    coverage_stats: dict[str, int] | None = None
    if coverage_csv is not None:
        coverage_stats = _audit_coverage_csv(root, coverage_csv, indexed_ids, findings, strict_release)

    exit_code = EXIT_OK if not findings else EXIT_FAIL
    payload: dict[str, Any] = {
        "status": "ok" if exit_code == EXIT_OK else "failed",
        "root": root.as_posix(),
        "files_scanned": len(md_files),
        "coverage_stats": coverage_stats,
        "finding_count": len(findings),
        "findings": [asdict(f) for f in findings],
    }
    return exit_code, payload


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Audit coverage gaps, stale references, conflicting frontmatter, and vendor notices."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--coverage",
        default=None,
        help="Optional path to a COVERAGE.csv file to audit against the library.",
    )
    parser.add_argument(
        "--strict-release",
        action="store_true",
        help="Also fail on status 'partial' in files and coverage rows.",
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

    cov_path = Path(args.coverage).resolve(strict=False) if args.coverage else None
    code, payload = run_audit(root=root, coverage_csv=cov_path, strict_release=args.strict_release)

    if code == EXIT_BLOCKED:
        lines = [f"BLOCKED: {payload.get('error')}"]
    else:
        lines = [
            f"audit: {payload['status']} ({payload['files_scanned']} files scanned, {payload['finding_count']} finding(s))"
        ]
        if payload["coverage_stats"]:
            cs = payload["coverage_stats"]
            lines.append(
                f"  coverage: {cs['covered_files_found']}/{cs['total_rows']} backed, "
                f"{cs['missing_files']} missing, {cs['unassessed']} unassessed"
            )
        for item in payload["findings"]:
            lines.append(
                f"  - [{item['rule']}] {item['location']}: {item['message']} (evidence: {item['evidence']})"
            )

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
