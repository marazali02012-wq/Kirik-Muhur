"""C05b denge simülasyonu (ADAY). Oranlar adaptörden (node ile KMC05B) okunur; elle kopya yok.
Kaynak formüller (V30a oyun kodu): baseStats seviye temeli (SAL c.attack+3(Sv−1), CAN c.hp+19(Sv−1), SAV c.def+(Sv−1)),
km324Power = SAL·2 + SAV·1,5 + CAN·0,2 + MP·0,08 + Sv·3; km334PetDmg = (4+2Sv)·km30PetMul(L); km334PetCd; oyuncu vuruş aralığı
p.cd = 0,76 sn (gözcü 0,62); C03 altın birimi unit(Sv) = 50 + ⌊Sv/5⌋; av altını COIN_KILL = 8,12 (olcum_av.json), sim29.KPM.
Varsayımlar (TAHMIN, raporda açık): günde 3 boss zaferi (B1/B2/kişisel haklar), dükkân kotası her gün/hafta tam kullanılır,
Muhafız sınıfı (hp 180, attack 18, def 8, mp 68), gün 1 saat oyun (VIP tablosunda 30 dk–4 sa profilleri).
Kullanım: python3 -I sim_c05b.py <km_c05b_adapter.js> <çıktı.json>"""
import json, os, subprocess, sys

ADAPTER, OUT = sys.argv[1:3]
QA = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(ADAPTER)), '..'))
sys.path.insert(0, os.path.join(QA, 'V29-XP-Siralama'))
import sim29  # noqa: E402

js = "const s=require('fs').readFileSync(process.argv[1],'utf8');const m=s.match(/const KMC05B=([\\s\\S]*?\\n\\}\\);)/);" \
     "console.log(JSON.stringify(new Function('Object','return '+m[1].slice(0,-1))({freeze:x=>x})));"
K = json.loads(subprocess.check_output(['node', '-e', js, ADAPTER]))
C = {'hp': 180, 'attack': 18, 'def': 8, 'mp': 68}
COIN_KILL = 8.12; BOSS_DAY = 3; HIT_S = 0.76


def unit(sv): return 50 + sv // 5
def lvbase(sv): return {'atk': C['attack'] + 3 * (sv - 1), 'hp': C['hp'] + 19 * (sv - 1), 'def': C['def'] + (sv - 1), 'mp': C['mp'] + 6 * (sv - 1)}
def power(s, sv): return round(s['atk'] * 2 + s['def'] * 1.5 + s['hp'] * .2 + s['mp'] * .08 + sv * 3)
def val(slot, r, st, lv): return slot['b'][r] * (1 + K['lvStep'] * lv) * (1 + K['stStep'] * st)


def gear_sum(r, st, lv, mlv):
    o = {'pdmg': 0.0, 'atk': 0.0, 'hp': 0.0, 'def': 0.0}
    for s in K['pet']: o[s['k']] += val(s, r, st, lv)
    for m in K['mount']: o[m['k']] += m['p'] * mlv
    return o


# 1) Güç ve hasar etkisi (ekipman en üst: Mor 3★ +10, binek +20)
rows = []
for sv in (50, 100, 200, 300, 500):
    b = lvbase(sv); p0 = power(b, sv); out = {'Sv': sv}
    for name, (r, st, lv, ml) in {'baslangic_yesil0': (1, 0, 0, 5), 'orta_mavi2_+5': (2, 2, 5, 10), 'tam_mor3_+10': (3, 3, 10, 20)}.items():
        g = gear_sum(r, st, lv, ml); s1 = {k: b[k] + round(b[k] * g.get(k, 0)) for k in b}
        out[name] = {'guc_artisi': round(power(s1, sv) / p0 - 1, 4), 'sal': round(g['atk'], 4), 'can': round(g['hp'], 4), 'sav': round(g['def'], 4), 'tilki_hasari': round(g['pdmg'], 4)}
    rows.append(out)

# 2) Aktif becerilerin sürekli savaş etkisi (tek hedef / çok hedef)
A = K['act']
act = {
    'gok_pencesi_boss_dps': round((A['wing']['m'] - 1) / (A['wing']['cd'] / HIT_S), 4),
    'geyik_hucumu_15sn_ilk_vurus': round((A['mount']['m'] - 1) / (A['mount']['cd'] / HIT_S), 4),
    # Tilki: 4+ düşmanda 12 sn'de bir 3·0,6 = 1,8 vuruş ek; tilki aralığı Sv50 ≈ 2,1 sn → 12 sn'de ≈ 5,7 vuruş
    'tilki_firtinasi_cok_hedef_tilki_ciktisi': round(A['pet']['max'] * A['pet']['m'] / (A['pet']['cd'] / 2.1), 4),
    'tilki_firtinasi_tek_hedef': 0.0,
}

# 3) İlerleme süresi ve altın
def purple0_per_week(sv):
    w = [x for x in K['rw'] if sv >= x['sv']][-1]['w']; t = sum(w)
    items = 7 * BOSS_DAY * K['drop']['gear'] + K['shop'][0]['week']
    conv = [81 ** -(3 - r) for r in range(4)]  # 81 alt-nadirlik 0★ = 1 üst 0★ (3★ = 27 adet 0★; 3×3★ = üst nadirlik)
    return items, items * sum(w[r] / t * conv[r] for r in range(4))
cry_need = sum(1 + lv // 5 for lv in range(K['mLvMax'])) * len(K['mount'])
cry_week = 7 * BOSS_DAY * K['drop']['cry'] + K['shop'][1]['week']
prog = {}
for sv in (100, 300, 500):
    items, p0w = purple0_per_week(sv)
    hunt_gold_week = 7 * sim29.KPM[min(sv, 500)] * max(0, 60 - sim29.OVERHEAD) * COIN_KILL
    shop_gold = (K['shop'][0]['week'] * K['shop'][0]['u'] + K['shop'][1]['week'] * K['shop'][1]['u']) * unit(sv)
    enh_gold = sum(1 + lv for lv in range(K['lvMax'])) * len(K['pet']) * unit(sv)
    m_gold = sum(1 + lv // 2 for lv in range(K['mLvMax'])) * len(K['mount']) * unit(sv)
    prog[sv] = {'esya_hafta': round(items, 2), 'mor0_esdeger_hafta': round(p0w, 3), 'tam_mor3_hafta': round(27 * len(K['pet']) / p0w, 1),
                'kristal_gerek': cry_need, 'kristal_hafta': round(cry_week, 1), 'binek_tam_hafta': round(cry_need / cry_week, 1),
                'dukkan_altini_haftalik_av_altina': round(shop_gold / hunt_gold_week, 3), 'gelistirme_altini_toplam_av_haftasi': round((enh_gold + m_gold) / hunt_gold_week, 2)}

# 4) VIP haftalık Çiftlik Kartı: aday vektörleri; ölçüt (ADAY): VIP10 haftalık XP üstünlüğü ≤ %5, VIP4 ≤ %2 (her profil ve Sv),
#    haftada en çok 7 kart (gün başına 1 kart kullanımı ile gerçekten harcanabilir), VIP'e göre azalmayan; en cömert uygun vektör seçilir.
def card_share(L, m):
    p = sim29.daily_parts(L, m); day = p['hunt'] + p['dung'] + p['offl'] + p['content']; off = min(1200, 1440 - m)
    card = min(off, 480) * sim29.OFF_RATE[L]; return card / (7 * day + 2 * card)
worst = max(card_share(L, m) for L in (50, 100, 200, 300, 400, 500) for m in (30, 60, 120, 240))
cands = {'A_[0..0,1,1,1,1,1,1,1]': [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1], 'B_[..1,1,2,2,3,3,3]': [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 3],
         'C_[..1,2,2,3,3,4,5]': [0, 0, 0, 0, 1, 2, 2, 3, 3, 4, 5], 'D_[..2,2,3,3,4,4,5]': [0, 0, 0, 0, 2, 2, 3, 3, 4, 4, 5]}
vip = {}
for n, v in cands.items():
    adv10, adv4 = v[10] * worst, v[4] * worst
    okv = adv10 <= .05 and adv4 <= .02 and 2 + v[10] <= 7 and all(v[i] <= v[i + 1] for i in range(10))
    vip[n] = {'vektor': v, 'vip4_ust': round(adv4, 4), 'vip10_ust': round(adv10, 4), 'uygun': okv, 'toplam': sum(v)}
fit = [n for n in vip if vip[n]['uygun']]; best = max(fit, key=lambda n: (vip[n]['toplam'], vip[n]['vip10_ust'])) if fit else None
chosen_ok = best is not None and vip[best]['vektor'] == K['vipFarmWeek']

res = {'KMC05B': K, 'varsayim': __doc__.split('Varsayımlar')[1].split('Kullanım')[0].strip(), 'guc': rows, 'aktif': act, 'ilerleme': prog,
       'vip': {'kart_payi_en_kotu': round(worst, 4), 'adaylar': vip, 'secilen': best, 'adaptor_degeri_secilenle_ayni': chosen_ok}}
L = ['# C05b simülasyonu — yoldaş ekipmanı, aktif beceriler, VIP haftalık kart (ADAY)', '', '## 1. Güç etkisi (km324Power, seviye temeline göre)', '',
     '| Sv | Başlangıç (Yeşil 0★, binek +5) | Orta (Mavi 2★ +5, binek +10) | Tam (Mor 3★ +10, binek +20) | Tam: SAL / CAN / SAV / tilki hasarı |', '|---|---|---|---|---|']
for r in rows:
    t = r['tam_mor3_+10']
    L.append(f"| {r['Sv']} | +%{round(100 * r['baslangic_yesil0']['guc_artisi'], 2)} | +%{round(100 * r['orta_mavi2_+5']['guc_artisi'], 2)} | +%{round(100 * t['guc_artisi'], 2)} | +%{round(100 * t['sal'], 2)} / +%{round(100 * t['can'], 2)} / +%{round(100 * t['sav'], 2)} / +%{round(100 * t['tilki_hasari'], 1)} |")
L += ['', '## 2. Aktif becerilerin sürekli etkisi', '', f"- Gök Pençesi: boss DPS +%{round(100 * act['gok_pencesi_boss_dps'], 2)} (oyuncu vuruşu 0,76 sn).",
      f"- Geyik Hücumu: yalnız binekten inişte; sürekli savaşta üst sınır +%{round(100 * act['geyik_hucumu_15sn_ilk_vurus'], 2)} (pratikte binek savaşta iner, çoğu dövüşte bir kez).",
      f"- Tilki Fırtınası: tek hedefte 0; 4+ düşmanda tilki çıktısına +%{round(100 * act['tilki_firtinasi_cok_hedef_tilki_ciktisi'], 1)} (tilki toplam hasarın küçük payı).", '',
      '## 3. İlerleme ve altın (günde 3 boss zaferi, kota tam)', '', '| Sv | Eşya/hafta | Mor 0★ eşdeğeri/hafta | 5 yuva Mor 3★ (hafta) | Binek +20×4 (hafta) | Dükkân altını / haftalık av altını | Tüm geliştirme altını (av haftası) |', '|---|---|---|---|---|---|---|']
for sv, p in prog.items():
    L.append(f"| {sv} | {p['esya_hafta']} | {p['mor0_esdeger_hafta']} | {p['tam_mor3_hafta']} | {p['binek_tam_hafta']} | {p['dukkan_altini_haftalik_av_altina']} | {p['gelistirme_altini_toplam_av_haftasi']} |")
L += ['', '## 4. VIP haftalık Çiftlik Kartı', '', f"Bir kartın haftalık XP payı en kötü durumda %{round(100 * worst, 2)} (Sv 50–500, 30 dk–4 sa profilleri; sim29).", '',
      '| Aday | VIP0..10 ek kart | VIP4 üst sınır | VIP10 üst sınır | Uygun |', '|---|---|---|---|---|']
for n, v in vip.items():
    L.append(f"| {n} | {v['vektor']} | %{round(100 * v['vip4_ust'], 2)} | %{round(100 * v['vip10_ust'], 2)} | {'evet' if v['uygun'] else 'hayır'} |")
L += ['', f"Seçilen: **{best}** · adaptör değeri seçilenle aynı: **{'EVET' if chosen_ok else 'HAYIR'}**.", 'C04 öncesi durum: VIP4+ günlük +1 kart haftalık 2 sınırına takıldığı için haftalık kazanç 0 idi (J11 RED kanıtı).']
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
open(OUT.replace('.json', '.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
sys.exit(0 if chosen_ok else 1)
