#!/usr/bin/env python3
"""Topic dependency and link graph builder for the docs library (helper.graph).

Derives Mermaid and JSON topic graphs from frontmatter relations (depends_on,
related) and relative Markdown links, and lists notes unreachable from root
entrypoints (README.md, AGENTS.md, core/README.md). Cycles in `related` are
explicitly permitted.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import deque
from pathlib import Path
from typing import Any

from _common import (
    EXIT_BLOCKED,
    EXIT_OK,
    PathSafetyError,
    as_string_list,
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
    strip_link_fragment,
)

DEFAULT_ENTRYPOINTS: tuple[str, ...] = ("README.md", "AGENTS.md", "core/README.md")


def _mermaid_node_id(raw_id: str) -> str:
    """Convert a canonical ID or path into a valid Mermaid identifier."""
    safe = re.sub(r"[^A-Za-z0-9_]", "_", raw_id)
    if not safe or safe[0].isdigit():
        safe = f"n_{safe}"
    return safe


def _render_mermaid(nodes: list[dict[str, Any]], edges: list[dict[str, str]]) -> str:
    """Render a deterministic Mermaid flowchart LR diagram with quoted labels."""
    lines = ["flowchart LR"]
    id_map: dict[str, str] = {}
    for node in nodes:
        mid = _mermaid_node_id(node["id"])
        id_map[node["id"]] = mid
        label = node["title"].replace('"', "'")
        lines.append(f'  {mid}["{node["id"]}: {label}"]')

    arrow_by_rel = {
        "depends_on": "-->|depends_on|",
        "related": "-.->|related|",
        "link": "-->|link|",
    }
    for edge in edges:
        src = id_map.get(edge["source"], _mermaid_node_id(edge["source"]))
        dst = id_map.get(edge["target"], _mermaid_node_id(edge["target"]))
        arrow = arrow_by_rel.get(edge["relation"], "-->")
        lines.append(f"  {src} {arrow} {dst}")
    return "\n".join(lines)


def build_graph(
    *,
    root: Path,
    entrypoints: list[str] | None = None,
) -> dict[str, Any]:
    """Build topic graph, reachability sets, and Mermaid representation."""
    md_files = iter_library_markdown(root, exclude_rel_paths={"registry/catalog.md"})
    nodes_by_id: dict[str, dict[str, Any]] = {}
    path_to_id: dict[str, str] = {}
    raw_links: dict[str, list[str]] = {}

    for md_path in md_files:
        rel_posix = md_path.relative_to(root).as_posix()
        text, read_err = read_utf8_text(md_path)
        if read_err is not None or text is None:
            continue
        fm = parse_frontmatter(text)
        cid = str(fm.data.get("id") or rel_posix).strip()
        title = str(fm.data.get("title") or md_path.stem).strip()
        kind = str(fm.data.get("kind") or fm.data.get("type") or "document").strip()
        deps = sorted(set(as_string_list(fm.data.get("depends_on")) + as_string_list(fm.data.get("requires"))))
        rels = sorted(set(as_string_list(fm.data.get("related"))))

        path_to_id[rel_posix] = cid
        nodes_by_id[cid] = {
            "id": cid,
            "title": title,
            "kind": kind,
            "path": rel_posix,
            "depends_on": deps,
            "related": rels,
        }

        link_paths: set[str] = set()
        for link in extract_markdown_links(fm.body, start_line=fm.body_start_line):
            if is_external_url(link.target) or is_absolute_fs_link(link.target):
                continue
            cleaned = strip_link_fragment(link.target)
            if not cleaned:
                continue
            try:
                resolved = resolve_within(root, md_path.parent / cleaned)
                if resolved.is_file():
                    link_paths.add(resolved.relative_to(root).as_posix())
            except PathSafetyError:
                continue
        raw_links[cid] = sorted(link_paths)

    edges_set: set[tuple[str, str, str]] = set()
    adjacency: dict[str, set[str]] = {cid: set() for cid in nodes_by_id}

    for cid, node in nodes_by_id.items():
        for dep in node["depends_on"]:
            edges_set.add((cid, dep, "depends_on"))
            if dep in nodes_by_id:
                adjacency[cid].add(dep)
        for rel in node["related"]:
            edges_set.add((cid, rel, "related"))
            if rel in nodes_by_id:
                adjacency[cid].add(rel)
        for target_path in raw_links.get(cid, []):
            target_id = path_to_id.get(target_path)
            if target_id and target_id != cid:
                edges_set.add((cid, target_id, "link"))
                adjacency[cid].add(target_id)

    # Determine active entrypoints that exist in the scanned library
    requested_entries = entrypoints if entrypoints is not None else list(DEFAULT_ENTRYPOINTS)
    active_entry_ids: list[str] = []
    for ep in requested_entries:
        ep_norm = ep.strip().replace("\\", "/")
        if ep_norm in path_to_id:
            active_entry_ids.append(path_to_id[ep_norm])
        elif ep_norm in nodes_by_id:
            active_entry_ids.append(ep_norm)
    active_entry_ids = sorted(set(active_entry_ids))

    # BFS reachability from root entrypoints (handles related cycles cleanly via visited set)
    visited: set[str] = set()
    queue: deque[str] = deque(active_entry_ids)
    while queue:
        curr = queue.popleft()
        if curr in visited:
            continue
        visited.add(curr)
        for nxt in sorted(adjacency.get(curr, set())):
            if nxt not in visited:
                queue.append(nxt)

    nodes_list = [nodes_by_id[k] for k in sorted(nodes_by_id.keys())]
    edges_list = [
        {"source": s, "target": t, "relation": r}
        for s, t, r in sorted(edges_set, key=lambda x: (x[0], x[2], x[1]))
    ]
    unreachable = [
        {"id": n["id"], "path": n["path"]}
        for n in nodes_list
        if n["id"] not in visited
    ]
    mermaid = _render_mermaid(nodes_list, edges_list)

    return {
        "status": "ok",
        "root": root.as_posix(),
        "related_cycles_allowed": True,
        "entrypoints": active_entry_ids,
        "node_count": len(nodes_list),
        "edge_count": len(edges_list),
        "unreachable_count": len(unreachable),
        "unreachable": unreachable,
        "nodes": nodes_list,
        "edges": edges_list,
        "mermaid": mermaid,
    }


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Derive topic dependency/link graph (Mermaid and JSON) and unreachable notes."
    )
    parser.add_argument(
        "--root",
        default=str(default_repo_root()),
        help="Path to the docs library root directory.",
    )
    parser.add_argument(
        "--entrypoints",
        default=",".join(DEFAULT_ENTRYPOINTS),
        help="Comma-separated root entrypoint relative paths or IDs.",
    )
    parser.add_argument(
        "--format",
        choices=("mermaid", "json", "both"),
        default="mermaid",
        help="Output format for non-JSON CLI mode (default: mermaid).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit full machine-readable JSON payload.",
    )
    args = parser.parse_args(argv)

    try:
        root = require_dir(args.root, "docs root")
    except PathSafetyError as exc:
        emit_output({"status": "blocked", "error": str(exc)}, args.json, [f"BLOCKED: {exc}"])
        return EXIT_BLOCKED

    eps = [item.strip() for item in args.entrypoints.split(",") if item.strip()]
    payload = build_graph(root=root, entrypoints=eps)

    if args.json or args.format == "json":
        emit_output(payload, True, [])
        return EXIT_OK

    lines = [
        f"graph: {payload['node_count']} nodes, {payload['edge_count']} edges, "
        f"{payload['unreachable_count']} unreachable from entrypoints {payload['entrypoints']}"
    ]
    if payload["unreachable"]:
        lines.append("Unreachable notes:")
        for item in payload["unreachable"]:
            lines.append(f"  - {item['id']} ({item['path']})")
    lines.append("")
    lines.append(payload["mermaid"])
    emit_output(payload, False, lines)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
