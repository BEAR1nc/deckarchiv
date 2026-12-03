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
links = sorted({a['href'] for a in sp.select('a[href]') if 'magic' in a['href'].lower()})
o.append('MAGIC LINKS:\n' + '\n'.join(links[:60]))
o.append('NORESULT? ' + str('keine Produkte' in r.text or 'Keine Produkte' in r.text))
for u in [l for l in links if 'display' in l.lower()][:3]:
    rr = requests.get(u, headers=H, timeout=30); s2 = BeautifulSoup(rr.text, 'html.parser')
    bx = s2.select('.product-box')
    o.append(f'== {u} {rr.status_code} boxes={len(bx)} pages={[a.get("value") for a in s2.select(".pagination input")][:10]}')
    if bx: o.append(re.sub(r'\s+', ' ', bx[0].get_text(' | ', strip=True))[:600]); o.append(re.sub(r'\s+',' ',str(bx[0]))[:2500])
open(os.path.join(out, 'twomoons.txt'), 'w').write('\n\n'.join(o))
