"""E04/E05/E06: olay tabanlı gün simülasyonu (Kırık Mühür V26 kuralları + boss sunucusu 0004).

Kaynaklar. Ölçüm ya da oyunun/sunucunun kendi formülü; tahmin olanlar TAHMIN diye işaretli:
- olcum_av.json        : gerçek V26 otomatik av (seviye başına dakikada öldürme, altın, ruh tozu).
- olcum_xpzindan.json  : gerçek V26 XP Zindanı doğal savaş (koşu başına öldürme; low / v14 ekipman).
- V26 formülleri       : ihtiyaç 95·Sv; av bütçesi 0.75·L (km3132Ledger); av emri 0.10/0.15/0.20·L + cr.xp·n, altın cr.coin·n·2;
                         arena 3×floor(floor(Lt·95·0.45)·zXP); zindan öldürme başına floor(Lt·95·8·zXP/90);
                         çevrimdışı max(1,floor(L/800))/dk, birikim en çok 1200 dk; günlük tavan 10+10·gün, banka 10 seviye;
                         Sınav Mührü Sv·40 ve Sv·80 altın; tekrar görevleri 3/gün (~97 altın, ~130 XP);
                         etkinlik 250/gün + görev 150/gün + haftalık 480; Hazine Mahzeni 2×(150+8·Sv) (Sv25+);
                         Demir Mahzen 2×240 (Sv60+ TAHMIN güç kapısı); Peri ihtiyacı 47500+950·(p−1), tavansız, av XP'si yok.
- Boss sunucusu        : garanti altın B1 1.0×bossSv, B2 0.5×, B3 2.0×; B3 2/gün; B2 VIP'e göre 2/3/4; bosslar Sv≤150.
L = 95·Sv, Lt = zorluğa göre kırpılmış Sv (km1106Tier).
usage: python3 sim.py [outdir]
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
AV = json.load(open(os.path.join(HERE, 'olcum_av.json')))['rows']
XPD = json.load(open(os.path.join(HERE, 'olcum_xpzindan.json')))
LV = np.arange(501)

# ------------------------------------------------------------------ ölçüm tabloları (Sv 0..500)
def table(points):
    xs, ys = zip(*sorted(points)); return np.interp(LV, xs, ys)
KPM = table([(r['lv'], r['killsPerMin']) for r in AV if r['zone'] == 'forest'])          # muhafazakâr: orman
COIN_KILL = sum(r['coins'] for r in AV) / sum(r['kills'] for r in AV)
DUST_KILL = sum(r['mat'] for r in AV) / sum(r['kills'] for r in AV)
XP_KILL = sum(r['xp'] for r in AV) / sum(r['kills'] for r in AV)
def dk_table(g):
    # Yenilgi (ölüm) 0 XP verir: kaybedilen ölçüm 0 öldürme sayılır.
    pts = [(r['level'], r['kills'] if r.get('status') == 'won' else 0) for r in XPD if r['gear'] == g and r.get('entered')]
    return table(pts) if pts else None
DKILLS = {g: dk_table(g) for g in ('low', 'v14')}
if DKILLS['v14'] is None: DKILLS['v14'] = DKILLS['low']

DIFF = [(4, 1.0), (30, 1.25), (80, 1.5), (150, 1.8)]
def best_i(lv): return max([0] + [i for i, d in enumerate(DIFF) if lv >= d[0]])
def tier_lv(lv, i): return min(lv, DIFF[i + 1][0]) if i + 1 < len(DIFF) else lv
ARENA = np.array([0] + [0 if l < 2 else math.floor(max(1, math.floor(tier_lv(l, best_i(l)) * 95 * 0.45)) * DIFF[best_i(l)][1]) for l in range(1, 501)])
PERKILL = np.array([0] + [0 if l < 4 else max(1, math.floor(tier_lv(l, best_i(l)) * 95 * 8 * round(DIFF[best_i(l)][1] * 100) / 9000)) for l in range(1, 501)])
ORDERS_XP = np.array([sum(math.floor(l * 95 * (0.10 + 0.05 * k)) + 19 * c for k, c in enumerate((6, 8, 10))) for l in range(501)])
# Zindan kaynak modu: 'v26' = öldürme başına ödeme (ölçülen öldürme × PERKILL);
# 'v25cap' = koşu başına en çok V25 ödülü floor(Lt·95·0.8)·zXP (kaynak dengesi önerisi; oyunda henüz yok).
DUNGEON_MODE = 'v26'
RUNCAP = np.array([0] + [0 if l < 4 else math.floor(max(1, math.floor(tier_lv(l, best_i(l)) * 95 * 0.8)) * DIFF[best_i(l)][1]) for l in range(1, 501)])
def dungeon_xp(Lc, kills):
    x = kills * PERKILL[Lc]
    return np.minimum(x, RUNCAP[Lc]) if DUNGEON_MODE == 'v25cap' else x
# Sınav Mührü altın fiyatı: k. alım (k=1,2). V26: 40·k·Sv. V28 bunu değiştirebilir.
SEAL_PRICE = lambda k, L: 40 * k * L
# Peri'de sayılmayan içerik XP'si (V28: günlük 20 tur Peri'de XP değil altın/malzeme verir).
PERI_EXCLUDE = np.zeros(501)
PERI_NEED = np.array([0] + [47500 + 950 * (p - 1) for p in range(1, 100)] + [0])

# ------------------------------------------------------------------ profiller
PROFILES = {
    'P30':      dict(minutes=(30, 30), days=7, vip=0, seals=0, gear='v14'),
    'P60':      dict(minutes=(60, 60), days=7, vip=0, seals=0, gear='v14'),
    'DUZENLI':  dict(minutes=(30, 60), days=7, vip=0, seals=0, gear='v14'),   # hedef: düzenli ücretsiz, 30–60 dk, orta ekipman
    'YOGUN':    dict(minutes=(120, 180), days=7, vip=0, seals=2, gear='v14'),
    'DUZENSIZ': dict(minutes=(30, 60), days=3, vip=0, seals=0, gear='v14'),
    'VIP4':     dict(minutes=(30, 60), days=7, vip=4, seals=0, gear='v14'),
    'VIP6':     dict(minutes=(30, 60), days=7, vip=6, seals=0, gear='v14'),
    'DUZENLI_MUHUR': dict(minutes=(30, 60), days=7, vip=0, seals=1, gear='v14'),   # düzenli + günde 1 altın mühür
    'DUSUK_EKIP': dict(minutes=(30, 60), days=7, vip=0, seals=0, gear='low'),  # duyarlılık: hiç gelişmeyen ekipman
}
B2_RIGHTS = [2, 2, 2, 2, 3, 3, 4, 4]
OVERHEAD_MIN = 18   # TAHMIN: arena 3 + zindan 2×2.5 + mahzen + 3 tekrar görevi + B3 2 koşu ≈ 18 dk; kalan süre sahada av
BOSS_LV = np.array([20, 35, 50, 65, 80, 100, 125, 150])

def boss_gold(L, mul):
    """Oyuncunun girebileceği en yüksek boss seviyesi × çarpan (boss Sv ≤ oyuncu Sv)."""
    ok = BOSS_LV[None, :] <= L[:, None]
    top = np.where(ok.any(1), (BOSS_LV[None, :] * ok).max(1), 0)
    return top * mul

def cap_v26(day): return min(500, 10 + 10 * max(1, day))

class Curve:
    def __init__(self, name, need, cap):
        self.name, self.need = name, np.asarray(need, np.int64)
        self.need[0] = 0; self.need[500] = 0
        self.cum = np.concatenate([[0, 0], np.cumsum(self.need[1:500])])   # cum[L] = Sv1..Sv(L-1) ihtiyaç toplamı; cum[1]=0, cum[500]=toplam
        self.cap = cap
        self.bankmax = np.array([self.need[l:min(500, l + 10)].sum() for l in range(501)])

def simulate(profile, curve, n=1000, days=300, seed=20261206, fee=None, b1_entries=0):
    P = PROFILES[profile]; rng = np.random.default_rng(seed)
    eff = rng.lognormal(0, 0.2, n)                    # TAHMIN: oyuncu verimi (rota, ekipman, hız) ±%20
    lvl = np.ones(n, np.int64); x = np.zeros(n, np.int64); bank = np.zeros(n, np.int64)
    peri = np.zeros(n, np.int64); px = np.zeros(n, np.int64); off = np.zeros(n)
    gold = np.full(n, 45.0)
    H = dict(lv=np.zeros((n, days), np.int16), peri=np.zeros((n, days), np.int16), inc=np.zeros((n, days)), seal=np.zeros((n, days)), fee=np.zeros((n, days)), capped=np.zeros((n, days), bool))
    for d in range(days):
        day = d + 1; cap = curve.cap(day)
        active = rng.random(n) < (P['days'] / 7.0) if P['days'] < 7 else np.ones(n, bool)
        mins = np.where(active, rng.uniform(*P['minutes'], n), 0.0)
        off = np.minimum(1200.0, off + (1440 - mins))
        L = lvl; base = L * 95; Lc = np.minimum(L, 500)
        field = np.maximum(0, mins - OVERHEAD_MIN)
        kills = KPM[Lc] * eff * field
        hunt = np.where(L < 500, np.minimum(kills * XP_KILL, np.maximum(95, base * 0.75)), 0)
        seal_cost = sum(SEAL_PRICE(k, Lc) for k in range(1, P['seals'] + 1)) if P['seals'] else np.zeros(n)
        sealable = (P['seals'] > 0) & (gold >= seal_cost)
        runs = 2 + np.where(sealable, P['seals'], 0)
        dung = runs * dungeon_xp(Lc, DKILLS[P['gear']][Lc] * eff)
        offl = np.where(L >= 10, off * np.maximum(1, np.floor(Lc * 95 / 800)), 0)
        content = ORDERS_XP[Lc] + 3 * 130 + 3 * ARENA[Lc] + dung + offl
        add = np.where(active, np.floor(hunt + content), 0).astype(np.int64)
        off = np.where(active & (L >= 10), 0, off)
        # altın
        inc = (760 + COIN_KILL * kills + 360 + np.where(L >= 25, 2 * (150 + 8 * Lc), 0) + np.where(L >= 60, 480, 0)
               + 2 * boss_gold(Lc, 2.0) + np.array(B2_RIGHTS)[P['vip']] * boss_gold(Lc, 0.5))
        inc = np.where(active, inc, 0)
        seal = np.where(active & sealable, seal_cost, 0)
        f = np.zeros(n) if fee is None else np.where(active, b1_entries * fee(Lc, P['vip']), 0)
        gold = gold + inc - seal - f
        H['inc'][:, d], H['seal'][:, d], H['fee'][:, d] = inc, seal, f
        # Peri (Sv500 sonrası, tavansız; av XP'si yok)
        isP = L >= 500
        if isP.any():
            padd = np.where(isP & active, np.floor(content - PERI_EXCLUDE[Lc]), 0).astype(np.int64)
            px = px + padd; peri = np.where(isP & (peri == 0), 1, peri)
            for _ in range(10):
                need = PERI_NEED[np.clip(peri, 0, 100)]
                up = isP & (peri < 100) & (px >= need) & (need > 0)
                if not up.any(): break
                px = np.where(up, px - need, px); peri = np.where(up, peri + 1, peri)
        # normal seviye: km1106Apply (tavan + 10 seviyelik banka) kümülatif tabloyla
        nP = ~isP
        pos = curve.cum[L] + x + np.where(nP, add + bank, 0)
        newL = np.searchsorted(curve.cum, pos, side='right') - 1
        newL = np.minimum(np.minimum(newL, 500), max(cap, 1))
        newL = np.maximum(newL, L)                        # seviye asla düşmez
        rem = pos - curve.cum[newL]
        atcap = (newL < 500) & (rem >= curve.need[newL])
        nb = np.where(atcap, np.minimum(rem - (curve.need[newL] - 1), curve.bankmax[newL]), 0)
        nx = np.where(newL >= 500, 0, np.where(atcap, curve.need[newL] - 1, rem))
        lvl = np.where(nP, newL, L); x = np.where(nP, nx, x); bank = np.where(nP, nb, 0)
        H['capped'][:, d] = nP & atcap
        H['lv'][:, d] = lvl; H['peri'][:, d] = peri
    return H

def reach(H, level, key='lv'):
    hit = H[key] >= level
    return np.where(hit.any(1), hit.argmax(1) + 1, 10 ** 6)

def pct(a, q):
    a = a[a < 10 ** 6]
    return None if len(a) < 0.5 * len(a) or len(a) == 0 else float(np.percentile(a, q))

def pq(a, q):
    """Yüzdelik; ulaşamayanlar sonsuz sayılır (P90 'ulaşılamadı' olabilir)."""
    v = np.percentile(np.where(a >= 10 ** 6, np.inf, a), q)
    return None if not np.isfinite(v) else int(round(v))
