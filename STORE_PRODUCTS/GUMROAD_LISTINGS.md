# Gumroad Listing Copy — Wave 1 (Dec 2026)

> Copy-paste texts for the 4 new products. Uploaded from `STORE_PRODUCTS/dist/*.zip`
> + cover PNGs. Pricing per SPEC.md.

---

## 1) IconForge — Favicon & App Icon Studio

**Permalink slug:** `iconforge`
**Price:** PWYW · minimum $0 · suggested $19
**Cover:** `STORE_PRODUCTS/covers/cover-iconforge.png`

**Name:**
IconForge — Favicon & App Icon Studio (100% Offline)

**Tagline:**
Design a complete favicon set — browser tabs, app icons, PWA manifest, OG image — in one offline HTML file. No upload, no CDN, no account.

**Description:**

```
IconForge turns one idea into a complete icon set, entirely in your browser.

Drop in text, an emoji, or your own image — then export every size a modern
project actually needs: favicon.ico (16/32/48), PNGs at 16–512, Apple touch
icon, Android maskable icon, webmanifest icons, and a 1200×630 Open Graph
image for social cards.

WHY IT EXISTS
Favicon generators are either web apps that upload your artwork to a server,
or design tools that need a subscription. IconForge is a single HTML file:
double-click it, work offline, export ZIP. Your logo never leaves your
machine.

WHAT'S INSIDE
• Text / emoji / image-upload modes with live rendering
• Real-size previews: browser tab simulation, bookmarks bar, iOS home
  screen, Android launcher — see the icon where it will actually appear
• Exports: multi-size favicon.ico, PNG ladder (16→512), apple-touch-icon,
  maskable PWA icons, site.webmanifest, 1200×630 OG image
• One-click ZIP of the whole set, plus individual downloads
• 100% offline — no CDN, no fonts over the network, no telemetry

PERFECT FOR
Developers shipping a side project tonight, agencies standardizing client
favicons, anyone who has ever stretched a logo into a blurry 16×16 tab.

LICENSE
Personal + commercial use. Modify freely for your projects.
You may not resell or repackage IconForge itself.

Baranavi Security Tools — https://baranavi-security-tools.vercel.app/
```

---

## 2) CompressLab — Offline Batch Image Compressor

**Permalink slug:** `comprsslab` → use `compresslab`
**Price:** PWYW · minimum $0 · suggested $19
**Cover:** `STORE_PRODUCTS/covers/cover-compresslab.png`

**Name:**
CompressLab — Offline Batch Image Compressor (100% Offline)

**Tagline:**
Drag in a folder of images, pick a quality or a target file size, get a ZIP back. Everything happens in your browser — nothing is uploaded.

**Description:**

```
CompressLab shrinks images without sending them anywhere.

Drag in JPG, PNG, or WebP files (or a whole folder), set a quality slider —
or type the exact KB you need — and download a ZIP with the compressed
files plus a before/after report.

WHY IT EXISTS
Every "free image compressor" online is a upload-your-files-to-a-stranger's-
server app with a wait screen and a watermark. CompressLab is one HTML file
that runs entirely on your machine: no queue, no upload, no size limit but
your own RAM.

WHAT'S INSIDE
• Batch drag-and-drop (files or folders), with live progress
• Quality slider (1–100) AND target-size mode: binary search finds the
  quality that hits your exact KB target per image
• Optional resize (max width/height) before compression
• EXIF metadata stripped by default (GPS out, privacy in)
• Before/after modal per image: side-by-side + byte savings
• ZIP export with a summary report (original vs compressed per file)
• 100% offline — no CDN, no network calls, no telemetry

PERFECT FOR
Cutting page weight before a launch, prepping store listing screenshots,
batch-converting exports from a designer, staying under an upload limit.

LICENSE
Personal + commercial use. Modify freely for your projects.
You may not resell or repackage CompressLab itself.

Baranavi Security Tools — https://baranavi-security-tools.vercel.app/
```

---

## 3) Secure AI Coding Agent Kit

**Permalink slug:** `secure-ai-agent-kit`
**Price:** $19 fixed
**Cover:** `STORE_PRODUCTS/covers/cover-ai-agent-kit.png`
**File:** `STORE_PRODUCTS/dist/baranavi-secure-ai-agent-kit.zip`

**Name:**
Secure AI Coding Agent Kit — AGENTS.md + 120 Review Prompts + Pre-commit Hooks

**Tagline:**
Make Claude Code, Cursor, and Codex paranoid by default: standing security rules, 120 copy-paste review prompts, and hooks that block secrets before they land.

**Description:**

```
AI coding agents are generous with "done" and short on paranoia. This kit
fixes that at all three failure points: what the agent writes, what the
reviewer asks, and what git lets through.

WHAT'S INSIDE (plain files, 100% offline)

1) AGENTS.md — 13 sections of standing security rules your agent reads
   automatically (Claude Code, Codex, Gemini CLI; copy to .cursor/rules for
   Cursor): secrets, injection, dependencies, auth, crypto, web headers,
   files, logging, SSRF, CI/CD, containers, AI-feature specifics (prompt
   injection, tool least-privilege), and a "before you say done" checklist
   with the exact commands to run.

2) 120 security review prompts — 12 categories, copy-paste ready with
   <CODE>/<DIFF> placeholders: PR review, secrets, injection, authz, crypto,
   supply chain, GitHub Actions, containers/IaC, headers/CORS/CSRF/SSRF,
   files & logging, AI/LLM features, incident response.

3) Pre-commit hooks — gitleaks + private-key detection + a custom guard
   that blocks hardcoded credentials, TLS downgrades, wildcard CORS,
   over-broad workflow permissions, curl|sh, and force-push. Tested:
   7/7 detection cases pass. Findings print the offending line; false
   positives are fixed by moving the value to an env var, never by
   deleting the hook.

INSTALL: 2 minutes — copy AGENTS.md to your repo root, run
`pip install pre-commit && pre-commit install`, keep the prompts next to
your chat.

LICENSE
Personal + commercial use for your team. You may modify the files.
You may not resell or repackage this kit as your own product.

Baranavi Security Tools — https://baranavi-security-tools.vercel.app/
```

---

## 4) The 60-Minute Security Audit

**Permalink slug:** `60-minute-security-audit`
**Price:** $12 fixed
**Cover:** `STORE_PRODUCTS/covers/cover-60-minute-audit.png`
**File:** `STORE_PRODUCTS/dist/baranavi-60-minute-security-audit.zip`

**Name:**
The 60-Minute Security Audit — Terminal Field Checklist (PDF)

**Tagline:**
Ten timed sections, one hour, every command free and copy-paste ready: TLS, exposed files, secrets, deps, authz, injection, CI/CD, containers, AI features.

**Description:**

```
A field checklist you run from a terminal in one hour — not a textbook.

Set a 60-minute timer, pick a system you own, and work through ten timed
sections. Every check is a command you can paste. Every fail gets written
down with a severity, an owner, and a date — because an unwritten fail
didn't happen.

THE SECTIONS (60 minutes total)
 01  Perimeter: TLS, headers, redirects .................. 5 min
 02  Exposed files & artifacts ......................... 6 min
 03  Secrets in code and history ....................... 6 min
 04  Dependencies & supply chain ....................... 7 min
 05  Authentication & sessions ......................... 7 min
 06  Authorization & data access (IDOR) ................ 6 min
 07  Injection & input handling ....................... 6 min
 08  CI/CD & GitHub Actions ........................... 6 min
 09  Containers & infrastructure ...................... 6 min
 10  AI features & agents ............................. 5 min
 A   Incident: the first five minutes ... appendix
 B   The free toolbelt (every tool, all open source) .. appendix

WHAT YOU GET
• the-60-minute-security-audit.pdf — 13-page print-ready book (A4)
• book.html — same content, searchable, re-print to PDF anytime
• Severity legend (CRITICAL/HIGH/MEDIUM/LOW) and verdicts that matter,
  e.g. a soft-404 means you can't trust any check

EVERY TOOL IS FREE
curl, openssl, gitleaks, trufflehog, npm audit, pip-audit, govulncheck,
osv-scanner, trivy, checkov — no subscriptions, no dashboards, no excuses.

SCOPE RULE: only test systems you own or have written permission to test.

LICENSE
Personal + commercial use (run it on your own team's systems).
You may not resell or repackage this book as your own product.

Baranavi Security Tools — https://baranavi-security-tools.vercel.app/
```

---

## Upload checklist (per product)

- [ ] New product → Name / Tagline / Description (above)
- [ ] Price: PWYW min $0 suggested $19 (1,2) · $19 (3) · $12 (4)
- [ ] Upload cover PNG (1280×720)
- [ ] Upload content ZIP from `STORE_PRODUCTS/dist/`
- [ ] Category: Software → Developer Tools (1,2,3) / Books → Security (4)
- [ ] Tags: favicon, icons, offline, image compression, privacy ·
      ai agents, claude code, cursor, security, agnets.md ·
      security audit, checklist, devsecops, pdf
- [ ] Publish → verify public URL loads → update landing page
