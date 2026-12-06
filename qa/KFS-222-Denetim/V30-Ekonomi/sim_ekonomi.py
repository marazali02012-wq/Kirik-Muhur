"""Kırık Mühür — 730 günlük tam ekipman ekonomisi simülasyonu (TASLAK; gerçek oynanış değil).

Kaynaklar (kod/ölçüm): ../kanit/tablolar_v29d.json (oyunun çalışan sabitleri), ../../V29-XP-Siralama/v29_sonuc.json
(profil başına Sv–gün eğrisi), ../../BOSS-E04-E06-Ekonomi/olcum_av.json (av: öldürme/dk, altın/öldürme).
Senaryo ve plan değerleri: plan_v30.json (TASLAK, referanstan kopyalanmadı).

Model (oyuncu başına, günlük adım, 10 yuva):
  seviye      : profil eğrisi × oyuncu hız çarpanı (lognormal) ; Sv500 sonrası Peri (ayrı sayaç)
  ekipman     : kule günlük (yuva sırayla) + B1/B2/B3 düşüşü (oyunun km27Loot kuralı: ekipman → yuva → nadirlik → yıldız,
                yalnız kademede yasal yıldızlar) ; daha güçlü olan kuşanılır
  füzyon      : km3162Recipe — aynı yuva+kademe+yıldız, gerek 3/5/5/5/5 ; altın 40·R·(4+yıldız)
  parça (B)   : kuşanılmayan ve füzyona yetmeyen Kadim parça → aynı yıldızın parçası ; N parça → hedef yuvaya o yıldız
  garanti (C) : her B3 girişinde sayaç ; Kadim düşmeden P girişe ulaşınca hedef yuvaya Kadim (yasal en yüksek−1 yıldız)
  altın/toz   : av (ölçüm) + günlük sabit (KM3131/mahzenler) + boss ; gider: B1 ücreti, füzyon, güçlendirme, yoldaş
  yoldaş      : mevcut 40·l altın, 2·l toz, tavan 10 ; plan (V30a ile birebir): tavan Sv/5 (≤100), evrim kapısı 3·evre öz,
                altın 40·l·(1+⌊l/10⌋) (kanat 60·n·…), toz 2l+(l−9)² (kanat 5n+(n−9)²)
Çıktı: 30/90/180/365/730. gün P10/P50/P90 ve darboğazlar."""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); QA = os.path.join(HERE, '..', '..')
T = json.load(open(os.path.join(HERE, '..', 'kanit', 'tablolar_v29d.json'), encoding='utf-8'))
V29 = json.load(open(os.path.join(QA, 'V29-XP-Siralama', 'v29_sonuc.json'), encoding='utf-8'))
AV = json.load(open(os.path.join(QA, 'BOSS-E04-E06-Ekonomi', 'olcum_av.json'), encoding='utf-8'))['rows']
PLAN = json.load(open(os.path.join(HERE, 'plan_v30.json'), encoding='utf-8'))

REQ = np.array([0] + T['req'][1:] + [10 ** 9]); NT = len(T['req']) - 1          # 24 kademe
STARMIN = np.array([0] + T['starmin27'])                                       # 1★..5★ en düşük kademe
RAR_M = np.array([0] + [r['m'] for r in T['rar'][1:]])
STAR_M = np.array([1.0] + [s['m'] for s in T['stars3164'][1:]])
NEED = np.array([0, 3, 5, 5, 5, 5])                                            # k★ üretmek için (k−1)★ adedi
LV = np.arange(0, 501)
TIER_OF = np.array([max([t for t in range(1, NT + 1) if REQ[t] <= l] or [1]) for l in range(0, 501)])
MAXSTAR = np.array([int((STARMIN <= t).sum()) - 1 if t >= 3 else 0 for t in range(0, NT + 1)])
MAXSTAR[0] = 0
for t in range(NT + 1):
    MAXSTAR[t] = max([k for k in range(0, 6) if k == 0 or STARMIN[k] <= t])
KPM = np.interp(LV, *zip(*sorted((r['lv'], r['killsPerMin']) for r in AV if r['zone'] == 'forest')))
GPK = sum(r['coins'] for r in AV) / sum(r['kills'] for r in AV)                # ölçüm ~8,1 altın/öldürme
DPK = sum(r['mat'] for r in AV) / sum(r['kills'] for r in AV)
PROFILE_MIN = {'30dk': 30, '1s': 60, '2s': 120, '4s': 240, '8s': 480, '24s': 1440, 'duzensiz': 60}
DAYS = 730; CHECK = [30, 90, 180, 365, 730]


def power(t, r, s):
    return (6 * t + 2) * RAR_M[r] * STAR_M[s]


def fusion_affordable(c, gold, unit):
    """Allocate each player's shared wallet once, in stable slot order."""
    unit = np.maximum(1, unit).astype(np.int64)
    left = np.maximum(0, np.floor(gold)).astype(np.int64)
    afford = np.zeros_like(c, dtype=np.int64)
    for slot in range(c.shape[1]):
        afford[:, slot] = np.minimum(c[:, slot], left // unit)
        left -= afford[:, slot] * unit
    return afford


def dust_upgrade_limit(enh, dust):
    """Inverse of 10 * (triangular(new) - triangular(old))."""
    capacity = enh * (enh + 1) / 2 + np.maximum(dust, 0) / 10
    return np.floor((-1 + np.sqrt(1 + 8 * capacity)) / 2)


def level_curve(prof):
    """P50 Sv–gün eğrisi (V29 simülasyonu) → gün başına Sv; düzensiz = 1s × 3/7 oyun günü."""
    p = V29['profiller']['1s' if prof == 'duzensiz' else prof]['sv_gun_P10_P50_P90']
    pts = [(0, 1)] + sorted((v[1], int(k)) for k, v in p.items())
    peri = V29['profiller']['1s' if prof == 'duzensiz' else prof]['peri100_gun_P50']
    return pts, peri


def run(prof, vip, sc, n=10000, seed=20261206):
    rng = np.random.default_rng(seed); P = PLAN; S = P['senaryolar'][sc]
    mins = PROFILE_MIN[prof]; pts, peri_days = level_curve(prof)
    xs, ys = zip(*pts); speed = rng.lognormal(0, 0.08, n)                       # P10/P90 ≈ ±10 % (V29 dağılımı)
    if prof == 'duzensiz': speed = speed * 3 / 7
    fam = np.array(P['boss_aileleri_mevcut'] + (P['boss_aileleri_plan'] if S['yeni_bolgeler'] else []), dtype=float)
    fam_res = np.array(P['yeniden_dogma_mevcut'] + (P['yeniden_dogma_plan'] if S['yeni_bolgeler'] else []), dtype=float)
    b2r = P['b2_hak_vip'][str(vip)]; b3r = 2
    N = S.get('parca_N'); PITY = S.get('garanti_P'); toff = S['kule_yildiz_eksi']
    KB = S.get('kule_biriktir', 1); bank = np.zeros(n, np.int64)                # kule hakkı kaç gün birikebilir (1 = biriktirmez, mevcut)
    # durum
    eq_t = np.ones((n, 10), np.int64); eq_r = np.ones((n, 10), np.int64); eq_s = np.zeros((n, 10), np.int64)
    spare = np.zeros((n, 10, 6), np.int64); spare_t = np.zeros(n, np.int64)                 # yalnız güncel kademe
    frag = np.zeros((n, 6), np.int64); pity = np.zeros(n, np.int64)
    gold = np.zeros(n); dust = np.zeros(n); enh = np.zeros(n)                                 # yuva başı ort. güçlendirme
    ess = np.zeros((n, 3)); comp_l = np.ones((n, 3)); comp_evo = np.zeros((n, 3), np.int64)   # pet, binek, kanat
    streak = np.zeros(n); maxstreak = np.zeros(n); lastp = np.zeros(n)
    first4 = np.full(n, -1); first5 = np.full(n, -1); full5 = np.full(n, -1)
    sinks = dict(fuzyon=0.0, guclendirme=0.0, yoldas=0.0, b1_ucret=0.0); src = dict(av=0.0, sabit=0.0, boss=0.0)
    craft_n = 0; pity_n = 0; out = {}
    idx = np.arange(n)
    for day in range(1, DAYS + 1):
        dd = day * speed
        L = np.interp(dd, xs, ys).astype(np.int64); L = np.clip(L, 1, 500)
        peri = np.where(dd >= xs[-1], np.clip(((dd - xs[-1]) / peri_days * 100).astype(np.int64), 0, 100), 0)
        pm = (rng.random(n) < 3 / 7).astype(float) if prof == 'duzensiz' else np.ones(n)   # düzensiz: haftada ~3 gün
        Tcur = TIER_OF[L]
        # ---- altın / toz gelirleri
        boss_min = 6 + 2.5 * (b3r + b2r)                                          # boss + yol (TASLAK)
        field = max(0, mins - 18 - boss_min) if prof != '24s' else 1440 - 18 - boss_min
        kills = KPM[L] * field
        g_av = kills * GPK; d_av = kills * DPK
        g_fix = 400 + np.where(L >= 25, 2 * (150 + 8 * L), 0) + np.where(L >= 50, 480, 0)
        d_fix = 40 + np.where(L >= 25, 2 * (12 + L // 4), 0) + np.where(L >= 50, 44, 0)
        acc = np.searchsorted(fam, L, side='right') - 1                         # erişilen en üst aile
        has = acc >= 0; blv = np.where(has, fam[np.maximum(acc, 0)], 0).astype(np.int64)
        btier = np.where(has, TIER_OF[np.clip(blv, 1, 500)], 0)
        # B1 öldürme: oturum başına en üst 3 aileyi yeniden doğma süresine göre (TASLAK)
        sess = P['oturum'][prof]; b1k = np.zeros(n)
        for j in range(3):
            a = acc - j; ok = a >= 0
            b1k += np.where(ok, np.minimum(sess * (1 + (mins * 60 / sess) / fam_res[np.maximum(a, 0)]), P['b1_tavan_oldurme'][prof] / 3), 0)
        b1k = np.floor(b1k)
        g_boss = b1k * blv * 1.0 + b2r * blv * 0.5 + b3r * blv * 2.0
        d_boss = b1k * (1 + blv // 50) + b2r * (2 + 2 * (blv // 50)) + b3r * (3 + 2 * (blv // 50))
        region = np.searchsorted(np.array([50, 150, 200, 300, 400, 500]), blv, side='left') + 1
        fee = np.where(vip >= np.array([0, 0, 4, 5, 6, 7, 8, 9])[np.clip(region, 0, 7)], 0, np.array([0, 0, 550, 700, 800, 900, 950, 950])[np.clip(region, 0, 7)]) * sess
        g_av, d_av, g_fix, d_fix, g_boss, d_boss, fee, b1k = (x * pm for x in (g_av, d_av, g_fix, d_fix, g_boss, d_boss, fee, b1k))
        gold += g_av + g_fix + g_boss - fee; dust += d_av + d_fix + d_boss
        src['av'] += g_av.sum(); src['sabit'] += g_fix.sum(); src['boss'] += g_boss.sum(); sinks['b1_ucret'] += fee.sum()
        # ---- kademe değişince eski yedekler eritilir
        newt = Tcur != spare_t
        spare[newt] = 0; spare_t = np.where(newt, Tcur, spare_t)
        # ---- düşüşler: (oyuncu, yuva, kademe, nadirlik, yıldız)
        drops = []
        def boss_drops(count, gear_p, rar_w, star_w, tier_arr, src_mask, src_name):
            c = rng.binomial(np.asarray(count).astype(np.int64), gear_p) * src_mask
            pid = np.repeat(idx, c); m = len(pid)
            if not m: return
            tt = tier_arr[pid]; slot = rng.integers(0, 10, m)
            rw = np.array(rar_w, float); rar = rng.choice(5, m, p=rw / rw.sum()) + 1
            st = np.zeros(m, np.int64); k5 = rar == 5
            if k5.any():
                w = np.array(star_w, float)[None, :] * (STARMIN[1:][None, :] <= tt[k5][:, None])
                tot = w.sum(1); u = rng.random(k5.sum()) * tot
                st[k5] = np.where(tot > 0, (u[:, None] >= np.cumsum(w, 1)).sum(1) + 1, 0)
            drops.append((pid, slot, tt, rar, st, src_name))
        L1, L2, L3 = (T['loot27'][k] for k in '123'); sw = S.get('yildiz_agirlik', T['star27'])
        boss_drops(b1k, L1['gear'] / 100, L1['rar'], sw, btier, has, 'b1')
        boss_drops(np.full(n, b2r) * pm, L2['gear'] / 100, L2['rar'], sw, btier, has & (L >= 20), 'b2')
        b3c = (np.full(n, b3r) * pm * (has & (L >= 20))).astype(np.int64)
        boss_drops(b3c, L3['gear'] / 100, L3['rar'], sw, btier, has & (L >= 20), 'b3')
        # kule günlük: kademe = kat Sv (oyuncu Sv − gecikme), yıldız = yasal en yüksek − senaryo farkı
        tt = TIER_OF[np.clip(np.where(dd >= xs[-1] + 30, 500, L - P['kule_gecikme_sv']), 1, 500)]   # Sv500'den 30 gün sonra kat 500
        tst = np.maximum(0, MAXSTAR[tt] - toff)
        bank = np.where(L >= 20, np.minimum(KB, bank + 1), 0)
        for j in range(KB):                                                          # oynanan gün: biriken hakların hepsi alınır
            tw = (pm > 0) & (bank > j)
            drops.append((idx[tw], np.full(tw.sum(), (day - j) % 10), tt[tw], np.where(tst[tw] > 0, 5, 3), tst[tw], 'kule'))
        bank = np.where(pm > 0, 0, bank)
        # B2 evrim özleri
        if S['yoldas_plan']:
            ess += rng.binomial(b2r, 0.35, (n, 3)) * (pm * (has & (L >= 20)))[:, None] * np.array(P['oz_aile_payi'])[None, :]
        # ---- uygula: daha güçlüyse kuşan; kuşanılmayan güncel kademe Kadim → yedek
        for pid, slot, tt, rar, st, sname in drops:
            pw = power(tt, rar, st); cur = power(eq_t[pid, slot], eq_r[pid, slot], eq_s[pid, slot])
            better = pw > cur
            # aynı (oyuncu,yuva) için birden çok düşüş: en güçlüsünü uygula
            order = np.lexsort((pw, slot, pid)); pid2, slot2 = pid[order], slot[order]
            last = np.r_[(pid2[1:] != pid2[:-1]) | (slot2[1:] != slot2[:-1]), True]
            sel = order[last & better[order]]
            old_kad = (eq_r[pid[sel], slot[sel]] == 5) & (eq_t[pid[sel], slot[sel]] == spare_t[pid[sel]])
            np.add.at(spare, (pid[sel][old_kad], slot[sel][old_kad], eq_s[pid[sel], slot[sel]][old_kad]), 1)
            eq_t[pid[sel], slot[sel]] = tt[sel]; eq_r[pid[sel], slot[sel]] = rar[sel]; eq_s[pid[sel], slot[sel]] = st[sel]
            rest = np.ones(len(pid), bool); rest[sel] = False
            keep = rest & (rar == 5) & (tt == spare_t[pid])
            np.add.at(spare, (pid[keep], slot[keep], st[keep]), 1)
            if PITY and sname == 'b3':
                b3k = (rar == 5)
                pity[np.unique(pid[b3k])] = 0
        # ---- garanti sayacı (yalnız B3 girişleri)
        if PITY:
            pity += b3c
            hit = pity >= PITY
            if hit.any():
                ws = np.argmin(power(eq_t, eq_r, eq_s), 1)
                s_ = np.maximum(1, MAXSTAR[spare_t] - 1)
                spare[idx[hit], ws[hit], s_[hit]] += 1; pity[hit] = 0; pity_n += hit.sum()
        # ---- parça modeli B: füzyona yetmeyen yedekler parçaya, N parça → hedef yuvaya
        if N:
            ws = np.argmin(power(eq_t, eq_r, eq_s), 1)
            # yalnız kuşanılandan en az 2 yıldız düşük yedekler parçaya döner (füzyon zinciri korunur)
            low = np.arange(6)[None, None, :] < (eq_s[:, :, None] - 1)   # iki ve daha alt yıldız: füzyon zincirine katkısı yok
            stuck = np.where(low, spare, 0)
            frag += stuck.sum(1); spare -= stuck
            for k in range(1, 6):
                c = frag[:, k] // N; c = np.where((MAXSTAR[spare_t] >= k) & (k >= eq_s[idx, ws] - 1), c, 0)
                spare[idx, ws, k] += c; frag[:, k] -= c * N; craft_n += c.sum()
        # ---- füzyon (yuva başına, artan yıldız) ve en iyi yedeği kuşan
        for k in range(0, 5):
            legal = (MAXSTAR[spare_t] >= k + 1)[:, None]
            c = np.where(legal, spare[:, :, k] // NEED[k + 1], 0)
            afford = fusion_affordable(c, gold, 40 * spare_t * (k + 5))
            spare[:, :, k] -= afford * NEED[k + 1]; spare[:, :, k + 1] += afford
            spent = (afford * 40 * spare_t[:, None] * (k + 5)).sum(1); gold -= spent; sinks['fuzyon'] += spent.sum()
        best = np.where(spare > 0, np.arange(6)[None, None, :], -1).max(2)
        sw_ = (best > eq_s) & (best >= 1) & (eq_t <= spare_t[:, None])
        if sw_.any():
            p_, s_ = np.nonzero(sw_)
            old = (eq_r[p_, s_] == 5) & (eq_t[p_, s_] == spare_t[p_])
            spare[p_[old], s_[old], eq_s[p_[old], s_[old]]] += 1
            spare[p_, s_, best[p_, s_]] -= 1
            eq_t[p_, s_] = spare_t[p_]; eq_r[p_, s_] = 5; eq_s[p_, s_] = best[p_, s_]
        # ---- yoldaş: tavan + evrim (plan) ; mevcut: tavan 10
        if S['yoldas_plan']:
            cap = np.minimum(100, np.maximum(10, L // 5 + peri // 10 * 0))
            for c_ in range(3):
                stage_need = (comp_l[:, c_] >= 10 * (comp_evo[:, c_] + 1))
                need_e = P['evrim_oz_carpan'] * (comp_evo[:, c_] + 1)
                evo = stage_need & (ess[:, c_] >= need_e) & (comp_evo[:, c_] < 9)
                ess[evo, c_] -= need_e[evo]; comp_evo[evo, c_] += 1
                for _ in range(3):
                    can = (comp_l[:, c_] < np.minimum(cap, 10 * (comp_evo[:, c_] + 1))) & (comp_l[:, c_] < L)
                    l_ = comp_l[:, c_]; ga, da = (60, 5) if c_ == 2 else (40, 2)   # V30a km334Cost / km3134Price
                    cg = ga * l_ * (1 + l_ // 10); cd = da * l_ + np.maximum(0, l_ - 9) ** 2
                    ok = can & (gold > cg + P['yoldas_altin_rezerv']) & (dust > cd)
                    gold -= np.where(ok, cg, 0); dust -= np.where(ok, cd, 0); comp_l[ok, c_] += 1; sinks['yoldas'] += cg[ok].sum()
        else:
            for c_ in range(3):
                can = (comp_l[:, c_] < 10) & (comp_l[:, c_] < L)
                cg = 40 * comp_l[:, c_]; cd = 2 * comp_l[:, c_]
                ok = can & (gold > cg) & (dust > cd)
                gold -= np.where(ok, cg, 0); dust -= np.where(ok, cd, 0); comp_l[ok, c_] += 1; sinks['yoldas'] += cg[ok].sum()
        # ---- güçlendirme (yuva bazlı): eşit seviye, tavan min(100, 5·R) ; maliyet 20(l+1)R altın, 1+l toz
        capE = np.minimum(100, 5 * np.maximum(1, eq_t.min(1)))
        R = np.maximum(1, eq_t.mean(1))
        budget = np.maximum(0, gold - P['guclendirme_rezerv'])
        # 10 yuva e → e': 10·10R·(e'(e'+1) − e(e+1)) altın ; toz 10·Σ(1+i)
        target = np.floor((-1 + np.sqrt(1 + 4 * (enh * (enh + 1) + budget / (100 * R)))) / 2)
        dmax = dust_upgrade_limit(enh, dust)
        newe = np.minimum(np.minimum(target, capE), np.maximum(enh, dmax))
        newe = np.maximum(newe, enh)
        gcost = 100 * R * (newe * (newe + 1) - enh * (enh + 1)); dcost = 10 * ((newe - enh) + (newe * (newe - 1) - enh * (enh - 1)) / 2)
        gold -= gcost; dust -= dcost; enh = newe; sinks['guclendirme'] += gcost.sum()
        # ---- kayıtlar
        pw_now = power(eq_t, eq_r, eq_s).sum(1)
        streak = np.where(pw_now > lastp + 1e-9, 0, streak + pm); lastp = np.maximum(lastp, pw_now)
        if day > 30: maxstreak = np.maximum(maxstreak, np.where(L < 500, streak, 0) if False else streak)
        has4 = (eq_s >= 4).any(1); has5 = (eq_s >= 5).any(1); all5 = (eq_s >= 5).all(1)
        first4 = np.where((first4 < 0) & has4, day, first4); first5 = np.where((first5 < 0) & has5, day, first5)
        full5 = np.where((full5 < 0) & all5, day, full5)
        if day in CHECK:
            q = lambda a: [float(np.percentile(a, x)) for x in (10, 50, 90)]
            lag = (TIER_OF[L][:, None] - eq_t).clip(0)
            out[day] = dict(Sv=q(L), Peri=q(peri), ort_yildiz=q(eq_s.mean(1)), kadim_yuva=q((eq_r == 5).sum(1)),
                            yuva_kademe_geride=q((lag >= 2).sum(1)), dort_yildiz_yuva=q((eq_s >= 4).sum(1)), bes_yildiz_yuva=q((eq_s >= 5).sum(1)),
                            guclendirme=q(enh), altin_stok=q(gold), toz_stok=q(dust), parca_stok=q(frag.sum(1)), yedek_stok=q(spare.sum((1, 2))),
                            en_uzun_gelismesiz_gun=q(maxstreak), yoldas_sv=q(comp_l.mean(1)), yoldas_evrim=q(comp_evo.mean(1)), oz_stok=q(ess.sum(1)))
    q = lambda a: [float(np.percentile(a[a >= 0], x)) if (a >= 0).any() else None for x in (10, 50, 90)] + [float((a >= 0).mean())]
    return dict(profil=prof, vip=vip, senaryo=sc, n=n, tohum=seed, gun=out, ilk_4yildiz_gun=q(first4), ilk_5yildiz_gun=q(first5),
                tum_5yildiz_gun=q(full5), gelir_payi={k: round(v / max(1, sum(src.values())), 3) for k, v in src.items()},
                gider_payi={k: round(v / max(1, sum(sinks.values())), 3) for k, v in sinks.items()},
                parca_uretim_oyuncu_basi=round(craft_n / n, 2), garanti_oyuncu_basi=round(pity_n / n, 2))


if __name__ == '__main__':
    jobs = json.load(open(os.environ.get('KM_JOBS', os.path.join(HERE, 'isler.json')))) if len(sys.argv) < 3 else [dict(profil=sys.argv[1], vip=int(sys.argv[2]), senaryo=sys.argv[3])]
    n = int(os.environ.get('KM_N', 10000)); res = []
    for j in jobs:
        r = run(j['profil'], j['vip'], j['senaryo'], n=n); res.append(r)
        g = r['gun'][max(r['gun'])]
        print(j, 'Sv', g['Sv'][1], 'ort★', g['ort_yildiz'], '4★', r['ilk_4yildiz_gun'], '5★', r['ilk_5yildiz_gun'], 'tam5★', r['tum_5yildiz_gun'], flush=True)
    json.dump(res, open(os.environ.get('KM_OUT', os.path.join(HERE, 'sim_sonuc.json')), 'w'), ensure_ascii=False, indent=1)
