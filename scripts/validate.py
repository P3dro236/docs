#!/usr/bin/env python3
"""Deterministic validator for the docs library (helper.validate).

Checks:
- Required YAML frontmatter keys (id, title, kind, status)
- Unique canonical IDs
- Valid relative Markdown links (flags dangling links and absolute FS paths)
- Directory-to-kind contracts
- Vendor attribution/license notices in vendor/
- Acyclic depends_on graph (cycles in related are explicitly allowed)
- Sensitive content (API keys, private keys, .env secrets, local user paths)
- English-language prose heuristic
- Control characters and LaTeX commands damaged by escape decoding
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from _common import (
    EXIT_BLOCKED,
    EXIT_FAIL,
    EXIT_OK,
    IGNORED_DIRS,
    ROOT_FRONTMATTER_EXEMPT,
    PathSafetyError,
    as_string_list,
    check_english_heuristic,
    configure_stdio,
    default_repo_root,
    emit_output,
    extract_markdown_links,
    is_absolute_fs_link,
    is_external_url,
    iter_library_markdown,
    parse_frontmatter,
    read_utf8_text,
    require_dir,
    resolve_within,
    scan_sensitive_content,
    scan_text_integrity,
    strip_link_fragment,
)

REQUIRED_FRONTMATTER_KEYS: tuple[str, ...] = ("id", "title", "kind", "status")

# Expected frontmatter 'kind' values by top-level directory (non-README files)
DIRECTORY_KIND_CONTRACTS: dict[str, set[str]] = {
    "core": {"core", "policy", "area", "control"},
    "knowledge": {"knowledge", "area"},
    "skills": {"skill", "area"},
    "workflows": {"workflow", "area"},
    "agents": {"role", "agent", "area"},
    "commands": {"command", "area"},
    "templates": {"template", "area"},
    "adapters": {"adapter", "area"},
    "integrations": {"integration", "area"},
    "prompts": {"prompt", "area"},
    "maintenance": {"maintenance", "policy", "area"},
    "registry": {"registry", "control", "area"},
    "scripts": {"area", "helper"},
    "vendor": {"area", "vendor"},
}

VENDOR_NOTICE_PREFIXES: tuple[str, ...] = (
    "license",
    "notice",
    "attribution",
    "copying",
    "provenance",
)


@dataclass
class ValidationFinding:
    """Single validation issue with exact offending file, line/field, and rule."""

    severity: str  # "error" or "warning"
    rule: str
    file: str
    line: int | None
    field: str | None
    message: str


def _detect_dependency_cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    """Find directed cycles in depends_on graph using 3-color DFS."""
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {node: WHITE for node in graph}
    stack: list[str] = []
    cycles: list[list[str]] = []
    seen_cycles: set[tuple[str, ...]] = set()

    def dfs(node: str) -> None:
        color[node] = GRAY
        stack.append(node)
        for neighbor in sorted(graph.get(node, [])):
            if neighbor not in color:
                continue
            if color[neighbor] == GRAY:
                idx = stack.index(neighbor)
                cycle = stack[idx:] + [neighbor]
                # Canonicalize rotation to avoid duplicate cycle reports
                core = cycle[:-1]
                min_pos = core.index(min(core))
                sig = tuple(core[min_pos:] + core[:min_pos])
                if sig not in seen_cycles:
                    seen_cycles.add(sig)
                    cycles.append(cycle)
            elif color[neighbor] == WHITE:
                dfs(neighbor)
        stack.pop()
        color[node] = BLACK

    for node in sorted(graph.keys()):
        if color[node] == WHITE:
            dfs(node)
    return cycles


def _is_vendor_notice_file(rel_posix: str) -> bool:
    """Return True for license/notice/attribution files under vendor/."""
    parts = Path(rel_posix).parts
    if len(parts) < 2 or parts[0] != "vendor":
        return False
    return parts[-1].lower().startswith(VENDOR_NOTICE_PREFIXES)


def _check_vendor_notices(root: Path, findings: list[ValidationFinding]) -> None:
    """Verify every subdirectory under vendor/ has license/attribution evidence."""
    vendor_dir = root / "vendor"
    if not vendor_dir.is_dir():
        return
    for entry in sorted(vendor_dir.iterdir(), key=lambda p: p.name):
        if entry.name.startswith(".") or not entry.is_dir():
            continue
        rel_dir = entry.relative_to(root).as_posix()
        children = [p for p in entry.rglob("*") if p.is_file()]
        has_notice_file = any(
            p.name.lower().startswith(VENDOR_NOTICE_PREFIXES) for p in children
        )
        has_readme_attribution = False
        readme = entry / "README.md"
        if readme.is_file():
            raw_txt, read_err = read_utf8_text(readme)
            if read_err is None and raw_txt is not None:
                txt = raw_txt.lower()
                if "license" in txt and ("upstream" in txt or "source" in txt or "attribution" in txt or "copyright" in txt):
                    has_readme_attribution = True
        if not (has_notice_file or has_readme_attribution):
            findings.append(
                ValidationFinding(
                    severity="error",
                    rule="vendor.notice",
                    file=rel_dir,
                    line=None,
                    field=None,
                    message="Vendor package directory is missing a LICENSE/NOTICE/ATTRIBUTION file or README attribution notice.",
                )
            )


def _check_env_files(root: Path, findings: list[ValidationFinding]) -> None:
    """Flag any .env secret files inside the repository root."""
    ignored = set(IGNORED_DIRS)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in ignored and not d.startswith("."))
        for fname in sorted(filenames):
            lower = fname.lower()
            if lower == ".env" or (lower.startswith(".env.") and not lower.endswith(".example") and not lower.endswith(".sample")):
                rel = (Path(dirpath) / fname).relative_to(root).as_posix()
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="security.env_file",
                        file=rel,
                        line=None,
                        field=None,
                        message="Environment secret file (.env) must not exist in shared library clone.",
                    )
                )


def run_validate(
    *,
    root: Path,
    check_english: bool = True,
    check_vendor: bool = True,
) -> tuple[int, dict[str, Any]]:
    """Run full validation suite on root and return (exit_code, payload)."""
    findings: list[ValidationFinding] = []
    md_files = iter_library_markdown(root)

    seen_ids: dict[str, str] = {}
    id_to_file: dict[str, str] = {}
    depends_graph: dict[str, list[str]] = {}
    depends_lines: dict[str, int | None] = {}
    covers_owner: dict[str, str] = {}
    checked_count = 0

    for md_path in md_files:
        checked_count += 1
        rel_posix = md_path.relative_to(root).as_posix()
        text, read_err = read_utf8_text(md_path)
        if read_err is not None or text is None:
            findings.append(
                ValidationFinding(
                    severity="error",
                    rule="encoding.utf8",
                    file=rel_posix,
                    line=1,
                    field="encoding",
                    message=read_err or "Invalid UTF-8 encoding.",
                )
            )
            continue
        fm = parse_frontmatter(text)

        is_frontmatter_exempt = (
            rel_posix in ROOT_FRONTMATTER_EXEMPT or _is_vendor_notice_file(rel_posix)
        )

        # 1. Frontmatter parsing & required keys
        if fm.errors:
            for err in fm.errors:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="frontmatter.syntax",
                        file=rel_posix,
                        line=1,
                        field=None,
                        message=err,
                    )
                )

        if not fm.has_frontmatter:
            if not is_frontmatter_exempt:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="frontmatter.missing",
                        file=rel_posix,
                        line=1,
                        field="frontmatter",
                        message="Missing required YAML frontmatter block.",
                    )
                )
        else:
            for req_key in REQUIRED_FRONTMATTER_KEYS:
                val = fm.data.get(req_key)
                if val is None or (isinstance(val, str) and not val.strip()):
                    findings.append(
                        ValidationFinding(
                            severity="error",
                            rule="frontmatter.required",
                            file=rel_posix,
                            line=fm.field_lines.get(req_key, 1),
                            field=req_key,
                            message=f"Missing or empty required frontmatter key '{req_key}'.",
                        )
                    )

            cid_raw = fm.data.get("id")
            if isinstance(cid_raw, str) and cid_raw.strip():
                cid = cid_raw.strip()
                if cid in seen_ids:
                    findings.append(
                        ValidationFinding(
                            severity="error",
                            rule="id.duplicate",
                            file=rel_posix,
                            line=fm.field_lines.get("id", 1),
                            field="id",
                            message=f"Duplicate canonical id '{cid}' (already defined in {seen_ids[cid]}).",
                        )
                    )
                else:
                    seen_ids[cid] = rel_posix
                    id_to_file[cid] = rel_posix
                    deps = as_string_list(fm.data.get("depends_on")) + as_string_list(fm.data.get("requires"))
                    depends_graph[cid] = sorted(set(deps))
                    for topic in as_string_list(fm.data.get("covers")):
                        covers_owner.setdefault(topic, cid)
                    depends_lines[cid] = fm.field_lines.get("depends_on") or fm.field_lines.get("requires")

            # 2. Directory contract check
            parts = Path(rel_posix).parts
            if len(parts) >= 2:
                top_dir = parts[0]
                kind_val = str(fm.data.get("kind") or "").strip().lower()
                if top_dir in DIRECTORY_KIND_CONTRACTS and kind_val:
                    allowed_kinds = DIRECTORY_KIND_CONTRACTS[top_dir]
                    if kind_val not in allowed_kinds:
                        findings.append(
                            ValidationFinding(
                                severity="error",
                                rule="contract.directory_kind",
                                file=rel_posix,
                                line=fm.field_lines.get("kind", 1),
                                field="kind",
                                message=f"Kind '{kind_val}' violates directory contract for '{top_dir}/' (allowed: {sorted(allowed_kinds)}).",
                            )
                        )
                    if top_dir == "skills" and len(parts) == 3 and parts[2] == "SKILL.md" and kind_val != "skill":
                        findings.append(
                            ValidationFinding(
                                severity="error",
                                rule="contract.skill_file",
                                file=rel_posix,
                                line=fm.field_lines.get("kind", 1),
                                field="kind",
                                message="Files at skills/<name>/SKILL.md must declare kind: skill.",
                            )
                        )

        # 3. Relative link validation
        for link in extract_markdown_links(fm.body, start_line=fm.body_start_line):
            target = link.target
            if is_external_url(target):
                continue
            if is_absolute_fs_link(target):
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="link.absolute_path",
                        file=rel_posix,
                        line=link.line,
                        field="link",
                        message=f"Absolute filesystem link is forbidden: '{target}'. Use relative paths.",
                    )
                )
                continue
            rel_target = strip_link_fragment(target)
            if not rel_target:
                continue
            try:
                resolved = resolve_within(root, md_path.parent / rel_target)
            except PathSafetyError:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="link.escapes_root",
                        file=rel_posix,
                        line=link.line,
                        field="link",
                        message=f"Relative link escapes library root: '{target}'.",
                    )
                )
                continue
            if not resolved.exists():
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="link.dangling",
                        file=rel_posix,
                        line=link.line,
                        field="link",
                        message=f"Dangling relative link target does not exist: '{target}'.",
                    )
                )

        # 4. Sensitive content & local path scan (never prints matched secret)
        for line_no, rule, desc in scan_sensitive_content(text):
            findings.append(
                ValidationFinding(
                    severity="error",
                    rule=rule,
                    file=rel_posix,
                    line=line_no,
                    field=None,
                    message=desc,
                )
            )

        # Raw bytes: read_text() would translate a lone CR into LF and hide it.
        for line_no, rule, desc in scan_text_integrity(md_path.read_bytes().decode("utf-8")):
            findings.append(
                ValidationFinding(
                    severity="error",
                    rule=rule,
                    file=rel_posix,
                    line=line_no,
                    field=None,
                    message=desc,
                )
            )

        # 5. English prose heuristic check
        if check_english:
            is_en, ratio, hit_count = check_english_heuristic(fm.body)
            if not is_en:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="language.non_english",
                        file=rel_posix,
                        line=fm.body_start_line,
                        field="body",
                        message=f"Prose appears non-English (non-English marker ratio={ratio:.2%}, matches={hit_count}). Shared library files must be in English.",
                    )
                )

    # 6. Dependency integrity & cycle checks (depends_on ONLY; related cycles are allowed)
    # Resolve covered topics to the article that owns them, so cycles through them are still found.
    depends_graph = {
        src: sorted({dep if dep in seen_ids else covers_owner.get(dep, dep) for dep in deps})
        for src, deps in depends_graph.items()
    }
    for src_id in sorted(depends_graph.keys()):
        for dep_id in depends_graph[src_id]:
            if dep_id not in seen_ids:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        rule="dependency.dangling",
                        file=id_to_file.get(src_id, "<graph>"),
                        line=depends_lines.get(src_id),
                        field="depends_on",
                        message=f"Dangling dependency ID '{dep_id}' in depends_on does not exist in library.",
                    )
                )

    cycles = _detect_dependency_cycles(depends_graph)
    for cycle in cycles:
        start_id = cycle[0]
        findings.append(
            ValidationFinding(
                severity="error",
                rule="dependency.cycle",
                file=id_to_file.get(start_id, "<graph>"),
                line=None,
                field="depends_on",
                message=f"Dependency cycle detected in depends_on: {' -> '.join(cycle)}",
            )
        )

    # 7. Vendor attribution & .env checks
    if check_vendor:
        _check_vendor_notices(root, findings)
    _check_env_files(root, findings)

    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warning"]
    exit_code = EXIT_OK if not errors else EXIT_FAIL

    payload: dict[str, Any] = {
        "status": "ok" if exit_code == EXIT_OK else "failed",
        "root": root.as_posix(),
        "files_checked": checked_count,
        "ids_checked": len(seen_ids),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "findings": [asdict(f) for f in findings],
    }
    return exit_code, payload


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Validate docs frontmatter, IDs, links, contracts, cycles, secrets, and English prose."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--no-english-check",
        action="store_true",
        help="Disable English-language prose heuristic.",
    )
    parser.add_argument(
        "--no-vendor-check",
        action="store_true",
        help="Disable vendor/ attribution notice check.",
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

    code, payload = run_validate(
        root=root,
        check_english=not args.no_english_check,
        check_vendor=not args.no_vendor_check,
    )

    lines = [
        f"validate: {payload['status']} ({payload['files_checked']} files, {payload['ids_checked']} IDs, {payload['error_count']} errors, {payload['warning_count']} warnings)"
    ]
    for item in payload["findings"]:
        loc = item["file"]
        if item["line"] is not None:
            loc += f":{item['line']}"
        field_part = f" [{item['field']}]" if item["field"] else ""
        lines.append(f"  - {item['severity'].upper()} ({item['rule']}) {loc}{field_part}: {item['message']}")

    emit_output(payload, args.json, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
