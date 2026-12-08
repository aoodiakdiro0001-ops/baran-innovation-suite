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

## 2026-12-07 — Agensi Basic edition built + 4 link slots in promo docs

- Model: `opencode/mimo-v2.6-flash-free` (hosted free)
- Features: shell (pwsh + python line-range surgery), edit/write/grep/read
- Outcome: done — Basic ($0) ZIP ready at `AGENSI/dist/audit-skill-basic.zip`
  (68.7 KB, 17 entries): `selftest: ALL PASS`, 26 rules, `edition=basic`,
  v1.0.0; stripped ALL Pro surface from shipped source (SEC016-021 rules,
  render_sarif/render_html, `--baseline`/`--rules` flags, Pro fixtures) so the
  $9.99 Pro tier stays protected; docs needed no changes (already Basic-only);
  © 2026 Baran present in LICENSE/README/index.html. Added 4 Agensi link
  slots (Free $0 / Pro $9.99 / Affiliate / Storefront) as TBD rows in
  `POST_LAUNCH_CONTENT_PLAN.md` + `COMMAND3_TEXTS.md`.
- BLOCKED: `audit-skill-pro.zip` selftest broken (6 fixtures missing —
  bidi/dropper/extract/unsafe/clipboard/beacon — + `render_sarif` type crash)
  — must fix before selling Pro; Agensi upload + saashunt.best publish need a
  connected browser + user email/wallet codes.


## 2026-12-08 — Agensi resubmit (clean) + Gumroad 5-day reminder + Posts 5&6

- Model: `opencode/mimo-v2.6-flash-free` (hosted free)
- Features: browser MCP (tabs/evaluate/click/fill/press/snapshot), webfetch, edit/write/grep
- Outcome:
  - **Agensi**: root cause of both rejections = sales content in `index.html`
    (Gumroad link + LAUNCH25 + price/wallets). Stripped both editions
    (`AGENSI/fix_index.py`, 5 + 14 transforms), Pro index.html rebranded
    byte-identical-copy bug fixed (26 -> 32 rules, SEC016-021, SARIF/HTML/
    baseline/custom-rules). Rebuilt clean ZIPs (basic 17 / pro 23 entries,
    `sales-content hits: NONE`), both selftests ALL PASS. **Basic + Pro
    resubmitted -> both Pending Review / In review.** Pro submitted as
    **Free** per user decision (One-time $9.99 deferred until payouts
    connected; allowed, no subscribers yet).
  - **Gumroad reminder (4 items)**: (1) sales = 3 total, all $0 Excalibur
    free copies -> vmnkiz/pjxxx = 0 sales, $0 total; (2) threshold 4-5 sales
    / $100 NOT met -> Discover NOT enabled (risk-review step skipped);
    (3) no new buyers -> no thank-you messages needed; (4) Reddit
    u/AffectionateFilm4338 appeal NOT resolved — all 5 posts still
    "removed by Reddit's filters" -> COMMAND3_TEXTS re-publish ignored
    (account itself posts normally: last post 5d, comment yesterday).
  - **Content plan**: Post 5 published on DEV.to (IconForge+CompressLab,
    tags javascript/webdev/opensource/privacy) and Post 6 on Hashnode
    (AI Kit+60-Minute Audit, tags ai/security/devops/productivity/
    web-development) — both verified live via webfetch. 0 comments on
    Posts 1-4 (first-5 replies still pending). Checklist updated in
    `COMMAND3_TEXTS.md`; Wave 2 status -> "UPLOADED, in review" in
    `POST_LAUNCH_CONTENT_PLAN.md`.
- Gotchas: Hashnode tag input — `fill()` wipes existing chips; must click
  Tags box, type with `press` key-by-key, click suggestion button; do NOT
  Ctrl+A/Backspace after chips exist (deletes chips). Agensi edit pages:
  never `location.reload()` (loses price/ZIP); Save opens Version panel +
  final-review alertdialog -> click "Submit for review".
