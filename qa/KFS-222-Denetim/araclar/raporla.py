"""SISTEM_MATRISI.csv + ekonomi_500.json + denetim_sonucu.json -> DENETIM_222_TABLOLAR.md (elle yazılmaz)."""
import csv, json, sys, os
d = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(d, 'SISTEM_MATRISI.csv'), encoding='utf-8-sig')))
eko = json.load(open(os.path.join(d, 'kanit/ekonomi_500.json')))
den = json.load(open(os.path.join(d, 'denetim_sonucu.json')))
o = ['# 222 KFS denetimi — üretilmiş tablolar', '',
     f"Kaynak: `SISTEM_MATRISI.csv`, `kanit/ekonomi_500.json`, `denetim_sonucu.json`. Kontrol {den['kontrol']}, hata {len(den['hata'])}.", '']
grp = {}
for r in rows: grp.setdefault(r['durum'], []).append(r)
for st in ['TAM', 'KISMİ', 'EKSİK', 'YOK', 'SUNUCU', 'KAPSAM_DISI']:
    o += [f'## {st} ({len(grp.get(st, []))})', '']
    for r in grp.get(st, []):
        o += [f"### {r['sistem']} — {r['ad']}" + (f"  `[{r['bayrak']}]`" if r['bayrak'] else ''), '',
              f"- **Referans ekran:** {r['ref_ekranlar'] or '— (yalnız önceki denetim)'}" + (f" · önceki: {r['onceki_denetim']}" if r['onceki_denetim'] else ''),
              f"- **Kod konumu:** {r['km_kod_kaniti']}",
              f"- **Doğrulanan işaret:** {r['var_isaretleri'] or '—'}" + (f" · yokluğu doğrulanan: {r['yok_isaretleri']}" if r['yok_isaretleri'] else '') + (f" · oyun içi: {r['oyun_ici_giris_durumu']}" if r['oyun_ici_giris_durumu'] else ''),
              f"- **Eksik:** {r['eksik']}", f"- **Çözüm:** {r['cozum']}", f"- **Kabul testi:** {r['kabul_testi']}", f"- **Aşama:** {r['asama']}", '']
o += ['## Ekonomi tablosu (10 yuva, kademeli güçlendirme yolu)', '',
      '| Sv | Kademe | Güç. tavanı | Kademeli yol altın | Günlük sabit altın | Gün (yalnız sabit gelir) | B1 öldürme (o seviyede) |', '|---|---|---|---|---|---|---|']
for t in eko['tablo']:
    o.append(f"| {t['seviye']} | {t['kademe']} | {t['guclendirme_tavani']} | {t['kademeli_yol_altin']:,} | {t['gunluk_sabit_altin']:,} | {t['kademeli_gun_altin']} | {t['b1_oldurme_gerekli']:,} |")
open(os.path.join(d, 'DENETIM_222_TABLOLAR.md'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')
print('yazıldı', len(rows))
