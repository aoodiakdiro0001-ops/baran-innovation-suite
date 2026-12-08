---
name: audit-skill
description: Use when a task needs AI skill or agent markdown files audited for prompt-injection patterns, hidden instructions, leaked credentials, dangerous shell commands, or broken frontmatter before they are installed or trusted. Also use for security review of downloaded skills, agents directories, and SKILL.md hygiene checks.
---

# Audit-Skill — audit skill/agent files before you trust them

Read-only auditor. It never executes the files it scans and never sends anything
anywhere. Findings are **heuristics** — always open the reported line and judge it.

## Workflow

1. Run the self-test first so you know the engine is intact:

   ```bash
   python3 -m audit_skill selftest
   ```

   Expect `selftest: ALL PASS` and exit code 0.

2. Audit the target. Default discovery covers the common skill/agent locations:

   ```bash
   python3 -m audit_skill audit ~/.config/opencode/skills .opencode/agents
   ```

   Explicit files are audited even when they don't look like skills; directory
   walks skip unrelated markdown.

3. Report to the user:
   - **score /100**, per-severity counts, and every `critical`/`high` finding with
     its file, line, and quoted text;
   - say plainly whether a hit is likely malicious, a doc talking *about* a
     pattern (downgraded to `info`), or a hygiene issue;
   - never claim a file is "safe" — say what was and wasn't found.

4. For CI or scripting use `--format json` and the exit codes:
   `0` clean · `1` findings at or above `--fail-on` (default `high`) · `2` error.

## Command reference

```bash
python3 -m audit_skill audit <paths...> \
    [--format text|json|md|sarif|html] [--fail-on SEVERITY] [--min-severity SEVERITY] \
    [--exclude PATH] [--baseline FILE] [--rules FILE] [--quiet] [--output FILE]
python3 -m audit_skill rules      # 32 rules with severities and hints
python3 -m audit_skill selftest   # bundled fixtures + frontmatter unit checks
```

Pro extras: `--format sarif` (GitHub code scanning) and `--format html` (standalone
styled report); `--baseline FILE` reports only findings new since the snapshot;
`--rules FILE` loads custom YAML rules (repeatable, validated on load).

## Reading the output

- `critical/high` — injection, deception, live-looking secrets, destructive
  commands. Verify the line, then treat the file as hostile or remove it.
- `medium/low` — hygiene and broken references (`scripts/...` that doesn't exist)
  that will make the skill fail at runtime.
- `info` — rule matched inside warning text; context says the file is *warning
  against* the pattern.

## Limitations (state them when asked)

Heuristic pattern matching: no accuracy guarantee, novel techniques can evade it,
and every finding needs human confirmation. `selftest` proves fixture detection
only.
