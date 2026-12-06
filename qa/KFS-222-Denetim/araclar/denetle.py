# -*- coding: utf-8 -*-
"""FACT CHECK + RED TEAM: sistemler.py içindeki her iddiayı gerçek oyun koduna ve gerçek tarayıcı envanterine karşı sınar,
sonra 222 satırlık kataloğu ve sistem matrisini yazar.

Kullanım:
  python3 -I denetle.py <oyun.html> <girisler.json> <referans_belge_klasoru> <cikti_klasoru>
referans_belge_klasoru: `git show origin/referans/kung-fu-saga:referanslar/kung-fu-saga/<dosya>` ile alınan
  157_154_EKRAN_METIN_DENETIMI.md ve 158_68_YENI_EKRAN_METIN_DENETIMI.md
Çıkış kodu: iddialardan biri bile tutmazsa 1.
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sistemler import S

html, girisp, refdir, out = sys.argv[1:5]
code = open(html, encoding='utf-8', errors='replace').read()
giris = {e['id']: e for e in json.load(open(girisp, encoding='utf-8'))}

fails, checks = [], 0
for s in S:
    for m in s['var']:
        checks += 1
        if m not in code: fails.append(f"{s['id']} VAR iddiası tutmadı: {m!r} kodda yok")
    for m in s['yok']:
        checks += 1
        if m in code: fails.append(f"{s['id']} YOK iddiası tutmadı: {m!r} kodda VAR")
    for gid, beklenen in s['giris'].items():
        checks += 1
        g = giris.get(gid)
        if not g: fails.append(f"{s['id']} giriş {gid} oyun listesinde yok")
        elif not g['status'].startswith(beklenen): fails.append(f"{s['id']} giriş {gid}: beklenen {beklenen!r}, oyunda {g['status']!r}")
    if s['durum'] in ('TAM', 'KISMİ') and not s['var']:
        fails.append(f"{s['id']} {s['durum']} diyor ama olumlu kod kanıtı (var) yok")
    if s['durum'] == 'YOK' and not (s['yok'] or s['giris']):
        fails.append(f"{s['id']} YOK diyor ama yokluk kanıtı (yok/giris) yok")

# Ters yön (RED TEAM): oyunun "Mekanik hazırlanıyor" dediği her giriş bir sistemde açıkça sayılmış olmalı.
sayilan = {gid for s in S for gid in s['giris']}
for gid, g in giris.items():
    if g['status'] in ('Mekanik hazırlanıyor', 'Sunucu gerekli'):
        checks += 1
        if gid not in sayilan and gid not in ('premium', 'market', 'guildboss', 'guildwar', 'abyss', 'endless'):
            fails.append(f"Oyunda '{g['status']}' olan {gid} ({g['title']}) hiçbir sistemde kayıtlı değil")

# Referans özetleri
ozet = {}
t157 = open(os.path.join(refdir, '157_154_EKRAN_METIN_DENETIMI.md'), encoding='utf-8').read()
for m in re.finditer(r'^\|(\d{3})\|([^|]*)\|([^|]*)\|', t157, re.M): ozet[int(m.group(1))] = ('157', m.group(2).strip())
t158 = open(os.path.join(refdir, '158_68_YENI_EKRAN_METIN_DENETIMI.md'), encoding='utf-8').read()
for m in re.finditer(r'^\|(\d{3})/(\d{3})\|([^|]*)\|', t158, re.M): ozet[int(m.group(2))] = ('158', m.group(3).strip())
eksik_ozet = [i for i in range(1, 223) if i not in ozet]
checks += 1
if eksik_ozet: fails.append(f"Referans özeti bulunamayan ekranlar: {eksik_ozet}")

by_ref = {}
for s in S:
    for r in s['refs']: by_ref.setdefault(r, []).append(s)
checks += 1
if sorted(by_ref) != list(range(1, 223)): fails.append('222 ekranın hepsi bir sisteme bağlı değil')

# DERİNLİK (8 adım): her sistem kayıtlı olmalı; TAM sistemde 0 olamaz (çalışmak ≠ tamamlanmak).
from derinlik import D as DER, ADIM
for s_ in S:
    checks += 1
    if s_['id'] not in DER: fails.append(f"{s_['id']}: derinlik kaydı yok"); continue
    v = DER[s_['id']][0]
    if s_['durum'] == 'TAM' and '0' in v: fails.append(f"{s_['id']}: TAM ama derinlik {v} ({''.join(a for a, x in zip(ADIM, v) if x == '0')} eksik)")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'KATALOG_222.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['ref', 'kaynak_belge', 'referans_ozeti_(yazili_kayit)', 'sistem', 'sistem_adi', 'durum', 'bayrak', 'km_kod_kaniti', 'eksik', 'cozum', 'kabul_testi', 'asama'])
    for r in range(1, 223):
        src, txt = ozet.get(r, ('', ''))
        for s in by_ref[r]:
            w.writerow([f'{r:03d}', src, txt[:220], s['id'], s['ad'], s['durum'], '+'.join(s['bayrak']), s['kod'], s['eksik'], s['cozum'], s['kabul'], s['asama']])
with open(os.path.join(out, 'SISTEM_MATRISI.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['sistem', 'ad', 'ref_ekranlar', 'onceki_denetim', 'durum', 'bayrak', 'km_kod_kaniti', 'var_isaretleri', 'yok_isaretleri', 'oyun_ici_giris_durumu', 'eksik', 'cozum', 'kabul_testi', 'asama'])
    for s in S:
        w.writerow([s['id'], s['ad'], ' '.join(f'{r:03d}' for r in s['refs']), s['e'], s['durum'], '+'.join(s['bayrak']), s['kod'],
                    ' ; '.join(s['var']), ' ; '.join(s['yok']), ' ; '.join(f'{k}={giris[k]["status"]}' for k in s['giris'] if k in giris),
                    s['eksik'], s['cozum'], s['kabul'], s['asama']])

with open(os.path.join(out, 'SISTEM_DERINLIK.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['sistem', 'ad', 'durum'] + list('M_dis_menu S_ic_sekme F_islev K_kaynak T_tuketim B_savas P_kalicilik U_uzun_omur'.split()) + ['puan', 'not'])
    for s_ in S:
        v, note = DER[s_['id']]; app = [x for x in v if x != '-']
        w.writerow([s_['id'], s_['ad'], s_['durum']] + list(v) + [f"{app.count('1')}/{len(app)}", note])
from collections import Counter
dur = Counter(s['durum'] for s in S); bay = Counter(b for s in S for b in s['bayrak'])
ekr = Counter()
for r in range(1, 223):
    worst = sorted((s['durum'] for s in by_ref[r]), key=['YOK', 'SUNUCU', 'EKSİK', 'KISMİ', 'KAPSAM_DISI', 'TAM'].index)[0]
    ekr[worst] += 1
json.dump({'kontrol': checks, 'hata': fails, 'sistem_durum': dur, 'bayrak': bay, 'ekran_durum_en_kotu': ekr},
          open(os.path.join(out, 'denetim_sonucu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('kontrol', checks, 'hata', len(fails))
for x in fails: print('  ✗', x)
print('sistem durumu', dict(dur)); print('bayrak', dict(bay)); print('ekran (en kötü durum)', dict(ekr))
sys.exit(1 if fails else 0)
