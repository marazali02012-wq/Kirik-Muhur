"""V28 XP eğrisi kalibrasyonu (madde 1–3). E04–E06 simülasyonu (../BOSS-E04-E06-Ekonomi/sim.py) + V28 kuralları:
- XP Zindanı: koşu tavanı CAP = floor(max(1, floor(Lt·95·0.8))·zXP) (V25 koşu ödülü); öldürme başına floor(CAP/40).
  Ölçüm: kazanılan doğal koşular 49–93 öldürme (olcum_xpzindan.json) → kazanan koşu tavana ulaşır; yenilgi 0 (değişmez).
- Günlük 20 tur: tur başına floor(95·Sv·0.06) XP; DUZENLI günde ortalama 15 tur (TAHMIN).
- İhtiyaç: need(Sv) = round(e(Sv)·K(Sv)). K = günlük XP kapasitesi (artan, yumuşatılmış); e = efor, düğümleri
  Sv 1/50/100/200/300/400/500 arası doğrusal ve azalmayan. DUZENLI P50 hedef günlerine (7/21/51/86/131/191)
  ortak en küçük karelerle oturtulur, V26 tavanıyla (tavan değil eğri tutsun).
  (İlk sürüm 95·Sv·m(Sv) idi; efor Sv150–200 ve Sv275–325'te düşüyordu → kök neden: eforda kısıt yoktu.)
- Günlük tavan: hedef çizginin %15 önü (gün1 Sv20), banka 10 seviye.
Kısıt: need kesin artan; efor (ihtiyaç/kapasite) tüm seviyelerde azalmaz.
usage: python3 calib.py → v28_egri.json (+ ekrana özet). Tohum 20261206."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'BOSS-E04-E06-Ekonomi'))
import sim
from sim import Curve, simulate, reach, pq

KILL_DIV = 40
PERKILL28 = np.array([0 if l < 4 else max(1, int(sim.RUNCAP[l]) // KILL_DIV) for l in range(501)])
# Zorluk seçimi: oyuncu kazanamadığı en üst zorluk yerine kazanabildiği zorluğa iner (TAHMIN: Kâbus ölçümde
# kaybedilen Sv≥300'de Zor seçilir; Zor'da düşman Lt = min(Sv,150) olduğundan ölçülen Sv150 Zor/Kâbus zaferi (49 öldürme) alınır).
ZOR_CAP = math.floor(math.floor(150 * 95 * 0.8) * 1.5)
def dungeon_v28(Lc, kills):
    top = np.minimum(np.floor(kills) * PERKILL28[Lc], sim.RUNCAP[Lc])
    zor = np.minimum(np.floor(np.maximum(kills, 49.0)) * (ZOR_CAP // KILL_DIV), ZOR_CAP)
    # Sv≥150: oyuncu daha çok ödeyen zorluğu seçer (kaybedilen üst zorlukta 0; az öldürmeli üst zorluk < Zor tavanı olabilir).
    # İlk sürüm yalnız top<=0'da düşüyordu → Sv296'da yapay %18 ihtiyaç sıçraması (kök neden).
    return np.where(Lc >= 150, np.maximum(top, zor), top)
sim.dungeon_xp = dungeon_v28
D20_ROUNDS = 15
D20 = np.array([0] + [D20_ROUNDS * math.floor(95 * l * 0.06) for l in range(1, 501)])
_orders = sim.ORDERS_XP.copy(); sim.ORDERS_XP = _orders + D20      # günlük 20 tur içerik XP'sine eklenir
sim.PERI_EXCLUDE = D20.astype(float)                                # Peri'de 20 tur XP vermez (Peri temposu korunur)

MS = [50, 100, 200, 300, 400, 500]
JUMP = float(os.environ.get("KM28_JUMP", "0.15"))   # komşu seviye ihtiyaç artışı sınırı (Sv≥10)
KN = [1, 50, 100, 200, 300, 400, 500]
# Günlük tavan: son eğride DÜZENLİ P50 seviye yolunun %15 önü (gün1 en az Sv20), artan; v28_egri.json 'cap'.
def cap_from(H):
    med = np.median(H['lv'], axis=0)
    c = [int(min(500, max(20, math.floor(med[min(d - 1, med.size - 1)] * 1.15)))) for d in range(1, 400)]
    return list(np.maximum.accumulate(c).astype(int))

# Kapasite: 45 dk DÜZENLİ oyuncunun günlük XP kapasitesi (degerlendir.daily_cap ile aynı model), artan (yürüyen en büyük).
# Yumuşatma yok (_W = 1): zorluk basamağında (Sv30/80/150) kapasite sıçrar; ihtiyaç da sıçramazsa efor düşer (ilk denemede Sv151–175).
def _daily_cap(lv, minutes=45, gear='v14'):
    L = min(lv, 500); base = L * 95; field = max(0, minutes - sim.OVERHEAD_MIN)
    hunt = min(sim.KPM[L] * field * sim.XP_KILL, max(95, base * 0.75))
    dung = 2 * float(sim.dungeon_xp(np.array([L]), np.array([sim.DKILLS[gear][L]]))[0])
    offl = min((1440 - minutes), 1200) * max(1, math.floor(base / 800)) if lv >= 10 else 0
    return hunt + sim.ORDERS_XP[L] + 390 + 3 * sim.ARENA[L] + dung + offl
_D = np.maximum.accumulate(np.array([_daily_cap(l) for l in range(1, 500)]))
_W = 1; _P = np.concatenate([np.full(_W // 2, _D[0]), _D, np.full(_W // 2, _D[-1])])
DCAP = np.concatenate([[0.0], np.convolve(_P, np.ones(_W) / _W, mode='valid'), [0.0]])   # DCAP[1..499], artan
# İhtiyaç = efor(Sv) · kapasite(Sv). Efor düğümleri azalmaz → seviye yükseldikçe ilerleme gereksinimi düşmez (madde 2).
# Sv1 düğümü need[1] = 95 olacak şekilde sabit (hikâye başlangıcı V26 ile aynı).
def need_from(knots):
    e = np.interp(np.arange(501), KN, knots)
    need = [0] + [int(round(e[l] * DCAP[l])) for l in range(1, 500)] + [0]
    for l in range(2, 500): need[l] = max(need[l], need[l - 1] + 1)
    return need

def p50(need, level, n=300, cap=sim.cap_v26):
    return pq(reach(simulate('DUZENLI', Curve('t', need, cap), n=n, days=330), level), 50) or 10 ** 6

# Ortak en küçük kareler (koordinat inişi). Serbest: e50, e100, e200 ve g (Sv200 sonrası 100 seviyede efor çarpanı):
# e300 = e200·g, e400 = e200·g², e500 = e200·g³ → 200 sonrası kademeli (geometrik) ağırlaşma; g ≥ 1.
# Hedefler: Sv500 191 gün (madde 1: 180–210; ağırlık 20, alt sınıra yaslanmasın), Sv200 50 gün (ilk 200 akıcı), Sv100 20 gün, Sv50 7 gün.
FIT = {50: (7, 1.0), 100: (20, 1.0), 200: (50, 1.0), 500: (191, 20.0)}
def knots_of(p):
    e50, e100, e200, g = p
    return [E1, e50, e100, e200, e200 * g, e200 * g * g, e200 * g ** 3]
def days(k, n=300):
    H = simulate('DUZENLI', Curve('t', need_from(k), sim.cap_v26), n=n, days=330)
    return {m: (pq(reach(H, m), 50) or 999) for m in MS}
def loss(p):
    k = knots_of(p)
    if any(k[j] < k[j - 1] - 1e-12 for j in range(1, 7)) or p[3] < 1: return 1e9, None
    d = days(k); nd = need_from(k)
    jump = max(nd[l + 1] / nd[l] for l in range(10, 499)) - 1
    rough = max(0.0, jump - JUMP) * 20
    return sum(w * ((d[m] - t) / t) ** 2 for m, (t, w) in FIT.items()) + rough ** 2, d
E1 = 95 / DCAP[1]
par = [0.08, 0.3, 0.33, 1.2]
best, bd = loss(par)
for step in (0.3, 0.15, 0.08, 0.04, 0.02, 0.01):
    improved = True
    while improved:
        improved = False
        for j in range(4):
            for sgn in (1, -1):
                p = par[:]; p[j] = round(p[j] * (1 + sgn * step), 6)
                L, d = loss(p)
                if L < best - 1e-7: best, bd, par, improved = L, d, p, True
    print('adım', step, 'hata', round(best, 5), bd, [round(x, 4) for x in par], flush=True)
knots = knots_of(par)
need = need_from(knots)
print('need örnek', {l: need[l] for l in (1, 50, 100, 200, 201, 300, 400, 499)})
H = simulate('DUZENLI', Curve('t', need, sim.cap_v26), n=1000, days=330)
print('DUZENLI P50 (V26 tavanı)', {m: pq(reach(H, m), 50) for m in MS})
CAPT = cap_from(H); print('tavan', {d: CAPT[d - 1] for d in (1, 7, 30, 60, 120, 180, 220)})
json.dump(dict(knots=dict(zip(KN, [round(k, 6) for k in knots])), model='efor*kapasite', kill_div=KILL_DIV, d20_rounds=D20_ROUNDS, need=need,
               cap={d: int(CAPT[d - 1]) for d in range(1, 400)}), open(os.path.join(HERE, 'v28_egri.json'), 'w'), indent=0)
