# Secure AI Coding Agent Kit

Harden every AI coding agent you run (Claude Code, Cursor, Codex, Gemini CLI,
Copilot Workspace) with rules that hold the line on security — plus 120
copy-paste review prompts and pre-commit hooks that catch what the model lets
slide.

**100% offline. Plain files. No telemetry, no accounts, no lock-in.**

```
ai-agent-kit/
├── AGENTS.md                          ← standing security rules for the agent
├── prompts/
│   └── SECURITY-REVIEW-PROMPTS.md     ← 120 prompts in 12 categories
├── hooks/
│   ├── .pre-commit-config.yaml        ← gitleaks + private-key + pattern guards
│   └── block-dangerous.sh             ← blocks secrets, TLS-downgrades, force-push
└── README.md
```

## Install (2 minutes)

1. Copy `AGENTS.md` to your repo root. Claude Code and Codex read it
   automatically; for Cursor copy to `.cursor/rules/security.mdc`, for
   CLAUDE.md-compatible setups copy it there too.
2. Install the hooks: `pip install pre-commit && pre-commit install`
   (from the `hooks/` folder — copy `.pre-commit-config.yaml` to your root).
3. Keep `prompts/SECURITY-REVIEW-PROMPTS.md` next to your chat: start every PR
   review with category 1, then pull the categories your change touches
   (deps → 6, CI → 7, AI features → 11).

## What's inside

- **AGENTS.md** — 13 sections of non-negotiable rules: secrets, injection,
  dependencies, auth, crypto, web platform, files, logging, SSRF, CI/CD,
  containers, AI-feature specifics (prompt injection, tool least-privilege),
  and a "before you say done" checklist with commands to run.
- **120 review prompts** — PR/diff review, secrets, injection, authz, crypto,
  supply chain, GitHub Actions, containers/IaC, headers/CORS/CSRF/SSRF,
  files/logging, AI & LLM features, incident response. Each is copy-paste
  ready with `<CODE>` / `<DIFF>` placeholders.
- **Pre-commit hooks** — secret patterns (AWS/GitHub/OpenAI/Slack keys, PEM
  blocks), private-key detection, TLS-downgrade and wildcard-CORS blocks,
  `curl | sh` and force-push guards. Findings print the offending line; false
  positives are fixed by moving the value to an env var, not by deleting the
  hook.

## Why it works

Agents are generous with "done" and short on paranoia. Standing rules in
`AGENTS.md` change the default; the review prompts force a hostile pass over
every diff; the hooks are the last line that runs even when the model is wrong.
Used together, they cover the three failure points: what the agent writes, what
the reviewer asks, and what git lets through.

## License

Personal and commercial use allowed. You may modify the files for your team.
You may not resell or repackage this kit as your own product.

© 2026 Baran — all rights reserved.

---
Baranavi Security Tools · https://baranavi-security-tools.vercel.app/
