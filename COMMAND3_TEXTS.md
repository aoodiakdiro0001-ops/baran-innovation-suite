# Command 3 — Niche Community Posts (Day 2, tomorrow)

## Published:

- **Post 1 — DEV.to · ExposedScan** (2026-12-04)
  https://dev.to/aoodiakdiro0001ops/your-secret-scanner-checks-git-nothing-checks-what-your-server-is-serving-right-now-1aoh
  - Tags: security, opensource, devops, webdev (4 max on DEV.to; `productivity` dropped)
  - Verified: landing URL + Gumroad + disclosure line all present.
- **Post 2 — Hashnode · CrawlerGuard** (2026-12-04)
  https://baranavi.hashnode.dev/ai-crawlers-ate-40-of-my-bandwidth-here-s-the-robots-txt-that-fixed-it
  - New Hashnode account created via GitHub OAuth: **Baran Hunter** (@baranavisat),
    publication **Baranavi Security Tools** (baranavi.hashnode.dev).
  - Tags: ai, security, web-development, performance
  - Verified: landing URL + Gumroad ($19) + disclosure line all present.
- **Post 3 — DEV.to · GitHub Actions Workflow Bundle** (2026-12-06)
  https://dev.to/aoodiakdiro0001ops/42-cicd-security-workflows-i-got-tired-of-rewriting-now-theyre-one-pr-away-2d35
  - Tags: security, github, devops, ci (4 max)
- **Post 4 — Hashnode · IndexLens** (2026-12-06)
  https://baranavi.hashnode.dev/why-aren-t-your-pages-indexed-ahrefs-costs-99-mo-this-one-command-doesn-t
  - Tags: seo, javascript, productivity, devtools
- **Post 5 + Post 6 (Wave 1):** texts ready below, publish next available slot
  (max 1 post per platform per day).
- **Reddit:** excluded until the u/AffectionateFilm4338 appeal resolves.

> Reddit is ON HOLD until the appeal for u/AffectionateFilm4338 resolves.
> Tomorrow: publish on **DEV.to** and **Hashnode** only. Reddit texts are at the
> bottom, ready for when the account is cleared.

---

## Agensi links — PENDING (reference in posts when live)

> Four Agensi links. Fill in when the listing is approved, then append the
> affiliate link to every post published after that point.

| # | Link | Purpose | URL |
|---|---|---|---|
| 1 | Audit Skill — Free | free listing ($0, undercuts $5+ default) | `TBD — after upload` |
| 2 | Audit Skill — Pro | paid listing ($9.99, undercuts $20+ default) | `TBD — after upload` |
| 3 | Affiliate link | referral tracking — earns on every sale | `TBD — seller dashboard` |
| 4 | Seller storefront | profile link for bios | `TBD — seller dashboard` |

- **Rule:** once live, append link **3 (affiliate)** to every promo post so
  referrals are attributed to you. Links 1–2 go in any "get it here" line.

---

## Post 1 — DEV.to · ExposedScan

**URL:** https://dev.to/new
**Title:**

```
Your Secret Scanner Checks Git. Nothing Checks What Your Server Is Serving Right Now.
```

**Tags:** `security`, `devops`, `webdev`, `opensource`, `productivity`

**Body (copy-paste):**

```markdown
Every security checklist I've seen starts and ends with `git grep -i password`.
That's history. The actual incident is usually in the *live* server:

- `.env.production` sitting in the deploy artifact
- `/.git/HEAD` reachable from the public internet (full history, downloadable)
- `wp-config.php.bak` next to the real config
- `phpinfo.php` from a "temporary" debug session in 2019
- `.aws/credentials` inside the build image

I kept finding these the same manual way — guessing paths and curling them — so I
packaged it: **ExposedScan**, a Python CLI (stdlib only, no dependencies) that
requests 15 sensitive paths plus 200+ variants against any host you own, and
returns a verdict table:

| Verdict | Meaning |
|---|---|
| `EXPOSED` | file answers with real content — fix today |
| `SOFT-404` | server returns 200 to everything (false comfort) |
| `BLOCKED` | correctly denied / 404 |
| `REDIRECT` | path exists but bounces — often still recoverable |

## Free scan for the first 5 commenters

Drop a domain you're authorized to test in the comments and I'll run the full
scan against it and post the verdict table here — **first 5 commenters only**,
one URL each, no signup.

- Live catalog & demos: https://baranavi-security-tools.vercel.app/
- Free scan (3 URLs, no card): https://baranavi.gumroad.com/l/pjxxx

*Discloses: I built this tool. Authorized testing of systems you own only.*
```

---

## Post 2 — Hashnode · CrawlerGuard

**URL:** https://hashnode.com/new
**Title:**

```
AI Crawlers Ate 40% of My Bandwidth — Here's the robots.txt That Fixed It
```

**Tags:** `ai`, `security`, `web-development`, `performance`

**Body (copy-paste):**

```markdown
The log line that started it: a single AI crawler requesting 90k pages in one
day, all of them valid, all of them wasted on a training pipeline. The robots.txt
file that should have stopped it had three mistakes that nobody talks about:

1. **Disallowed the path, not the user-agent.** Every AI crawler has its own
   UA now (`GPTBot`, `CCBot`, `ClaudeBot`, `Google-Extended`...). A generic
   `Disallow: /private/` doesn't stop any of them from crawling your *public*
   pages at full rate.
2. **No crawl-delay, no rate story.** robots.txt has no rate field, so
   bandwidth protection has to happen at the edge or the server.
3. **Nobody re-checks it.** The file was written in 2021, since then six new
   crawler UAs appeared.

**CrawlerGuard** is what I use to check this now: it audits your robots.txt
against the current AI crawler UA list, tells you which bots are allowed to eat
your bandwidth, and gives you the corrected file plus the server/CDN rules to
enforce it.

- Free check of your own robots.txt + full catalog: https://baranavi-security-tools.vercel.app/
- One-time $19, no subscription: https://baranavi.gumroad.com/l/pueakr

## First 5 commenters

Paste your site's domain in the comments and I'll run the crawler audit against
your live robots.txt and reply with the gaps — **first 5 only**.

*I build defensive security tools. This one only reads files you already publish.*
```

---

## Post 3 — DEV.to · GitHub Actions Workflow Bundle

**URL:** https://dev.to/new
**Title:**

```
42 CI/CD Security Workflows I Got Tired of Rewriting — Now They're One PR Away
```

**Tags:** `github`, `devops`, `security`, `ci`, `automation`

**Body (copy-paste):**

```markdown
Every repo needs the same security workflows, and every team rewrites them
badly at 11pm before an audit:

- secret scanning on every push (`gitleaks`)
- dependency audit + lockfile freeze (`osv-scanner`, `npm audit` gate)
- SAST on PR (`codeql`, `semgrep`)
- container image scanning before push (`trivy`)
- SBOM generation on release (`syft`)
- IaC lint for terraform/cloudformation (`checkov`, `tflint`)
- license policy check, provenance/attestation, pinned actions by SHA...

That list is basically **GitHub Actions Workflow Bundle** — 42 ready-to-merge
workflow YAMLs, each with sane defaults, permissions blocks (`permissions: read-all`
style), and comments explaining the knob you'd actually tune. Drop one into
`.github/workflows/`, change the trigger, done.

- Full list & live catalog: https://baranavi-security-tools.vercel.app/
- Get the bundle ($19 one-time): https://baranavi.gumroad.com/l/gha-bundle

## First 5 commenters

Comment the workflow you keep re-writing (e.g. "codeql for monorepo") and I'll
reply with the exact YAML from the bundle — **first 5 commenters**, posted
publicly so everyone benefits.

*Disclosure: I made this bundle. Workflows run on your own runners and never
exfiltrate anything — they're plain YAML you can read before merging.*
```

---

## Post 4 — Hashnode · IndexLens (SEO audience)

**URL:** https://hashnode.com/new
**Title:**

```
Why Aren't Your Pages Indexed? Ahrefs Costs $99/Mo. This One Command Doesn't.
```

**Tags:** `seo`, `javascript`, `productivity`, `devtools`

**Body (copy-paste):**

```markdown
The question nobody can answer cheaply: *"Is this URL actually in Google, and
if not, why?"* — Ahrefs charges $99/month to tell you it's `noindex`.

**IndexLens** scans every URL of your site and names the exact blocker per page:

- `BLOCKED:NOINDEX` — meta robots or header says no
- `BLOCKED:ROBOTS` — robots.txt disallows it
- `BLOCKED:REDIRECT` — it bounces (chain mapped)
- `BLOCKED:HTTP_404` — dead page still in your sitemap
- `NOT_INDEXED` — crawlable but Google chose not to (content/backlink issue)
- `INDEXED` — fine, do nothing

One command, Python 3.9+ stdlib only, one-time $29 — no subscription, no
dashboard login, no seat pricing.

- Live demo & catalog: https://baranavi-security-tools.vercel.app/
- Free scan (3 URLs): https://baranavi.gumroad.com/l/vmnkiz

## First 5 commenters

Paste a sitemap or a domain you own and I'll run IndexLens and reply with the
per-URL verdict list — **first 5 commenters**, one site each.

*I build these tools solo. Authorized scanning of your own sites only.*
```

---

## Wave 1 promo posts — READY (added 2026-12-06)

> Four new products live. Spacing rule: max 1 post per platform per day.

### Post 5 — DEV.to · IconForge + CompressLab (offline tools)

**URL:** https://dev.to/new
**Title:**

```
I Stopped Trusting "Free" Favicon Generators and Image Compressors — So I Built Offline Ones
```

**Tags:** `webdev`, `javascript`, `privacy`, `opensource`, `productivity`

**Body (copy-paste):**

```markdown
Every "free favicon generator" and "free image compressor" on page 1 of Google
is an upload-your-files-to-a-stranger's-server app: a wait screen, a watermark,
and your product screenshots sitting on someone else's S3 bucket.

Two offline alternatives, one HTML file each, zero network calls:

**IconForge** — drop in text, an emoji, or an image; export the full modern set:
favicon.ico (16/32/48), PNGs 16–512, Apple touch icon, Android maskable icon,
PWA manifest icons, and the OG image. Opens with `file://`, works on a plane.

**CompressLab** — drag in a folder of images, pick a quality slider *or* type
the exact KB you need (binary search finds the quality that hits your target),
optional resize, EXIF stripped by default (GPS out), ZIP + before/after report
back. Nothing is uploaded, ever.

- IconForge (pay what you want, $0+): https://baranavi.gumroad.com/l/abvoga
- CompressLab (pay what you want, $0+): https://baranavi.gumroad.com/l/compresslab
- Full catalog: https://baranavi-security-tools.vercel.app/

*Disclosure: I built both. They run entirely in your browser — open the HTML
file and watch the network tab stay empty.*
```

### Post 6 — Hashnode · Secure AI Coding Agent Kit + 60-Minute Audit

**URL:** https://hashnode.com/new
**Title:**

```
Your AI Coding Agent Says "Done." 120 Security Review Prompts Say Otherwise.
```

**Tags:** `ai`, `security`, `devops`, `productivity`, `web-development`

**Body (copy-paste):**

```markdown
Claude Code, Cursor, and Codex are generous with "done" and short on paranoia.
The fix isn't a new platform — it's three plain files:

**Secure AI Coding Agent Kit** ($19, one-time):
- `AGENTS.md` — 13 sections of standing security rules the agent reads
  automatically (secrets, injection, deps, auth, CI/CD, containers, AI-feature
  specifics, plus a "before you say done" checklist with exact commands).
- 120 copy-paste security review prompts — 12 categories with `<CODE>`/`<DIFF>`
  placeholders: PR review, secrets, injection, authz, crypto, supply chain,
  GitHub Actions, containers, headers/CORS/CSRF/SSRF, files & logging, AI/LLM
  features, incident response.
- Pre-commit hooks — gitleaks + private-key detection + a guard that blocks
  hardcoded credentials, wildcard CORS, over-broad workflow permissions,
  `curl|sh`, force-push. Tested 7/7 detection cases.

**The 60-Minute Security Audit** ($12): a 13-page field checklist — ten timed
sections, every check a pasteable command (TLS, exposed files, secrets, deps,
authz, injection, CI/CD, containers, AI features), every tool free and open
source.

- AI Agent Kit: https://baranavi.gumroad.com/l/secure-ai-agent-kit
- 60-Minute Audit: https://baranavi.gumroad.com/l/60-minute-security-audit
- Catalog: https://baranavi-security-tools.vercel.app/

*Disclosure: I built these. Personal + commercial use; you may not resell them.*
```

---

## REDdit texts — HOLD until appeal resolves

> Do NOT post these until u/AffectionateFilm4338 is cleared or a replacement
> account is established. Proven failure: 5/5 posts auto-removed account-level.

### r/TechSEO or r/SEO — IndexLens

**Title:**

```
I got tired of explaining "it's noindex" to clients, so I built a one-command indexation audit
```

**Body:** same as Post 4 body, opening with "Hey r/TechSEO," and removing the
Hashnode-specific framing.

### r/webdev — ExposedScan

**Title:**

```
Your secret scanner checks git history — but what is your server actually serving?
```

**Body:** same as Post 1, opening with "Hey r/webdev,".

### r/selfhosted — CrawlerGuard

**Title:**

```
AI crawlers were eating my NAS bandwidth — audited my robots.txt and it was wrong in 3 ways
```

**Body:** same as Post 2, opening with "Hey r/selfhosted,".

**Reddit timing rule:** 9–11 AM ET, Tue–Thu. Reply to every comment in the first 2 hours.

---

## Posting checklist (tomorrow)

- [x] DEV.to Post 1 (ExposedScan) — published 2026-12-04 (link above)
- [x] Hashnode Post 2 (CrawlerGuard) — published 2026-12-04 (link above)
- [ ] DEV.to Post 1 — reply to first 5 commenters with scan results (0 comments as of 2026-12-08)
- [ ] Hashnode Post 2 — reply to first 5 commenters (0 comments as of 2026-12-04)
- [x] DEV.to Post 3 (GHA Bundle) — published 2026-12-06 (link above)
- [x] Hashnode Post 4 (IndexLens) — published 2026-12-06 (link above)
- [x] DEV.to Post 5 (IconForge + CompressLab) — published 2026-12-08
  https://dev.to/aoodiakdiro0001ops/i-stopped-trusting-free-favicon-generators-and-image-compressors-so-i-built-offline-ones-23k6
  (tags: javascript, webdev, opensource, privacy)
- [x] Hashnode Post 6 (AI Kit + 60-Minute Audit) — published 2026-12-08
  https://baranavi.hashnode.dev/your-ai-coding-agent-says-done-120-security-review-prompts-say-otherwise
  (tags: ai, security, devops, productivity, web-development)
- [ ] Track each: landing URL present, disclosure line present, first-5 offer honored
- [ ] Reddit: hold
- [ ] Update all four Wave 1 links in posts when publishing (see table in POST_LAUNCH_CONTENT_PLAN.md)

---

## Reply templates — first 5 commenters

> Status 2026-12-04: **0 comments on both posts.** Use these the moment a
> comment lands. Commenter slots are first-come, first-served, 1 per person.

### Reply A — DEV.to, commenter gives a domain (ExposedScan scan offer)

```
Ran it — here's the verdict table for <DOMAIN> (authorized test, you asked for it):

| Path | Verdict |
|---|---|
| ... | ... |

Full breakdown + the fix list: <paste table rows / screenshot>
If anything shows EXPOSED, rotate the credential and delete the file today.
Tools I used: https://baranavi-security-tools.vercel.app/ (free tier: 3 URLs, no card).
```

### Reply B — DEV.to, commenter has a question / no domain

```
Good question — <answer briefly and specifically>.
If you want the same check on your own host, the free edition covers 3 URLs
per run, no card: https://baranavi.gumroad.com/l/pjxxx
(only scan hosts you own or have written permission for.)
```

### Reply C — Hashnode, commenter gives a domain (CrawlerGuard robots.txt audit)

```
Audited <DOMAIN>/robots.txt against the current AI-crawler UA list:

- Allowed that shouldn't be: <UA list>
- Missing: <rules>
- Corrected file:
```
<corrected robots.txt>
```
Edge/CDN rule to enforce it: <one-liner>
Catalog of what each crawler eats: https://baranavi-security-tools.vercel.app/
```

### Reply D — Hashnode, commenter has a question / no domain

```
<answer briefly and specifically>.
If you want the audit on your own robots.txt: https://baranavi.gumroad.com/l/pueakr
— or drop a domain below and I'll run it, first 5 still open.
```

### Reply E — either platform, skeptical / "is this an ad?"

```
Fair — yes, I built it, disclosure is in the post. The repo/free tier is
genuinely usable without paying: <link to free tier>. I only run scans
against domains the commenter owns and posts the results publicly here.
```
