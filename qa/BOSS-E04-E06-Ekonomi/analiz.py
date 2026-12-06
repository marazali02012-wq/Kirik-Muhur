"""E04/E05/E06 analiz: V26 temel durum, ALT3 XP eğrisi kalibrasyonu, 1000 oyuncu × 7 profil, altın P25/P50/P90 ve B1 ücret adayı.
usage: python3 analiz.py  → sonuc.json + sonuc.md (aynı klasör). Tohum sabit (20261206): aynı girdi aynı sonuç.
"""
import json, math, os
import numpy as np
import sim
from sim import Curve, simulate, reach, pq, PROFILES

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
MODE = sys.argv[1] if len(sys.argv) > 1 else 'v26'
sim.DUNGEON_MODE = MODE
MS = [50, 100, 200, 300, 400, 500]
TARGET = dict(zip(MS, [7, 21, 51, 86, 131, 191]))
R = {'girdi': dict(coin_per_kill=round(sim.COIN_KILL, 2), dust_per_kill=round(sim.DUST_KILL, 2), xp_per_kill=round(sim.XP_KILL, 2),
                   kpm={l: round(float(sim.KPM[l]), 1) for l in (20, 60, 150, 300, 480)},
                   dungeon_kills={g: {l: round(float(sim.DKILLS[g][l]), 1) for l in (10, 50, 110, 150, 300, 480)} for g in sim.DKILLS})}

def milestones(H):
    return {m: dict(p10=pq(reach(H, m), 10), p50=pq(reach(H, m), 50), p90=pq(reach(H, m), 90)) for m in MS}

def peri_days(H):
    a, b = reach(H, 500), reach(H, 100, 'peri')
    d = np.where((a < 10 ** 6) & (b < 10 ** 6), b - a, 10 ** 6)
    return dict(p50=pq(d, 50), p90=pq(d, 90))

# ------------------------------------------------------------------ 1) V26 temel durum
v26 = Curve('V26', [95 * l for l in range(501)], sim.cap_v26)
R['v26'] = {p: milestones(simulate(p, v26, n=1000, days=200)) for p in ('P30', 'DUZENLI', 'P60', 'YOGUN')}

# ------------------------------------------------------------------ 2) düzenli oyuncunun günlük net XP kapasitesi D(Sv) (tavansız, verim 1, 45 dk)
def daily_xp(lv, minutes=45, gear='v14', eff=1.0):
    L = min(lv, 500); base = L * 95; field = max(0, minutes - sim.OVERHEAD_MIN)
    kills = sim.KPM[L] * eff * field
    hunt = min(kills * sim.XP_KILL, max(95, base * 0.75))
    dung = 2 * float(sim.dungeon_xp(np.array([L]), np.array([sim.DKILLS[gear][L] * eff]))[0])
    offl = (1440 - minutes) * max(1, math.floor(base / 800)) if lv >= 10 else 0
    offl = min(offl, 1200 * max(1, math.floor(base / 800)))
    return hunt + sim.ORDERS_XP[L] + 390 + 3 * sim.ARENA[L] + dung + offl
D = np.array([0] + [daily_xp(l) for l in range(1, 501)])
R['D_L_payi'] = {l: round(D[l] / (95 * l), 2) for l in (10, 50, 100, 150, 200, 300, 400, 499)}

def rate(lv):
    prev = (1, 0)
    for m in MS:
        if lv <= m: return (m - prev[0]) / (TARGET[m] - prev[1])
        prev = (m, TARGET[m])
    return 1.67

# günlük tavan önerisi: hedef çizginin %15 üstü (yoğun oyuncu en çok ~%15 önde), V26 gibi gün 1 = Sv20 tabanı
TGT = np.interp(np.arange(0, 400), [0] + [TARGET[m] for m in MS], [1] + MS)
def cap_new(day): return int(min(500, max(20, math.floor(TGT[min(day, 399)] * 1.15))))

# ALT3: need = D / hedef hız (tam sayı, en az 95·Sv)
alt3 = [0] + [max(95 * l, int(round(D[l] / rate(l)))) for l in range(1, 500)] + [0]
# 200 sonrası ihtiyaç/kapasite oranı azalmasın (02 §C: monoton yükselmeli): oranın koşan en büyüğü uygulanır.
_r = 0.0
for l in range(201, 500):
    _r = max(_r, alt3[l] / D[l]); alt3[l] = int(round(_r * D[l]))
# Seviye başına ihtiyaç hiçbir yerde azalmasın (Sv300+ XP Zindanı yenilgisi D'yi düşürür; bkz. RAPOR §E05).
for l in range(2, 500): alt3[l] = max(alt3[l], alt3[l - 1])
# ALT2: 50'lik bant çarpanı (bant ortasında ALT3 ile aynı oran), 200 sonrası art arda en az %15
bands = []
for b in range(10):
    lo, hi = 50 * b + 1, 50 * b + 50; mid = (lo + hi) // 2
    m = (D[mid] / rate(mid)) / (95 * mid)
    if b >= 4 and bands: m = max(m, bands[-1] * 1.15)
    bands.append(max(1.0, m))
alt2 = [0] + [int(round(95 * l * bands[min(9, (l - 1) // 50)])) for l in range(1, 500)] + [0]
# ALT1: m = a (Sv≤200), a·(Sv/200)^k (Sv>200); a ve k ikiye bölmeyle (DUZENLI P50: Sv200 → 51. gün, Sv500 → 191. gün)
def alt1_need(a, k): return [0] + [int(round(95 * l * (a if l <= 200 else a * (l / 200) ** k))) for l in range(1, 500)] + [0]
def p50_day(need, level, n=200):
    # Kalibrasyon gevşek V26 tavanıyla: hedefi tavan değil XP eğrisi tutturmalı (02 §C).
    return pq(reach(simulate('DUZENLI', Curve('t', need, sim.cap_v26), n=n, days=320), level), 50) or 10 ** 6
lo, hi = 0.5, 8.0
for _ in range(14):
    a = (lo + hi) / 2
    if p50_day(alt1_need(a, 0), 200) < 51: lo = a
    else: hi = a
a1 = (lo + hi) / 2; lo, hi = 0.0, 4.0
for _ in range(14):
    k = (lo + hi) / 2
    if p50_day(alt1_need(a1, k), 500) < 191: lo = k
    else: hi = k
k1 = (lo + hi) / 2
alt1 = alt1_need(a1, k1)
R['alt1_param'] = dict(a=round(a1, 3), k=round(k1, 3)); R['alt2_bant'] = [round(b, 3) for b in bands]

CURVES = {'ALT1_parcali_guc': alt1, 'ALT2_bant_tablosu': alt2, 'ALT3_net_gunluk': alt3}
R['egriler'] = {}
for name, need in CURVES.items():
    prof = {}
    for p in PROFILES:
        Hl = simulate(p, Curve(name, need, sim.cap_v26), n=1000, days=330)      # yalnız eğri (V26 tavanı)
        H = simulate(p, Curve(name, need, cap_new), n=1000, days=330)           # eğri + önerilen tavan
        prof[p] = dict(ms_yalniz_egri=milestones(Hl), ms=milestones(H), peri=peri_days(H),
                       capped_gun_orani=round(float(H['capped'].mean()), 3))
    ratio = [round(float(np.mean(np.array(need[l:l + 50]) / D[l:l + 50])), 3) for l in range(201, 500, 50)]
    mono_need = all(need[l] >= need[l - 1] for l in range(2, 500))
    R['egriler'][name] = dict(profiller=prof, toplam_xp=int(sum(need)), ihtiyac_kapasite_orani_200sonrasi=ratio,
                              monoton_oran=all(ratio[i] <= ratio[i + 1] for i in range(len(ratio) - 1)), monoton_ihtiyac=mono_need,
                              ornek={l: int(need[l]) for l in (1, 50, 100, 200, 201, 300, 400, 499)})
pd = R['egriler']['ALT3_net_gunluk']['profiller']['DUZENLI']['peri']['p50']
R['peri_oneri'] = dict(mevcut_p50_gun=pd, carpan_60_gun=round(60 / pd, 2) if pd else None, carpan_90_gun=round(90 / pd, 2) if pd else None,
                       not_='Peri ihtiyacı tavansız ve ödüller Sv500 tabanında; gün sayısı ihtiyaçla yaklaşık doğrusal. Kullanıcı hedefi verilmedi.')
R['tavan_onerisi'] = {d: cap_new(d) for d in (1, 7, 21, 51, 86, 131, 165, 191)}

# ------------------------------------------------------------------ 3) altın: gün başı gelir P25/P50/P90 (Sv bandı), B1 ücret adayı
best = 'ALT3_net_gunluk'; c = Curve(best, CURVES[best], cap_new)
bands_lv = [(1, 50), (51, 150), (151, 200), (201, 300), (301, 400), (401, 500)]
G = {}
for p in ('P30', 'DUZENLI', 'P60', 'YOGUN'):
    H = simulate(p, c, n=1000, days=330); G[p] = {}
    for lo_, hi_ in bands_lv:
        m = (H['lv'] >= lo_) & (H['lv'] <= hi_) & (H['inc'] > 0)
        v = (H['inc'] - H['seal'])[m]
        if len(v): G[p][f'{lo_}-{hi_}'] = dict(p25=int(np.percentile(v, 25)), p50=int(np.percentile(v, 50)), p90=int(np.percentile(v, 90)))
R['altin_gunluk_net'] = G
# ücret adayı: DUZENLI P50 günlük net × %5 ve %10, 50'ye yuvarlı; P25 (P30 profili P25) en az 3 girişi gelirin ≤%30'u ile karşılasın
fees = {}
for lo_, hi_ in bands_lv:
    k = f'{lo_}-{hi_}'
    if k not in G['DUZENLI']: continue
    p50 = G['DUZENLI'][k]['p50']; p25 = G['P30'].get(k, G['DUZENLI'][k])['p25']
    f5, f10 = 50 * round(p50 * 0.05 / 50), 50 * round(p50 * 0.10 / 50)
    fees[k] = dict(p50_net=p50, p25_net=p25, aday_5=f5, aday_10=f10,
                   p25_3_giris_payi_5=round(3 * f5 / p25, 3) if p25 > 0 else None,
                   p25_3_giris_payi_10=round(3 * f10 / p25, 3) if p25 > 0 else None)
R['b1_ucret_adayi_bant'] = fees
# sunucu bölgeleri (km_boss_region): 1 ücretsiz (kullanıcı kuralı); 2..6 bölgenin seviye bandı; 7 Peri = 401-500 bandı.
# Öneri: %5 adayı (P25 oyuncu 3 girişi gelirinin ≤ ~%30'u ile öder; kalan yükseltmeye).
REG = {1: None, 2: '51-150', 3: '151-200', 4: '201-300', 5: '301-400', 6: '401-500', 7: '401-500'}
R['b1_ucret_onerisi_bolge'] = {r: (0 if b is None else fees.get(b, {}).get('aday_5')) for r, b in REG.items()}

R['zindan_modu'] = MODE
json.dump(R, open(os.path.join(HERE, f'sonuc_{MODE}.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False)[:4000])
