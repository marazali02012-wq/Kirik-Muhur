"""sim_sonuc*.json → TABLOLAR_V30.md (raporun bütün sayıları buradan; elle sayı yazılmaz). usage: tablo_uret.py <out.md> <sonuc.json>..."""
import json, sys
out, files = sys.argv[1], sys.argv[2:]
R = []
for f in files:
    for r in json.load(open(f, encoding='utf-8')): r['_kaynak'] = f.split('/')[-1]; R.append(r)
f0 = lambda v: '—' if v is None else (f'{v:.0f}' if abs(v) >= 10 else f'{v:.1f}')
q = lambda a: '/'.join(f0(x) for x in a[:3])
def ms(a):
    if a[3] >= .5: s = q(a)
    else: s = f'P50 yok'
    return s + ('' if a[3] >= .999 else f' ({a[3]*100:.0f}%)')
L = ['# V30 ekonomi simülasyonu — tablolar (otomatik)', '',
     f'Kaynak: {", ".join(sorted(set(files)))}. Her hücre P10/P50/P90; oyuncu sayısı n satırda. "%" = 730 günde o eşiğe ulaşan oran.', '']
L += ['## 1. Kilometre taşları (gün)', '', '| kaynak | profil | VIP | senaryo | n | ilk 4★ | ilk 5★ | 10 yuva 5★ | parça/oyuncu | garanti/oyuncu |', '|---|---|---|---|---|---|---|---|---|---|']
for r in R:
    L.append(f"| {r['_kaynak']} | {r['profil']} | {r['vip']} | {r['senaryo']} | {r['n']} | {ms(r['ilk_4yildiz_gun'])} | {ms(r['ilk_5yildiz_gun'])} | {ms(r['tum_5yildiz_gun'])} | {r.get('parca_uretim_oyuncu_basi','—')} | {r.get('garanti_oyuncu_basi','—')} |")
M = [('Sv', 'Sv'), ('Peri', 'Peri'), ('ort_yildiz', 'ort★'), ('kadim_yuva', 'Kadim yuva'), ('yuva_kademe_geride', '≥2 kademe geride'), ('bes_yildiz_yuva', '5★ yuva'),
     ('guclendirme', 'güçlendirme'), ('altin_stok', 'altın stok'), ('toz_stok', 'toz stok'), ('parca_stok', 'parça'), ('en_uzun_gelismesiz_gun', 'en uzun gelişmesiz gün'),
     ('yoldas_sv', 'yoldaş Sv'), ('yoldas_evrim', 'evrim'), ('oz_stok', 'öz stok')]
L += ['', '## 2. Gün 30 / 90 / 180 / 365 / 730', '']
for r in R:
    L += [f"### {r['profil']} · VIP{r['vip']} · {r['senaryo']} ({r['_kaynak']}, n={r['n']})", '', '| ölçü | ' + ' | '.join(f'gün {d}' for d in r['gun']) + ' |', '|---|' + '---|' * len(r['gun'])]
    for k, lab in M:
        L.append(f'| {lab} | ' + ' | '.join(q(r['gun'][d][k]) for d in r['gun']) + ' |')
    gp, cp = r['gelir_payi'], r['gider_payi']
    L += ['', 'Altın kaynağı: ' + ', '.join(f'{k} %{v*100:.0f}' for k, v in gp.items()) + ' · harcama: ' + ', '.join(f'{k} %{v*100:.0f}' for k, v in cp.items()), '']
open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print(out, len(R), 'iş')
