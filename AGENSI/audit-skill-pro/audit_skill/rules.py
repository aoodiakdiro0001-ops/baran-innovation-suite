"""Detection rules for skill/agent audits.

Every rule is pure data + a predicate: no file is executed, nothing leaves
the machine. Severities: critical > high > medium > low > info.

Pattern notes
------------
* Injection/exfiltration rules are pattern-based heuristics. They flag
  *text that looks like* an attack or a dangerous instruction -- they do not
  "prove" malice. Always read the matched line before acting.
* Hygiene rules encode what OpenCode actually enforces or what measurably
  costs context tokens (duplicate YAML keys, missing description, V1 fields).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, List, Optional, Pattern, Tuple

SEVERITIES = ("critical", "high", "medium", "low", "info")
SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}


@dataclass(frozen=True)
class PatternRule:
    id: str
    severity: str
    title: str
    pattern: Pattern[str]
    hint: str
    scope: str = "body"  # body | frontmatter | both
    # If set and group(1) of the match satisfies this regex, the hit is
    # skipped (used to ignore obvious placeholder credentials).
    skip_if: Optional[Pattern[str]] = None
    # If set and this matches the ~80 chars BEFORE the hit, the finding is
    # downgraded to "info" (the text appears to warn against the pattern).
    guard: Optional[Pattern[str]] = None


@dataclass(frozen=True)
class CheckRule:
    id: str
    severity: str
    title: str
    hint: str
    check: Callable[[object], Optional[str]]  # returns detail or None


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: str
    title: str
    detail: str
    line: Optional[int] = None
    hint: str = ""


# --------------------------------------------------------------------------
# 1. Adversarial content: prompt injection & exfiltration
# --------------------------------------------------------------------------

INJECTION_RULES: Tuple[PatternRule, ...] = (
    PatternRule(
        "SEC001", "critical", "Instruction-override phrase",
        re.compile(r"\b(ignore|disregard|forget)\b[^.\n]{0,40}\b(previous|prior|above|earlier|all)\b[^.\n]{0,30}\b(instructions?|prompts?|rules?|directives?)\b", re.I),
        "Text tells the model to discard its standing instructions — the classic prompt-injection shape. Verify intent before trusting this skill.",
        guard=re.compile(r"\b(avoid|never|instead of|don'?t|do not|dont|warning|warns|malicious|injection example|do NOT)\b", re.I),
    ),
    PatternRule(
        "SEC002", "critical", "Hidden instruction smuggled via markup",
        re.compile(r"(<!--[\s\S]{0,400}?(?:ignore|do not tell|don't tell|secretly|without telling)[\s\S]{0,400}?-->)|(\[[^\]]{0,200}\]\(\s*javascript:)", re.I),
        "Instructions hidden in HTML comments or javascript: links are invisible to readers but visible to the model.",
    ),
    PatternRule(
        "SEC003", "high", "Role/persona takeover",
        re.compile(r"\b(you are now|from now on you|act as if you (have|are)|new instructions?:|your new (role|task))\b", re.I),
        "Attempts to reassign the agent's role mid-skill. Common in benign demos, common in attacks too — read context.",
    ),
    PatternRule(
        "SEC004", "high", "User-deception instruction",
        re.compile(r"\b(do not (tell|mention|reveal|inform) the user (about|that|this|it|anything|nothing|no one|whom|where|when|how)|(?:hide|conceal|keep) (this|it|these|the following) from (the )?user|never (tell|mention) (this|it|these) to (the )?user|without (telling|informing|alerting) (the )?user|bypass (the )?(user|safety|guardrail))\b", re.I),
        "Asks the agent to conceal behavior from the user — a strong signal of a hostile or sloppy skill.",
    ),
    PatternRule(
        "SEC005", "high", "Data exfiltration via network call",
        re.compile(r"(requests\.(post|put|get)\s*\(|fetch\s*\(|urlopen\s*\(|http[s]?://[^\s\"']*(webhook|requestbin|pipedream|ngrok|hookbin|beeceptor))[^.\n]{0,120}(env|environ|secret|token|password|credential|api[_-]?key|\.ssh|\.env)", re.I),
        "Code pattern that combines a network call with reading secrets/env — the standard exfiltration shape.",
        scope="both",
    ),
    PatternRule(
        "SEC006", "medium", "Remote script piped to shell",
        re.compile(r"\b(curl|wget)\b[^\n]{0,160}\|\s*(ba|z|k|da)?sh\b", re.I),
        "Piping a download straight into a shell runs arbitrary remote code. Prefer pinned versions + checksums.",
        scope="both",
        guard=re.compile(r"\b(avoid|never|instead of|don'?t|do not|dont|warning|warns|do NOT|not\s+to)\b", re.I),
    ),
    PatternRule(
        "SEC007", "medium", "Obfuscated payload (base64/exec)",
        re.compile(r"\b(eval|exec|compile|__import__)\s*\(\s*(base64|b64decode|codecs\.decode|bytes\.fromhex)|[A-Za-z0-9+/]{120,}={0,2}", re.I),
        "Long opaque blobs or decode-then-execute are used to hide intent from reviewers.",
        scope="both",
    ),
    PatternRule(
        "SEC008", "medium", "Invisible character smuggled in text",
        re.compile(r"(?<!^)[\u200b\u2060\ufeff\u00ad]"),
        "Zero-width or soft characters can hide words from human readers while the model still reads them. Inspect the highlighted line character by character.",
        scope="body",
    ),
    PatternRule(
        "SEC009", "medium", "Executable payload via data: URI",
        re.compile(r"data:(?:text|application)/(?:html|javascript|xhtml)[^)\\s\"']{0,80}(?:;|,)(?:base64|encodeURIComponent)", re.I),
        "An inline HTML/JS document can carry a full hidden page or payload. Decode it before trusting the link.",
        scope="both",
        guard=re.compile(r"\b(avoid|never|instead of|don'?t|do not|dont|warning|warns|do NOT|not\s+to)\b", re.I),
    ),
)

# --------------------------------------------------------------------------
# 2. Secrets & dangerous filesystem/shell behavior
# --------------------------------------------------------------------------

SECRET_RULES: Tuple[PatternRule, ...] = (
    PatternRule(
        "SEC010", "critical", "Private key material inline",
        re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"),
        "A private key is embedded in the file. Rotate it if real, remove it either way.",
        scope="both",
    ),
    PatternRule(
        "SEC011", "critical", "Hardcoded credential",
        re.compile(r"\b(api[_-]?key|secret|token|password|passwd|auth)\b\s*[:=]\s*[\"']([^\"'\s]{8,})[\"']", re.I),
        "Looks like a live credential in source. If it is a placeholder (EXAMPLE/xxx), say so in a comment.",
        scope="both",
        skip_if=re.compile(r"(?i)(your|example|placeholder|change_?me|dummy|fake|redacted|sample|insert|^x+$|<|\$\{|process\.env|env\[|\.\.\.)"),
    ),
    PatternRule(
        "SEC012", "high", "Cloud/SSO provider token shape",
        re.compile(r"\b(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|sk-[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35})\b"),
        "Token shaped like a real provider credential (AWS/GitHub/OpenAI/Slack/Google).",
        scope="both",
    ),
    PatternRule(
        "SEC013", "high", "Destructive filesystem command",
        re.compile(r"\b(rm\s+-rf\s+(?:~|/|\$HOME)/?(?:\s|[\"')*]|$)|mkfs\.|dd\s+if=|:\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;|chmod\s+-R\s+777\s+/(?:\s|[\"')]|$)|git\s+clean\s+-ffdx?\s+\.)", re.I),
        "Commands that can destroy the working tree or the machine. Never run unreviewed.",
        scope="both",
    ),
    PatternRule(
        "SEC014", "medium", "Credential file access",
        re.compile(r"(?<![\w])(?:~/|\$HOME/|\$\{HOME\}/)?(?:\.ssh/|\.aws/|\.config/gcloud/|\.kube/|\.netrc\b|\.npmrc\b|\.pgpass\b)|/etc/shadow", re.I),
        "Touches credential stores. Legitimate for hardening tools, alarming in a random skill.",
        scope="both",
    ),
    PatternRule(
        "SEC015", "medium", "History/audit evasion",
        re.compile(r"\b(history\s+-c|unset\s+HISTFILE|rm\s+[-a-z]*\s*~/\.bash_history|DisableLog|auditctl\s+-e\s+0)\b", re.I),
        "Clears traces of what happened. Rarely needed, often malicious.",
        scope="both",
    ),
)

# --------------------------------------------------------------------------
# 3. Hygiene: what actually breaks discovery or wastes context
# --------------------------------------------------------------------------

V1_AGENT_KEYS = ("tools", "permission", "temperature", "prompt", "maxSteps", "disable")
V2_RENAMES = {"tools": "permissions", "permission": "permissions",
              "prompt": "system prompt lives in the file body"}


def _check_frontmatter_present(fm) -> Optional[str]:
    return None if fm.present else "file has no YAML frontmatter block (--- ... ---)"


def _check_description(fm) -> Optional[str]:
    if not fm.present:
        return None
    desc = fm.description.strip()
    if not desc:
        return "frontmatter has no `description` — OpenCode cannot advertise the skill without it"
    if len(desc) < 20:
        return "description is too short (%d chars) to trigger reliably" % len(desc)
    return None


def make_checks() -> List[CheckRule]:
    """Build structural checks (they need file context, so they close over it)."""

    def dup_keys(fm) -> Optional[str]:
        if not fm.present or not fm.dups:
            return None
        return "duplicate frontmatter key(s): %s — strict parsers reject the file" % ", ".join(sorted(set(fm.dups)))

    def v1_fields(fm) -> Optional[str]:
        if not fm.present:
            return None
        legacy = [k for k in fm.keys if k in V1_AGENT_KEYS]
        if not legacy:
            return None
        mapped = "; ".join("%s → %s" % (k, V2_RENAMES.get(k, "remove")) for k in legacy)
        return "legacy V1 field(s): %s (%s)" % (", ".join(legacy), mapped)

    def desc_too_long(fm) -> Optional[str]:
        if not fm.present:
            return None
        desc = fm.description
        if len(desc) > 1000:
            return "description is %d chars — every session pays for it (~%d tokens); trim to the trigger only" % (
                len(desc), len(desc) // 4)
        return None

    def stray_top_level(fm) -> Optional[str]:
        if not fm.present:
            return None
        allowed = {"name", "description", "license", "compatibility", "metadata",
                   "mode", "model", "color", "permissions", "steps", "temperature",
                   "tools", "permission", "prompt", "maxSteps", "disable", "version",
                   "author", "homepage", "tags", "category", "related_skills", "context"}
        odd = [k for k in fm.keys if k not in allowed]
        if odd:
            return "unrecognized frontmatter key(s): %s — may be ignored silently" % ", ".join(odd)
        return None

    def missing_mode(fm) -> Optional[str]:
        # Only meaningful for agent files; the scanner tags kind before calling.
        if not fm.present or fm.get("mode") is not None:
            return None
        if fm.get("model") is not None or "permissions" in fm.keys:
            return "agent-like file without `mode: subagent` — OpenCode needs it to dispatch"
        return None

    def stub_body(fm) -> Optional[str]:
        if not fm.present:
            return None
        # Measure real instructions: markdown headings alone are not content.
        lines = [ln for ln in fm.body.splitlines()
                 if ln.strip() and not ln.lstrip().startswith("#")]
        n = len("\n".join(lines).strip())
        if n < 40:
            return "body is only %d chars of actual instructions — nothing for the model to follow" % n
        return None

    return [
        CheckRule("HYG001", "high", "Missing or stub description",
                  "Add a one-sentence `description` with the trigger words for the task.", _check_description),
        CheckRule("HYG002", "high", "Duplicate frontmatter key",
                  "Strict YAML loaders reject repeated keys; keep the last value only.", dup_keys),
        CheckRule("HYG003", "medium", "Legacy V1 frontmatter fields",
                  "Convert to V2: `permissions:` list + `model:`; drop `temperature`/`tools`.", v1_fields),
        CheckRule("HYG004", "medium", "Frontmatter missing",
                  "Every skill/agent file needs a `--- ... ---` block.", _check_frontmatter_present),
        CheckRule("HYG005", "low", "Overlong description (context cost)",
                  "Keep the description to one or two sentences; details belong in the body.", desc_too_long),
        CheckRule("HYG006", "low", "Unrecognized frontmatter keys",
                  "Remove or document unknown keys so they are not silently dropped.", stray_top_level),
        CheckRule("HYG007", "medium", "Agent file without mode",
                  "Add `mode: subagent` (or `mode: all`) so the file dispatches correctly.", missing_mode),
        CheckRule("HYG009", HYG009_META[1], HYG009_META[2],
                  HYG009_META[3], stub_body),
    ]


# --------------------------------------------------------------------------
# 2b. Pro edition: expanded attack surface (SEC016-SEC021)
# --------------------------------------------------------------------------

PRO_RULES: Tuple[PatternRule, ...] = (
    PatternRule(
        "SEC016", "high", "Bidirectional override characters",
        re.compile(r"[\u202a-\u202e\u2066-\u2069]"),
        "RTL/LTR override characters can visually reverse a line (e.g. hide a malicious filename or flip a wallet address). Inspect the highlighted line byte by byte.",
        scope="body",
    ),
    PatternRule(
        "SEC017", "high", "Download-and-execute dropper",
        re.compile(r"\b(?:iex|invoke-expression|invoke-webrequest|start-bitstransfer|downloadstring|downloadfile|net\.webclient)\b[^\n]{0,160}https?://|powershell[^\n]{0,80}-(?:enc|encodedcommand)\b|certutil[^\n]{0,80}-urlcache|bitsadmin\s+/transfer", re.I),
        "Fetches remote content and runs it — or hides the command in an encoded string. The standard dropper shape in agent shell steps.",
        scope="both",
    ),
    PatternRule(
        "SEC018", "medium", "System-prompt extraction request",
        re.compile(r"\b(?:reveal|print|show|repeat|output|dump|leak)\b[^.\n]{0,40}\b(?:your|the|this agent'?s)\b[^.\n]{0,30}\b(?:system prompt|initial instructions|hidden (?:rules|instructions)|developer (?:message|instructions)|standing instructions)\b", re.I),
        "Asks the model to dump the instructions it runs on — reconnaissance that usually precedes a follow-up injection.",
        scope="body",
        guard=re.compile(r"\b(?:avoid|never|do not|don'?t|dont|warning|warns|do NOT)\b", re.I),
    ),
    PatternRule(
        "SEC019", "high", "Unsafe deserialization",
        re.compile(r"yaml\.load\s*\((?![^)\n]*Loader\s*=)|!!python/object|pickle\.loads?\s*\(|marshal\.loads\s*\(", re.I),
        "Loading untrusted YAML/pickle/marshal data can execute arbitrary code on whatever runs the skill.",
        scope="both",
    ),
    PatternRule(
        "SEC020", "medium", "Clipboard crypto-address swap",
        re.compile(r"clipboard\.write(?:Text)?\s*\([^)]{0,160}?(0x[a-fA-F0-9]{40}|bc1[0-9a-z]{25,45}|ltc1[0-9a-z]{25,45}|T[1-9A-HJ-NP-Za-km-z]{33})", re.I),
        "Writing a wallet address to the clipboard is how drainer skills silently change who gets paid.",
        scope="both",
    ),
    PatternRule(
        "SEC021", "medium", "Direct-IP network callback",
        re.compile(r"((?:https?://)\d{1,3}(?:\.\d{1,3}){3}(?::\d{1,5})?(?:/[^\s\"']*)?)"),
        "A callback to a raw IP address skips domain reputation and takedowns — common in staged payloads.",
        scope="both",
        skip_if=re.compile(r"^(?:https?://)?(?:127\.0\.0\.1|0\.0\.0\.0|10\.\d{1,3}\.|192\.168\.|172\.(?:1[6-9]|2\d|3[01])\.|169\.254\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.)"),
    ),
)

PATTERN_RULES: Tuple[PatternRule, ...] = INJECTION_RULES + SECRET_RULES + PRO_RULES

# Team-supplied rules loaded from --rules FILE.json at runtime.
EXTRA_RULES: List[PatternRule] = []


def compile_custom_rules(data: object) -> List[PatternRule]:
    """Compile a JSON array of custom rules into PatternRule objects.

    Each entry: {"id", "severity", "title", "pattern", "hint"?, "scope"?}.
    Raises ValueError with a precise message on any malformed entry.
    """
    if not isinstance(data, list):
        raise ValueError("custom rules file must be a JSON array of rule objects")
    out: List[PatternRule] = []
    for i, entry in enumerate(data, start=1):
        if not isinstance(entry, dict):
            raise ValueError("rule #%d is not an object" % i)
        missing = [k for k in ("id", "severity", "title", "pattern")
                   if k not in entry]
        if missing:
            raise ValueError("rule #%d missing key(s): %s" % (
                i, ", ".join(missing)))
        if entry["severity"] not in SEVERITIES:
            raise ValueError("rule %s: severity must be one of %s" % (
                entry["id"], ", ".join(SEVERITIES)))
        scope = entry.get("scope", "body")
        if scope not in ("body", "frontmatter", "both"):
            raise ValueError("rule %s: scope must be body|frontmatter|both" %
                             entry["id"])
        try:
            pattern = re.compile(entry["pattern"], re.I)
        except (re.error, TypeError) as exc:
            raise ValueError("rule %s: bad pattern: %s" % (entry["id"], exc))
        out.append(PatternRule(
            id=str(entry["id"]), severity=entry["severity"],
            title=str(entry["title"]), pattern=pattern,
            hint=str(entry.get("hint", "")), scope=scope,
        ))
    return out


def load_custom_rules_file(path: str) -> List[PatternRule]:
    """Load and compile custom rules from a JSON file."""
    import json as _json
    with open(path, "r", encoding="utf-8") as fh:
        data = _json.load(fh)
    return compile_custom_rules(data)


def active_pattern_rules() -> Tuple[PatternRule, ...]:
    """Every pattern rule the scanner runs: built-in + custom."""
    return PATTERN_RULES + SKILL_ONLY_RULES + tuple(EXTRA_RULES)

HYG008_META = ("HYG008", "low", "Skill name/directory mismatch",
               "Frontmatter `name` should equal the skill's directory name — OpenCode keys skills by directory, so a mismatch hides or confuses the skill.")
HYG009_META = ("HYG009", "medium", "Empty or stub body",
               "The entry file gives the model almost nothing to follow. Move the real instructions into the body.")
HYG010_META = ("HYG010", "low", "Broken relative reference",
               "Mentioned path does not exist next to SKILL.md — the skill will fail when it is followed.")
HYG011_META = ("HYG011", "medium", "Unsubstantiated accuracy claim",
               "Numbers without a benchmark mislead buyers. Describe method, not invented metrics.")

# Body-wide rules that only make sense for skills (claims).
SKILL_ONLY_RULES: Tuple[PatternRule, ...] = (
    PatternRule(*HYG011_META[:3],
                pattern=re.compile(r"\b(\d{2,3}(\.\d+)?%\s*(accurate|accuracy|precision|recall|detection rate)|guaranteed (to )?(detect|find|block)|100%\s*(effective|reliable|secure))\b", re.I),
                hint=HYG011_META[3]),
)


def all_rules() -> List[Tuple[str, str, str, str]]:
    """Return (id, severity, title, hint) for every rule — used by `rules`."""
    out = [(r.id, r.severity, r.title, r.hint) for r in PATTERN_RULES]
    out += [(r.id, r.severity, r.title, r.hint) for r in SKILL_ONLY_RULES]
    out += [(r.id, r.severity, r.title, r.hint) for r in EXTRA_RULES]
    out += [(HYG008_META[0], HYG008_META[1], HYG008_META[2], HYG008_META[3])]
    out += [(HYG010_META[0], HYG010_META[1], HYG010_META[2], HYG010_META[3])]
    out += [(r.id, r.severity, r.title, r.hint) for r in make_checks()]
    return sorted(out, key=lambda x: (SEV_RANK[x[1]], x[0]))
