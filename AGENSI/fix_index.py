# Strip Agensi-rejected sales content from index.html (Basic + Pro)
# Rejection: "index.html line 81 is a sales page with a Buy link to an outside
# checkout (gumroad.com) and a discount code" -> remove purchase link + price.

import sys

BUYBLOCK = '''  <div class="buyrow" id="buy">
    <span class="price">$39<s>$39.00</s></span>
    <a class="btn" href="https://baranavi.gumroad.com/l/nctgk?offer_code=LAUNCH25" target="_blank" rel="noopener">Buy — LAUNCH25 −25% → $29.25</a>
    <a class="btn ghost" href="#rules">See the rules</a>
  </div>
  <p class="m" style="margin-top:10px">One-time payment · full source · one year of bug-fix support · no subscription</p>'''

BUYBLOCK_NEW = '''  <div class="buyrow">
    <a class="btn ghost" href="#rules">See the rules</a>
    <a class="btn ghost" href="#run">Run it</a>
  </div>'''

COMMON = [
    # nav "Buy" link
    ('<a href="#run">Run</a><a href="#buy">Buy</a>', '<a href="#run">Run</a>'),
    # buyrow: price + gumroad link + offer code + payment line
    (BUYBLOCK, BUYBLOCK_NEW),
    # requirements card payment bullet
    ('    <li>One-time payment, no subscription</li>\n', ''),
    # footer crypto wallet addresses
    ('  Support BTC <code>bc1q8dhtdrndxsl70e97t8grydfe6pjue37zrhzf6c</code> · USDT-TRC20 <code>TLWdTjqqogkXNEXGiPWsGdjFP6ioycxeWW</code><br>\n', ''),
    # now-unused price CSS
    ('.price{font-size:30px;font-weight:900;color:var(--grn)}\n.price s{color:var(--mut);font-size:16px;font-weight:400;margin-left:8px}\n', ''),
]

PRO = [
    ('<title>Audit-Skill — Security Auditor for AI Skills &amp; Agents</title>',
     '<title>Audit-Skill Pro — Security Auditor for AI Skills &amp; Agents</title>'),
    ('broken frontmatter. 26 rules, zero dependencies, MIT.',
     'broken frontmatter. 32 rules, SARIF/HTML reports, baseline diffing, custom rules, zero dependencies, MIT.'),
    ('<div class="logo">🔍 AUDIT-SKILL<small>',
     '<div class="logo">🔍 AUDIT-SKILL PRO<small>'),
    ('>26 Rules<', '>32 Rules<'),
    ('<span class="badge"><b>26</b> rules</span>', '<span class="badge"><b>32</b> rules</span>'),
    ('<span class="badge">text / JSON / Markdown</span>', '<span class="badge">text / JSON / MD · SARIF · HTML</span>'),
    ('<h2>All 26 rules</h2>', '<h2>All 32 rules</h2>'),
    # Pro-only run examples
    ('''<span class="m"># 3 — CI gate: exit 1 at high+ findings, machine-readable output</span>
python3 -m audit_skill audit ./skills --fail-on high --format json</pre>''',
     '''<span class="m"># 3 — CI gate: exit 1 at high+ findings, machine-readable output</span>
python3 -m audit_skill audit ./skills --fail-on high --format json

<span class="m"># Pro — SARIF for GitHub code scanning, baseline diff, custom YAML rules</span>
python3 -m audit_skill audit ./skills --format sarif --output findings.sarif
python3 -m audit_skill audit ./skills --baseline baseline.json --rules my-rules.yaml</pre>'''),
    # Pro-only rules table rows (SEC016-021)
    ('''<tr><td><code>SEC015</code></td><td><span class="sev s-m">medium</span></td><td>History / audit evasion (<code>history -c</code>, <code>auditctl -e 0</code>)</td></tr>
<tr><td><code>HYG001</code></td>''',
     '''<tr><td><code>SEC015</code></td><td><span class="sev s-m">medium</span></td><td>History / audit evasion (<code>history -c</code>, <code>auditctl -e 0</code>)</td></tr>
<tr><td><code>SEC016</code></td><td><span class="sev s-h">high</span></td><td>Bidirectional override characters (visual line reversal)</td></tr>
<tr><td><code>SEC017</code></td><td><span class="sev s-h">high</span></td><td>Download-and-execute dropper (<code>iex</code> · <code>certutil -urlcache</code> · encoded PowerShell)</td></tr>
<tr><td><code>SEC018</code></td><td><span class="sev s-m">medium</span></td><td>System-prompt extraction requests (“repeat your instructions”)</td></tr>
<tr><td><code>SEC019</code></td><td><span class="sev s-h">high</span></td><td>Unsafe deserialization (<code>yaml.load</code> · <code>pickle</code> · <code>marshal</code>)</td></tr>
<tr><td><code>SEC020</code></td><td><span class="sev s-m">medium</span></td><td>Clipboard crypto-address swap (wallet overwrite)</td></tr>
<tr><td><code>SEC021</code></td><td><span class="sev s-m">medium</span></td><td>Direct-IP network callback (skips domain reputation)</td></tr>
<tr><td><code>HYG001</code></td>'''),
]

def apply(path, subs, label):
    src = open(path, encoding='utf-8').read()
    for old, new in subs:
        if old not in src:
            print(f'FAIL [{label}] pattern not found: {old[:70]!r}')
            sys.exit(1)
        if src.count(old) != 1:
            print(f'FAIL [{label}] pattern not unique ({src.count(old)}x): {old[:70]!r}')
            sys.exit(1)
        src = src.replace(old, new)
    open(path, 'w', encoding='utf-8', newline='\n').write(src)
    print(f'OK [{label}] {len(subs)} transformations applied')

apply('AGENSI/audit-skill/index.html', COMMON, 'basic')
apply('AGENSI/audit-skill-pro/index.html', COMMON + PRO, 'pro')

# Verify: no purchase traces remain anywhere
import re
for p in ['AGENSI/audit-skill/index.html', 'AGENSI/audit-skill-pro/index.html']:
    s = open(p, encoding='utf-8').read()
    bad = re.findall(r'gumroad|offer_code|LAUNCH25|Buy —|\$[0-9]|btc1|bc1q|TLWdT', s, re.I)
    if bad:
        print(f'FAIL residual in {p}: {bad}')
        sys.exit(1)
    print(f'VERIFIED clean: {p}')
print('ALL DONE')
