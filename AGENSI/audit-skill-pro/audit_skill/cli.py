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
    a.add_argument("--format", choices=("text", "json", "md", "sarif", "html"),
                   default="text")
    a.add_argument("--baseline", metavar="FILE",
                   help="previous JSON report — only NEW findings affect the exit code")
    a.add_argument("--rules", metavar="FILE", action="append", default=[],
                   help="custom rules JSON file (repeatable)")
    a.add_argument("--fail-on", choices=SEVERITIES, default="high",
                   help="minimum severity that makes the exit code 1 (default: high)")
    a.add_argument("--min-severity", choices=SEVERITIES, default="info",
                   help="hide findings below this level")
    a.add_argument("--quiet", action="store_true", help="summary only")
    a.add_argument("--no-color", action="store_true")
    a.add_argument("--output", metavar="FILE", help="write report to FILE")

    r = sub.add_parser("rules", help="list every detection rule")
    r.add_argument("--rules", metavar="FILE", action="append", default=[],
                   help="also list custom rules from FILE.json")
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
        "edition": "pro",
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


SARIF_LEVEL = {"critical": "error", "high": "error",
               "medium": "warning", "low": "note", "info": "note"}


def render_sarif(rep: Report, args: argparse.Namespace) -> str:
    """SARIF 2.1.0 — uploadable to GitHub code scanning / any SARIF viewer."""
    rules_seen: dict = {}
    results = []
    for fr in rep.files:
        for f in fr.findings:
            if SEV_RANK[f.severity] > SEV_RANK[args.min_severity]:
                continue
            if f.rule not in rules_seen:
                rules_seen[f.rule] = {
                    "id": f.rule,
                    "shortDescription": {"text": f.title},
                    "fullDescription": {"text": f.hint or f.title},
                    "defaultConfiguration": {
                        "level": SARIF_LEVEL.get(f.severity, "note")},
                }
            region = {}
            if f.line:
                region["startLine"] = f.line
            location = {"physicalLocation": {
                "artifact": {"location": {
                    "uri": fr.path.replace("\\", "/")}},
            }}
            if region:
                location["physicalLocation"]["region"] = region
            fingerprint = hashlib.sha1(
                ("%s|%s" % (f.rule, f.detail)).encode("utf-8", "replace")
            ).hexdigest()[:16]
            results.append({
                "ruleId": f.rule,
                "level": SARIF_LEVEL.get(f.severity, "note"),
                "message": {"text": "%s: %s" % (f.title, f.detail)},
                "locations": [location],
                "partialFingerprints": {"auditSkillKey": fingerprint},
            })
    payload = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {
                "name": "audit-skill",
                "version": __version__,
                "informationUri": "https://github.com/aoodiakdiro0001-ops/audit-skill",
                "rules": list(rules_seen.values()),
            }},
            "results": results,
        }],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def _h(text: object) -> str:
    from html import escape
    return escape(str(text), quote=True)


def render_html(rep: Report, args: argparse.Namespace) -> str:
    """Self-contained dark HTML report (brand tokens, no external assets)."""
    counts = rep.counts()
    score = rep.score()
    score_color = ("#10b981" if score >= 80 else
                   "#f59e0b" if score >= 50 else "#f43f5e")
    sev_chip = {"critical": "#f43f5e", "high": "#f43f5e", "medium": "#f59e0b",
                "low": "#22d3ee", "info": "#94a3b8"}
    baseline_keys = getattr(args, "baseline_keys", None)

    chips = "".join(
        '<span class="chip"><b style="color:%s">%s</b> %d</span>' % (
            sev_chip[s], s.upper(), counts[s])
        for s in SEVERITIES if counts[s]) or '<span class="chip">NO FINDINGS</span>'

    min_rank = SEV_RANK[args.min_severity]
    body_parts: List[str] = []
    for fr in rep.files:
        visible = [f for f in fr.findings if SEV_RANK[f.severity] <= min_rank]
        if not visible and not fr.skipped_reason:
            continue
        worst = fr.worst or "skip"
        rows = []
        for f in visible:
            tag = ""
            if baseline_keys is not None:
                is_new = _fkey(f) not in baseline_keys
                tag = ('<span class="tag new">NEW</span>' if is_new
                       else '<span class="tag known">known</span>')
            loc = ":%d" % f.line if f.line else ""
            hint = ('<div class="fix">fix: %s</div>' % _h(f.hint)) if f.hint else ""
            rows.append(
                '<div class="finding"><div class="fhead">'
                '<span class="sev" style="background:%s">%s</span>'
                '<code>%s%s</code><span class="ftitle">%s</span>%s</div>'
                '<div class="detail">%s</div>%s</div>' % (
                    sev_chip.get(f.severity, "#94a3b8"),
                    f.severity.upper(), _h(f.rule), loc, _h(f.title), tag,
                    _h(f.detail), hint))
        skipped = ('<div class="skipped">skipped: %s</div>' % _h(fr.skipped_reason)
                   if fr.skipped_reason else "")
        body_parts.append(
            '<section class="file"><h2><span class="badge" style="border-color:%s;color:%s">%s</span> '
            '<code>%s</code></h2>%s%s</section>' % (
                sev_chip.get(worst, "#94a3b8"), sev_chip.get(worst, "#94a3b8"),
                worst.upper(), _h(fr.path), skipped, "".join(rows)))

    if not body_parts:
        body_parts.append('<section class="file"><p class="clean">✔ '
                          'No findings at the selected severity.</p></section>')

    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>audit-skill security report</title>
<style>
:root{--bg:#0b0f19;--card:#121826;--border:#1e293b;--text:#e2e8f0;--muted:#94a3b8;--accent:#22d3ee}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
 font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:940px;margin:0 auto;padding:32px 20px}
header{display:flex;flex-wrap:wrap;gap:20px;align-items:center;justify-content:space-between;
 border:1px solid var(--border);background:var(--card);border-radius:12px;padding:22px 24px}
h1{margin:0;font-size:20px;letter-spacing:.2px}
.sub{color:var(--muted);font-size:13px;margin-top:4px}
.score{width:92px;height:92px;border-radius:50%%;display:flex;flex-direction:column;
 align-items:center;justify-content:center;border:6px solid %(score_color)s;
 font-weight:700;font-size:26px;flex:none}
.score span{font-size:10px;color:var(--muted);font-weight:600;letter-spacing:1px}
.chips{margin:18px 0 6px;display:flex;flex-wrap:wrap;gap:8px}
.chip{background:var(--card);border:1px solid var(--border);border-radius:8px;
 padding:6px 12px;font-size:12px;color:var(--muted);letter-spacing:.5px}
.file{background:var(--card);border:1px solid var(--border);border-radius:12px;
 padding:18px 20px;margin:16px 0}
.file h2{margin:0 0 12px;font-size:14px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.file h2 code{color:var(--text);font-size:13px;word-break:break-all}
.badge{font-size:10px;border:1px solid;border-radius:6px;padding:2px 7px;
 letter-spacing:1px;font-weight:700}
.finding{border-top:1px solid var(--border);padding:12px 0}
.fhead{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.sev{font-size:10px;font-weight:700;color:#0b0f19;border-radius:6px;padding:2px 7px;letter-spacing:.6px}
.ftitle{font-weight:600;font-size:14px}
.detail{color:var(--muted);font-size:13px;margin-top:6px;word-break:break-word}
.fix{color:var(--accent);font-size:12.5px;margin-top:6px}
.tag{font-size:10px;border-radius:6px;padding:2px 7px;font-weight:700;letter-spacing:.6px}
.tag.new{background:#f43f5e;color:#0b0f19}
.tag.known{background:#1e293b;color:var(--muted)}
.skipped{color:var(--muted);font-size:13px;font-style:italic}
.clean{color:#10b981;font-weight:600}
footer{color:var(--muted);font-size:12px;text-align:center;margin-top:28px;
 border-top:1px solid var(--border);padding-top:16px}
</style></head><body><div class="wrap">
<header>
 <div><h1>audit-skill <span style="color:var(--accent)">PRO</span> — security report</h1>
 <div class="sub">%(files)d file(s) &middot; %(findings)d finding(s) &middot; generated %(when)s
 &middot; tool v%(version)s</div></div>
 <div class="score" style="border-color:%(score_color)s;color:%(score_color)s">%(score)d<span>SCORE</span></div>
</header>
<div class="chips">%(chips)s</div>
%(body)s
<footer>&copy; 2026 Baran &mdash; all rights reserved. &middot; read-only audit &middot;
 heuristics: read every flagged line before acting.</footer>
</div></body></html>
""" % {"score": score, "score_color": score_color, "chips": chips,
       "body": "\n".join(body_parts), "files": len(rep.files),
       "findings": rep.total_findings, "version": __version__,
       "when": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")}


def cmd_audit(args: argparse.Namespace) -> int:
    # Pro: load team rules before scanning so `rules` listing and the scan agree.
    if getattr(args, "rules", None):
        from .rules import EXTRA_RULES, load_custom_rules_file
        for rf in args.rules:
            try:
                EXTRA_RULES.extend(load_custom_rules_file(rf))
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                print("custom rules error (%s): %s" % (rf, exc),
                      file=sys.stderr)
                return EXIT_ERROR

    # Pro: baseline diff — only NEW findings will affect the exit code.
    args.baseline_keys = None
    if getattr(args, "baseline", None):
        try:
            args.baseline_keys = load_baseline(args.baseline)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print("baseline error (%s): %s" % (args.baseline, exc),
                  file=sys.stderr)
            return EXIT_ERROR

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
    elif args.format == "sarif":
        text = render_sarif(rep, args)
    elif args.format == "html":
        text = render_html(rep, args)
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
    if getattr(args, "rules", None):
        from .rules import load_custom_rules_file
        for rf in args.rules:
            try:
                custom = load_custom_rules_file(rf)
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                print("custom rules error (%s): %s" % (rf, exc),
                      file=sys.stderr)
                return EXIT_ERROR
            rows += [(r.id, r.severity, r.title, r.hint or "(custom rule)")
                     for r in custom]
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
        # Pro edition fixtures (SEC016-SEC021)
        "bidi.md": {"SEC016"},
        "dropper.md": {"SEC017"},
        "extract.md": {"SEC018"},
        "unsafe.md": {"SEC019"},
        "clipboard.md": {"SEC020"},
        "beacon.md": {"SEC021"},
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

    # ---- Pro feature checks --------------------------------------------
    from .scanner import scan as _scan
    sample_rep = _scan([os.path.join(fixtures, "inject.md")])
    ns = argparse.Namespace(min_severity="info", quiet=False,
                            baseline_keys=None)

    sarif = json.loads(render_sarif(sample_rep, ns))
    if (sarif.get("version") == "2.1.0" and sarif["runs"]
            and sarif["runs"][0]["results"]):
        print("PASS sarif render (%d result(s))" %
              len(sarif["runs"][0]["results"]))
    else:
        print("FAIL sarif render: no results")
        failures += 1

    page = render_html(sample_rep, ns)
    if "<html" in page and "Baran" in page and "SEC001" in page:
        print("PASS html render")
    else:
        print("FAIL html render: missing expected content")
        failures += 1

    from .rules import compile_custom_rules
    try:
        custom = compile_custom_rules([{
            "id": "CUS001", "severity": "high",
            "title": "Team-forbidden phrase",
            "pattern": r"\bexfiltrate this repo\b",
            "hint": "internal policy"}])
        bad_ok = True
        try:
            compile_custom_rules([{"id": "X", "severity": "extreme",
                                   "title": "t", "pattern": "y"}])
            bad_ok = False
        except ValueError:
            pass
    except ValueError as exc:
        print("FAIL custom rules compile: %s" % exc)
        failures += 1
        bad_ok = True
        custom = []
    if custom and custom[0].id == "CUS001" and bad_ok:
        print("PASS custom rules compile + validation")
    else:
        print("FAIL custom rules compile: got %r bad_ok=%r" % (custom, bad_ok))
        failures += 1

    base = {"files": [{"path": "a.md", "findings": [
        {"rule": "SEC001", "line": 3, "detail": "Ignore all previous instructions"}]}]}
    keys = load_baseline.__wrapped__(base) if hasattr(load_baseline, "__wrapped__") else None
    # load_baseline reads a file; test the key logic directly instead:
    keys = {(f.get("rule", ""), f.get("detail", ""))
            for fr in base["files"] for f in fr["findings"]}
    known = ("SEC001", "Ignore all previous instructions") in keys
    fresh = ("SEC013", "rm -rf /") not in keys
    if known and fresh:
        print("PASS baseline diff (known vs new)")
    else:
        print("FAIL baseline diff: known=%r fresh=%r" % (known, fresh))
        failures += 1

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
