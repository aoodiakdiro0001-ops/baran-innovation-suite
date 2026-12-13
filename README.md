# 🛡️ Cyber-SentinelBaran
🎬 **Demo (GIF):** https://public-files.gumroad.com/3kzezssdf8wvoz2f4t6nofpqvj0p
🛒 **Get Pro:** ExposedScan https://baranavi.gumroad.com/l/pjxxx · IndexLens https://baranavi.gumroad.com/l/vmnkiz
🌐 **Live demo & full catalog:** https://baranavi-security-tools.vercel.app/ · Old suite: https://baran-innovation-suite.vercel.app

## Autonomous Security Scanning, Penetration Testing & Self-Protection Suite

**An integrated intelligent system for automated penetration testing, web and port scanning, and vulnerability discovery in applications and websites.**

It periodically crawls your servers and repositories, scans code and links for well-known flaws (OWASP Top 10, injection, misconfigurations), delivers an instant severity-ranked report, and even suggests automatic fix code — without spending a dollar on any paid security tool, using a 100% free stack.

---

## 📋 Why every company and individual would want it?

| Feature | Description |
|---|---|
| 💰 **Astronomical cost savings** | Commercial security scanning and pentesting tools cost fortunes per year; this system does the same job at zero cost. |
| ⚡ **Proactive protection** | Discovers vulnerabilities before attackers exploit them, preventing breaches and catastrophic data leaks. |
| 🔒 **Full sovereignty & privacy** | Your scanning runs locally or through open-source tools — no sensitive data is sent to third parties. |

---

## 🛠️ Purely Free Resources (The Free Tech Stack)

| Component | Technology | Role |
|---|---|---|
| Scheduling engine | **GitHub Actions** | Runs the scheduled scan on every push/PR |
| Scanning engine | **Python + Semgrep + Nuclei + Nmap** | Code, web, and port scanning |
| AI brain | **Gemini API / Groq API (Free)** | Vulnerability analysis and fix-code generation |
| Database | **Supabase (PostgreSQL Free Tier)** | Historical scan records |
| Alerting channel | **Telegram Bot API** | Instant urgent notifications |

---

## 📐 Software Architecture

```
[Target repository / servers]
              │
              ▼
[GitHub Actions + Semgrep/Nuclei/Nmap]
              │
              ▼
[Gemini AI — analysis + fix-code generation]
              │
              ▼
[Supabase ──► Telegram Bot (alert + fix)]
```

### The Four Layers:

1. **Scanning layer** — Python script integrating Semgrep/Nuclei/Nmap
2. **AI core** — Gemini analyzes and proposes fixes
3. **Persistence layer** — Supabase stores historical records
4. **Alerts layer** — Telegram sends instant notifications

---

## ⚙️ Quick Start

### Prerequisites:
- Python 3.11+
- GitHub repository with Actions enabled
- API keys:
  - `GEMINI_API_KEY` (free from Google AI Studio)
  - `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`
  - `SUPABASE_URL` + `SUPABASE_ANON_KEY` (free from Supabase)

### Configuring GitHub Secrets:
1. Go to Repository → Settings → Secrets and variables → Actions
2. Add the secrets listed above

### Launching a manual scan:
```bash
gh workflow run security-scan.yml -f target=. -f scan_type=full
```

### Or a direct local scan:
```bash
# 1. Scan the code
python scanner/scanner.py --target=. --scan-type=full --output=scan-results.json

# 2. AI analysis
python scanner/ai_analyzer.py --scan-results=scan-results.json --provider=gemini

# 3. Save to Supabase
python scanner/supabase_client.py --action=save-scan --report=ai-report.json --target=.

# 4. Send to Telegram
python scanner/telegram_notifier.py --report=ai-report.json --min-severity=high
```

---

## 📁 Project Structure

```
cyber-sentinelbaran/
├── src/                          # Next.js dashboard
│   ├── app/
│   │   ├── api/
│   │   │   ├── scans/            # Scan APIs
│   │   │   ├── vulnerabilities/  # Vulnerability APIs
│   │   │   ├── ai-analyze/       # AI analysis API
│   │   │   ├── alerts/           # Alerts API
│   │   │   ├── settings/         # Settings API
│   │   │   └── stats/            # Statistics API
│   │   ├── page.tsx              # Home page
│   │   └── layout.tsx
│   └── components/
│       └── sentinel/             # System components
│           ├── stats-grid.tsx
│           ├── charts-grid.tsx
│           ├── scans-list.tsx
│           ├── vulnerabilities-list.tsx
│           ├── alerts-list.tsx
│           ├── settings-panel.tsx
│           ├── architecture-docs.tsx
│           └── new-scan-card.tsx
├── scanner/                      # Python scripts
│   ├── scanner.py                # Security scanner
│   ├── ai_analyzer.py            # AI analysis
│   ├── telegram_notifier.py      # Notifications
│   └── supabase_client.py        # Persistence layer
├── .github/workflows/            # GitHub Actions
│   ├── security-scan.yml         # Scan on push/PR
│   └── scheduled-scan.yml        # Daily scheduled scan
├── prisma/schema.prisma         # Database schema (dev)
└── scripts/seed.ts              # Seed data
```

---

## 🚀 Key Features

- ✅ **Fully automated scanning** via GitHub Actions (push/PR/cron)
- ✅ **SAST scanning** with Semgrep (OWASP Top 10, injection, secrets)
- ✅ **DAST scanning** with Nuclei (known web vulnerabilities)
- ✅ **Port scanning** with Nmap (exposed services)
- ✅ **AI analysis** via Gemini/Groq (severity score + fix code)
- ✅ **Instant Telegram alerts** with copy-ready fix code
- ✅ **Historical archive** in Supabase to track security posture over time
- ✅ **Professional dashboard** with charts and statistics
- ✅ **Zero cost** — every tool is free-tier or open source

---

## 📞 Support & Contributing

- 👤 Owner: **Baran Avisat**
- 📧 Official support email: `baranavisat@gmail.com`
- 💬 WhatsApp / Phone: `00905313263722`
- 🛍️ Official store: https://baranavi.gumroad.com/
- 🐛 To report vulnerabilities: `baranavisat@gmail.com` (subject line: Security Report)
- 🤝 For support and contributions: `baranavisat@gmail.com`

---

## 📜 License

MIT License — free to modify and distribute, provided intellectual property rights are retained.

```
MIT License

Copyright (c) 2026 Baran Avisat (baranavisat@gmail.com) — Baran Innovation Suite

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND...
```

---

## 🏆 Record

- **Project #14** in the software innovation database record.
- Creation date: 2026-10-30
- Author: Baran Avisat (baranavisat@gmail.com)

---

## ⚠️ Disclaimer

This system is for educational and security-testing purposes on **your own property only**. Using the tools against targets you do not have authorization to test is illegal. Use responsibly and ethically.

---

<div align="center">

### Designed and built with love to protect developers and organizations across the Arab and Islamic world 🛡️

</div>
