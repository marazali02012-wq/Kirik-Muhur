"""C07 lonca ekonomisi simülasyonu (ADAY). Değerler c07_lonca.sql içindeki 'guild' yapılandırmasından okunur; elle kopya yok.
Ölçülenler: kasa girişi ve haftalık çağrılabilir lonca bossu, lonca seviyesi süresi, üye katkı puanı (KP) ve mağaza doluluğu,
bossun gerçekçi DPS ile ölme süresi, lonca altın akışının (bağış − boss ödülü) net etkisi, Ay Kristali hızlanması (C05b binek +20×4).
Varsayımlar (TAHMIN, raporda açık): bağış oranı p_don, kademe karışımı MIX, üye başına günde 3 boss zaferi (C05b ile aynı),
gerçekçi DPS = (18 + 3(Sv−1))·1,5 / 0,76 sn (taban saldırı × ekipman payı / vuruş aralığı), lonca bossuna katılım %60.
Kullanım: python3 -I sim_c07.py <c07_lonca.sql> <çıktı.json>"""
import json, re, sys

SQL, OUT = sys.argv[1:3]
s = open(SQL, encoding='utf-8').read()
G = json.loads(re.search(r"\('guild', '(\{.*?\})'\);", s, re.S).group(1))

MIX = [.6, .3, .1]                 # kademe 1/2/3 olasılığı (TAHMIN)
P_DON = .7                         # günlük bağış yapan üye oranı (TAHMIN)
BOSS_DAY = 3; JOIN = .6; HIT_S = .76


def unit(sv): return G['unit']['base'] + sv // G['unit']['per']
def cap(level, k): return G[k + '_base'] + G[k + '_step'] * (level - 1)
def real_dps(sv): return (18 + 3 * (sv - 1)) * 1.5 / HIT_S


def week(n, sv, glevel):
    T = G['donate']['tiers']; t = G['task']
    don_day = n * P_DON
    gold_in = 7 * don_day * sum(m * x['u'] for m, x in zip(MIX, T)) * unit(sv)
    xp = 7 * don_day * sum(m * x['xp'] for m, x in zip(MIX, T))
    # görevler: boss hedefi (n·3 zafer/gün), bağış hedefi; zindan görevi C07'de km_run zaferi (günde ~2/üye, TAHMIN)
    done = {'boss': n * BOSS_DAY >= t['boss']['target'], 'donate': don_day >= t['donate']['target'], 'dungeon': n * 2 >= t['dungeon']['target']}
    bp = 7 * sum(t[k]['bp'] for k, v in done.items() if v)
    xp += 7 * sum(t[k]['xp'] for k, v in done.items() if v)
    B = G['boss']
    nn = max(B['summon_min_members'], n)
    cost = B['summon_u_per_member'] * nn * unit(sv)
    bosses = min(B['weekly'], bp // B['summon_bp'], int(gold_in // cost))
    # İlk sürüm (sabit 50.000 altın, can 4e6·lonca Sv) kök neden kaydı için ayrıca hesaplanır.
    old_bosses = min(B['weekly'], bp // B['summon_bp'], int(gold_in // 50000))
    hp = B['hp_per_member_tier'] * nn * glevel
    kill_min = hp / (max(1, round(n * JOIN)) * real_dps(sv)) / 60
    killed = bosses if kill_min * 60 <= B['duration_s'] else 0
    # üye başına KP ve altın
    cp = 7 * P_DON * sum(m * x['cp'] for m, x in zip(MIX, T)) + 7 * min(t['member_daily_cap'], t['member_cp'] * (BOSS_DAY + 1)) + killed * JOIN * (B['reward']['cp'] + B['reward']['cp_per_tier'] * (glevel - 1))
    shop_cp = sum(v['cp'] * v['week'] for v in G['shop'].values())
    member_gold_out = 7 * P_DON * sum(m * x['u'] for m, x in zip(MIX, T)) * unit(sv)
    member_gold_in = killed * JOIN * B['reward']['gold_u'] * unit(sv)
    return {'kasa_girisi': round(gold_in), 'cagri_bedeli': cost, 'ilk_surum_cagrilabilir': old_bosses, 'lonca_xp': round(xp), 'boss_puani': bp, 'cagrilabilir_boss': bosses,
            'boss_olme_dk': round(kill_min, 1), 'oldurulen_boss': killed, 'uye_kp_hafta': round(cp),
            'magaza_kp_tam': shop_cp, 'magaza_doluluk': round(min(1, cp / shop_cp), 2),
            'uye_net_altin_hafta': round(member_gold_in - member_gold_out), 'net_altin_birim': round((member_gold_in - member_gold_out) / unit(sv), 1)}


def level_days(n, sv):
    lvl, xp, d = 1, 0, 0
    days = {}
    w = week(n, sv, 1)
    per_day = w['lonca_xp'] / 7
    while lvl < G['level_max'] and d < 3650:
        d += 1; xp += per_day
        while xp >= G['xp_per_level'] * lvl and lvl < G['level_max']:
            xp -= G['xp_per_level'] * lvl; lvl += 1; days[lvl] = d
    return days


res = {'varsayim': {'MIX': MIX, 'P_DON': P_DON, 'BOSS_DAY': BOSS_DAY, 'JOIN': JOIN, 'real_dps_150': round(real_dps(150))}, 'tablo': {}, 'seviye_gun': {}}
for n in (5, 10, 20, 30):
    for sv in (100, 150, 300):
        for gl in (1, 3, 5):
            if n > cap(gl, 'members'):
                continue
            res['tablo'][f'{n}uye_Sv{sv}_L{gl}'] = week(n, sv, gl)
    res['seviye_gun'][f'{n}uye'] = level_days(n, 150)

# Ay Kristali: C05b binek +20×4 = 200 kristal; C05b kaynağı 23.4/hafta (3 boss/gün ·0,4 ·7 + dükkân 15)
cry_need = 200; c05b = 7 * BOSS_DAY * .4 + 15; guild = G['shop']['cry']['week'] * G['shop']['cry'].get('qty', 1)
res['kristal'] = {'c05b_hafta': round(cry_need / c05b, 1), 'c05b_c07_hafta': round(cry_need / (c05b + guild), 1)}

# Ölçütler (ADAY): (1) 20 üyelik Sv150 L1 lonca haftada en az 1 boss çağırabilir ve öldürebilir; (2) 5 ve 10 üyelik loncalar da
# (Sv100–300, zorluk 1) haftada en az 1 boss çağırıp öldürebilir; (3) lonca üyeye net altın KAYNAĞI değildir
# (net_altin_birim ≤ 0, her satırda); (4) mağaza tam doluluk için ≥ 1 hafta gerekir (KP enflasyonu yok);
# (5) kristal hızlanması C05b süresini %40'tan fazla kısaltmaz.
t = res['tablo']
checks = {
    '20uye_boss': t['20uye_Sv150_L1']['oldurulen_boss'] >= 1,
    'kucuk_lonca_boss': all(t[f'{n}uye_Sv{sv}_L1']['oldurulen_boss'] >= 1 for n in (5, 10) for sv in (100, 150, 300)),
    'net_altin_kaynak_degil': all(v['net_altin_birim'] <= 0 for v in t.values()),
    'magaza_enflasyon_yok': all(v['magaza_doluluk'] <= 1 for v in t.values()),
    'kristal_hizlanma_sinirli': res['kristal']['c05b_c07_hafta'] >= .6 * res['kristal']['c05b_hafta'],
}
res['olcut'] = checks
res['kucuk_lonca'] = {k: [v['ilk_surum_cagrilabilir'], v['cagrilabilir_boss'], v['oldurulen_boss']] for k, v in t.items() if k.startswith(('5uye', '10uye'))}
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(json.dumps({'olcut': checks, 'kucuk_lonca': res['kucuk_lonca'], 'kristal': res['kristal'], 'seviye_gun': res['seviye_gun']}, ensure_ascii=False))
for k, v in t.items():
    print(k, v)
sys.exit(0 if all(checks.values()) else 1)
