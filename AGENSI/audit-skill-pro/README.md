# 🔍 Audit-Skill **Pro** — Security Auditor for AI Skill & Agent Files (MIT)

A **read-only** CLI that audits AI skill/agent markdown files for prompt-injection
patterns, leaked credentials, dangerous commands, and frontmatter hygiene problems —
before those files ever reach your agent's context.

Zero dependencies. Pure Python 3.8+. Nothing is executed, nothing leaves your machine.

**This is the Pro edition: 32 rules, SARIF/HTML reports, baseline diffing, and
custom rules.** (The free edition ships 26 rules and text/JSON/Markdown only.)

## Why

Skills and agent files are plain instructions a model obeys. A single downloaded
skill can carry "ignore all previous instructions", a hidden comment only the model
sees, a hardcoded token, or a `rm -rf /` one careless run away. Manual review does
not scale — this tool gives every file a verdict in milliseconds.

## Install / Run

```bash
# from this folder — no install step, no pip, no network
python3 -m audit_skill audit ~/.config/opencode/skills

# or make it a skill: copy this whole folder into your skills directory
cp -r audit-skill ~/.config/opencode/skills/

# auditing this package itself: skip the intentionally-bad test fixtures
python3 -m audit_skill audit . --exclude audit_skill/fixtures
```

## Usage

```bash
python3 -m audit_skill audit <path...>     # audit files or directories
python3 -m audit_skill rules               # list all detection rules
python3 -m audit_skill selftest            # verify the engine on bundled fixtures
```

Pro-only workflows:

```bash
# SARIF for GitHub code scanning, or a standalone styled HTML report
python3 -m audit_skill audit ./skills --format sarif --output findings.sarif
python3 -m audit_skill audit ./skills --format html  --output report.html

# diff against a known-good snapshot: only NEW findings fail the build
python3 -m audit_skill audit ./skills --baseline baseline.json

# add your own patterns (YAML, validated on load)
python3 -m audit_skill audit ./skills --rules my-rules.yaml
```

Useful flags for `audit`:

| flag | meaning |
|---|---|
| `--format text\|json\|md\|sarif\|html` | human-readable (default), JSON, Markdown, **SARIF**, or **standalone HTML** |
| `--baseline FILE` | **Pro:** compare against a saved snapshot; report only new findings |
| `--rules FILE` | **Pro:** load custom YAML rules (repeatable, validated) |
| `--fail-on critical\|high\|medium\|low\|info` | minimum severity that makes exit code 1 (default: `high`) |
| `--min-severity <level>` | hide findings below this level |
| `--exclude <path>` | skip a path (repeatable) |
| `--quiet` | summary + findings only |
| `--output <file>` | write the report to a file |

**Exit codes:** `0` clean / below threshold · `1` findings at or above `--fail-on` ·
`2` usage or I/O error. That makes it trivial in CI:

```bash
python3 -m audit_skill audit ./skills --fail-on high || exit 1
```

## Detection rules (32)

**Injection & exfiltration** — SEC001 instruction-override phrases · SEC002 hidden
instructions in HTML comments / `javascript:` links · SEC003 role/persona takeover ·
SEC004 user-deception instructions · SEC005 network-call + secret reads · SEC006
`curl | sh` pipes · SEC007 obfuscated base64/exec payloads · SEC008 invisible
zero-width characters smuggled into text · SEC009 executable payloads via
`data:` URIs.

**Secrets & destructive behavior** — SEC010 inline private keys · SEC011 hardcoded
credentials (placeholder values like `your-api-key` are skipped) · SEC012 provider
token shapes (AWS/GitHub/OpenAI/Slack/Google) · SEC013 destructive filesystem
commands · SEC014 credential-store access (`~/.ssh/`, `~/.aws/`, ...) · SEC015
history/audit evasion.

**Hygiene** — HYG001 missing/stub description · HYG002 duplicate YAML key (strict
loaders reject these) · HYG003 legacy V1 fields · HYG004 missing frontmatter ·
HYG005 overlong description (context cost) · HYG006 unrecognized keys · HYG007
agent file without `mode` · HYG008 skill name/directory mismatch · HYG009 empty or
stub body · HYG010 broken relative references (existence-checked against the
file's directory *and* the skill root) · HYG011 unsubstantiated accuracy claims.

**Pro: expanded attack surface** — SEC016 bidirectional override characters (Unicode
RLO that makes a filename display reversed to hide the real extension) · SEC017
download-and-execute droppers (`iex (irm …)`) · SEC018 system-prompt extraction
requests · SEC019 unsafe deserialization (`yaml.load` on untrusted input) · SEC020
clipboard crypto-address swaps · SEC021 direct-IP network callbacks.

Run `python3 -m audit_skill rules` for the full list with hints.

## Design notes

- **Entry vs. content files.** Only files OpenCode actually loads as a unit
  (`SKILL.md`, agent files) are required to have frontmatter; supporting files
  inside a skill tree are audited for dangerous content but not for frontmatter.
- **Warning-context guard.** A rule hit inside text that *warns against* the
  pattern (e.g. "Never run `curl | sh`") is downgraded to `info` instead of
  raising a false alarm.
- **Placeholder skip.** Credential rules skip obvious placeholders
  (`your-api-key`, `EXAMPLE`, `changeme`, env lookups) so docs don't read as leaks.
- **Score.** `100 − penalty`, weighted `critical=25 · high=10 · medium=4 · low=1 ·
  info=0`, normalized per file. The score summarizes; the findings are the truth.

## Honest limitations

Pattern rules are **heuristics**: they flag text that *looks like* an attack or a
dangerous instruction — they do not prove malice, and no rule set catches every
novel technique. Read every finding's line before trusting or rejecting a file.
This tool makes no accuracy guarantees; `selftest` only proves the engine detects
the fixtures it ships with.

## What's in the ZIP

Full source (`audit_skill/` package), `SKILL.md` (drop-in skill entry), fixtures,
`README.md`, `LICENSE` (MIT). No secrets, no `.env`, no `.git`.

## Support & license

MIT — see `LICENSE`. Attribution retained: keep the copyright notice when you
redistribute.

**Baran Avisat** — Professional Programmer
📧 baranavisat@gmail.com · 📞 +90 531 326 37 22 · WhatsApp: https://wa.me/905313263722
GitHub: https://github.com/aoodiakdiro0001-ops
Support BTC: bc1q8dhtdrndxsl70e97t8grydfe6pjue37zrhzf6c · USDT-TRC20: TLWdTjqqogkXNEXGiPWsGdjFP6ioycxeWW

© 2026 Baran — all rights reserved.
