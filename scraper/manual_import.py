"""Manuell erfasste Angebote einspielen (für Shops, die automatische Abfragen sperren).

Aufruf: python scraper/manual_import.py <ordner>
Im Ordner liegt pro Shop eine Datei «<Shopname>.txt» mit Zeilen «Titel|Preis|lieferbar(1/0)».
"""
import os, sys, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scrape as S
import normalize as N

def main(folder):
    try:
        r = S.get('https://api.scryfall.com/sets', headers={'Accept': 'application/json'})
        N.add_scryfall_sets(r.json().get('data', []))
    except Exception as e:
        print('Scryfall-Sets nicht geladen:', e)
    offers_path = os.path.join(S.DATA, 'offers.json'); status_path = os.path.join(S.DATA, 'status.json')
    offers = json.load(open(offers_path, encoding='utf-8')); status = json.load(open(status_path, encoding='utf-8'))
    shops = {n: (l, d) for n, l, d, _ in S.SHOPS}
    for fn in sorted(os.listdir(folder)):
        name = fn[:-4]
        if not fn.endswith('.txt') or name not in shops:
            print('übersprungen:', fn); continue
        raw = []
        for line in open(os.path.join(folder, fn), encoding='utf-8'):
            if line.strip():
                t, p, a = line.rstrip('\n').rsplit('|', 2)
                if S.is_display(t):
                    raw.append((t, float(p), a.strip() == '1'))
        rows = N.normalize(name, shops[name][1], raw)
        for x in rows:
            x['stand'] = S.TODAY
        offers = [o for o in offers if o['shop'] != name] + rows
        st = status.get(name, {})
        st.update(link=shops[name][0], last_ok=S.TODAY, count=len(rows), note=f'manuell aktualisiert am {S.TODAY}')
        status[name] = st
        print(f'{name}: {len(raw)} roh -> {len(rows)} ({sum(1 for r in rows if r["lang"] == "EN")} EN)')
    offers.sort(key=lambda o: (o['shop'], o['set'], o['type'], o['lang'], o['price']))
    json.dump(offers, open(offers_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(status, open(status_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    import excel
    excel.build(offers, status, os.path.join(S.ROOT, 'shopping', 'MTG_Display_Preisvergleich_EN.xlsx'))

if __name__ == '__main__':
    main(sys.argv[1])
