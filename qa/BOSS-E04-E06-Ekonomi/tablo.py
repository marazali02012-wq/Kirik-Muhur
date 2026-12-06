"""sonuc_*.json → RAPOR tabloları (markdown). usage: python3 tablo.py > tablolar.md"""
import json
MS = ['50', '100', '200', '300', '400', '500']
f = lambda x: '—' if x is None else str(x)
for m in ('v26', 'v25cap'):
    d = json.load(open(f'sonuc_{m}.json'))
    print(f'\n### Zindan modu: {m}\n\n**Mevcut V26 eğrisi (95·Sv, V26 tavanı)** — Sv ulaşma günü P10/P50/P90\n')
    print('| Profil | ' + ' | '.join('Sv' + x for x in MS) + ' |\n|---|' + '---|' * len(MS))
    for p, v in d['v26'].items(): print(f'| {p} | ' + ' | '.join(f"{f(v[x]['p10'])}/{f(v[x]['p50'])}/{f(v[x]['p90'])}" for x in MS) + ' |')
    print(f"\nDüzenli oyuncunun günlük net XP kapasitesi / seviye ihtiyacı (D/L): {d['D_L_payi']}\n")
    print('**Aday eğriler (önerilen tavanla)** — DUZENLI P50 gün; hedef 7/21/51/86/131/191\n')
    print('| Eğri | ' + ' | '.join('Sv' + x for x in MS) + ' | Peri P50 | ihtiyaç/kapasite 200+ | oran monoton | ihtiyaç monoton | toplam XP |\n|---|' + '---|' * (len(MS) + 5))
    for n, c in d['egriler'].items():
        v = c['profiller']['DUZENLI']
        print(f'| {n} | ' + ' | '.join(f(v['ms'][x]['p50']) for x in MS) + f" | {f(v['peri']['p50'])} | {c['ihtiyac_kapasite_orani_200sonrasi']} | {c['monoton_oran']} | {c['monoton_ihtiyac']} | {c['toplam_xp']:,} |")
    print('\n**E06 profiller (ALT1, önerilen tavan)** — P10/P50/P90 gün; tavanda geçen gün oranı\n')
    print('| Profil | ' + ' | '.join('Sv' + x for x in MS) + ' | Peri P50/P90 | tavanda gün |\n|---|' + '---|' * (len(MS) + 2))
    for p, v in d['egriler']['ALT1_parcali_guc']['profiller'].items():
        print(f'| {p} | ' + ' | '.join(f"{f(v['ms'][x]['p10'])}/{f(v['ms'][x]['p50'])}/{f(v['ms'][x]['p90'])}" for x in MS) + f" | {f(v['peri']['p50'])}/{f(v['peri']['p90'])} | {v['capped_gun_orani']} |")
    print('\n**E04 günlük net altın (gelir − Sınav Mührü alımı), ALT3 + önerilen tavan** — P25/P50/P90\n')
    bands = list(next(iter(d['altin_gunluk_net'].values())).keys())
    print('| Profil | ' + ' | '.join(bands) + ' |\n|---|' + '---|' * len(bands))
    for p, v in d['altin_gunluk_net'].items(): print(f'| {p} | ' + ' | '.join(f"{v[b]['p25']}/{v[b]['p50']}/{v[b]['p90']}" if b in v else '—' for b in bands) + ' |')
    print('\n| Bant | DUZENLI P50 net | P30 P25 net | aday %5 | aday %10 | P25: 3 giriş payı (%5) | (%10) |\n|---|---|---|---|---|---|---|')
    for b, v in d['b1_ucret_adayi_bant'].items(): print(f"| {b} | {v['p50_net']} | {v['p25_net']} | {v['aday_5']} | {v['aday_10']} | {v['p25_3_giris_payi_5']} | {v['p25_3_giris_payi_10']} |")
    print(f"\nBölge ücreti önerisi (%5): {d['b1_ucret_onerisi_bolge']} · ALT1 a/k: {d['alt1_param']} · tavan önerisi (gün→Sv): {d['tavan_onerisi']}")
