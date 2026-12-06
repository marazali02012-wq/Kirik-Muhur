"""E04/E05/E06: olay tabanlı gün simülasyonu (Kırık Mühür V26 kuralları + boss sunucu kuralları).

Girdiler (hepsi ölçüm ya da oyunun/sunucunun kendi formülü; tahmin olanlar TAHMIN diye işaretli):
- olcum_av.json        : gerçek V26 otomatik av, seviye başına dakikadaki öldürme/altın/ruh tozu.
- olcum_xpzindan.json  : gerçek V26 XP Zindanı doğal savaş, koşu başına öldürme (low / v14 ekipman).
- V26 formülleri       : seviye ihtiyacı 95·Sv; av bütçesi 0.75·L; av emri 0.10/0.15/0.20·L (+cr.xp·n) ve cr.coin·n·2 altın;
                         arena 3×floor(floor(Lt·95·0.45)·zXP); zindan öldürme başına floor(Lt·95·8·zXP/90);
                         çevrimdışı floor(L/800)/dk, en çok 1200 dk; günlük tavan 10+10·gün, banka 10 seviye;
                         Sınav Mührü Sv×40 ve Sv×80 altın (günde en çok 2); tekrar görevleri 3/gün ~97 altın, ~130 XP;
                         etkinlik ödülleri 250/gün + haftalık 480; Hazine Mahzeni 2×(150+8·Sv); Demir Mahzen 2×240;
                         eşya yükseltme 20·(e+1)·kademe altın + (1+e) ruh tozu.
- Boss sunucusu (0004) : B1 garanti altın = boss Sv × 1.0, B2 × 0.5, B3 × 2.0; B3 2/gün; B2 VIP'e göre 2/3/4.
L = Sv·95. Lt = zorluğa göre kırpılmış Sv (km1106Tier).
usage: python3 sim.py <outdir>
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
AV = json.load(open(os.path.join(HERE, 'olcum_av.json')))['rows']
XPD = json.load(open(os.path.join(HERE, 'olcum_xpzindan.json')))

# ------------------------------------------------------------------ ölçümlerden enterpolasyon
def interp(points, x):
    xs, ys = zip(*sorted(points))
    return float(np.interp(x, xs, ys))

FOREST = [(r['lv'], r['killsPerMin']) for r in AV if r['zone'] == 'forest']
COIN_PER_KILL = sum(r['coins'] for r in AV if r['kills']) / max(1, sum(r['kills'] for r in AV if r['kills']))
DUST_PER_KILL = sum(r['mat'] for r in AV if r['kills']) / max(1, sum(r['kills'] for r in AV if r['kills']))
XP_PER_KILL = 19.0   # cr.xp ortalaması (gölge 15, diken 20, nöbetçi 24, kıvılcım 22); av bütçesiyle kırpılır
DK = {g: [(r['level'], r['kills']) for r in XPD if r['gear'] == g and r.get('status') == 'won'] for g in ('low', 'v14')}

DIFF = [dict(lv=4, xp=1.0), dict(lv=30, xp=1.25), dict(lv=80, xp=1.5), dict(lv=150, xp=1.8)]
def tier_lv(lv, i): return min(lv, DIFF[i + 1]['lv']) if i + 1 < len(DIFF) else lv
def best_diff(lv): return max(i for i, d in enumerate(DIFF) if lv >= d['lv'])
def arena_xp(lv):
    i = best_diff(lv); return math.floor(max(1, math.floor(tier_lv(lv, i) * 95 * 0.45)) * DIFF[i]['xp'])
def dungeon_perkill(lv):
    i = best_diff(lv); return max(1, math.floor(tier_lv(lv, i) * 95 * 8 * round(DIFF[i]['xp'] * 100) / 9000))
def dungeon_kills(lv, gear):
    pts = DK[gear] or DK['low']
    return interp(pts, lv) if pts else 0.0

# ------------------------------------------------------------------ XP eğrisi seçenekleri: need(lv) tam sayı tablosu
MILESTONES = [(50, 7), (100, 21), (200, 51), (300, 86), (400, 131), (500, 191)]

def need_v26(lv): return 95 * lv

def make_alt1(a, k):
    """ALT1 parçalı güç eğrisi: m = a (Sv<=200), a·(Sv/200)^k (Sv>200)."""
    return [0] + [int(round(95 * lv * (a if lv <= 200 else a * (lv / 200) ** k))) for lv in range(1, 500)]

def make_alt2(bands):
    """ALT2 bant tablosu: 50'lik bant başına sabit çarpan (10 değer)."""
    return [0] + [int(round(95 * lv * bands[min(9, (lv - 1) // 50)])) for lv in range(1, 500)]

def make_alt3(daily_xp_at, rate_at):
    """ALT3 net günlük kazanç modeli: need = günlük net XP(Sv) / hedef seviye/gün(Sv)."""
    return [0] + [max(95 * lv, int(round(daily_xp_at(lv) / rate_at(lv)))) for lv in range(1, 500)]

def target_rate(lv):
    prev = (1, 0)
    for L, d in MILESTONES:
        if lv <= L: return (L - prev[0]) / (d - prev[1])
        prev = (L, d)
    return 1.67

# ------------------------------------------------------------------ profiller
PROFILES = {
    'P30':      dict(minutes=(30, 30), days=7, vip=0, seals=0, gear='low'),
    'P60':      dict(minutes=(60, 60), days=7, vip=0, seals=0, gear='low'),
    'DUZENLI':  dict(minutes=(30, 60), days=7, vip=0, seals=0, gear='low'),   # hedef profil: 30–60 dk, ücretsiz
    'YOGUN':    dict(minutes=(120, 180), days=7, vip=0, seals=2, gear='v14'),
    'DUZENSIZ': dict(minutes=(30, 60), days=3, vip=0, seals=0, gear='low'),
    'VIP4':     dict(minutes=(30, 60), days=7, vip=4, seals=0, gear='low'),
    'VIP6':     dict(minutes=(30, 60), days=7, vip=6, seals=0, gear='low'),
}
B2_RIGHTS = [2, 2, 2, 2, 3, 3, 4, 4]

def cap_v26(day): return min(500, 10 + 10 * max(1, day))

def simulate(profile, need, cap_fn, n=1000, days=210, seed=20261206, fee_fn=None, b1_entries=0):
    """Gün gün: XP (tavan+banka) ve altın. Dönen: seviye[n, days], altın gelir/gider günlükleri."""
    P = PROFILES[profile]; rng = np.random.default_rng(seed)
    eff = rng.lognormal(0, 0.2, n)                  # TAHMIN: oyuncu verimi (ekipman/rota farkı) ±%20
    lvl = np.ones(n, int); xp = np.zeros(n, np.int64); bank = np.zeros(n, np.int64)
    gold = np.full(n, 45, np.int64); off = np.zeros(n)
    LV = np.zeros((n, days), int); INC = np.zeros((n, days)); NETB = np.zeros((n, days))
    bank_max = lambda L: sum(need[l] for l in range(L, min(500, L + 10)))
    for d in range(days):
        day = d + 1
        active = (rng.random(n) < P['days'] / 7.0) if P['days'] < 7 else np.ones(n, bool)
        mins = rng.uniform(*P['minutes'], n)
        for i in range(n):
            L = int(lvl[i]); cap = cap_fn(day)
            # banka gün dönümünde seviyeye çevrilir (km1106Apply)
            add = 0; inc = 0.0
            off[i] = min(1200.0, off[i] + (24 * 60 - (mins[i] if active[i] else 0)))
            if active[i]:
                base = L * 95
                kills = interp(FOREST, L) * eff[i] * mins[i] * 0.5   # TAHMIN: sürenin yarısı sahada av, kalanı içerik
                add += min(int(kills * XP_PER_KILL), int(max(95, base * 0.75)))
                add += sum(math.floor(base * (0.10 + 0.05 * k)) + 20 * c for k, c in enumerate((6, 8, 10)))  # av emirleri
                add += 3 * 130                                                                              # tekrar görevleri
                add += 3 * arena_xp(L)
                runs = 2 + (P['seals'] if gold[i] >= L * 40 + L * 80 else 0)
                add += int(runs * dungeon_kills(L, P['gear']) * eff[i] * dungeon_perkill(L))
                if L >= 10: add += int(off[i] * max(1, math.floor(base / 800))); off[i] = 0
                # altın (net gelir)
                inc += 760 + COIN_PER_KILL * kills + 24 * 2 * 7.5                         # sabit + öldürme + av emri
                if L >= 25: inc += 2 * (150 + 8 * L)                                        # Hazine Mahzeni
                if L >= 60: inc += 2 * 240                                                  # Demir Mahzen
                inc += 2 * min(150, L) * 2.0                                                # B3 garanti altın
                inc += B2_RIGHTS[P['vip']] * min(150, L) * 0.5                              # B2 garanti altın
                spent = (P['seals'] and gold[i] >= L * 120) and L * 120 or 0
                fee = 0
                if fee_fn and b1_entries: fee = b1_entries * fee_fn(L, P['vip'])
                inc_net = inc - spent - fee
                gold[i] += int(inc_net); INC[i, d] = inc; NETB[i, d] = inc - spent
            # XP uygulama: tavan ve banka (km1106Apply mantığı, yeni need tablosuyla)
            x = xp[i] + add + bank[i]; bank[i] = 0
            while L < 500 and L < cap and x >= need[L]: x -= need[L]; L += 1
            if L == 500: x = 0
            elif x >= need[L]:
                bank[i] = min(x - (need[L] - 1), bank_max(L)); x = need[L] - 1
            lvl[i] = L; xp[i] = x; LV[i, d] = L
    return LV, INC, NETB

def day_reach(LV, level):
    hit = LV >= level; first = np.where(hit.any(1), hit.argmax(1) + 1, 10 ** 6)
    return first

def pct(a, q):
    a = a[a < 10 ** 6]
    return None if len(a) == 0 else float(np.percentile(a, q))

if __name__ == '__main__':
    print('coin/kill', round(COIN_PER_KILL, 2), 'dust/kill', round(DUST_PER_KILL, 2))
    print('forest kpm', FOREST); print('dungeon kills', DK)
