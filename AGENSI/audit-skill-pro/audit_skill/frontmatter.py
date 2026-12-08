"""Line-oriented YAML frontmatter reader for skill/agent files.

Why not PyYAML? Two reasons that matter for an *auditor*:

1. PyYAML silently accepts duplicate keys (last value wins). Duplicate keys
   are one of the exact bugs this tool exists to catch -- OpenCode rejects
   skills whose frontmatter repeats a key, so silent acceptance is a trap.
2. Zero dependencies: the auditor must run on a bare Python 3.8+ install.

The reader understands the subset used by skill/agent files: top-level
scalars, quoted strings, block scalars (| and >), nested mappings to any
depth, and lists of mappings (the ``permissions:`` form).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

KEY_RE = re.compile(r"^([A-Za-z0-9_./-]+):[ \t]*(.*)$")
BLOCK_SCALARS = {"|", "|-", "|+", ">", ">-", ">+"}
SEP_RE = re.compile(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", re.S)


def split_frontmatter(text: str) -> Tuple[Optional[str], str, Optional[str]]:
    """Split ``text`` into (frontmatter_raw, body, error)."""
    if text.startswith("\ufeff"):
        text = text[1:]
    if not text.startswith("---"):
        return None, text, "missing"
    m = SEP_RE.match(text)
    if not m:
        return None, text, "unterminated"
    return m.group(1), text[m.end():], None


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        inner = value[1:-1]
        return inner.replace('\\"', '"').replace("\\\\", "\\")
    return value


def _parse_scalar(lines: List[Tuple[int, str]], i: int, indent: int,
                  indicator: str) -> Tuple[str, int]:
    """Consume a block scalar (| or >) starting at lines[i]."""
    collected: List[str] = []
    while i < len(lines) and (lines[i][0] > indent or not lines[i][1].strip()):
        collected.append(lines[i][1].strip())
        i += 1
    while collected and not collected[-1]:
        collected.pop()
    if indicator.startswith(">"):
        return " ".join(x for x in collected if x), i
    return "\n".join(collected), i


def _parse_node(lines: List[Tuple[int, str]], i: int, indent: int,
                path: str, dups: List[str]) -> Tuple[Any, int]:
    if i >= len(lines):
        return {}, i
    if lines[i][1].lstrip().startswith("- "):
        return _parse_list(lines, i, indent, path, dups)
    return _parse_mapping(lines, i, indent, path, dups)


def _parse_mapping(lines: List[Tuple[int, str]], i: int, indent: int,
                   path: str, dups: List[str]) -> Tuple[Dict[str, Any], int]:
    result: Dict[str, Any] = {}
    while i < len(lines):
        ind, text = lines[i]
        if ind < indent:
            break
        if ind > indent:
            # Unexpected deeper line at mapping level: skip it defensively.
            i += 1
            continue
        m = KEY_RE.match(text.strip())
        if not m:
            i += 1
            continue
        key, raw_val = m.group(1), m.group(2).strip()
        dotted = "%s.%s" % (path, key) if path else key
        i += 1
        if raw_val in BLOCK_SCALARS:
            value, i = _parse_scalar(lines, i, indent, raw_val)
        elif raw_val:
            value = _unquote(raw_val)
        else:
            # Child block: mapping, list, or empty.
            if i < len(lines) and (lines[i][0] > indent or not lines[i][1].strip()):
                child_indent = None
                j = i
                while j < len(lines) and not lines[j][1].strip():
                    j += 1
                if j < len(lines) and lines[j][0] > indent:
                    child_indent = lines[j][0]
                if child_indent is None:
                    value = ""
                else:
                    value, i = _parse_node(lines, i, child_indent, dotted, dups)
            else:
                value = ""
        if key in result:
            dups.append(dotted)
        result[key] = value
    return result, i


def _parse_list(lines: List[Tuple[int, str]], i: int, indent: int,
                path: str, dups: List[str]) -> Tuple[List[Any], int]:
    items: List[Any] = []
    while i < len(lines):
        ind, text = lines[i]
        if ind < indent:
            break
        stripped = text.strip()
        if ind == indent and stripped.startswith("- "):
            content = stripped[2:].strip()
            i += 1
            if not content:
                if i < len(lines) and lines[i][0] > indent:
                    item, i = _parse_node(lines, i, lines[i][0], path, dups)
                else:
                    item = None
                items.append(item)
                continue
            # Inline mapping start ("- action: edit") plus continuation lines.
            virtual: List[Tuple[int, str]] = [(ind + 2, content)]
            while i < len(lines) and lines[i][0] > ind:
                virtual.append(lines[i])
                i += 1
            item, _ = _parse_node(virtual, 0, ind + 2, path, dups)
            items.append(item)
            continue
        if ind > indent:
            i += 1
            continue
        break
    return items, i


@dataclass
class Frontmatter:
    present: bool = False
    raw: str = ""
    body: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    keys: List[str] = field(default_factory=list)
    dups: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    split_error: Optional[str] = None

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    @property
    def description(self) -> str:
        value = self.data.get("description", "")
        return value if isinstance(value, str) else ""

    @property
    def name(self) -> str:
        value = self.data.get("name", "")
        return value if isinstance(value, str) else ""


def parse(text: str) -> Frontmatter:
    """Parse ``text`` and return a :class:`Frontmatter` record."""
    raw, body, split_error = split_frontmatter(text)
    fm = Frontmatter(body=body, split_error=split_error)
    if raw is None:
        return fm
    fm.present = True
    fm.raw = raw

    lines: List[Tuple[int, str]] = []
    for line in raw.split("\n"):
        if not line.strip():
            continue
        lines.append((_indent(line), line.strip()))

    # First pass: top-level key order (first appearance wins for ordering).
    for ind, text_line in lines:
        if ind == 0:
            m = KEY_RE.match(text_line)
            if m and m.group(1) not in fm.keys:
                fm.keys.append(m.group(1))

    data, _ = _parse_node(lines, 0, 0, "", fm.dups)
    if isinstance(data, dict):
        fm.data = data
    else:
        fm.errors.append("frontmatter is not a mapping")
    return fm


def top_level_blocks(raw: str) -> List[Tuple[str, List[str]]]:
    """Split raw frontmatter text into (key, block_lines) at indent 0.

    Blank lines attach to the preceding block. Used by the fixer so it can
    drop/replace a whole key (including its nested children) as text.
    """
    blocks: List[Tuple[str, List[str]]] = []
    current_key: Optional[str] = None
    current: List[str] = []
    for line in raw.split("\n"):
        m = KEY_RE.match(line) if line and not line[0].isspace() else None
        if m:
            if current_key is not None:
                blocks.append((current_key, current))
            current_key, current = m.group(1), [line]
        elif current_key is not None:
            current.append(line)
        elif line.strip():
            # Stray top-level content before any key.
            blocks.append(("", [line]))
    if current_key is not None:
        blocks.append((current_key, current))
    return blocks
