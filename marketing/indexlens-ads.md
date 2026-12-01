# IndexLens — Ad Copy & Hooks (Launch Kit)
Owner: Baran Avisat | © 2026 | Store: https://baranavi.gumroad.com/l/vmnkiz
Landing: https://aoodiakdiro0001-ops.github.io/indexlens/
Rule: Hook in the first 3 seconds. Pain → mechanism → offer.

---

## 1. Primary Hook (hero headline — already on landing)
> Your pages aren't in Google. Now you'll know exactly why.
> Ahrefs charges $99/month to tell you "something's wrong."
> IndexLens names the exact blocker — per URL — in minutes. $29 once.

## 2. X/Twitter thread (5 tweets)

**Tweet 1 (hook):**
Your client's pages aren't indexed.
You've tried: re-submitting the sitemap. Praying. Asking ChatGPT.
Still nothing.
Here's the 5-minute diagnosis most "SEO experts" charge $200 for 🧵

**Tweet 2 (pain):**
Google Search Console says "Discovered – currently not indexed" and offers ZERO explanation.
Ahrefs wants $99/month to show you a graph.
site: operator lies to you since 2024.
Nobody tells you WHICH BLOCKER is actually firing. Until now.

**Tweet 3 (mechanism):**
IndexLens scans every URL in your sitemap and returns ONE verdict per page:
→ BLOCKED:NOINDEX (a tag is hiding it)
→ BLOCKED:ROBOTS (your robots.txt is the culprit)
→ BLOCKED:REDIRECT_301 (you're pointing at the wrong URL)
→ NOT_INDEXED (crawled, but Google said no)
→ BLOCKED:HTTP_404 (it's just... dead)

**Tweet 4 (proof):**
$ python indexlens.py https://client.com/sitemap.xml
→ 142 URLs: 118 indexed, 14 noindex, 6 robots-blocked, 4 not indexed
→ Priority Fix List, ordered by traffic impact
→ report.md your client can actually read
1 command. No API keys. No subscription.

**Tweet 5 (offer):**
$29. Once. MIT license — use it on unlimited client sites.
Ahrefs = $99/month forever.
https://baranavi.gumroad.com/l/vmnkiz
(RT if your sitemap has ever betrayed you)

## 3. Reddit-style post (r/SEO, r/bigseo, r/webdev) — value-first

**Title:** I built a one-shot tool that names the exact reason a URL isn't indexed — tired of $99/mo suites for a one-time problem

**Body:** Indexation problems are one-time problems. You fix the noindex tag, it's fixed. Why pay monthly forever? IndexLens parses your sitemap, checks per-URL: noindex (meta + X-Robots-Tag), robots.txt (real wildcard/Allow logic), redirect chains, canonicals, plus live search presence — then gives a verdict per URL and a priority fix list. Python stdlib only, MIT, $29 once. Honest feedback welcome: [link]

## 4. Cold outreach template (freelancers/agency owners)

**Subject:** your /pricing page has a noindex tag (probably unintentional)

Hi [Name] — I noticed [site] has pages that aren't showing up in Google, and the cause is usually a one-line fix that nobody catches because the big tools bury it under graphs.

I built a small tool that scans a whole sitemap and names the exact blocker per URL — noindex, robots.txt, dead redirects — in about 5 minutes. Ran it on [site] out of curiosity: [finding].

If you want the full report, it's $29 one-time: [link]. Happy to run it free the first time if you'd rather see it first.

— Baran Avisat

## 5. Short ads (Google/Meta style, 90-char)

- "Ahrefs $99/mo to say 'something's wrong.' IndexLens says exactly what, per URL. $29 once."
- "Why isn't my page on Google? — 1 command gives you the exact answer. $29, no subscription."
- "noindex? robots? dead redirect? IndexLens names the blocker in 5 minutes. One-time $29."

## 6. Comparison closer (for objections)

| Objection | Answer |
|---|---|
| "GSC is free" | GSC tells you *that* it's not indexed, never *why*. IndexLens names the blocker. |
| "I can check manually" | 142 URLs × 6 checks = your afternoon. IndexLens: one command. |
| "Is it a subscription?" | No. $29 once, free updates, MIT license. |
| "Does it work on client sites?" | Yes — MIT, unlimited sites, white-label the report.md. |

---

## Distribution checklist
- [ ] Tweet thread (schedule Day 1, 10:00 UTC)
- [ ] Reddit posts (r/SEO, r/webdev — read each sub's self-promo rules first)
- [ ] Hacker News "Show HN: IndexLens — names exactly why a URL isn't indexed"
- [ ] Cold outreach: 10 personalized emails/week (manual send, human-reviewed)
- [ ] Gumroad Discover + product gallery images (next task)
