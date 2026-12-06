# Free Stack — Project Policy & Index

> This file is loaded as project instructions for every OpenCode session in this
> repository. Keep it short; full data lives in `registry.json`, history in
> `USAGE_LOG.md`.

## Policy: 100% free & open source

- **No paid subscriptions, no rented plans.** Only free tiers, hosted-free
  models, and fully local models are allowed for work in this project.
- **Approved model sources** (see `registry.json` for the live list):
  - `opencode/*-free` — hosted free models (current default:
    `opencode/mimo-v2.6-flash-free`)
  - `groq/*` — Groq free tier (incl. `allam-2-7b` for Arabic)
  - `openrouter/*:free` — OpenRouter free-tagged models
  - `ollama/*` and `lmstudio/*` — 100% local, full privacy, zero tokens
  - `vercel/*` — free contributor/free models
- **Privacy:** for anything sensitive prefer local models (`ollama/qwen3:8b`,
  the `menay` agent). Never send secrets to cloud models.
- **Secrets** live only in `C:\Users\Excaliburr\.secrets\opencode\*.key`
  (outside git, ACL-locked) and are referenced from the global config via
  `{file:...}`. Never inline keys into config, code, or commits.

## Before starting a task

1. Check `registry.json` → `features` for what is enabled (LSP, plugins, MCP,
   automations) and `verification` for the last known-good state.
2. Prefer free/local models listed under `policy.approved_sources`.
3. After finishing a task, append an entry to `USAGE_LOG.md` (date, task,
   model used, tools/features used, outcome) so future sessions can build on it.

## Standing rules (owner directives — never drop these)

1. **3-strike subagent rule:** any subagent that fails/errors 3 times on the
   same task → the main session takes over and completes the task itself.
   (Proven 2026-12-05: free-coder crashed 4× with `reasoning_content
   unsupported`; main session built IconForge solo, verified ALL PASS.)
2. **"Baran" copyright in every product:** every product we ship must carry
   `© 2026 Baran — all rights reserved.` in its README/license section AND
   visibly in the UI (or book footer/cover). Applies to Gumroad listings,
   ZIP contents, and generated PDFs.

## Quick feature map

| Feature | Where | Status |
|---|---|---|
| Free LLMs | `registry.json` → `providers` | 51 free models indexed |
| LSP | global `opencode.json` → `"lsp": true` | 9 servers installed |
| Plugins | `~/.config/opencode/plugins/menay-failover` | active (quota failover) |
| MCP | global `opencode.json` → `mcp.servers.browse` | active |
| Background automation | OpenCode automations | 1 active (Dec 8 check) |
| Session sharing | `opencode export <sessionID> --sanitize` | available |
| Custom tools/skills | plugins, MCP, `skills/`, `commands` | 64 vendor skills |
| Secrets | `~/.secrets/opencode/*.key` | isolated, ACL-locked |
