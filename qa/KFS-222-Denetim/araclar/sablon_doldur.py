"""V29b paketinin boş şablonlarını oyunun çalışan tablolarından (kanit/tablolar_v29d.json) doldurur.
Kanıtsız yüzde yazılmaz: her satırın evidence sütunu kod sabitini ya da ölçümü gösterir."""
import csv, json, math, os, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8')); os.makedirs(out, exist_ok=True)
def w(name, head, rows):
    with open(os.path.join(out, name), 'w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f); c.writerow(head); c.writerows(rows)
    print(name, len(rows))
tier, req, rar = d['tier'], d['req'], d['rar']
def tier_of(lv):
    t = 1
    for i in range(2, len(req)):
        if lv >= req[i]: t = i
    return t
# items: kademe × yuva; temel stat km3163Base(t,r)=(6t+2)·m_r, yuva ağırlığı w=[atk,def]
items = []
for t in range(1, len(tier)):
    for slot, sd in d['slots'].items():
        base = 6 * t + 2
        items.append([f'R{t}_{slot}', f'R{t}', slot, 'sınıf (silah) / ortak', 'ortak', '1–5 (Sıradan..Kadim)',
                      '0–3 (boss), 0–' + ('5' if t >= 20 else '4' if t >= 12 else '3' if t >= 5 else '2' if t >= 4 else '1' if t >= 3 else '0') + ' (füzyon)',
                      '0–' + str(min(100, max(10, 5 * t))), req[t],
                      f'atk≈{round(base*sd["w"][0])}·m, def≈{round(base*sd["w"][1])}·m (m: ' + '/'.join(str(r['m']) for r in rar[1:]) + ')',
                      'boss B1–B3 (R≤10) / kule günlük (R=min(Sv,kat Sv)) / Demir Mahzen (R6–8)', f'km3162Recipe({slot},{t},r)'])
w('items.csv', ['item_id','rank','slot','class','gender','rarity','star','enhance','min_level','stats','source_id','recipe_id'], items)
# boss
L = d['loot27']; fee = [0,550,700,800,900,950,950]
boss = []
for b in d['bosses']:
    bz = b.get('bz')
    reg = b.get('region')
    boss.append([b['id'], b.get('fam') or b['kind'], reg or b.get('zone'), b['level'], '—' if b['kind'] not in ('xpdungeon','xparena') else 'Normal/Zor/Kâbus/Cehennem',
                 f"×{b.get('hpMul',1)}", f"×{b.get('atkMul',1)}", f"×{b.get('defMul',1)}", b.get('respawn'),
                 (f'{fee[reg-1]} altın (VIP muaf eşiği KM27.free)' if bz == '1' and reg else ('2 bilet' if bz == '3' else 0)),
                 (f"günlük {b.get('daily')}" if b.get('daily') else 'sınırsız') + (f" · havuz {b['pool']}" if b.get('pool') else ''),
                 b.get('power', ''), f'bz{bz}' if bz else ('kule_günlük' if b['kind'] == 'tower' else b['kind']),
                 'KM3102_BOSSES (çalışan oyun)'])
w('boss.csv', ['boss_id','family_id','region','level','difficulty','hp','atk','def','respawn_sec','fee','rights_pool','recommended_power','loot_id','evidence'], boss)
# loot: kod olasılığı + 10 000 örnek ölçümü
loot = []; mc = {m['id']: m for m in d['mc']}
for bz, l in L.items():
    rw = l['rar']; tot = sum(rw)
    loot.append([f'bz{bz}', f'B{bz} (8 aile)', 'gear', 'ekipman (yuva eşit, 10 yuva)', l['gear']/100, 1, 1, 'bağımsız zar', 'KM27_LOOT', 'KOD'])
    for i, x in enumerate(rw, 1):
        loot.append([f'bz{bz}', f'B{bz}', 'rarity (ağırlıklı, ekipman düştüyse)', rar[i]['n'], round(x/tot, 4), 1, 1, 'gear düştüyse', 'KM27_LOOT.rar', 'KOD'])
    loot.append([f'bz{bz}', f'B{bz}', 'gold', 'altın', 1, f"floor(Sv·{l['gold']})", f"floor(Sv·{l['gold']})", 'garanti', 'km27Loot', 'KOD'])
    loot.append([f'bz{bz}', f'B{bz}', 'dust', 'ruh tozu', 1, f"{l['mb']}+floor(Sv/50)·{l['m50']}", '', 'garanti', 'km27Loot', 'KOD'])
    if l['ex']:
        loot.append([f'bz{bz}', 'B2 aile havuzu (KM29_B2X)', 'extra (her malzeme ayrı zar)', '2 malzeme/aile', l['ex']/100, 0, 2, 'bağımsız, malzeme başına', 'KM27_LOOT.ex', 'KOD'])
sw = d['star27']; smin = d['starmin27']
for t in range(3, 25):
    ws = [x if t >= smin[i] else 0 for i, x in enumerate(sw)]; s = sum(ws)
    if s and t in (3, 4, 5, 10, 12, 20):
        loot.append([f'star_R{t}', 'Kadim eşya düştüyse', 'stars (ağırlıklı)', ' / '.join(f'{i+1}★ {ws[i]/s:.4f}' for i in range(5) if ws[i]), '', 1, 1,
                     f'R{t}' + (' — boss aileleri R≤10, bu satır boss için ulaşılamaz' if t > 10 else ''), 'KM27_STAR/KM27_STARMIN', 'KOD'])
for m in d['mc']:
    n = m['n']
    loot.append([m['id'], m['fam'], 'ÖLÇÜM', f"R{m['tier']} ekipman {m['gear']/n:.4f}; Kadim {m['rar'][5]/n:.4f}; 1★ {m['stars'][1]/n:.4f}; 2★ {m['stars'][2]/n:.4f}; 3★ {m['stars'][3]/n:.4f}; 4★ {m['stars'][4]/n:.4f}; 5★ {m['stars'][5]/n:.4f}",
                 '', '', '', 'n=10000, mulberry32 tohum', 'km27Loot (oyun işlevi)', 'ÖLÇÜLDÜ'] + [])
    if m['mats']: loot[-1][3] += '; ' + '; '.join(f'{k} {v/n:.4f}' for k, v in m['mats'].items())
w('loot.csv', ['loot_id','boss_id','roll_group','item_id','probability','quantity_min','quantity_max','condition','evidence','status'], loot)
# recipes
rec = []
for i, s in enumerate(d['stars3164'][1:], 1):
    rec.append([f'fuse_star{i}', f'Kadim aynı yuva/kademe ({i-1}★)', f"{s['need']} (kolye/tılsım 2★: 3; R7 yüzük/küpe 2★: 2)", '40·R·(4+yıldız)', '2·R·(4+yıldız) toz', 1.0, 'başarısızlık yok (deterministik)', f'{i}★, stat ×{s["m"]}', f"KM3164_STARS, R≥{s['tier']}"])
for r_ in range(1, 5):
    rec.append([f'fuse_rar{r_}', f"{rar[r_]['n']} aynı yuva/kademe", 3 if r_ <= 2 else 5, f'40·R·{r_}', f'2·R·{r_} toz', 1.0, 'deterministik', rar[r_+1]['n'], 'km3162Recipe'])
rec.append(['forge_level', 'takılı eşya', 1, '20·(l+1)·R', '1+l toz (Geliştirme Taşı toz yerine)', 1.0, 'deterministik; tavan min(100,5R)', '+1 güçlendirme', 'km335Cost/km3163Cap'])
rec.append(['seal_ticket', 'Mühür Yeşimi Kırığı', d['seal']['need'], d['seal']['gold'], '—', 1.0, 'kırık %10 düşer (KM1103.drop), günde 2 üretim', 'Sınav Mührü (XP Zindanı bileti)', 'KM1103 (sabit; Sv×40 formülü V29d kodunda yok)'])
rec.append(['companion_level', 'pet/binek', 1, '40·l', '2·l toz (ya da 1 pet_evo/mount_evo)', 1.0, 'tavan Sv10 (KM334_CMAX)', '+1 seviye', 'km334Cost/km334CanUp'])
w('recipes.csv', ['recipe_id','input_ids','input_counts','gold','materials','success_probability','failure_policy','output_id','evidence'], rec)
# source_sink
ss = []
for t in d['daily']['tasks']: ss.append(['gold', 'source', 'S43 günlük görev', t['gold'], 'günlük', 'tüm', '—', f"KM3131_TASKS.{t['id']}"])
for t in d['daily']['rewards']: ss.append(['gold', 'source', 'S43 etkinlik ödülü', t['gold'], 'günlük' if t['type']=='day' else 'haftalık', 'tüm', '—', f"KM3131_REWARDS.{t['id']}"])
for x in d['lvrew']: ss.append(['gold', 'source', 'S47 seviye ödülü', x['coin'], 'bir kez', f"Sv{x['lv']}", '—', 'KM335_LVREW'])
ss += [['gold','source','B1 dünya bossu','floor(Sv·1)','öldürme başı, günlük sınırsız','Sv20–150 aile','VIP yalnız ücret muafiyeti','KM27_LOOT.1'],
       ['gold','sink','B1 giriş ücreti','0/550/700/800/900/950/950','giriş','bölge 1–7','VIP4+ muaf (KM27.free)','KM27.fee'],
       ['gold','source','B2','floor(Sv·0.5)','günlük 2–4 hak','Sv20–150','VIP hak artışı','KM27_LOOT.2/KM27.b2'],
       ['gold','source','B3','floor(Sv·2)','günlük 2 hak + 2 bilet','Sv20–150','VIP yok','KM27_LOOT.3'],
       ['gold','source','Hazine Mahzeni','150+8·Sv','günlük 2','Sv25+','—','km3107Loot resvault'],
       ['gold','source','Demir Mahzen','240','günlük 2','Sv50+','—','km3107Loot gearvault'],
       ['gold','source','XP içeriği ilk zafer','400/1500/4000','zorluk başına bir kez','Sv30/80/150','—','KM3132_DIFF'],
       ['gold','sink','Güçlendirme','20·(l+1)·R','her seviye','R1–24','—','km335Cost'],
       ['gold','sink','Füzyon','40·R·r','tarif','R1–24','—','km3162Recipe'],
       ['gold','sink','Pet/binek','40·l','seviye','l<10','—','km334Cost'],
       ['gold','sink','Sınav Mührü altın','KM1103.gold=200','günlük 2','—','—','KM1103'],
       ['upgrade_stone','source','B2 aile havuzu','%35 zar','öldürme','Sv20–150','—','KM29_B2X'],
       ['upgrade_stone','sink','Güçlendirme toz yerine','1 taş = 1 adımın tozu','her seviye','R1–24','—','km29Take upgrade_stone'],
       ['wing_essence','source','B2 aile havuzu','%35 zar','öldürme','B050/B100/B150','—','KM29_B2X'],
       ['wing_essence','sink','Kanat yükseltme','1','seviye','kanat <10','—','km29Take wing_essence'],
       ['pet_evo','source','B2','%35 zar','öldürme','B020/B080/B150','—','KM29_B2X'],
       ['pet_evo','sink','Pet seviye (toz yerine)','1','seviye','pet <10 — sonrasında tüketici YOK','—','km334CanUp'],
       ['mount_evo','source','B2','%35 zar','öldürme','B065/B125','—','KM29_B2X'],
       ['mount_evo','sink','Binek seviye (toz yerine)','1','seviye','binek <10 — sonrasında tüketici YOK','—','km334CanUp'],
       ['gem','source','B2','%35 zar → rastgele tür Sv1','öldürme','B035/B080/B125','—','km29MatGrant'],
       ['gear_R11+','source','Kule günlük ekipman','1 parça','günlük','R=min(Sv, en yüksek kat Sv)','—','km3163DailyGear'],
       ['gear_R11+','source','Boss','0','—','boss aileleri R≤10','—','KM27_FAM (Sv≤150)']]
w('source_sink.csv', ['resource_id','source_or_sink','system_id','quantity','frequency','level_band','vip_condition','evidence'], ss)
# sim: hedefli ekipman bekleme (bağımsız sabit p) — P50/P90 deneme sayısı
sim = []
for m in d['mc']:
    t = m['tier']; ws = [x if t >= smin[i] else 0 for i, x in enumerate(sw)]; s = sum(ws) or 1
    lg = L[m['bz']]; pk = lg['gear']/100 * lg['rar'][4]/sum(lg['rar'])
    for tgt, p in [('belirli yuva Kadim', pk/10), ('belirli yuva Kadim 1★', pk/10*ws[0]/s), ('belirli yuva Kadim 3★', pk/10*ws[2]/s if ws[2] else 0)]:
        p50 = math.ceil(math.log(.5)/math.log(1-p)) if p else 'ulaşılamaz'; p90 = math.ceil(math.log(.1)/math.log(1-p)) if p else 'ulaşılamaz'
        per = 'sınırsız (süre)' if m['bz']=='1' else ('günde 2–4' if m['bz']=='2' else 'günde 2')
        days = '' if not p or m['bz']=='1' else f"P50 {math.ceil(p50/(2 if m['bz']=='3' else 2))} gün / P90 {math.ceil(p90/2)} gün (VIP0, 2/gün)"
        sim.append(['analitik', m['id'], tgt, '', f'R{t}', '', '', '', '', '', '', f'p={p:.6f}', f'P50 {p50} / P90 {p90} deneme', per + ('; ' + days if days else ''), 'TASLAK — gerçek oynanış değil'])
w('sim_results.csv', ['seed','profile','day','level','peri','power','gold_in','gold_out','material_stock','set_completion','target_star','wins','losses','rare_wait_days','status'], sim)
