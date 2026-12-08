"""CLI entry point: audit, rules, and self-test subcommands.

Exit codes: 0 = clean / no finding at or above --fail-on, 1 = findings at or
above the threshold, 2 = usage or I/O error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from typing import List, Optional, Set, Tuple

from . import __version__
from .rules import SEV_RANK, SEVERITIES, all_rules
from .scanner import Report, scan

EXIT_OK, EXIT_FINDINGS, EXIT_ERROR = 0, 1, 2

SEV_COLOR = {
    "critical": "\033[91m",   # bright red
    "high": "\033[95m",       # magenta
    "medium": "\033[93m",     # yellow
    "low": "\033[94m",        # blue
    "info": "\033[90m",       # gray
}
RESET = "\033[0m"
BOLD = "\033[1m"


def _use_color(args: argparse.Namespace) -> bool:
    if getattr(args, "no_color", False) or not sys.stdout.isatty():
        return False
    return os.environ.get("NO_TERM_COLOR") != "1"


def _c(text: str, color: str, enabled: bool) -> str:
    return "%s%s%s" % (color, text, RESET) if enabled else text


def _default_roots() -> List[str]:
    """Best-effort discovery of local skill/agent trees."""
    candidates = [
        os.path.expanduser("~/.config/opencode/skills"),
        os.path.expanduser("~/.config/opencode/agents"),
        ".opencode/skills",
        ".opencode/agents",
        ".claude/skills",
        ".claude/agents",
        os.path.expanduser("~/.claude/skills"),
        os.path.expanduser("~/.claude/agents"),
    ]
    return [c for c in candidates if os.path.exists(c)]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="audit-skill",
        description="Audit AI skill/agent files for prompt-injection patterns, "
                    "leaked secrets, and frontmatter hygiene. Read-only.",
    )
    p.add_argument("--version", action="version",
                   version="audit-skill %s" % __version__)
    sub = p.add_subparsers(dest="cmd")

    a = sub.add_parser("audit", help="audit files or directories (default)")
    a.add_argument("paths", nargs="*", help="files/dirs (default: auto-discover)")
    a.add_argument("--exclude", action="append", default=[],
                   help="path to exclude (repeatable)")
    a.add_argument("--format", choices=("text", "json", "md"),
                   default="text")
    a.add_argument("--fail-on", choices=SEVERITIES, default="high",
                   help="minimum severity that makes the exit code 1 (default: high)")
    a.add_argument("--min-severity", choices=SEVERITIES, default="info",
                   help="hide findings below this level")
    a.add_argument("--quiet", action="store_true", help="summary only")
    a.add_argument("--no-color", action="store_true")
    a.add_argument("--output", metavar="FILE", help="write report to FILE")

    r = sub.add_parser("rules", help="list every detection rule")
    sub.add_parser("selftest", help="run built-in fixtures and verify expected hits")
    return p


def _fkey(f) -> Tuple[str, str]:
    """Stable identity of a finding for baseline comparison (line numbers
    shift when a file grows; the rule + excerpt do not)."""
    return (f.rule, f.detail)


def load_baseline(path: str) -> Set[Tuple[str, str]]:
    """Read a previous `--format json` report and return its finding keys."""
    with open(path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    keys: Set[Tuple[str, str]] = set()
    for fr in payload.get("files", []):
        for f in fr.get("findings", []):
            keys.add((f.get("rule", ""), f.get("detail", "")))
    return keys


def render_text(rep: Report, args: argparse.Namespace, color: bool) -> str:
    out: List[str] = []
    counts = rep.counts()
    header = "audit-skill %s — %d file(s), %d finding(s)" % (
        __version__, len(rep.files), rep.total_findings)
    out.append(_c(header, BOLD, color))
    out.append("")

    min_rank = SEV_RANK[args.min_severity]
    for fr in rep.files:
        visible = [f for f in fr.findings if SEV_RANK[f.severity] <= min_rank]
        if args.quiet and not visible:
            continue
        if not visible and not fr.skipped_reason:
            if args.quiet:
                continue
            out.append("  %s  %s" % (_c("PASS", "\033[92m", color), fr.path))
            continue
        label = _c("[%s]" % (fr.worst or "skip").upper(),
                   SEV_COLOR.get(fr.worst or "info", ""), color) if fr.worst else "SKIP"
        out.append("%s %s  (%s)" % (label, fr.path, fr.kind))
        if fr.skipped_reason:
            out.append("      skipped: %s" % fr.skipped_reason)
        for f in visible:
            loc = ":%d" % f.line if f.line else ""
            tag = ""
            if getattr(args, "baseline_keys", None) is not None:
                tag = ("  (new)" if _fkey(f) not in args.baseline_keys
                       else "  (known)")
            out.append("      %s %s%s  %s%s" % (
                _c(f.severity.upper().ljust(8), SEV_COLOR[f.severity], color),
                f.rule, loc, f.title, tag))
            out.append("          %s" % f.detail)
            if f.hint and not args.quiet:
                out.append("          fix: %s" % f.hint)
        out.append("")

    if rep.errors:
        out.append(_c("errors:", SEV_COLOR["high"], color))
        out.extend("  %s" % e for e in rep.errors)
        out.append("")

    out.append(_c("summary", BOLD, color))
    out.append("  score: %d/100   clean files: %d/%d" % (
        rep.score(), rep.clean_files, len(rep.files)))
    by_sev = "  ".join("%s=%d" % (s, counts[s]) for s in SEVERITIES if counts[s])
    out.append("  " + (by_sev if by_sev else "no findings"))
    if getattr(args, "baseline_keys", None) is not None:
        keys = args.baseline_keys
        new_n = sum(1 for fr in rep.files for f in fr.findings
                    if _fkey(f) not in keys)
        out.append("  baseline: %d new / %d known" % (
            new_n, rep.total_findings - new_n))
    return "\n".join(out) + "\n"


def render_json(rep: Report, args: argparse.Namespace) -> str:
    baseline_keys = getattr(args, "baseline_keys", None)
    findings_out = []
    new_n = 0
    for f in rep.files:
        visible = []
        for x in f.findings:
            if SEV_RANK[x.severity] > SEV_RANK[args.min_severity]:
                continue
            entry = {"rule": x.rule, "severity": x.severity,
                     "title": x.title, "detail": x.detail,
                     "line": x.line, "hint": x.hint}
            if baseline_keys is not None:
                is_new = _fkey(x) not in baseline_keys
                entry["new"] = is_new
                if is_new:
                    new_n += 1
            visible.append(entry)
        findings_out.append({
            "path": f.path,
            "kind": f.kind,
            "bytes": f.bytes,
            "skipped": f.skipped_reason,
            "findings": visible,
        })
    payload = {
        "tool": "audit-skill",
        "edition": "basic",
        "version": __version__,
        "roots": rep.roots,
        "score": rep.score(),
        "summary": rep.counts(),
        "files": findings_out,
        "errors": rep.errors,
    }
    if baseline_keys is not None:
        payload["baseline"] = {"known": rep.total_findings - new_n,
                               "new": new_n}
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def render_md(rep: Report, args: argparse.Namespace) -> str:
    counts = rep.counts()
    lines = ["# audit-skill report", "",
             "| metric | value |", "|---|---|",
             "| score | %d/100 |" % rep.score(),
             "| files | %d |" % len(rep.files),
             "| findings | %d |" % rep.total_findings, ""]
    for s in SEVERITIES:
        if counts[s]:
            lines.append("- **%s**: %d" % (s, counts[s]))
    lines.append("")
    min_rank = SEV_RANK[args.min_severity]
    baseline_keys = getattr(args, "baseline_keys", None)
    for fr in rep.files:
        visible = [f for f in fr.findings if SEV_RANK[f.severity] <= min_rank]
        if not visible and not fr.skipped_reason:
            continue
        lines.append("## `%s`" % fr.path)
        lines.append("")
        if fr.skipped_reason:
            lines.append("- skipped: %s" % fr.skipped_reason)
        for f in visible:
            loc = " (line %d)" % f.line if f.line else ""
            tag = ""
            if baseline_keys is not None:
                tag = " — **new**" if _fkey(f) not in baseline_keys else " — known"
            lines.append("- **%s** `%s`%s — %s: %s%s" % (
                f.severity, f.rule, loc, f.title, f.detail, tag))
            if f.hint:
                lines.append("  - fix: %s" % f.hint)
        lines.append("")
    return "\n".join(lines) + "\n"


def cmd_audit(args: argparse.Namespace) -> int:
    roots = args.paths or _default_roots()
    if not roots:
        print("no skill/agent paths found — pass a path explicitly "
              "(e.g. audit-skill audit ./my-skills)", file=sys.stderr)
        return EXIT_ERROR
    missing = [r for r in roots if not os.path.exists(r)]
    if missing:
        print("path(s) not found: %s" % ", ".join(missing), file=sys.stderr)
        return EXIT_ERROR

    rep = scan(roots, exclude=args.exclude)
    if args.format == "json":
        text = render_json(rep, args)
    elif args.format == "md":
        text = render_md(rep, args)
    else:
        text = render_text(rep, args, _use_color(args))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("report written: %s" % args.output, file=sys.stderr)
    else:
        sys.stdout.write(text)

    threshold = SEV_RANK[args.fail_on]
    keys = getattr(args, "baseline_keys", None)
    hit = any(SEV_RANK[f.severity] <= threshold
              and (keys is None or _fkey(f) not in keys)
              for fr in rep.files for f in fr.findings)
    return EXIT_FINDINGS if hit else EXIT_OK


def cmd_rules(args: argparse.Namespace) -> int:
    rows = list(all_rules())
    print("%-8s %-9s %s" % ("ID", "SEVERITY", "TITLE"))
    for rid, sev, title, hint in rows:
        print("%-8s %-9s %s" % (rid, sev, title))
        print("         %s" % hint)
    print("\n%d rules" % len(rows))
    return EXIT_OK


def cmd_selftest(_args: argparse.Namespace) -> int:
    """Scan bundled fixtures and assert the expected rules fire."""
    here = os.path.dirname(os.path.abspath(__file__))
    fixtures = os.path.join(here, "fixtures")
    if not os.path.isdir(fixtures):
        print("fixtures directory missing", file=sys.stderr)
        return EXIT_ERROR

    expectations = {
        "inject.md": {"SEC001", "SEC004", "SEC008", "SEC009"},
        "secrets.md": {"SEC011", "SEC013"},
        "hygiene.md": {"HYG002", "HYG003", "HYG009"},
        "mismatch/SKILL.md": {"HYG008"},
        "clean.md": set(),
    }
    failures = 0
    for name, expected in sorted(expectations.items()):
        path = os.path.join(fixtures, name)
        if not os.path.isfile(path):
            print("FAIL %s: fixture missing" % name)
            failures += 1
            continue
        from .scanner import scan_file
        rep = scan_file(path, force=True)
        got = {f.rule for f in rep.findings}
        missing = expected - got
        # The clean fixture must be pristine: any hit is a false positive.
        false_positives = got if not expected else set()
        if missing:
            print("FAIL %s: expected %s, missing %s" % (
                name, sorted(expected), sorted(missing)))
            failures += 1
        elif false_positives:
            print("FAIL %s: false positive(s): %s" % (
                name, sorted(false_positives)))
            failures += 1
        else:
            print("PASS %s (%d finding(s))" % (name, len(rep.findings)))

    # Frontmatter unit checks
    from . import frontmatter as fm_mod
    sample = "---\nname: x\ndescription: y\nname: z\n---\nbody\n"
    parsed = fm_mod.parse(sample)
    if parsed.dups != ["name"]:
        print("FAIL frontmatter dup detection: %r" % parsed.dups)
        failures += 1
    else:
        print("PASS frontmatter duplicate-key detection")
    if parsed.body.strip() != "body":
        print("FAIL frontmatter body split: %r" % parsed.body)
        failures += 1
    else:
        print("PASS frontmatter body split")

    print("\nselftest: %s" % ("ALL PASS" if failures == 0 else
                              "%d FAILURE(S)" % failures))
    return EXIT_OK if failures == 0 else EXIT_FINDINGS


def main(argv: Optional[List[str]] = None) -> int:
    raw = list(argv) if argv is not None else sys.argv[1:]
    known = {"audit", "rules", "selftest"}
    # Bare invocation (`audit-skill ./path`) behaves like `audit`.
    if not raw or (raw[0] not in known and raw[0] not in ("-h", "--help", "--version")):
        raw = ["audit"] + raw
    parser = build_parser()
    args = parser.parse_args(raw)
    cmd = args.cmd or "audit"
    try:
        if cmd == "rules":
            return cmd_rules(args)
        if cmd == "selftest":
            return cmd_selftest(args)
        return cmd_audit(args)
    except KeyboardInterrupt:
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
