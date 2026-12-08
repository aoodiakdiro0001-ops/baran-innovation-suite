import re

for p in ['AGENSI/audit-skill/index.html', 'AGENSI/audit-skill-pro/index.html']:
    src = open(p, encoding='utf-8').read()
    print('==', p, len(src), 'bytes')
    for m in re.finditer(r'href="(http[^"]+)"', src):
        print('   LINK:', m.group(1))
    for m in re.finditer(r'.{50}(\$[0-9]+|offer_code|Buy ).{50}', src, re.S):
        print('   PRICE:', ' '.join(m.group(0).split()))
