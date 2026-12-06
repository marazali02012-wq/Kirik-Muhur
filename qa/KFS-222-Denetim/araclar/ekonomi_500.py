# -*- coding: utf-8 -*-
"""500+100 seviye ekonomi ölçümü: V29d kodundaki GERÇEK formüllerle (formül metni koddan doğrulanır).

Kullanım: python3 -I ekonomi_500.py <oyun.html> <cikti.json>
Ölçülenler: XP ihtiyacı, günlük sabit kaynaklar (deterministik), ana altın/toz lavaboları.
Rastgele ve oyun süresine bağlı kaynaklar (B1 öldürme başı altın) ayrı satırda "öldürme başı" olarak verilir.
"""
import json, re, sys

html, out = sys.argv[1], sys.argv[2]
s = open(html, encoding='utf-8', errors='replace').read()

def must(txt):
    if txt not in s:
        raise SystemExit('FORMÜL KODDA YOK (değişmiş olabilir): ' + txt)

# --- formüller (kodla birebir) ---
must('function km335Cost(k){const d=itemdefs[state.equipment[k]],t=(d&&d.tier)||1,l=km335Lv(k);return {gold:20*(l+1)*t,toz:1+l}}')
must('function km3163Cap(d){return Math.min(100,Math.max(10,5*(d?.tier||1)));}')
must('const KM3163_REQ=[0,1,6,11,16,21,...Array.from({length:19},(_,i)=>50+i*25)];')
must('function km334Cost(kind){const l=kind===\'pet\'?(state.petLv||1):(state.mountLv||1);return {gold:40*l,toz:2*l}}')
must('KM334_CMAX=10;')
must('function km333Cost(id){const l=km333Lv(id);return {gold:30*l,toz:l}}')
must("return {gold:150+8*lv,dust:12+Math.floor(lv/4)")          # Hazine Mahzeni
must("return {gold:240,dust:22,slot:")                           # Demir Mahzen
must("return {gold:Math.floor(lv*L.gold),dust:L.mb+Math.floor(lv/50)*L.m50")  # B1/B2/B3
must("KM27_LOOT=Object.freeze({'1':{gear:30,rar:[40,30,18,9,3],gold:1,mb:1,m50:1,ex:0}")
must('function km3165Need(l){return l>=100?0:47500+(l-1)*950;}')
must("const KM335_LVREW=[{lv:5,coin:150,mat:4,gear:0},{lv:10,coin:300,mat:8,gear:3},{lv:15,coin:500,mat:12,gear:4}]")

need = json.loads('[' + re.search(r'const KM29=Object\.freeze\(\{v:29,kref:Object\.freeze\(\[[^\]]*\]\),need:Object\.freeze\(\[([0-9,]+)\]', s).group(1) + ']')
tasks = re.search(r'const KM3131_TASKS=Object\.freeze\((\[.*?\])\);', s).group(1)
rews = re.search(r'const KM3131_REWARDS=Object\.freeze\((\[.*?\])\);', s).group(1)
gold_tasks = sum(int(x) for x in re.findall(r'gold:(\d+)', tasks))
gold_day_rew = sum(int(g) for t, g in re.findall(r"type:'(day)',(?:need:\d+,)?gold:(\d+)", rews))

REQ = [0, 1, 6, 11, 16, 21] + [50 + i * 25 for i in range(19)]
def tier(l):
    t = 1
    for i in range(2, len(REQ)):
        if l >= REQ[i]: t = i
    return t
def cap(t): return min(100, max(10, 5 * t))
SLOTS = 10

rows = []
for L in [1, 25, 50, 100, 150, 200, 300, 400, 500]:
    t = tier(L); c = cap(t)
    forge_gold = sum(20 * (l + 1) * t for l in range(c)) * SLOTS
    forge_dust = sum(1 + l for l in range(c)) * SLOTS
    # günlük deterministik kaynaklar (hak/kota tam kullanılırsa)
    daily = gold_tasks + gold_day_rew
    res = 2 * (150 + 8 * L) if L >= 25 else 0
    res_d = 2 * (12 + L // 4) if L >= 25 else 0
    gear = 2 * 240 if L >= 50 else 0
    day_gold = daily + res + gear
    day_dust = (4 + 5 + 6 + 3 + 4 + 8 + 10) + res_d + (2 * 22 if L >= 50 else 0)
    b1_gold = L * 1; b1_dust = 1 + (L // 50) * 1
    # kademeli yol: her kademe yükseldikçe yalnız yeni açılan +seviyeler o kademenin fiyatıyla alınır (gerçekçi en düşük)
    path_gold = path_dust = 0; prev = 0
    for tt in range(1, t + 1):
        cc = cap(tt)
        path_gold += sum(20 * (l + 1) * tt for l in range(prev, cc)) * SLOTS
        path_dust += sum(1 + l for l in range(prev, cc)) * SLOTS
        prev = max(prev, cc)
    rows.append(dict(seviye=L, kademe=t, guclendirme_tavani=c,
        tam_guclendirme_altin=forge_gold, tam_guclendirme_toz=forge_dust,
        gunluk_sabit_altin=day_gold, gunluk_sabit_toz=day_dust,
        gun_altin=round(forge_gold / day_gold, 1), gun_toz=round(forge_dust / day_dust, 1),
        b1_oldurme_altin=b1_gold, b1_oldurme_toz=b1_dust,
        b1_oldurme_gerekli=round(forge_gold / b1_gold),
        kademeli_yol_altin=path_gold, kademeli_yol_toz=path_dust,
        kademeli_gun_altin=round(path_gold / day_gold, 1), kademeli_gun_toz=round(path_dust / day_dust, 1)))

xp500 = sum(need[1:500]); peri = sum(47500 + (l - 1) * 950 for l in range(1, 100))
res = dict(kaynak=html.split('/')[-1], xp_1_500=xp500, xp_peri_1_100=peri,
    sabit_lavabolar=dict(pet_tam=sum(40 * l for l in range(1, 10)), binek_tam=sum(40 * l for l in range(1, 10)),
        beceri_tam_4=4 * sum(30 * l for l in range(1, 10)), seviye_odulu_son_seviye=15),
    gunluk_gorev_altin=gold_tasks, gunluk_odul_altin=gold_day_rew, tablo=rows)
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
print('XP 1→500:', xp500, '| Peri 1→100:', peri)
print('Sv  kad tavan  kademeli_altın günlük_altın gün(altın) kademeli_toz günlük_toz gün(toz) | hepsi_bu_kademe_altın')
for r in rows:
    print(f"{r['seviye']:>3} {r['kademe']:>3} {r['guclendirme_tavani']:>5} {r['kademeli_yol_altin']:>14,} {r['gunluk_sabit_altin']:>11,} {r['kademeli_gun_altin']:>9} {r['kademeli_yol_toz']:>11,} {r['gunluk_sabit_toz']:>9} {r['kademeli_gun_toz']:>7} | {r['tam_guclendirme_altin']:>12,}")
