"""C04 XP dengesi simülasyonu (ADAY). İksir ve Çiftlik Kartı, V29 XP modelinin üstüne eklenir; V29 modeli DEĞİŞMEZ.

Girdiler (ölçüm / mevcut model, değiştirilmeden içe alınır):
  qa/V29-XP-Siralama/sim29.py   daily_parts(): av (ölçülmüş dakikada öldürme × öldürme başına XP), XP zindanı (2 hak),
                                 içerik (emirler + 3×130 + 3 XP arenası), çevrim dışı (en çok 1200 dk, oran ⌊Sv·95/800⌋)
  qa/V29-XP-Siralama/v29_egri.json  seviye başına gereken XP (oyundaki KM29 eğrisi)
  qa/BOSS-E04-E06-Ekonomi/olcum_av.json  COIN_KILL (öldürme başına altın; C03 ile aynı ölçüm)
  qa/C04-XP-Farm-Iksir-Zindan/km_c04_adapter.js  KMC04 (node ile okunur; oranlar adaydan, elle kopya yok)
Varsayımlar (TAHMIN, raporda açık): oyuncu iksiri oturum başında içer ve kesintisiz oynar; önce Büyük iksir, sonra
Deneyim İksiri; zindan ve arena iksir süresi içinde yapılır; kart her toplamada kullanılır (elde varsa); verim eff=1 (P50).
Kullanım: python3 -I sim_c04.py <km_c04_adapter.js> <çıktı.json>
"""
import json, math, os, subprocess, sys

ADAPTER, OUT = sys.argv[1:3]
QA = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(ADAPTER)), '..'))
sys.path.insert(0, os.path.join(QA, 'V29-XP-Siralama'))
import sim29  # noqa: E402  (yalnız işlevler ve ölçüm tabloları)

js = "const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');const m=s.match(/const KMC04=([\\s\\S]*?\\n\\}\\);)/);" \
     "const Object2={freeze:x=>x};const K=new Function('Object','return '+m[1].slice(0,-1))(Object2);console.log(JSON.stringify(K));"
K = json.loads(subprocess.check_output(['node', '-e', js, ADAPTER]))
NEED = json.load(open(os.path.join(QA, 'V29-XP-Siralama', 'v29_egri.json')))['need']
COIN_KILL = 8.12  # olcum_av.json (C03 sim ile aynı)
PROFILES = {'30dk': 30, '1s': 60, '2s': 120, '4s': 240}
POT = K['pots']; FARM_MIN = K['farm']['min']
SHOP = {s['id']: s for s in K['shop']}
for _k in ('p15', 'p20', 'farm'): SHOP.setdefault(_k, {'id': _k, 'u': 0, 'day': 0, 'week': 0})


def unit(sv): return 50 + sv // 5


def ms_reward(lv): return {'p20': 1, 'farm': 1} if lv % 100 == 0 else {'p15': 1, 'farm': 1} if lv % 50 == 0 else {'p15': 2}


def best_diff(lv):  # oyuncu açık en yüksek, kazanılabilir zorluğu oynar (sim29.kills_of > 0)
    ok = [i for i in range(4) if lv >= sim29.DIFF[i][0] and sim29.kills_of(lv, i) > 0]
    return max(ok) if ok else 0


def day_xp(lv, minutes, inv, shop, card_ok, SHOP=SHOP):
    """Bir günün XP'si ve tüketim. inv: elde iksir/kart (yerinde güncellenir)."""
    p = sim29.daily_parts(lv, minutes)
    arena = 3 * sim29.ARENA[min(lv, 500)]; content_rest = p['content'] - arena
    if shop:
        for k in ('p15', 'p20'): inv[k] += SHOP[k]['day']
    field = max(0.0, minutes - sim29.OVERHEAD)
    # İksir dakikaları: önce Büyük (×2), sonra Deneyim (×1,5); süre oyun süresini aşamaz (gerçek saat).
    left = minutes; bonus_field = 0.0; used = {'p15': 0, 'p20': 0}; first_mul = 1.0
    for k in ('p20', 'p15'):
        while inv[k] > 0 and left > 0:
            m = min(POT[k]['min'], left); inv[k] -= 1; used[k] += 1; left -= m
            if first_mul == 1.0: first_mul = POT[k]['mul']
            # sahadaki payı: iksir dakikaları önce zindan/arena (OVERHEAD) sonra av
            bonus_field += (POT[k]['mul'] - 1) * m
    covered_over = min(sim29.OVERHEAD, minutes - left)
    hunt_bonus = 0.0
    if field > 0:
        # av kısmına düşen iksir-dakika × (çarpan−1): ilk OVERHEAD dakikası içerik/zindana gider (ilk iksirin çarpanı)
        hunt_bonus = p['hunt'] / field * max(0.0, bonus_field - (first_mul - 1) * covered_over)
    dung_bonus = (first_mul - 1) * (p['dung'] + arena) if covered_over >= sim29.OVERHEAD else 0.0
    offmin = 0 if minutes >= 1440 else min(1200, 1440 - minutes)
    card = 0.0
    if card_ok and inv['farm'] > 0 and offmin > 0:
        inv['farm'] -= 1; card = min(offmin, FARM_MIN) * sim29.OFF_RATE[min(lv, 500)]
    base = p['hunt'] + p['dung'] + p['offl'] + p['content']
    kills = sim29.KPM[min(lv, 500)] * field
    return base, hunt_bonus + dung_bonus + card, used, kills


def run(prof, policy, days=400, SHOP=SHOP):
    minutes = PROFILES[prof]; lv, xp = 1, 0.0; inv = {'p15': 0, 'p20': 0, 'farm': 0}; got = set(); wins = {}
    reach = {}; shop = policy in ('dukkan', 'dukkan_kart'); card_ok = policy in ('ucretsiz', 'dukkan_kart', 'dukkan')
    gold_cost = []; gold_in = []; ratio = {}; wk = 0
    for d in range(1, days + 1):
        if shop and d % 7 == 1: wk = 0
        if shop and wk < SHOP['farm']['week']: inv['farm'] += SHOP['farm']['day']; wk += 1
        cost = (SHOP['p15']['u'] * SHOP['p15']['day'] + SHOP['p20']['u'] * SHOP['p20']['day'] + (SHOP['farm']['u'] if shop and wk <= SHOP['farm']['week'] else 0)) * unit(lv) if shop else 0
        if policy == 'yok': inv = {'p15': 0, 'p20': 0, 'farm': 0}
        base, bonus, used, kills = day_xp(lv, minutes, inv, shop, card_ok and policy != 'yok', SHOP)
        gold_cost.append(cost); gold_in.append(kills * COIN_KILL)
        xp += base + bonus
        # ustalık: günde 2 zindan + 3 arena zaferi en iyi zorlukta (ücretsiz kaynak)
        if policy != 'yok':
            di = best_diff(lv)
            for kind, n in (('d', 2), ('a', 3)):
                key = (kind, di); before = wins.get(key, 0); wins[key] = before + n
                for j, need in enumerate(K['mw']):
                    if before < need <= wins[key]:
                        for k, v in K['mwReward'][j].items(): inv[k] = min(K['invCap'], inv[k] + v)
        while lv < 500 and xp >= NEED[lv]:
            xp -= NEED[lv]; lv += 1
            if policy != 'yok' and lv % K['msStep'] == 0 and lv not in got:
                got.add(lv)
                for k, v in ms_reward(lv).items(): inv[k] = min(K['invCap'], inv[k] + v)
            for m in (100, 200, 300, 400, 500):
                if lv >= m and m not in reach: reach[m] = d
        if lv >= 500: break
    g30 = sum(gold_cost[:30]) / max(1, sum(gold_in[:30])); g90 = sum(gold_cost[:90]) / max(1, sum(gold_in[:90]))
    for L in (50, 200, 400):
        inv2 = {'p15': 0, 'p20': 0, 'farm': 1 if shop else 0}; b, x, _, _ = day_xp(L, minutes, inv2, shop, True, SHOP); ratio[L] = round(x / b, 3)
    return {'gun': reach, 'ek_xp_orani_dukkan_gunu': ratio, 'dukkan_altin_av_altina_orani_30g': round(g30, 3), 'dukkan_altin_av_altina_orani_90g': round(g90, 3)}


def variant(p15, p20, farm_week):
    v = {k: dict(x) for k, x in SHOP.items()}; v['p15']['day'] = p15; v['p20']['day'] = p20; v['farm']['week'] = farm_week; v['farm']['day'] = 1 if farm_week else 0; return v


def variant_u(p15, p20, farm_week):
    v = variant(p15, p20, farm_week); v['p15']['u'] = 4; v['p20']['u'] = 10; v['farm']['u'] = 12; return v


VARIANTS = {'aday_A1': SHOP, 'ilk_aday_i2_b1_k4': variant_u(2, 1, 4), 'A2_i2_b0_k2': variant_u(2, 0, 2), 'A3_i1_b0_k1': variant_u(1, 0, 1)}
SEL = os.environ.get('C04_VARIANT')
res = {'KMC04': K, 'varsayim': __doc__.split('Varsayımlar')[1].split('Kullanım')[0].strip(), 'profil': {}, 'varyant': {}}
lines = ['# C04 simülasyonu (ADAY oranlar, V29 modeli üstüne)', '', 'Gün = Sv eşiğine ulaşılan gün (eff=1, P50 yaklaşık). "ek XP" = dükkan kotası + 1 kartla tipik bir günde temel XP üstüne ek.', '',
         '| Varyant | Profil | Politika | Sv100 | Sv200 | Sv300 | Sv500 | Sv500 kısalma | ek XP Sv50/200/400 | dükkan altını / av altını 30g · 90g |', '|---|---|---|---|---|---|---|---|---|---|']
for vn, V in VARIANTS.items():
    res['varyant'][vn] = {k: {'day': x['day'], 'week': x.get('week', 0)} for k, x in V.items()}; res['profil'][vn] = {}
    for prof in PROFILES:
        res['profil'][vn][prof] = {}; base500 = None
        for pol in ('yok', 'ucretsiz', 'dukkan_kart'):
            r = run(prof, pol, SHOP=V); res['profil'][vn][prof][pol] = r
            g = r['gun']; e = r['ek_xp_orani_dukkan_gunu']
            if pol == 'yok': base500 = g.get(500)
            short = '—' if not base500 or 500 not in g else str(round(100 * (1 - g[500] / base500))) + '%'
            lines.append(f"| {vn} | {prof} | {pol} | {g.get(100, '—')} | {g.get(200, '—')} | {g.get(300, '—')} | {g.get(500, '—')} | {short} | {' / '.join(str(round(100 * e.get(l, 0))) + '%' for l in (50, 200, 400)) if pol == 'dukkan_kart' else '—'} | {r['dukkan_altin_av_altina_orani_30g']} · {r['dukkan_altin_av_altina_orani_90g']} |")
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
open(OUT.replace('.json', '.md'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
