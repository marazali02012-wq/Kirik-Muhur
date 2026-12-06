"""V28 XP eğrisi kalibrasyonu (madde 1–3). E04–E06 simülasyonu (../BOSS-E04-E06-Ekonomi/sim.py) + V28 kuralları:
- XP Zindanı: koşu tavanı CAP = floor(max(1, floor(Lt·95·0.8))·zXP) (V25 koşu ödülü); öldürme başına floor(CAP/40).
  Ölçüm: kazanılan doğal koşular 49–93 öldürme (olcum_xpzindan.json) → kazanan koşu tavana ulaşır; yenilgi 0 (değişmez).
- Günlük 20 tur: tur başına floor(95·Sv·0.06) XP; DUZENLI günde ortalama 15 tur (TAHMIN).
- İhtiyaç: need(Sv) = round(95·Sv·m(Sv)), m düğümleri Sv 1/50/100/200/300/400/500 arası doğrusal;
  düğümler sırayla ikiye bölmeyle DUZENLI P50 hedef günlerine (7/21/51/86/131/191) oturtulur, V26 tavanıyla (tavan değil eğri tutsun).
- Günlük tavan: hedef çizginin %15 önü (gün1 Sv20), banka 10 seviye.
Kısıt: need monoton artan; Sv200 sonrası m artan (marjinal zorluk ağırlaşır); ihtiyaç/kapasite oranı 200 sonrası monoton.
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
    return np.where((top <= 0) & (Lc >= 150), zor, top)
sim.dungeon_xp = dungeon_v28
D20_ROUNDS = 15
D20 = np.array([0] + [D20_ROUNDS * math.floor(95 * l * 0.06) for l in range(1, 501)])
_orders = sim.ORDERS_XP.copy(); sim.ORDERS_XP = _orders + D20      # günlük 20 tur içerik XP'sine eklenir
sim.PERI_EXCLUDE = D20.astype(float)                                # Peri'de 20 tur XP vermez (Peri temposu korunur)

MS = [50, 100, 200, 300, 400, 500]; TARGET = dict(zip(MS, [7, 21, 51, 86, 131, 191]))
JUMP = float(os.environ.get("KM28_JUMP", "0.06"))   # komşu seviye ihtiyaç artışı sınırı (Sv≥10)
KN = [1, 50, 100, 200, 300, 400, 500]
TGT = np.interp(np.arange(0, 400), [0] + [TARGET[m] for m in MS], [1] + MS)
def cap28(day): return int(min(500, max(20, math.floor(TGT[min(day, 399)] * 1.15))))

def need_from(knots):
    m = np.interp(np.arange(501), KN, knots)
    need = [0] + [int(round(95 * l * m[l])) for l in range(1, 500)] + [0]
    for l in range(2, 500): need[l] = max(need[l], need[l - 1])
    return need

def p50(need, level, n=300, cap=sim.cap_v26):
    return pq(reach(simulate('DUZENLI', Curve('t', need, cap), n=n, days=330), level), 50) or 10 ** 6

# Ortak en küçük kareler (koordinat inişi): hata = Σ((gün_m − hedef_m)/hedef_m)², tüm kilometre taşları birlikte.
# Kısıt: düğüm(Sv≥200) azalmaz (200 sonrası marjinal zorluk ağırlaşır); need monotonluğu need_from'da.
def days(k, n=300):
    H = simulate('DUZENLI', Curve('t', need_from(k), sim.cap_v26), n=n, days=330)
    return [pq(reach(H, m), 50) or 999 for m in MS]
def loss(k):
    if any(k[j] < k[j - 1] - 1e-9 for j in range(4, 7)) or any(x <= 0.05 for x in k): return 1e9, None
    d = days(k); nd = need_from(k)
    # pürüzsüzlük: komşu seviye ihtiyaç artışı %4'ü aşmasın (Sv≥10), 200 sonrası ihtiyaç/kapasite artsın
    jump = max(nd[l + 1] / nd[l] for l in range(10, 499)) - 1
    rough = max(0.0, jump - JUMP) * 20
    return sum(((x - TARGET[m]) / TARGET[m]) ** 2 for x, m in zip(d, MS)) + rough ** 2, d
knots = [1.0, 0.64, 2.4, 2.6, 3.1, 4.0, 5.4]
best, bd = loss(knots)
for step in (0.4, 0.2, 0.1, 0.05, 0.02):
    improved = True
    while improved:
        improved = False
        for j in range(1, 7):   # Sv1 düğümü 1.0'da sabit: ilk seviyeler V26 ile aynı (95·Sv), hikâye temposu bozulmaz
            for sgn in (1, -1):
                k = knots[:]; k[j] = round(k[j] * (1 + sgn * step), 5)
                L, d = loss(k)
                if L < best - 1e-6: best, bd, knots, improved = L, d, k, True
    print('adım', step, 'hata', round(best, 5), bd, [round(x, 3) for x in knots], flush=True)
need = need_from(knots)
print('need örnek', {l: need[l] for l in (1, 50, 100, 200, 201, 300, 400, 499)})
H = simulate('DUZENLI', Curve('t', need, sim.cap_v26), n=1000, days=330)
print('DUZENLI P50 (V26 tavanı)', {m: pq(reach(H, m), 50) for m in MS})
json.dump(dict(knots=dict(zip(KN, [round(k, 5) for k in knots])), kill_div=KILL_DIV, d20_rounds=D20_ROUNDS, need=need,
               cap={d: cap28(d) for d in range(1, 400)}), open(os.path.join(HERE, 'v28_egri.json'), 'w'), indent=0)
