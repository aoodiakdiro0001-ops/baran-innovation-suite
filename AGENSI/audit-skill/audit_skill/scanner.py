"""Directory walker + rule engine.

Discovers skill directories (SKILL.md + siblings) and loose agent ``.md``
files, classifies them, runs every rule, and returns a structured report.
Read-only by construction: this module never writes or executes anything.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence

from . import frontmatter, rules as R

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".next",
             "dist", "build", ".cache", "coverage", ".trash"}
TEXT_EXT = {".md", ".markdown"}
# Code shipped inside a skill tree: pattern rules only (no frontmatter/hygiene).
CODE_EXT = {".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".rb",
            ".pl", ".ps1"}
MAX_FILE_BYTES = 1_000_000  # refuse to load absurd files into context


@dataclass
class FileReport:
    path: str
    kind: str  # "skill" | "agent" | "unknown"
    findings: List[R.Finding] = field(default_factory=list)
    frontmatter: Optional[frontmatter.Frontmatter] = None
    bytes: int = 0
    skipped_reason: Optional[str] = None

    @property
    def worst(self) -> Optional[str]:
        if not self.findings:
            return None
        return min((f.severity for f in self.findings),
                   key=lambda s: R.SEV_RANK[s])


@dataclass
class Report:
    roots: List[str]
    files: List[FileReport] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def counts(self) -> Dict[str, int]:
        out = {s: 0 for s in R.SEVERITIES}
        for f in self.files:
            for finding in f.findings:
                out[finding.severity] += 1
        return out

    @property
    def total_findings(self) -> int:
        return sum(len(f.findings) for f in self.files)

    @property
    def clean_files(self) -> int:
        return sum(1 for f in self.files if not f.findings and not f.skipped_reason)

    def score(self) -> int:
        """0-100 audit score: 100 start, weighted penalties, floored at 0."""
        penalty = {"critical": 25, "high": 10, "medium": 4, "low": 1, "info": 0}
        total = 0
        for f in self.files:
            for finding in f.findings:
                total += penalty.get(finding.severity, 0)
        scanned = max(1, len([f for f in self.files if not f.skipped_reason]))
        # Normalize so 1 bad file out of 100 doesn't zero the score.
        per_file_penalty = total / scanned
        return max(0, round(100 - per_file_penalty * 2))


def classify(path: str, fm: frontmatter.Frontmatter) -> str:
    base = os.path.basename(path)
    parent = os.path.basename(os.path.dirname(path))
    if base.upper() == "SKILL.MD":
        return "skill"
    if parent in ("agents", "agent") or fm.get("mode") in ("subagent", "all"):
        return "agent"
    if fm.present and ("permissions" in fm.keys or "model" in fm.keys
                       or "tools" in fm.keys):
        return "agent"
    if fm.present and fm.name:
        return "skill"
    return "unknown"


def _in_skill_tree(path: str) -> bool:
    parts = os.path.normpath(path).split(os.sep)
    return any(p in ("skills", "agents", "agent", "skill") for p in parts[:-1])


def iter_targets(roots: Sequence[str]) -> Iterable[str]:
    for root in roots:
        if os.path.isfile(root):
            yield root
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames
                                 if d not in SKIP_DIRS and not d.startswith("."))
            for fn in sorted(filenames):
                ext = os.path.splitext(fn)[1].lower()
                if ext in TEXT_EXT or ext in CODE_EXT:
                    yield os.path.join(dirpath, fn)


def _is_entry(path: str, fm: frontmatter.Frontmatter) -> bool:
    """True for files OpenCode loads as a unit (SKILL.md or an agent file)."""
    if os.path.basename(path).upper() == "SKILL.MD":
        return True
    parent = os.path.basename(os.path.dirname(path))
    if parent in ("agents", "agent"):
        return True
    return bool(fm.present and (fm.get("mode") in ("subagent", "all")
                                or "model" in fm.keys
                                or "permissions" in fm.keys
                                or "tools" in fm.keys))


def _skill_root(path: str) -> str:
    """Nearest ancestor directory that contains SKILL.md (else the file's dir)."""
    d = os.path.dirname(os.path.abspath(path))
    while True:
        if os.path.isfile(os.path.join(d, "SKILL.md")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return os.path.dirname(os.path.abspath(path))
        d = parent


def _check_broken_refs(path: str, body: str) -> List[R.Finding]:
    """HYG010: referenced relative paths must exist next to the file or at
    the skill root (references written from subfolders like reference/ are
    conventionally relative to SKILL.md)."""
    ref_re = re.compile(r"(?:^|[\s(])((?:references|scripts|assets|templates|examples)/[A-Za-z0-9_./-]+)", re.M)
    bases = [os.path.dirname(path)]
    root = _skill_root(path)
    if root not in bases:
        bases.append(root)
    findings: List[R.Finding] = []
    seen = set()
    for m in ref_re.finditer(body):
        rel = m.group(1).rstrip(".,;:)")
        if rel in seen:
            continue
        seen.add(rel)
        if "<" in rel or "*" in rel or rel.endswith("/"):
            continue  # placeholder or glob — can't resolve
        if any(os.path.exists(os.path.join(b, rel)) for b in bases):
            continue
        line = body[:m.start()].count("\n") + 1
        findings.append(R.Finding(
            rule="HYG010", severity="low", title="Broken relative reference",
            detail="`%s` does not exist next to %s or at the skill root" % (
                rel, os.path.basename(path)),
            line=line, hint=R.HYG010_META[3],
        ))
    return findings


def scan_file(path: str, force: bool = False) -> FileReport:
    """Audit one file. ``force=True`` audits even non-skill-looking files
    (used when the user names the file explicitly on the command line)."""
    rep = FileReport(path=path, kind="unknown")
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        rep.skipped_reason = "stat failed: %s" % exc
        return rep
    rep.bytes = size
    if size > MAX_FILE_BYTES:
        rep.skipped_reason = "too large (%d bytes)" % size
        return rep
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        rep.skipped_reason = "read failed: %s" % exc
        return rep

    fm = frontmatter.parse(text)
    rep.frontmatter = fm
    ext = os.path.splitext(path)[1].lower()
    if ext in CODE_EXT:
        # Code file inside a scanned tree: content rules only — no
        # frontmatter expectations, no reference checks.
        if not _in_skill_tree(path) and not force:
            rep.skipped_reason = "not a skill or agent file"
            return rep
        rep.kind = "code"
        _apply_pattern_rules(rep, text, text)
        rep.findings.sort(key=lambda f: (R.SEV_RANK[f.severity], f.rule, f.line or 0))
        return rep

    rep.kind = classify(path, fm)
    entry = _is_entry(path, fm)
    if rep.kind == "unknown" and not entry:
        if _in_skill_tree(path):
            rep.kind = "content"  # supporting file inside a skill tree
        elif force:
            rep.kind = "unknown"  # explicitly requested: audit as-is
        else:
            rep.skipped_reason = "not a skill or agent file"
            return rep

    # --- structural checks (entry files only) ------------------------------
    if entry or (fm.present and rep.kind in ("skill", "agent")):
        line_of_key = _key_line_index(fm)
        for check in R.make_checks():
            if check.id == "HYG007" and rep.kind != "agent":
                continue
            if check.id == "HYG009" and not entry:
                continue  # only entry files promise instructions in the body
            if check.id == "HYG004" and not entry and not fm.present:
                continue  # content files are not required to have frontmatter
            detail = check.check(fm)
            if detail:
                dup_line = None
                if check.id == "HYG002" and fm.dups:
                    dup_line = line_of_key.get(fm.dups[0].split(".")[0])
                rep.findings.append(R.Finding(
                    rule=check.id, severity=check.severity, title=check.title,
                    detail=detail, hint=check.hint, line=dup_line,
                ))

        # HYG008: SKILL.md frontmatter name must equal the directory name.
        if entry and fm.present and fm.name:
            dirname = os.path.basename(os.path.dirname(os.path.abspath(path)))
            if os.path.basename(path).upper() == "SKILL.MD" and fm.name != dirname:
                rep.findings.append(R.Finding(
                    rule="HYG008", severity="low", title=R.HYG008_META[2],
                    detail="frontmatter name `%s` != directory `%s`" % (fm.name, dirname),
                    hint=R.HYG008_META[3],
                ))

    # --- pattern rules -----------------------------------------------------
    body = fm.body if fm.present else text
    _apply_pattern_rules(rep, text, body)

    # --- HYG010: broken references (needs the real directory) --------------
    if rep.kind in ("skill", "content"):
        rep.findings.extend(_check_broken_refs(path, body))

    rep.findings.sort(key=lambda f: (R.SEV_RANK[f.severity], f.rule, f.line or 0))
    return rep


def _apply_pattern_rules(rep: FileReport, text: str, body: str) -> None:
    """Run SEC/HYG pattern rules against the right haystack for their scope."""
    fm = rep.frontmatter
    for rule in R.active_pattern_rules():
        if rule.id.startswith("HYG01") and rep.kind not in ("skill", "content"):
            continue
        if rule.scope == "frontmatter":
            if not fm or not fm.present:
                continue
            haystack = fm.raw
        elif rule.scope == "both":
            haystack = text
        else:  # body
            haystack = body
        m = rule.pattern.search(haystack)
        if not m:
            continue
        if rule.skip_if and any(
                m.group(i) and rule.skip_if.search(m.group(i))
                for i in range(1, (m.lastindex or 0) + 1)):
            continue  # placeholder value (your-api-key, EXAMPLE, ...)
        severity = rule.severity
        title = rule.title
        if rule.guard:
            context = haystack[max(0, m.start() - 160):m.start()]
            if rule.guard.search(context):
                severity, title = "info", rule.title + " (in warning context)"
        line = _line_of(haystack, m.start(), text, fm or frontmatter.Frontmatter())
        rep.findings.append(R.Finding(
            rule=rule.id, severity=severity, title=title,
            detail=_excerpt(haystack, m), line=line, hint=rule.hint,
        ))


def _line_of(haystack: str, offset: int, full_text: str, fm: frontmatter.Frontmatter) -> int:
    """1-based file line number for a match inside haystack."""
    if fm.present and haystack is fm.raw:
        pos = full_text.find(fm.raw)
        prefix = full_text[:pos] if pos >= 0 else ""
        return prefix.count("\n") + haystack[:offset].count("\n") + 1
    if fm.present and haystack is fm.body:
        # body is a suffix of the full text: everything before it is header.
        prefix = full_text[:len(full_text) - len(fm.body)]
        return prefix.count("\n") + haystack[:offset].count("\n") + 1
    return haystack[:offset].count("\n") + 1


def _excerpt(haystack: str, m: "re.Match[str]") -> str:
    start = haystack.rfind("\n", 0, m.start()) + 1
    end = haystack.find("\n", m.end())
    if end == -1:
        end = len(haystack)
    line = haystack[start:end].strip()
    if len(line) > 160:
        cut = max(m.start() - start, 0)
        line = line[:160]
        del cut
    return line


def _key_line_index(fm: frontmatter.Frontmatter) -> Dict[str, int]:
    idx: Dict[str, int] = {}
    if not fm.present:
        return idx
    for i, line in enumerate(fm.raw.split("\n"), start=1):
        m = re.match(r"^([A-Za-z0-9_./-]+):", line)
        if m and m.group(1) not in idx:
            idx[m.group(1)] = i
    return idx


def scan(roots: Sequence[str], exclude: Sequence[str] = ()) -> Report:
    rep = Report(roots=list(roots))
    ex = [os.path.abspath(e) for e in exclude]
    for path in iter_targets(roots):
        ap = os.path.abspath(path)
        if any(ap == e or ap.startswith(e + os.sep) for e in ex):
            continue
        # Explicitly named files are audited even if they don't look like
        # skills/agents; directory walks skip unrelated markdown.
        force = os.path.isfile(path) and any(
            os.path.isfile(r) and os.path.abspath(r) == ap for r in roots)
        rep.files.append(scan_file(path, force=force))
    # Drop files the auditor deliberately passed over (not skill-like).
    rep.files = [f for f in rep.files
                 if f.findings or f.skipped_reason != "not a skill or agent file"]
    return rep
