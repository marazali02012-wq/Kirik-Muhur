"""C03 ekonomi simülasyonu: altın gelir/harcama, malzeme kaynak/tüketici, ruh tozu, F2P–VIP farkı (7/30/90 gün).

Beklenen değer modeli (deterministik). Kaynak sınıfı her satırda:
  ÖLÇÜM  qa/BOSS-E04-E06-Ekonomi/olcum_av.json      gerçek otomatik av: dakikada öldürme (orman), öldürme başı altın/toz
  ÖLÇÜM  qa/V29-XP-Siralama/v29_sonuc.json           güncel XP eğrisiyle P50 Sv-gün tablosu (30 dk / 1 sa / 2 sa)
  KOD    V30a motoru                                  km334Cost, km3134Price, km30Gate/km30Sq/km30Cap, km218ForgePlan, KM3163_REQ,
                                                      KM27_LOOT (B2 malzeme %35, iki aile malzemesi), KM27.b2 VIP hakları, KM29_B2X
  KOD    E04 gelir formülü (sim.py satır 118–119)     760 + av + 360 + Hazine Mahzeni + Demir Mahzen + B3 2× + B2 hak× boss altını
  ADAY   km_c03_adapter.js KMC03                      bu dosya C03 değerlerini doğrudan adaptörden okur (node ile)
  TAHMIN profil başına tur sayısı, aktif gün, yoldaş/kanat açılış seviyesi, 30 günlük ay
Kullanım: python3 -I sim_c03.py <km_c03_adapter.js> <olcum_av.json> <v29_sonuc.json> <çıktı.json>
"""
import json, math, subprocess, sys

ADAPTER, AVF, V29F, OUT = sys.argv[1:5]

def kmc03(adapter):
    js = ("const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');"
          "const a=s.indexOf('const KMC03=Object.freeze(');const b=s.indexOf('\\n});',a)+4;"
          "const KMC03=eval('('+s.slice(a+12,b-1)+')');console.log(JSON.stringify(KMC03));")
    return json.loads(subprocess.check_output(['node', '-e', js, adapter]))

C = kmc03(ADAPTER)
AV = json.load(open(AVF))['rows']
V29 = json.load(open(V29F))['profiller']

def interp(pts, x):
    pts = sorted(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y0
    return pts[-1][1] if x > pts[-1][0] else pts[0][1]

FOREST = [(r['lv'], r['killsPerMin']) for r in AV if r['zone'] == 'forest']
COIN_KILL = sum(r['coins'] for r in AV) / sum(r['kills'] for r in AV)     # ÖLÇÜM
DUST_KILL = sum(r['mat'] for r in AV) / sum(r['kills'] for r in AV)       # ÖLÇÜM
KPM = lambda sv: interp(FOREST, sv)
OVERHEAD = 18                                                               # TAHMIN (E04 ile aynı)
BOSS_LV = [20, 35, 50, 65, 80, 100, 125, 150, 160, 175, 190, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500]
B2_RIGHTS = [2, 2, 2, 2, 3, 3, 4, 4, 4, 4, 4]                               # KOD KM27.b2 (VIP8+ tanımsız → 4, O-C02)
REQ = [0, 1, 6, 11, 16, 21] + [50 + i * 25 for i in range(19)]              # KOD KM3163_REQ
WINGS = [('feather', 5), ('crystal', 10), ('ember', 18)]                    # KOD KM3134_W lv (görev şartı TAHMIN: seviyeyle açık)
COMP_OPEN = 15                                                              # TAHMIN: Tilki/Geyik hikâye ödülü ~Sv15

def unit(sv): return C['unit']['base'] + sv // C['unit']['per']                 # ADAY altın birimi (adaptör kmC03Unit)
def boss_top(sv): return max([0] + [b for b in BOSS_LV if b <= sv])
def tier(sv): return max([1] + [i for i in range(2, len(REQ)) if sv >= REQ[i]])
def gate(l): return 3 * (l // 10) if l >= 10 and l % 10 == 0 else 0        # KOD km30Gate
def sq(l): return max(0, l - 9) ** 2                                        # KOD km30Sq
def ccap(sv): return min(100, max(10, sv // 5))                             # KOD km30Cap (ayrıca l < Sv)

def comp_need(L):   # yoldaşı L seviyesine getirmek: zorunlu öz (kapı), altın, toz; Sv<10 basamağında öz tozu karşılar (isteğe bağlı)
    ess = sum(gate(l) for l in range(1, L)); gold = sum(40 * l * (1 + l // 10) for l in range(1, L)); dust = sum(2 * l + sq(l) for l in range(1, L))
    return ess, gold, dust
def wing_need(N):   # kanadı N seviyesine (KOD km3134Price)
    ess = sum(gate(n) for n in range(1, N)); gold = sum(60 * n * (1 + n // 10) for n in range(1, N)); dust = sum(5 * n + sq(n) for n in range(1, N))
    return ess, gold, dust
def forge_need(sv): # 10 yuvayı geçerli kademenin tavanına (KOD km218ForgePlan: altın 20·(l+1)·t, toz l+1 ya da 1 taş)
    t = tier(sv); cap = min(100, max(10, 5 * t)); return 10 * cap, 10 * 20 * t * cap * (cap + 1) // 2, 10 * cap * (cap + 1) // 2

def sv_curve(table, scale=1.0):
    pts = [(0, 1)] + [(v[1] * scale, int(k)) for k, v in table['sv_gun_P10_P50_P90'].items()]
    return lambda d: int(min(500, interp(pts, d)))

PROFILES = {   # dk/gün, haftada aktif gün, aktif günde tamamlanan 20 tur sayısı (TAHMIN), VIP (yalnız sunucu kuralı)
    'HAFIF_F2P':     dict(table='30dk', mins=30, active=5, rounds=12, vip=0),
    'DUZENLI_F2P':   dict(table='1s', mins=60, active=7, rounds=20, vip=0),
    'YOGUN_F2P':     dict(table='2s', mins=120, active=7, rounds=20, vip=0),
    'HAFIF_VIP6':    dict(table='30dk', mins=30, active=5, rounds=12, vip=6),
    'DUZENLI_VIP6':  dict(table='1s', mins=60, active=7, rounds=20, vip=6),
    'DUZENLI_VIP10': dict(table='1s', mins=60, active=7, rounds=20, vip=10),
    'DUZENLI_TAS_ALTIN': dict(table='1s', mins=60, active=7, rounds=20, vip=0, stone_gold=True),   # duyarlılık: altınla taş da alır
}
MATS = ['upgrade_stone', 'wing_essence', 'pet_evo', 'mount_evo']
B2X = {20: ('upgrade_stone', 'pet_evo'), 35: ('upgrade_stone', 'gem'), 50: ('upgrade_stone', 'wing_essence'), 65: ('upgrade_stone', 'mount_evo'),
       80: ('gem', 'pet_evo'), 100: ('upgrade_stone', 'wing_essence'), 125: ('gem', 'mount_evo'), 150: ('wing_essence', 'pet_evo')}
def b2_pool(sv):    # oyuncu bulunduğu bandın son 4 B2 ailesini döndürür (TAHMIN); C02 aileleri de iki malzemeli, döngü aynı
    fams = [b for b in BOSS_LV if b <= sv][-4:]
    pool = {}
    cyc = list(B2X.values())
    for i, b in enumerate(fams):
        for m in B2X.get(b, cyc[BOSS_LV.index(b) % len(cyc)]):
            pool[m] = pool.get(m, 0) + 1 / len(fams)
    return pool

def open_mats(sv):
    o = ['upgrade_stone']
    if sv >= 5: o.append('wing_essence')
    if sv >= COMP_OPEN: o += ['pet_evo', 'mount_evo']
    return o

def pick_mat(have, need, sv):   # seçmeli sandık (TAHMIN: akılcı oyuncu): önce kapı özü açığı en büyük olan; kapı açığı yoksa taş
    o = open_mats(sv); gates = [m for m in o if m != 'upgrade_stone' and need.get(m, 0) - have.get(m, 0) > 0]
    if gates: return max(gates, key=lambda m: (need[m] - have[m], -MATS.index(m)))
    return 'upgrade_stone'

def run(name, P, days=90, use_c03=True):
    sv_of = sv_curve(V29[P['table']], 7 / P['active'] if P['active'] < 7 else 1.0)
    vip = P['vip']; gold = 0.0; dust = 0.0; have = {m: 0.0 for m in MATS}
    led = {k: 0.0 for k in ['g_base', 'g_d20', 'g_act', 'g_l7', 'g_mon', 'g_rec', 'g_shop', 'd_base', 'd_c03', 'd_shop']}
    src = {m: {'b2': 0.0, 'chest': 0.0, 'login': 0.0, 'shop': 0.0} for m in MATS}
    l7n = 0; mon_days = 0; mon_got = [0] * len(C['month']); missed = []; snaps = {}
    shop_d = {it['id']: 0 for it in C['shop']}; shop_w = {it['id']: 0 for it in C['shop']}
    for d in range(1, days + 1):
        sv = sv_of(d); active = ((d - 1) % 7) < P['active']
        if (d - 1) % 7 == 0: shop_w = {k: 0 for k in shop_w}
        if (d - 1) % 30 == 0: mon_days = 0; mon_got = [0] * len(C['month'])
        shop_d = {k: 0 for k in shop_d}
        # tüketim hedefi (kapı malzemesi): yoldaş ve kanatlar bugünkü tavanda
        cl = min(ccap(sv), sv - 1) if sv >= COMP_OPEN else 0
        need = {'pet_evo': comp_need(cl)[0] if cl else 0, 'mount_evo': comp_need(cl)[0] if cl else 0,
                'wing_essence': sum(wing_need(min(ccap(sv), sv - 1))[0] for _, lv in WINGS if sv >= lv), 'upgrade_stone': forge_need(sv)[0]}
        if active:
            kills = KPM(sv) * max(0, P['mins'] - OVERHEAD)
            inc = 760 + COIN_KILL * kills + 360 + (2 * (150 + 8 * sv) if sv >= 25 else 0) + (480 if sv >= 60 else 0) + 2 * boss_top(sv) * 2.0 + B2_RIGHTS[vip] * boss_top(sv) * 0.5
            gold += inc; led['g_base'] += inc
            dd = DUST_KILL * kills; dust += dd; led['d_base'] += dd
            for m, w in b2_pool(sv).items():
                if m in have:
                    x = B2_RIGHTS[vip] * 0.35 * w; have[m] += x; src[m]['b2'] += x
            if use_c03:
                r = P['rounds'] if sv >= C['d20Lv'] else 0
                g = r * math.floor(unit(sv) * C['roundGold']); gold += g; led['g_d20'] += g
                pts = C['actPer'] * r
                for j, ms in enumerate(C['actMs']):
                    if pts >= ms: gold += unit(sv) * C['actGold'][j]; led['g_act'] += unit(sv) * C['actGold'][j]; dust += C['actDust'][j]; led['d_c03'] += C['actDust'][j]
                for j, at in enumerate(C['chestAt']):
                    if r >= at:
                        dust += C['chestDust'][j]; led['d_c03'] += C['chestDust'][j]; m = pick_mat(have, need, sv); have[m] += C['chestMat'][j]; src[m]['chest'] += C['chestMat'][j]
                g7, m7, d7 = C['login7'][l7n % 7]; l7n += 1
                gold += unit(sv) * g7; led['g_l7'] += unit(sv) * g7; dust += d7; led['d_c03'] += d7
                if m7: m = pick_mat(have, need, sv); have[m] += m7; src[m]['login'] += m7
                mon_days += 1
                for j, (nd, gm, dm, mm) in enumerate(C['month']):
                    if not mon_got[j] and mon_days >= nd:
                        mon_got[j] = 1; gold += unit(sv) * gm; led['g_mon'] += unit(sv) * gm; dust += dm; led['d_c03'] += dm
                        if mm: m = pick_mat(have, need, sv); have[m] += mm; src[m]['login'] += mm
                # kaçırılan günler: son recDays içinde, aktif günde geri kazanılır (yalnız altın+XP)
                pct = C['vip']['recPct'][vip]
                for md, msv, miss in missed:
                    if d - md <= C['recDays']:
                        g = math.floor(math.floor(unit(min(msv, sv)) * C['roundGold']) * miss * pct / 100); gold += g; led['g_rec'] += g
                missed = []
                # dükkan politikası (TAHMIN): açığı olan kapı özünü altınla alır; taş yalnız toz takasıyla (taş yalnız tozun yerine geçer,
                # toz fazlası varken altınla taş almak akılcı değil). Altınla taş alımı ayrıca 'taş_altin' duyarlılığında ölçülür.
                for it in C['shop']:
                    m = it['mat']
                    if m == 'fly' or m not in open_mats(sv) or (m == 'upgrade_stone' and it['gold'] and not P.get('stone_gold')): continue
                    cap_d = it['day'] + (C['vip']['shopStoneDay'][vip] if m == 'upgrade_stone' and it['gold'] else 0)
                    while shop_d[it['id']] < cap_d and (not it['week'] or shop_w[it['id']] < it['week']) and have[m] < need[m]:
                        pg, pd = it['gold'] * unit(sv), it['dust'] * unit(sv)
                        if gold < pg or dust < pd: break
                        gold -= pg; dust -= pd; led['g_shop'] += pg; led['d_shop'] += pd; have[m] += 1; src[m]['shop'] += 1
                        shop_d[it['id']] += 1; shop_w[it['id']] += 1
        else:
            if use_c03 and sv >= C['d20Lv']: missed.append((d, sv, C['rounds']))
        if d in (7, 30, 90):
            cg = comp_need(cl)[1] * 2 if cl else 0; cdust = comp_need(cl)[2] * 2 if cl else 0
            wl = min(ccap(sv), sv - 1); wopen = [w for w, lv in WINGS if sv >= lv]
            wg = wing_need(wl)[1] * len(wopen); wd = wing_need(wl)[2] * len(wopen)
            fs, fg, fd = forge_need(sv)
            snaps[d] = dict(sv=sv, gold_net=round(gold), ledger={k: round(v) for k, v in led.items()},
                            c03_gold=round(led['g_d20'] + led['g_act'] + led['g_l7'] + led['g_mon'] + led['g_rec']),
                            demand_gold=dict(yoldas=cg, kanat=wg, yuva=fg), demand_dust=dict(yoldas=cdust, kanat=wd, yuva=fd),
                            dust_net=round(dust), mats={m: round(have[m], 1) for m in MATS}, need=need, src={m: {k: round(v, 1) for k, v in s.items()} for m, s in src.items()})
    return snaps

res = {'kaynak': {'COIN_KILL': round(COIN_KILL, 2), 'DUST_KILL': round(DUST_KILL, 3)}, 'KMC03': C, 'profil': {}, 'c03siz': {}}
for n, P in PROFILES.items():
    res['profil'][n] = run(n, P)
    res['c03siz'][n] = run(n, P, use_c03=False)

def row(n, d):
    s = res['profil'][n][d]; b = res['c03siz'][n][d]; L = s['ledger']
    dg = sum(s['demand_gold'].values()); base = L['g_base']
    cov = lambda m: '%.0f/%d' % (s['mats'][m], s['need'][m]) if s['need'][m] else '—'
    return '| %s | %d | %d | %s | %s (%.1f%%) | %s | %s | %s | %s | %s | %s | %s |' % (
        n, d, s['sv'], f"{base:,}", f"{s['c03_gold']:,}", 100 * s['c03_gold'] / max(1, base), f"{L['g_shop']:,}",
        f"{dg:,}", '%.2f' % ((base + s['c03_gold'] - L['g_shop']) / max(1, dg)), cov('wing_essence'), cov('pet_evo'), cov('mount_evo'),
        dust_x(s))
def dust_x(s):   # altın kısıtlı toz fazlası: harcanabilir altının hepsi tam-doldurma karışımına gitse bile tüketilecek toz = altın × (toz/altın)
    L = s['ledger']; dg = sum(s['demand_gold'].values()); dd = sum(s['demand_dust'].values())
    spend = L['g_base'] + s['c03_gold'] + L['g_rec'] * 0 - L['g_shop']; use = spend * dd / max(1, dg)
    return '%.1f×' % ((L['d_base'] + L['d_c03'] - L['d_shop']) / max(1, use))
lines = ['| Profil | Gün | Sv | Taban altın | C03 altın (taban payı) | Dükkan harcaması | Tam doldurma altın ihtiyacı | Gelir/ihtiyaç | Kanat özü elde/kapı | Tilki özü | Geyik özü | Toz fazlası (altın kısıtlı) |', '|' + '---|' * 13]
for n in PROFILES:
    for d in (7, 30, 90): lines.append(row(n, d))
for n in res['profil']:
    for d in res['profil'][n]: res['profil'][n][d]['toz_fazlasi_altin_kisitli'] = dust_x(res['profil'][n][d])
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
open(OUT.replace('.json', '.md'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
