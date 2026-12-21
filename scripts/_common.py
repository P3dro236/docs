"""Shared standard-library utilities for docs deterministic helpers."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_BLOCKED = 2

MANAGED_START = "<!-- docs:managed:start -->"
MANAGED_END = "<!-- docs:managed:end -->"

IGNORED_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".phase1-work",
        ".agents",
        "docs-phase-0",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        ".mypy_cache",
        ".pytest_cache",
    }
)

ROOT_FRONTMATTER_EXEMPT: frozenset[str] = frozenset(
    {
        "README.md",
        "AGENTS.md",
        "CHANGELOG.md",
    }
)

ADAPTER_SPECS: dict[str, dict[str, Any]] = {
    "antigravity": {
        "default_dest": "AGENTS.md",
        "template_rel": "adapters/antigravity/entry.md.tmpl",
        "cli_names": ["agy"],
    },
    "codex": {
        "default_dest": "AGENTS.md",
        "template_rel": "adapters/codex/AGENTS.md.tmpl",
        "cli_names": ["codex"],
    },
    "claude-code": {
        "default_dest": "CLAUDE.md",
        "template_rel": "adapters/claude-code/CLAUDE.md.tmpl",
        "cli_names": ["claude"],
    },
    "gemini-cli": {
        "default_dest": "GEMINI.md",
        "template_rel": "adapters/gemini-cli/GEMINI.md.tmpl",
        "cli_names": ["gemini"],
    },
    "cursor": {
        "default_dest": ".cursor/rules/docs.mdc",
        "template_rel": "adapters/cursor/docs.mdc.tmpl",
        "cli_names": ["cursor"],
    },
    "copilot": {
        "default_dest": ".github/copilot-instructions.md",
        "template_rel": "adapters/copilot/copilot-instructions.md.tmpl",
        "cli_names": ["gh"],
    },
    "opencode": {
        "default_dest": "AGENTS.md",
        "template_rel": "adapters/opencode/AGENTS.md.tmpl",
        "cli_names": ["opencode"],
    },
    "generic": {
        "default_dest": "AGENTS.md",
        "template_rel": "adapters/generic/AGENTS.md.tmpl",
        "cli_names": [],
    },
}


class PathSafetyError(ValueError):
    """Raised when a path escapes its permitted root or violates symlink safety."""


class ManagedBlockError(ValueError):
    """Raised when managed block delimiters in a target file are malformed."""


@dataclass
class FrontmatterResult:
    """Parsed YAML frontmatter and body split for a Markdown file."""

    has_frontmatter: bool
    data: dict[str, Any] = field(default_factory=dict)
    field_lines: dict[str, int] = field(default_factory=dict)
    body: str = ""
    body_start_line: int = 1
    errors: list[str] = field(default_factory=list)


@dataclass
class MarkdownLink:
    """A Markdown link or image extracted outside code blocks."""

    line: int
    label: str
    target: str
    is_image: bool = False


def configure_stdio() -> None:
    """Ensure stdout and stderr emit UTF-8 cleanly across platforms."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def default_repo_root() -> Path:
    """Return the repository root derived from scripts/_common.py."""
    return Path(__file__).resolve().parent.parent


def require_dir(path_str: str | Path, label: str = "root") -> Path:
    """Validate that a directory exists and return its resolved Path."""
    path = Path(path_str)
    if not path.exists():
        raise PathSafetyError(f"{label} does not exist: {path}")
    if not path.is_dir():
        raise PathSafetyError(f"{label} is not a directory: {path}")
    return path.resolve(strict=True)


def _is_relative_to(path: Path, root: Path) -> bool:
    """Case-aware Path.is_relative_to compatible across Windows and POSIX."""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def resolve_within(root: Path, candidate: Path | str) -> Path:
    """Resolve candidate safely and verify it stays strictly within root.

    Rejects both '..' traversal and symlinks (existing or dangling) whose
    resolved target leaves root.
    """
    root_real = root.resolve(strict=True)
    cand_path = Path(candidate)
    if not cand_path.is_absolute():
        combined = root_real / cand_path
    else:
        combined = cand_path

    # Check every existing ancestor and the leaf itself for symlink escapes.
    probe = combined
    checked: list[Path] = []
    while True:
        checked.append(probe)
        if probe == probe.parent:
            break
        probe = probe.parent

    for node in reversed(checked):
        try:
            if node.is_symlink():
                link_target = Path(os.readlink(node))
                if not link_target.is_absolute():
                    link_resolved = (node.parent / link_target).resolve(strict=False)
                else:
                    link_resolved = link_target.resolve(strict=False)
                if not _is_relative_to(link_resolved, root_real):
                    raise PathSafetyError(
                        f"Symlink escapes allowed root: {node.name}"
                    )
        except OSError:
            continue

    resolved = combined.resolve(strict=False)
    if not _is_relative_to(resolved, root_real):
        raise PathSafetyError(f"Path escapes allowed root: {candidate}")
    return resolved


def default_backup_dir(prefix: str = "docs-backup") -> Path:
    """Create a timestamped backup directory outside any target repository."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = Path(tempfile.gettempdir()) / f"{prefix}-{stamp}-{os.getpid()}"
    return base


def backup_file(src: Path, backup_root: Path, rel_label: Path | str) -> Path:
    """Copy an existing file into backup_root preserving relative structure."""
    rel = Path(rel_label)
    if rel.is_absolute() or ".." in rel.parts:
        rel = Path(src.name)
    dest = backup_root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return dest


def atomic_write_text(dest: Path, content: str) -> None:
    """Atomically write UTF-8 LF text to dest using a sibling temporary file."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=dest.parent,
            prefix=f".{dest.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, dest)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def read_utf8_text(path: Path) -> tuple[str | None, str | None]:
    """Read UTF-8 text from path, returning (text, error_message)."""
    try:
        return path.read_text(encoding="utf-8"), None
    except UnicodeDecodeError as exc:
        return None, f"Invalid UTF-8 encoding ({exc.reason} at byte {exc.start}); re-save as UTF-8."
    except OSError as exc:
        return None, f"Unable to read file: {exc}"


# C0 and C1 controls except TAB, LF and CR, plus DEL and the Unicode replacement character.
_CONTROL_CHAR_RE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufffd]")
_MATH_SPAN_RE = re.compile(r"\$\$.*?\$\$|(?<![\\$])\$(?![ \n])[^$\n]+?(?<!\s)\$(?![\d$])", re.DOTALL)


def scan_text_integrity(raw: str) -> list[tuple[int, str, str]]:
    """Find control characters and LaTeX commands damaged by string-escape decoding.

    ``\\frac`` decoded as an escape becomes a form feed plus ``rac``, ``\\text`` a tab
    plus ``ext`` and ``\\right`` a line break plus ``ight``. Tabs and line breaks are
    legitimate elsewhere, so those two are only reported inside math.
    Pass text read without newline translation so that a lone CR stays visible.
    """
    findings: list[tuple[int, str, str]] = []
    text = raw.replace("\r\n", "\n")
    for line_no, line in enumerate(text.split("\n"), start=1):
        for match in _CONTROL_CHAR_RE.finditer(line):
            findings.append((line_no, "text.control_char", f"Control character U+{ord(match.group()):04X} in text."))
        if "\r" in line:
            findings.append((line_no, "text.control_char", "Carriage return outside a CRLF line ending."))

    # Blank out code while keeping offsets, so shell variables and tabs in code are ignored.
    def blank(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group())

    prose = re.sub(r"^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1[`~]*[ \t]*$", blank, text, flags=re.DOTALL | re.MULTILINE)
    masked = re.sub(r"`+[^`\n]*`+", blank, prose)
    for match in _MATH_SPAN_RE.finditer(masked):
        body = match.group()
        line_no = masked.count("\n", 0, match.start()) + 1
        if re.search(r"[^\s]\s*\t|\t(?:ext|imes|heta|au|frac|ilde|riangle)", body):
            findings.append((line_no, "text.math_escape", "Tab inside a math expression; a LaTeX command probably lost its backslash."))
        if len(re.findall(r"\\left(?![a-z])", body)) != len(re.findall(r"\\right(?![a-z])", body)):
            findings.append((line_no, "text.math_escape", "Unbalanced \\left and \\right in a math expression."))

    # A decoded ``\\n\\n`` inside a code span ends the paragraph and leaves one unpaired backtick on each side.
    line_no = 1
    for paragraph in re.split(r"(\n[ \t]*\n)", prose):
        if "`" in re.sub(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", "", paragraph, flags=re.DOTALL):
            findings.append((line_no, "text.code_span", "Unpaired backtick in this paragraph; a code span probably contains a decoded line break."))
        line_no += paragraph.count("\n")
    return findings


def sha256_text(text: str) -> str:
    """Return hex SHA-256 digest for UTF-8 encoded text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_library_version(root: Path) -> str:
    """Read VERSION file from root or return '0.0.0-unversioned'."""
    version_file = root / "VERSION"
    if version_file.is_file():
        text, err = read_utf8_text(version_file)
        if err is None and text is not None:
            value = text.strip()
            if value:
                return value.splitlines()[0].strip()
    return "0.0.0-unversioned"


def _strip_inline_comment(raw: str) -> str:
    """Strip unquoted YAML inline comments starting with #."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(raw):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or raw[idx - 1].isspace():
                return raw[:idx].rstrip()
    return raw.rstrip()


def _parse_yaml_scalar(raw: str) -> Any:
    """Parse a single YAML scalar token into Python str/bool/None."""
    val = _strip_inline_comment(raw).strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"') and len(val) >= 2) or (
        val.startswith("'") and val.endswith("'") and len(val) >= 2
    ):
        quote = val[0]
        inner = val[1:-1]
        if quote == '"':
            inner = (
                inner.replace('\\"', '"')
                .replace("\\n", "\n")
                .replace("\\t", "\t")
                .replace("\\\\", "\\")
            )
        else:
            inner = inner.replace("''", "'")
        return inner
    lower = val.lower()
    if lower in ("null", "~"):
        return None
    if lower == "true":
        return True
    if lower == "false":
        return False
    return val


def _parse_inline_list(raw: str) -> list[Any]:
    """Parse a YAML inline list like [a, "b, c", 'd']."""
    inner = raw.strip()[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_double:
            buf.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
        elif ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
        elif ch == "," and not in_single and not in_double:
            items.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        items.append("".join(buf).strip())
    return [_parse_yaml_scalar(item) for item in items if item != ""]


def parse_frontmatter(text: str) -> FrontmatterResult:
    """Parse top-of-file YAML frontmatter using Python stdlib only."""
    cleaned = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = cleaned.split("\n")
    if not lines or lines[0].strip() != "---":
        return FrontmatterResult(has_frontmatter=False, body=cleaned, body_start_line=1)

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break

    if end_idx is None:
        return FrontmatterResult(
            has_frontmatter=True,
            body="",
            body_start_line=1,
            errors=["Unterminated YAML frontmatter block (missing closing '---')."],
        )

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, Any] = {}
    field_lines: dict[str, int] = {}
    errors: list[str] = []

    i = 0
    while i < len(fm_lines):
        raw_line = fm_lines[i]
        line_no = i + 2  # 1-based line number in original file
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        if raw_line[0].isspace():
            errors.append(f"Line {line_no}: unexpected indentation outside block.")
            i += 1
            continue

        if ":" not in raw_line:
            errors.append(f"Line {line_no}: expected 'key: value' mapping.")
            i += 1
            continue

        key_part, val_part = raw_line.split(":", 1)
        key = key_part.strip()
        if not key:
            errors.append(f"Line {line_no}: empty frontmatter key.")
            i += 1
            continue

        field_lines[key] = line_no
        val_stripped = _strip_inline_comment(val_part).strip()

        if val_stripped in ("|", ">", "|-", ">-", "|+", ">+"):
            fold = val_stripped.startswith(">")
            block_lines: list[str] = []
            i += 1
            base_indent: int | None = None
            while i < len(fm_lines):
                nxt = fm_lines[i]
                if not nxt.strip():
                    block_lines.append("")
                    i += 1
                    continue
                indent = len(nxt) - len(nxt.lstrip(" "))
                if indent == 0:
                    break
                if base_indent is None:
                    base_indent = indent
                block_lines.append(nxt[min(indent, base_indent) :])
                i += 1
            joined = " ".join(part.strip() for part in block_lines) if fold else "\n".join(block_lines)
            data[key] = joined.strip()
            continue

        if val_stripped.startswith("[") and val_stripped.endswith("]"):
            data[key] = _parse_inline_list(val_stripped)
            i += 1
            continue

        if val_stripped == "":
            # Check if followed by a block list (- item)
            items: list[Any] = []
            j = i + 1
            saw_list = False
            while j < len(fm_lines):
                nxt = fm_lines[j]
                nxt_strip = nxt.strip()
                if not nxt_strip or nxt_strip.startswith("#"):
                    j += 1
                    continue
                if nxt_strip.startswith("- ") or nxt_strip == "-":
                    saw_list = True
                    item_raw = nxt_strip[2:] if nxt_strip.startswith("- ") else ""
                    items.append(_parse_yaml_scalar(item_raw))
                    j += 1
                    continue
                if nxt[0].isspace():
                    # Nested mapping or continuation text
                    j += 1
                    continue
                break
            if saw_list:
                data[key] = items
                i = j
            else:
                data[key] = ""
                i += 1
            continue

        data[key] = _parse_yaml_scalar(val_part)
        i += 1

    return FrontmatterResult(
        has_frontmatter=True,
        data=data,
        field_lines=field_lines,
        body=body,
        body_start_line=end_idx + 2,
        errors=errors,
    )


def as_string_list(value: Any) -> list[str]:
    """Normalize a frontmatter value into a clean list of non-empty strings."""
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if v is not None and str(v).strip()]
    return [str(value).strip()]


def iter_library_markdown(
    root: Path,
    *,
    include_vendor: bool = True,
    exclude_rel_paths: set[str] | None = None,
) -> list[Path]:
    """Deterministically list library Markdown files sorted by POSIX relative path.

    Scans vendor/ documentation (e.g. vendor/README.md, vendor/<pkg>/SOURCE.md)
    while always excluding untouched third-party upstream subtrees under
    vendor/<pkg>/upstream/.
    """
    root_real = root.resolve(strict=True)
    excluded = exclude_rel_paths or set()
    ignored = set(IGNORED_DIRS)
    if not include_vendor:
        ignored.add("vendor")

    found: list[tuple[str, Path]] = []
    for dirpath, dirnames, filenames in os.walk(root_real):
        rel_dir = Path(dirpath).relative_to(root_real)
        rel_parts = rel_dir.parts
        skip_upstream = len(rel_parts) == 2 and rel_parts[0] == "vendor"
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in ignored
            and not d.startswith(".")
            and not (skip_upstream and d == "upstream")
        )
        for fname in sorted(filenames):
            if not fname.lower().endswith(".md"):
                continue
            full = Path(dirpath) / fname
            rel_posix = full.relative_to(root_real).as_posix()
            if rel_posix in excluded:
                continue
            found.append((rel_posix, full))

    found.sort(key=lambda pair: pair[0])
    return [pair[1] for pair in found]


_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
_INLINE_CODE_RE = re.compile(r"`+[^`]*`+")


def extract_markdown_links(text: str, start_line: int = 1) -> list[MarkdownLink]:
    """Extract Markdown links outside fenced code blocks and inline code."""
    links: list[MarkdownLink] = []
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    in_fence = False
    fence_char = ""
    fence_len = 0

    for offset, raw_line in enumerate(cleaned.split("\n")):
        line_no = start_line + offset
        stripped = raw_line.lstrip()

        if not in_fence:
            fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
            if fence_match:
                in_fence = True
                fence_char = fence_match.group(1)[0]
                fence_len = len(fence_match.group(1))
                continue
        else:
            if stripped.startswith(fence_char * fence_len) and stripped.strip() == fence_char * len(stripped.strip()):
                in_fence = False
                continue
            continue

        masked = _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), raw_line)
        for match in _LINK_RE.finditer(masked):
            is_img = match.group(1) == "!"
            label = match.group(2).strip()
            raw_target = match.group(3).strip()
            if raw_target.startswith("<") and ">" in raw_target:
                target = raw_target[1 : raw_target.index(">")].strip()
            else:
                # Strip optional title suffix like (path.md "title")
                title_split = re.match(r'^(\S+)\s+["\'].*["\']$', raw_target)
                target = title_split.group(1) if title_split else raw_target
            links.append(
                MarkdownLink(
                    line=line_no,
                    label=label,
                    target=target,
                    is_image=is_img,
                )
            )
    return links


def is_external_url(target: str) -> bool:
    """Return True if link target is an HTTP(S), mailto, tel, or pure anchor link."""
    lower = target.lower()
    return (
        lower.startswith(("http://", "https://", "mailto:", "tel:"))
        or target.startswith("#")
    )


def is_absolute_fs_link(target: str) -> bool:
    """Return True if target looks like a local absolute filesystem path."""
    lower = target.lower()
    if lower.startswith("file://"):
        return True
    if re.match(r"^[a-zA-Z]:[\\/]", target):
        return True
    if target.startswith("/") and not target.startswith("//"):
        return True
    return False


def strip_link_fragment(target: str) -> str:
    """Remove #anchor and ?query and URL-decode spaces from a relative link."""
    base = target.split("#", 1)[0].split("?", 1)[0]
    return unquote(base)


def strip_code_blocks(text: str) -> str:
    """Remove fenced code blocks and inline code from Markdown text."""
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    out_lines: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in cleaned.split("\n"):
        stripped = line.lstrip()
        if not in_fence:
            fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
            if fence_match:
                in_fence = True
                fence_char = fence_match.group(1)[0]
                fence_len = len(fence_match.group(1))
                continue
        else:
            if stripped.startswith(fence_char * fence_len) and stripped.strip() == fence_char * len(stripped.strip()):
                in_fence = False
            continue
        out_lines.append(_INLINE_CODE_RE.sub(" ", line))
    return "\n".join(out_lines)


_SECRET_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    (
        "security.private_key",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
        "Private key block detected",
    ),
    (
        "security.api_key",
        re.compile(
            r"\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
            r"AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z\-_]{35}|xox[baprs]-[A-Za-z0-9\-]{10,})\b"
        ),
        "Potential API key or access token detected",
    ),
    (
        "security.env_secret",
        re.compile(
            r"\b[A-Z0-9_]*(?:API_KEY|SECRET_KEY|ACCESS_TOKEN|AUTH_TOKEN|PRIVATE_KEY|PASSWORD)\s*=\s*"
            r"['\"]?(?!REPLACE|EXAMPLE|DUMMY|PLACEHOLDER|YOUR_|<|\$\{)[A-Za-z0-9_\-./+]{16,}['\"]?"
        ),
        "Hardcoded secret assignment detected",
    ),
    (
        "security.local_path",
        re.compile(
            r"(?:[A-Za-z]:[\\/]Users[\\/][^\\/\s\"'`]+|/Users/[A-Za-z0-9._-]+(?:/|\b)|/home/[A-Za-z0-9._-]+(?:/|\b))"
        ),
        "Local user filesystem path detected (use portable ~/ or relative paths)",
    ),
]


def scan_sensitive_content(text: str) -> list[tuple[int, str, str]]:
    """Scan text for sensitive secrets and local user paths without returning secrets."""
    findings: list[tuple[int, str, str]] = []
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    for line_no, line in enumerate(cleaned.split("\n"), start=1):
        for rule, pattern, desc in _SECRET_PATTERNS:
            if pattern.search(line):
                findings.append((line_no, rule, desc))
    return findings


def redact_url_credentials(text: str) -> str:
    """Redact credentials embedded in URLs (e.g. https://user:token@host)."""
    return re.sub(r"(https?://)([^@\s/]+)@", r"\1***@", text)


# High-signal non-English function words (Portuguese, Spanish, French, German)
_NON_ENGLISH_STOPWORDS: frozenset[str] = frozenset(
    {
        # Portuguese
        "não", "nao", "para", "você", "voce", "está", "esta", "estão", "também", "tambem",
        "uma", "como", "obrigatório", "obrigatorio", "configuração", "configuracao",
        "arquivo", "arquivos", "diretório", "diretorio", "projeto", "projetos",
        "usuário", "usuario", "sempre", "apenas", "quando", "antes", "depois",
        "porque", "então", "entao", "isso", "este", "essa", "pelo", "pela",
        "pelos", "pelas", "sobre", "entre", "ainda", "muito", "pode", "devem",
        "deve", "fazer", "feito", "todos", "todas", "outro", "outra", "são",
        "será", "foram", "tenha", "tudo", "mais", "menos", "aqui", "onde",
        # Spanish
        "también", "pero", "donde", "cuando", "porque", "todos", "todas",
        "archivo", "archivos", "proyecto", "usuario", "siempre", "antes",
        "después", "según", "puede", "deben", "hacer", "sobre", "desde",
        "hasta", "aunque", "mientras", "cualquier", "ningún",
        # French
        "avec", "pour", "dans", "mais", "aussi", "toujours", "fichier",
        "fichiers", "projet", "utilisateur", "avant", "après", "depuis",
        "peut", "doit", "faire", "tous", "toutes", "cette", "êtres", "être",
        # German
        "nicht", "auch", "aber", "immer", "datei", "dateien", "projekt",
        "benutzer", "vorher", "nachher", "kann", "muss", "machen", "alle",
        "diese", "dieser", "oder", "und", "wird", "werden", "durch",
    }
)


def check_english_heuristic(body: str) -> tuple[bool, float, int]:
    """Return (is_english, non_english_ratio, matched_count) for prose body."""
    prose = strip_code_blocks(body)
    prose = re.sub(r"https?://\S+", " ", prose)
    prose = re.sub(r"\[[^\]]*\]\([^)]+\)", " ", prose)
    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]{2,}", prose.lower())
    if len(words) < 15:
        return True, 0.0, 0
    hits = [w for w in words if w in _NON_ENGLISH_STOPWORDS]
    ratio = len(hits) / len(words)
    distinct_hits = len(set(hits))
    if ratio >= 0.12 or (distinct_hits >= 4 and ratio >= 0.08):
        return False, round(ratio, 4), len(hits)
    return True, round(ratio, 4), len(hits)


def merge_managed_block(existing: str | None, managed_block: str) -> tuple[str, str]:
    """Insert or replace a managed block without altering surrounding user content.

    Returns (new_content, action) where action is one of:
    'created', 'unchanged', 'updated', 'appended'.
    """
    block = managed_block.strip("\n") + "\n"
    if existing is None:
        return block, "created"

    norm_existing = existing.replace("\r\n", "\n").replace("\r", "\n")
    start_count = norm_existing.count(MANAGED_START)
    end_count = norm_existing.count(MANAGED_END)

    if start_count == 0 and end_count == 0:
        if not norm_existing.strip():
            return block, "updated"
        sep = "\n\n" if not norm_existing.endswith("\n\n") else ""
        if norm_existing.endswith("\n") and sep:
            sep = "\n"
        merged = norm_existing + sep + block
        return merged, "appended"

    if start_count != 1 or end_count != 1:
        raise ManagedBlockError(
            f"Malformed managed blocks: found {start_count} start and {end_count} end delimiters."
        )

    start_idx = norm_existing.index(MANAGED_START)
    end_idx = norm_existing.index(MANAGED_END)
    if end_idx < start_idx:
        raise ManagedBlockError("Malformed managed block: end delimiter appears before start delimiter.")

    end_after = end_idx + len(MANAGED_END)
    if end_after < len(norm_existing) and norm_existing[end_after] == "\n":
        end_after += 1

    merged = norm_existing[:start_idx] + block + norm_existing[end_after:]
    if merged == norm_existing:
        return merged, "unchanged"
    return merged, "updated"


def emit_output(payload: dict[str, Any], as_json: bool, human_lines: list[str]) -> None:
    """Print machine-readable JSON or concise human summary."""
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        for line in human_lines:
            print(line)
