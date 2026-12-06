"""V28 değerlendirme: v28_egri.json eğrisi + V28 tavanı (cap28) ile 1000 oyuncu × profiller; Peri; altın (mühür fiyat adayları).
usage: python3 degerlendir.py → v28_sonuc.json, v28_tablolar.md"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0]]
src = open(os.path.join(HERE, 'calib.py')).read().split('# Ortak en küçük kareler')[0]
exec(compile(src, 'calib.py', 'exec'))          # aynı V28 kuralları (zindan tavanı, 20 tur, zorluk seçimi, cap28)
E = json.load(open(os.path.join(HERE, 'v28_egri.json'))); need = E['need']
def cap28(day): return 500 if day > 399 else E['cap'][str(max(1, day))]
C = Curve('V28', need, cap28)
R = {'egri': {l: need[l] for l in (1, 10, 50, 100, 150, 200, 250, 300, 350, 400, 450, 499)}, 'dugum': E['knots']}

def daily_cap(lv, minutes=45, gear='v14'):
    L = min(lv, 500); base = L * 95; field = max(0, minutes - sim.OVERHEAD_MIN)
    kills = sim.KPM[L] * field
    hunt = min(kills * sim.XP_KILL, max(95, base * 0.75))
    dung = 2 * float(sim.dungeon_xp(np.array([L]), np.array([sim.DKILLS[gear][L]]))[0])
    offl = min((1440 - minutes), 1200) * max(1, math.floor(base / 800)) if lv >= 10 else 0
    return hunt + sim.ORDERS_XP[L] + 390 + 3 * sim.ARENA[L] + dung + offl
D = [0] + [daily_cap(l) for l in range(1, 500)]
ratio = [round(float(np.mean([need[l] / D[l] for l in range(a, min(a + 50, 500))])), 3) for a in range(201, 500, 50)]
R['ihtiyac_kapasite_200sonrasi'] = ratio
R['oran_monoton'] = all(ratio[i] <= ratio[i + 1] for i in range(len(ratio) - 1))
R['ihtiyac_monoton'] = all(need[l] >= need[l - 1] for l in range(2, 500))
R['efor_25lik'] = [round(float(np.mean([need[l] / D[l] for l in range(a, a + 25)])), 3) for a in range(1, 476, 25)]
R['efor_monoton_25lik'] = all(R['efor_25lik'][i] <= R['efor_25lik'][i + 1] + 1e-9 for i in range(len(R['efor_25lik']) - 1))
R['en_buyuk_komsu_artis_Sv10+'] = round(max(need[l + 1] / need[l] for l in range(10, 499)) - 1, 4)
R['tavan'] = {d: cap28(d) for d in (1, 7, 21, 51, 86, 131, 165, 191, 220)}

MS = [50, 100, 200, 300, 400, 500]
prof = {}
for p in sim.PROFILES:
    H = simulate(p, C, n=1000, days=330)
    a, b = reach(H, 500), reach(H, 100, 'peri'); dd = np.where((a < 10 ** 6) & (b < 10 ** 6), b - a, 10 ** 6)
    _g = [pq(reach(H, m), 50) for m in range(25, 501, 25)]
    prof[p] = dict(gun_25lik=[_g[i] - _g[i - 1] for i in range(1, len(_g))] if all(_g) else None, ms={m: [pq(reach(H, m), q) for q in (10, 50, 90)] for m in MS}, peri100_gun=[pq(dd, 50), pq(dd, 90)],
                   peri_seviye_gun330=[int(np.percentile(H['peri'][:, -1], q)) for q in (10, 50, 90)], tavanda_gun=round(float(H['capped'].mean()), 3))
R['profiller'] = prof

# altın: mühür fiyatı adayları; DUZENLI_MUHUR (günde 1 mühür) ve YOGUN (2 mühür) + B1 3 giriş (onaylı ücretler)
FEE = [0, 550, 700, 800, 900, 950, 950]
def b1fee(L, vip):
    reg = np.select([L <= 50, L <= 150, L <= 200, L <= 300, L <= 400], [1, 2, 3, 4, 5], 6)
    return np.array(FEE)[reg - 1]
bands = [(1, 50), (51, 150), (151, 200), (201, 300), (301, 400), (401, 500)]
ADAY = {'V26_40k': lambda k, L: 40 * k * L, 'V28_tavan6000': lambda k, L: k * np.minimum(40 * L, 6000),
        'V28_tavan4000': lambda k, L: k * np.minimum(40 * L, 4000)}
G = {}
for name, fn in ADAY.items():
    sim.SEAL_PRICE = fn; G[name] = {}
    for p in ('DUZENLI', 'DUZENLI_MUHUR', 'YOGUN'):
        H = simulate(p, C, n=1000, days=330, fee=b1fee, b1_entries=3); G[name][p] = {}
        for lo, hi in bands:
            m = (H['lv'] >= lo) & (H['lv'] <= hi) & (H['inc'] > 0)
            net = (H['inc'] - H['seal'] - H['fee'])[m]
            if len(net): G[name][p][f'{lo}-{hi}'] = dict(p25=int(np.percentile(net, 25)), p50=int(np.percentile(net, 50)),
                                                       eksi_gun_orani=round(float((net < 0).mean()), 3),
                                                       mühür_payi_p50=round(float(np.median(H['seal'][m] / H['inc'][m])), 3))
sim.SEAL_PRICE = ADAY['V26_40k']
R['altin_mühür_adaylari'] = G
json.dump(R, open(os.path.join(HERE, 'v28_sonuc.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in ('efor_25lik', 'efor_monoton_25lik', 'ihtiyac_kapasite_200sonrasi', 'oran_monoton', 'ihtiyac_monoton', 'en_buyuk_komsu_artis_Sv10+', 'tavan')}, ensure_ascii=False))
for p, v in prof.items(): print(p, v)
for n_, v in G.items():
    for p, b in v.items(): print(n_, p, {k: (x['p25'], x['eksi_gun_orani']) for k, x in b.items()})
