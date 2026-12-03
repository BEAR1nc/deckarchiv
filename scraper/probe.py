"""Einmaliger Test TwoMoons (wird wieder entfernt)"""
import os, re, requests
from bs4 import BeautifulSoup
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'}
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'probe'); os.makedirs(out, exist_ok=True)
r = requests.get('https://www.twomoons.ch/search', params={'search': 'magic display', 'p': 1}, headers=H, timeout=30)
sp = BeautifulSoup(r.text, 'html.parser')
o = [f'status {r.status_code} len {len(r.text)}', 'product-box: %d' % len(sp.select('.product-box'))]
classes = {}
for el in sp.find_all(class_=True):
    for c in el['class']:
        if 'product' in c: classes[c] = classes.get(c, 0) + 1
o.append(str(sorted(classes.items(), key=lambda x: -x[1])[:40]))
i = r.text.find('Booster Box')
o.append(r.text[max(0, i-3000):i+1500] if i >= 0 else 'NO "Booster Box"; snippet: ' + r.text[200000:203000])
open(os.path.join(out, 'twomoons.txt'), 'w').write('\n\n'.join(o))
