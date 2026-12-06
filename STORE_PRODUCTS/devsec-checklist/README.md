# The 60-Minute Security Audit

A field checklist you run from a terminal in one hour — ten timed sections,
every command free, every check ending in a written fail with an owner.

## What's inside

- **`the-60-minute-security-audit.pdf`** — 13-page book, print-ready (A4).
  Open it on a second monitor or print it and tick boxes by hand.
- **`book.html`** — the same content as HTML: searchable, copy-paste commands,
  re-print to PDF anytime with your browser (Ctrl+P → Save as PDF).

## The ten sections (60 minutes total)

| # | Section | Time |
|---|---|---|
| 01 | Perimeter: TLS, headers, redirects | 5 min |
| 02 | Exposed files & artifacts | 6 min |
| 03 | Secrets in code and history | 6 min |
| 04 | Dependencies & supply chain | 7 min |
| 05 | Authentication & sessions | 7 min |
| 06 | Authorization & data access (IDOR) | 6 min |
| 07 | Injection & input handling | 6 min |
| 08 | CI/CD & GitHub Actions | 6 min |
| 09 | Containers & infrastructure | 6 min |
| 10 | AI features & agents | 5 min |

Plus: **Appendix A** — incident first-five-minutes, and **Appendix B** — the
free toolbelt (every tool used, all open source).

## How to use it

1. Pick a system you own (scope rule: never test what you don't own).
2. Set a 60-minute timer. Run each section in order. Tick what passes.
3. Write every fail with severity, owner, and date — an unwritten fail didn't
   happen.
4. Re-run in 90 days. The second run is where the habit starts.

## License

Personal and commercial use allowed (use it on your own team's systems).
You may not resell or repackage this book as your own product.

© 2026 Baran — all rights reserved.

---
Baranavi Security Tools · https://baranavi-security-tools.vercel.app/
