"""V29 XP dengesi (06.12 düzeltme komutu): günlük XP/seviye tavanı YOK, XP Zindanı koşu tavanı YOK.
Kaynaklar birlikte: açık dünya av (otomatik savaş dahil), ana görev (46, tek sefer), yan görev/av emri, XP Arenası,
XP Zindanı (2 hak, 150 sn — korunur), çevrim dışı gelişim (birikim en çok 1200 dk — V27 kuralı).
Ölçüm: ../BOSS-E04-E06-Ekonomi/olcum_av.json (dakikada öldürme, öldürme başına XP ~17–22, seviyeden bağımsız),
olcum_xpzindan.json (kazanılan koşu öldürmeleri: Normal 63 · Zor 60–93 · Kâbus 69 · Cehennem 49).
XP Zindanı 7× kök neden: V26 öldürme başına = Lt·95·0,8·zXP/9,5 → formül koşu başına ~9,5 öldürme varsayıyor;
ölçülen kazanılan koşu 49–93 öldürme. V29: öldürme başına = Lt·95·0,8·R_z / K_z (K_z = ölçülen tipik zafer öldürmesi),
R_z zorluk koşu çarpanı. Tipik zafer V25 koşu ödülü × R_z öder; daha çok öldüren daha çok alır (tavan yok).
Profiller günde 30 dk / 1 / 2 / 4 / 8 / 24 saat (her gün). 24 saat = sürekli otomatik savaş, çevrim dışı yok.
usage: python3 sim29.py [fit] → v29_egri.json + v29_sonuc.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E4 = os.path.join(HERE, '..', 'BOSS-E04-E06-Ekonomi')
AV = json.load(open(os.path.join(E4, 'olcum_av.json')))['rows']
LV = np.arange(501)
def table(points):
    xs, ys = zip(*sorted(points)); return np.interp(LV, xs, ys)
KPM = table([(r['lv'], r['killsPerMin']) for r in AV if r['zone'] == 'forest'])      # muhafazakâr bölge
XPK = table([(r['lv'], r['xp'] / r['kills']) for r in AV if r['zone'] == 'forest'])  # öldürme başına XP (ölçüm)
DIFF = [(4, 1.0), (30, 1.25), (80, 1.5), (150, 1.8)]                                # oyundaki KM3132_DIFF (lv, xp)
KREF = [63, 76, 69, 49]                                                             # ölçülen tipik zafer öldürmesi
# Kazanılabilir öldürme (v14 ekipman, ölçüm): Normal/Zor/Kâbus kazanılıyor; Cehennem Sv150'de 49, Sv300'de kaybedildi.
def kills_of(lv, i):
    if lv < DIFF[i][0]: return 0.0
    if i < 3: return float(KREF[i])
    return 0.0 if lv >= 300 else 49.0 * (1 - max(0, lv - 150) / 150)               # TAHMIN: Sv150→300 doğrusal düşüş
def tier(lv, i): return min(lv, DIFF[i + 1][0]) if i + 1 < len(DIFF) else lv
def perkill(lv, i, mode):
    t = tier(lv, i)
    if mode == 'v26': return max(1, math.floor(t * 95 * 8 * round(DIFF[i][1] * 100) / 9000))
    return max(1, math.floor(t * 95 * 0.8 * DIFF[i][1] / KREF[i]))                  # V29
def dungeon_run(lv, mode):   # oyuncu en çok XP veren kazanılabilir zorluğu seçer
    return max([0.0] + [kills_of(lv, i) * perkill(lv, i, mode) for i in range(4) if lv >= DIFF[i][0]])
ARENA = [0] + [0 if l < 2 else math.floor(max(1, math.floor(tier(l, max(i for i, d in enumerate(DIFF) if l >= d[0] or i == 0)) * 95 * 0.45))
               * DIFF[max(i for i, d in enumerate(DIFF) if l >= d[0] or i == 0)][1]) for l in range(1, 501)]
ORDERS = [sum(math.floor(l * 95 * (0.10 + 0.05 * k)) + 19 * c for k, c in enumerate((6, 8, 10))) for l in range(501)]
OFF_RATE = [0 if l < 10 else max(1, math.floor(min(500, l) * 95 / 800)) for l in range(501)]   # dk başına (V27)
STORY_XP = 46 * 0  # ana görev XP'si oyunda seviyeyle sabit tablo; ilk günlerde verilir (aşağıda ayrıca)
PERI_NEED = [0] + [47500 + 950 * (p - 1) for p in range(1, 100)] + [0]
PROFILES = {'30dk': 30, '1s': 60, '2s': 120, '4s': 240, '8s': 480, '24s': 1440}
OVERHEAD = 18   # TAHMIN: zindan 2×2,5 + arena + görev/emir ≈ 18 dk; kalanı sahada otomatik av

def daily_parts(lv, minutes, mode='v29', eff=1.0):
    L = min(lv, 500); field = max(0.0, minutes - OVERHEAD); kills = KPM[L] * eff * field
    hunt = kills * XPK[L] if lv < 500 else 0.0
    dung = 2 * dungeon_run(L, mode) * eff
    offmin = 0 if minutes >= 1440 else min(1200, 1440 - minutes)
    offl = offmin * OFF_RATE[L]
    content = ORDERS[L] + 3 * 130 + 3 * ARENA[L]
    return dict(hunt=hunt, dung=dung, offl=offl, content=content)

def simulate(prof, need, n=600, days=500, seed=20261206, mode='v29'):
    rng = np.random.default_rng(seed); eff = rng.lognormal(0, 0.2, n)
    mins = PROFILES[prof]
    cum = np.concatenate([[0, 0], np.cumsum(need[1:500])])
    # gün başına kazanç tablosu (seviye × verim) — verim doğrusal: hunt ve dung eff ile, offline/içerik sabit
    parts = [daily_parts(l, mins, mode) for l in range(501)]
    var = np.array([p['hunt'] + p['dung'] for p in parts]); fix = np.array([p['offl'] + p['content'] for p in parts])
    perix = np.array([p['dung'] + p['offl'] + p['content'] for p in parts])          # Peri: av XP'si yok (V27)
    pos = np.zeros(n); lvl = np.ones(n, np.int64); peri = np.zeros(n, np.int64); px = np.zeros(n)
    # ana görev: 46 görev, ilk 3 günde (TAHMIN) toplam ~ hikâye XP'si (oyun tablosu ölçülmedi → 95·Sv eşdeğeri 30 seviye)
    reachd = np.full((n, 501), 10 ** 6, np.int32); perid = np.full((n, 101), 10 ** 6, np.int32)
    for d in range(1, days + 1):
        L = lvl; add = var[L] * eff + fix[L]
        normal = L < 500
        pos = np.where(normal, pos + add, pos)
        newL = np.minimum(np.searchsorted(cum, pos, side='right') - 1, 500)
        newL = np.maximum(newL, L)
        for l in np.unique(newL):
            m = (newL >= l) & (reachd[np.arange(n), min(l, 500)] == 10 ** 6)
        lvl = newL
        hit = lvl >= 500
        px = np.where(hit & ~normal, px + perix[500], px); peri = np.where(hit & (peri == 0), 1, peri)
        for _ in range(5):
            nd = np.array(PERI_NEED)[np.clip(peri, 0, 100)]; up = hit & (peri < 100) & (px >= nd) & (nd > 0)
            if not up.any(): break
            px = np.where(up, px - nd, px); peri = np.where(up, peri + 1, peri)
        yield d, lvl.copy(), peri.copy()

def milestones(prof, need, ms=(50, 100, 200, 300, 400, 500), mode='v29', n=600, days=500):
    first = {m: np.full(n, 10 ** 6) for m in ms}; pfirst = np.full(n, 10 ** 6); band = {}
    for d, lv, pe in simulate(prof, need, n=n, days=days, mode=mode):
        for m in ms: first[m] = np.where((lv >= m) & (first[m] == 10 ** 6), d, first[m])
        pfirst = np.where((pe >= 100) & (pfirst == 10 ** 6), d, pfirst)
        if all((first[m] < 10 ** 6).all() for m in ms) and (pfirst < 10 ** 6).all(): break
    q = lambda a, p: (None if np.percentile(np.where(a >= 10 ** 6, np.inf, a), p) == np.inf else int(round(np.percentile(a, p))))
    return {m: [q(first[m], p) for p in (10, 50, 90)] for m in ms}, [q(pfirst - first[500], 50) if (first[500] < 10 ** 6).all() and (pfirst < 10 ** 6).all() else None]

# ---- eğri: ihtiyaç = efor(Sv) × K1s(Sv); K1s = 1 saatlik oyuncunun günlük XP kapasitesi (artan, yürüyen en büyük)
K1 = np.maximum.accumulate(np.array([0.0] + [sum(daily_parts(l, 60).values()) for l in range(1, 501)]))
KN = [1, 50, 100, 200, 300, 400, 500]
def need_from(k):
    e = np.interp(LV, KN, k); need = np.zeros(501, np.int64)
    for l in range(1, 500): need[l] = max(int(round(e[l] * K1[l])), need[l - 1] + 1 if l > 1 else 1)
    need[1] = 95; need[500] = 0
    for l in range(2, 500): need[l] = max(need[l], need[l - 1] + 1)
    return need

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'fit':
        # 1 saat oyuncu: Sv200 ≈ 50 gün (ilk 200 akıcı), Sv500 ≈ 195 gün (referans 180–210); 200 sonrası efor ×g/100 Sv.
        FIT = {200: (50, 1.0), 500: (195, 6.0), 100: (20, 0.5)}
        E1 = 95 / K1[1]
        def kn(p): e50, e100, e200, g = p; return [E1, e50, e100, e200, e200 * g, e200 * g * g, e200 * g ** 3]
        def loss(p):
            k = kn(p)
            if any(k[j] < k[j - 1] for j in range(1, 7)) or p[3] < 1: return 1e9, None
            ms, _ = milestones('1s', need_from(k), ms=(100, 200, 500), n=200)
            d = {m: (ms[m][1] or 999) for m in ms}
            return sum(w * ((d[m] - t) / t) ** 2 for m, (t, w) in FIT.items()), d
        par = [0.05, 0.2, 0.3, 1.3]; best, bd = loss(par)
        for step in (0.3, 0.15, 0.08, 0.04, 0.02):
            imp = True
            while imp:
                imp = False
                for j in range(4):
                    for s in (1, -1):
                        p = par[:]; p[j] = round(p[j] * (1 + s * step), 6); L, d = loss(p)
                        if L < best - 1e-7: best, bd, par, imp = L, d, p, True
            print('adım', step, round(best, 5), bd, [round(x, 4) for x in par], flush=True)
        need = need_from(kn(par))
        json.dump(dict(model='efor*K1s', knots=dict(zip(KN, [round(x, 6) for x in kn(par)])), g=par[3], kref=KREF,
                       need=[int(x) for x in need]), open(os.path.join(HERE, 'v29_egri.json'), 'w'), indent=0)
    E = json.load(open(os.path.join(HERE, 'v29_egri.json'))); need = np.array(E['need'])
    R = {'egri_ornek': {l: int(need[l]) for l in (1, 10, 50, 100, 150, 200, 250, 300, 350, 400, 450, 499)}, 'profiller': {}}
    for p in PROFILES:
        ms, peri = milestones(p, need)
        parts = {l: {k: int(v) for k, v in daily_parts(l, PROFILES[p]).items()} for l in (50, 200, 400)}
        R['profiller'][p] = dict(sv_gun_P10_P50_P90=ms, peri100_gun_P50=peri[0], gunluk_kaynak=parts)
        print(p, {m: v[1] for m, v in ms.items()}, 'peri', peri[0], flush=True)
    # zindan: V26 vs V29 tipik zafer (2 hak) ve V27 ihtiyacıyla oran
    R['zindan'] = {l: dict(v26=int(2 * dungeon_run(l, 'v26')), v29=int(2 * dungeon_run(l, 'v29')), v25_odul=int(2 * max(math.floor(max(1, math.floor(tier(l, i) * 95 * 0.8)) * DIFF[i][1]) for i in range(4) if l >= DIFF[i][0])))
                   for l in (10, 30, 50, 80, 110, 150, 200, 300, 450)}
    K = np.array([0.0] + [sum(daily_parts(l, 60).values()) for l in range(1, 500)])
    R['efor_25lik_1s'] = [round(float(np.mean(need[a:a + 25] / K[a:a + 25])), 3) for a in range(1, 476, 25)]
    R['efor_monoton'] = all(R['efor_25lik_1s'][i] <= R['efor_25lik_1s'][i + 1] + 1e-9 for i in range(len(R['efor_25lik_1s']) - 1))
    json.dump(R, open(os.path.join(HERE, 'v29_sonuc.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(R['zindan'])); print('efor', R['efor_25lik_1s'], R['efor_monoton'])
