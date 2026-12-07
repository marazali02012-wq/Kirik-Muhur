"""C05 evrim becerileri denge tablosu (ADAY). Kaynak formüller oyun kodundan birebir (V30a): km30PetMul, km334PetDmg,
km334PetCd, km334MountMul, km334MountHp (km30MHp), km30WBonus; C05 oranları adaptörden (node) okunur.
Her yoldaş seviyesi L için karakter seviyesi en düşük açılış değeri Sv = 5·L alınır (km30Cap = Sv/5).
"Seviye temeli": sınıf sabiti hariç karakterin seviyeden gelen SAL 3(Sv−1), SAV (Sv−1), CAN 19(Sv−1) (baseStats formülü).
Kullanım: python3 -I sim_c05.py <km_c05_adapter.js> <çıktı.json>"""
import json, subprocess, sys
ADAPTER, OUT = sys.argv[1:3]
js = "const s=require('fs').readFileSync(process.argv[1],'utf8');const m=s.match(/const KMC05=([\\s\\S]*?\\n\\}\\);)/);" \
     "console.log(JSON.stringify(new Function('Object','return '+m[1].slice(0,-1))({freeze:x=>x})));"
K = json.loads(subprocess.check_output(['node', '-e', js, ADAPTER]))


def stage(l): return (max(1, l) - 1) // 10 + 1
def on(kind, l): return [s for s in K[kind] if stage(l) >= s['st']]
def mul(kind, key, l):
    m = 1.0
    for s in on(kind, l): m *= 1 + s.get(key, 0)
    return m
def summ(kind, key, l): return sum(s.get(key, 0) for s in on(kind, l))
def pet_mul(l): return 1 + .15 * (l - 1) if l <= 10 else 2.35 + .03 * (l - 10)
def pet_dmg(l, sv): return round((4 + sv * 2) * pet_mul(l))
def pet_cd(l): return max(2.3, 3.4 - .12 * (l - 1))
def wb(n): a, b = min(n, 10), max(0, n - 10); return {'atk': 2 * a + b, 'def': a + b // 2, 'hp': 8 * a + 4 * b}
def mhp(l): return .02 * (min(l, 10) - 1) + .006 * max(0, l - 10)


rows = []; worst = 0.0
for L in range(10, 101):
    sv = 5 * L
    d0 = pet_dmg(L, sv); c0 = pet_cd(L); d1 = round(d0 * mul('pet', 'dmg', L)); r = summ('pet', 'cd', L); c1 = max(K['cdFloor'], round((c0 - r) * 100) / 100) if r else c0
    dps0, dps1 = d0 / c0, d1 / c1
    w0 = wb(L); w1 = {k: round(w0[k] * mul('wing', k, L)) for k in w0}
    lvl = {'atk': 3 * (sv - 1), 'def': sv - 1, 'hp': 19 * (sv - 1)}
    m0 = 1.55 + .03 * (min(10, L) - 1); m1 = m0 + summ('mount', 'spd', L)
    row = {'L': L, 'Sv': sv, 'evre': stage(L), 'pet_dps_kat': round(dps1 / dps0, 3), 'kanat_sal_ek': w1['atk'] - w0['atk'], 'kanat_sal_ek_seviye_temeline': round((w1['atk'] - w0['atk']) / lvl['atk'], 4),
           'kanat_can_ek_seviye_temeline': round((w1['hp'] - w0['hp']) / lvl['hp'], 4), 'binek_hiz': round(m1, 3), 'binek_hiz_taban': round(m0, 3), 'boss_kat': round(1.05 + summ('wing', 'boss', L), 3)}
    if rows: worst = max(worst, row['pet_dps_kat'] / rows[-1]['pet_dps_kat'] - 1)
    rows.append(row)
pick = [r for r in rows if r['L'] in (10, 11, 30, 31, 50, 51, 70, 71, 90, 91, 100)]
lines = ['# C05 evrim becerileri — denge tablosu (ADAY oranlar, kod formülleri)', '',
         '| Yoldaş Sv | Karakter Sv | Evre | Pet DPS katı | Kanat SAL eki | Kanat SAL eki / seviye SAL temeli | Kanat CAN eki / seviye CAN temeli | Binekli hız çarpanı (taban) | Boss vuruş katı (kanat ≥5) |', '|---|---|---|---|---|---|---|---|---|']
for r in pick:
    lines.append(f"| {r['L']} | {r['Sv']} | {r['evre']} | ×{r['pet_dps_kat']} | +{r['kanat_sal_ek']} | %{round(100 * r['kanat_sal_ek_seviye_temeline'], 2)} | %{round(100 * r['kanat_can_ek_seviye_temeline'], 2)} | {r['binek_hiz']} ({r['binek_hiz_taban']}) | ×{r['boss_kat']} |")
lines += ['', f"En büyük tek seviyelik pet DPS sıçraması: %{round(100 * worst, 1)} (evre geçişinde).", 'Ekonomi etkisi: yok (yeni maliyet, kaynak veya kayıt alanı eklenmedi; beceriler mevcut evrim kapısının sonucudur).']
json.dump({'KMC05': K, 'satirlar': rows, 'en_buyuk_sicrama': worst}, open(OUT, 'w'), ensure_ascii=False, indent=1)
open(OUT.replace('.json', '.md'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
