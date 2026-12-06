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

## 2026-12-05 — Store review + search indexing push (GSC, IndexNow, HN, X)

- Model: `opencode/mimo-v2.6-flash-free` (hosted free)
- Features: browser MCP (GSC/IndexNow/Gmail/X/HN flows), git push to
  `baranavi-security-tools` (IndexNow key file), OpenCode automations
- Outcome: mixed —
  - **Store audit done**: 10 products published, 0 paid sales, 35 views/30d,
    0 checkouts; removed a copy-paste "trading bots" line from the OCTOPUS
    BARAN description (was live on the product page).
  - **Google Search Console: PASS** — property `https://baranavi-security-tools.vercel.app/`
    verified automatically (HTML tag `google18d6db54a618df98.html` already in repo);
    `/sitemap.xml` submitted → status Success, 1 page discovered.
    "Request Indexing" hit the daily quota → retry scheduled
    (automation `aut_245ea54f0001cL0673gxnY8O09`, 2026-12-06 10:00 Istanbul).
  - **IndexNow: PASS** — key `08b67e75c9d72b3093e70874bfecd001` committed + live
    (HTTP 200 verified), 3 URLs submitted → HTTP 202 (Bing/Yandex/Naver).
  - **Bing Webmaster Tools: blocked** — Google OAuth requires 2FA on the
    user's phone (Galaxy S25 Ultra prompt pending); IndexNow covers Bing
    indexing regardless. Optional to finish later.
  - **Show HN: blocked by platform** — HN temporarily restricts Show HN for
    new accounts (account `baranavisat` created, creds in
    `~/.secrets/opencode/hackernews.key`); engage in community first, retry later.
  - **X/Twitter: blocked** — stored password rejected by X; email verification
    code goes to `Aoodiakdiro31@gmail.com` which is not signed in on this
    browser (Google rejects sign-in from it). Needs the user's current X
    password or a manual login.
  - Search visibility at start: 0 results site: on Google AND Bing.

## 2026-12-06 - Wave 1: 4 new Gumroad listings published + landing page 13 cards

- Model: `opencode/mimo-v2.6-flash-free` (hosted free)
- Features: browser MCP (browser.* via code mode), `publisher` subagent
  (failed 2x -> 3-strike rule: main session took over), Edge headless
  screenshots, git push to `baran-innovation-suite` (develop) + `baranavi-security-tools` (main)
- Outcome: done -
  - **IconForge** live: https://baranavi.gumroad.com/l/abvoga (PWYW min $0,
    suggested $19; cover, ZIP 97.7 KB, summary+description with (c) 2026 Baran,
    category Software Development > Software & Plugins, type Full application,
    language JavaScript, license Commercial, tags favicon/icons/offline/pwa).
    NOTE: slug `iconforge` is taken globally by another store -> auto-slug `abvoga`.
  - **CompressLab** live: https://baranavi.gumroad.com/l/compresslab (PWYW
    $0/$19, ZIP 59.4 KB, tags offline/image compression/privacy/compressor)
  - **Secure AI Coding Agent Kit** live: https://baranavi.gumroad.com/l/secure-ai-agent-kit
    ($19, PPP discount verified, ZIP 18.5 KB, type Boilerplate/Starter,
    tags ai agents/claude code/cursor/security/agentsmd)
  - **The 60-Minute Security Audit** live: https://baranavi.gumroad.com/l/60-minute-security-audit
    ($12, ZIP 223.4 KB, category Cybersecurity > Security & Compliance -
    Gumroad has no Books/Security category, tags security audit/checklist/devsecops/pdf)
  - Landing page: 9 -> 13 product cards + new "New - Offline Tools & Field
    Guides" section + 4 JSON-LD entries; pushed `714913c` to
    `baranavi-security-tools` main (Vercel auto-deploy)
  - Repo: `STORE_PRODUCTS/` (sources, covers, dist zips, SPEC.md,
    GUMROAD_LISTINGS.md) + promo docs committed `6e2dce1` to develop
  - Gotchas learned: Gumroad editor fields reset on reload (re-fill before
    save); cover upload = Cover button -> "Computer files" hidden input ->
    files.upload; content ZIP = Content tab hidden input; react-select Tags
    must be typed with key presses (fill() wipes existing chips); slug field
    only sticks when the permalink is globally free
