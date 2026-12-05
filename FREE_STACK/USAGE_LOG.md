# Usage Log — Free Stack

Append one entry per completed task. Format:

```
## YYYY-MM-DD — <task title>
- Model: <provider/model actually used>
- Features: <LSP / plugin / MCP / automation / subagent ... used>
- Outcome: <done / blocked / partial + short note>
```

## 2026-12-04 — GitHub Actions workflow bundle repair (all 42 workflows)

- Model: `opencode/mimo-v2.6-flash-free` (hosted free)
- Features: `tools.execute` code mode, shell tool, GitHub REST via token,
  actionlint + PyYAML + node --test + pytest local verification
- Outcome: done — 38/38 runs green (27 push + 11 manual dispatch), all 42
  workflows active with green last run; recurring failure emails stopped

## 2026-12-04 — excalibur-demo.mp4 → 19s GIF, publish to Gumroad + DEV.to + Hashnode

- Model: `opencode/mimo-v2.6-flash-free` (hosted free)
- Features: browser MCP (`browse`) with file upload by ref, imageio-ffmpeg
  palette pipeline, DOM paste-event workaround for Hashnode editor
- Outcome: done — GIF live on 3 surfaces (305 KB, 960×540)

## 2026-12-04 — Free Stack setup: inventory, LSP, secrets isolation, registry

- Model: `opencode/mimo-v2.6-flash-free` (hosted free) + verification call on
  `groq/gpt-oss-20b` (free tier)
- Features: `tools.opencode.models` inventory (51 free models), LSP enabled +
  9 servers installed, `{file:}` secret migration to `~/.secrets/opencode/`
  (ACL-locked), plugin audit (menay-failover active), automations audit,
  project instructions wired to `FREE_STACK/README.md`
- Outcome: done — both isolated keys proven live:
  Groq `openai/gpt-oss-20b` → `FREE_STACK_OK`;
  OpenRouter `liquid/lfm-3-1.7b:free` → `FREE_STACK_OK` (auth: 436 models listed).
  Note: OpenRouter `:free` models rate-limit with HTTP 429 — rotate to another
  free model and retry. See `registry.json` `verification` block.
