# STORE_PRODUCTS — New Gumroad product line (Wave 1, 2026-12-05)

Market-gap driven expansion of https://baranavi.gumroad.com/ (see FREE_STACK/USAGE_LOG.md).

## Wave 1 products

| ID | Product | Price model | Files |
|---|---|---|---|
| iconforge | IconForge — Favicon & App Icon Studio | PWYW $0+ (suggested $19) | `iconforge/index.html`, `iconforge/README.md` → zip |
| compresslab | CompressLab — Offline Batch Image Compressor | PWYW $0+ (suggested $19) | `compresslab/index.html`, `compresslab/README.md` → zip |
| ai-agent-kit | Secure AI Coding Agent Kit | Fixed $19 | `ai-agent-kit/**` → zip |
| devsec-checklist | The 60-Minute Security Audit (ebook PDF+MD) | Fixed $12 | `devsec-checklist/**` → pdf + zip |

## Shared constraints (all products)

- 100% offline / no CDN / no external fonts / no network calls / no telemetry.
- English UI and docs. Brand design tokens (match landing page):
  - bg `#0b0f19`, card `#121826`, border `#1e293b`, text `#e2e8f0`,
    muted `#94a3b8`, accent `#22d3ee`, success `#10b981`, danger `#f43f5e`,
    warning `#f59e0b`.
  - font: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
  - radius 12px cards / 8px controls, 8px spacing grid, dark theme only.
- License: personal + commercial use OK; no resale of the source as your own product.
- **Copyright: every product must carry `© 2026 Baran — all rights reserved.`**
  in README/license + visible UI or book footer (owner directive, 2026-12-05).
- Deliverables per product: installable file(s) + `README.md` + generated cover PNG
  (1280×720, via Edge headless screenshot of a cover.html).

## Status

- [ ] iconforge (subagent build)
- [ ] compresslab (subagent build)
- [x] ai-agent-kit (main session) — built, hook tested 7/7, zip `dist/baranavi-secure-ai-agent-kit.zip`
- [x] devsec-checklist (main session) — 13-page PDF verified (colors in streams), zip `dist/baranavi-60-minute-security-audit.zip`
- [x] listing copy ready → `GUMROAD_LISTINGS.md`
- [ ] Gumroad listings (4) + landing page update + commit
