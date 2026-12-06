"""V29b 04_TAKIP.csv (S01–S26) + 222 denetimi (S01–S67) → V29b-Birlesik/04_TAKIP_GUNCEL.csv ve ESLEME.csv.
Eski sütunlar korunur; yalnız Mevcut_kanit_V29d, Esleme_222, Siniflama, Commit_test_kaniti, Son_durum doldurulur."""
import csv, sys, os
zipdir, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(os.path.join(zipdir, '04_TAKIP.csv'), encoding='utf-8-sig')))
K = '0aebca8 + bu commit; araclar/denetle.py 178/0, tablolar.js, sablon_doldur.py'
M = {
'S01': ('S04 S05 S06 S55', 'DOĞRULANMADI', 'Otomatik görev/NPC kodu var (S05 TAM). O6/O7 görev 13 ölüm riski bu denetimde yeniden koşulmadı. Fiziksel Android yok.', 'AÇIK — fiziksel test BEKLİYOR'),
'S02': ('S03 S06 S67', 'EKSİK/ONAY', '46 görev kodda; bölge 5–7 içeriği yok (S67 KISMİ); O29 planı onay bekliyor.', 'ENGEL — O29'),
'S03': ('S53 S54 S34', 'EKSİK', 'Çevrim dışı TAM (KM121 Sv10, 1200 dk). EXP iksiri YOK (kodda "İksir" 0). XP 1→500 = 36 699 366, Peri 9 310 950 (ekonomi_500.py). Yapay XP tavanı kodda yok (V29).', 'AÇIK — S53 A1'),
'S04': ('S07 S09 S10', 'DOĞRULANDI', 'Yıldız renkleri kullanıcı kuralıyla aynı: KM_GEAR_STAR_NAMES Beyaz/Turuncu/Kırmızı/Yeşil/Çok renkli (kmGearStar). KM3164_STARS içindeki eski n/c alanları (Altın/Kızıl/Pembe/Prizmatik) hiçbir yerde okunmuyor → ölü veri. 10 yuva (legs dahil). Çanta: "30 açık" eski; kullanıcı kararı 42 açık + 7×6 = 84 çanta, 42 + 5×6 = 72 depo (KM200_RULES, ANA_DUZEN 1058). R1–R24 kademe (KM332_TIER), nadirlik 1–5 ayrı alan.', 'O23 kapandı (görünen renk doğru); ölü alan temizliği nit'),
'S05': ('S22 S24', 'DENGE', 'Füzyon deterministik (%100, başarısızlık yok). Girdi: aynı yuva+kademe+nadirlik/yıldız, güçlendirilmemiş (km3162Eligible). 1★=3 Kadim, 2★/3★=5 (kolye/tılsım 2★=3). 4★ R≥12, 5★ R≥20. Güçlendirme yuvada (state.slotEn) → eşya değişince yatırım otomatik kalır; ayrı aktarım gerekmez. Güçlendirme gideri Sv300 kademeli 7,2 M altın (~1204 gün sabit gelir).', 'DENGE — O36'),
'S06': ('S23 S25 S26 S29 S30', 'EKSİK', 'Mücevher 3 tür × 12 sv (KM3133). Kader 6 taş, 3 yuva (kule 1/3/5). Set ve set taşı KISMİ. Meridyen 6 düğüm, ruh donanımı 4 parça.', 'AÇIK — A2/A5'),
'S07': ('S39', 'DENGE', 'B1: 8 aile Sv20–150, bölge 3–7 ailesi yok. Ücret 0/550/700/800/900/950/950, VIP4+ muaf (KM27.free). Günlük sınır yok. Ölçüm (10 000): ekipman %30, Kadim %0,9–1,1, 4★/5★ %0. Belirli yuva Kadim 3★ P50 6 226 / P90 20 680 öldürme (R10).', 'DENGE — bölge 3–7 O29'),
'S08': ('S39 S14 S15 S16', 'DENGE', 'B2: KM29_B2X aile başına 2 malzeme, her biri bağımsız %35 (ölçüm 0,345–0,358). Hak KM27.b2 = 2,2,2,2,3,3,4,4 (VIP0–7). Evrim özleri yalnız pet/binek Sv<10 iken toza ikame → Sv10 sonrası tüketici yok.', 'DENGE — O34'),
'S09': ('S40', 'DENGE', 'B3: günde 2 hak + 2 bilet (KM3103_COST), eski bilet korunur. Ekipman %70, Kadim %3,5. Belirli yuva Kadim 1★ P50 175 gün / P90 580 gün; 3★ P50 801 / P90 2 659 gün (2 giriş/gün).', 'DENGE — ödül hedefi onayı'),
'S10': ('S36 S37', 'DENGE', 'XP Zindanı 150 sn, günde 2; XP Arena 90 sn, günde 3. 4 zorluk: XP ×1/1,25/1,5/1,8 ve yalnız ilk zafer 400/1500/4000 altın. Kaynak zindanlarında zorluk yok. Arena O1 süresi yeniden ölçülmedi.', 'DENGE — O1'),
'S11': ('S27 S26 S34', 'DOĞRULANMADI', 'Kule 500 kat (KM3105_TOWER), kat Sv = 18+⌈(f−5)·482/495⌉ (kat 500 = Sv500), 5 katta bir büyük boss. Kule günlük ekipman: ≥5 kat → günde 1 parça, R = min(Sv, kat Sv) → R11–R24 için TEK kaynak. Doğal 500 kat koşusu yok.', 'AÇIK — doğal test'),
'S12': ('S37 S35 S28', 'EKSİK', 'Hazine Mahzeni Sv25 2/gün 150+8·Sv altın. Demir Mahzen Sv50 2/gün R = tier(min(Sv,100)) → R6–R8, nadirlik 4. Pet zindanı yok. Hikâye zindanı / uçurum / kesintisiz yer tutucu.', 'AÇIK — A4'),
'S13': ('S14 S32', 'İLERİ', 'Pet 1–10 (KM334_CMAX), 40·l altın, 2·l toz ya da 1 pet_evo. Evrim ve pet ekipmanı yok.', 'AÇIK — A3'),
'S14': ('S15', 'İLERİ', 'Binek 1–10, geyik özü toz ikamesi. Binek ekipmanı/evrim yok.', 'AÇIK — A3'),
'S15': ('S12 S13 S16 S17 S48', 'EKSİK', 'Kanat 3 tür × 10, Kanat Özü yükseltmede harcanır (km29Take wing_essence). Kostüm yalnız görünüm. Unvanlar YOK (yer tutucu görünür).', 'AÇIK — A3/A5'),
'S16': ('S18 S19 S20 S21 S10 S11', 'İLERİ', '9 terfi (KM3135_RANKS), 4 beceri × 10, yetenek 45 puan, 12 pasif kitap, 8 disiplin. Yetenek ağacının iç durum etiketi tutarsız (H01, oyuncuya görünmez).', 'AÇIK — H01 bir sonraki onaylı yamada'),
'S17': ('S28 S29 S30 S31 S33', 'ONAY', 'Meridyen ve ruh donanımı KISMİ; iç zırh, dönüşüm YOK; enstrüman/gizli silah/savaş ruhu yer tutucu.', 'ONAY/A5'),
'S18': ('S50 S51 S52 S22 S57 S66', 'EKSİK', 'Mağaza YOK, sandık YOK, ayrı defterler KISMİ. Gelir/gider tablosu: V29b-Birlesik/source_sink.csv. Sınav Mührü = 10 kırık + 200 sabit altın (KM1103, üretim ekranı); O27\'nin Sv×40 formülü V29d kodunda bulunamadı → O27 bu adayda geçerli değil, ana index için ayrıca doğrulanmalı.', 'AÇIK — A2, O36'),
'S19': ('S43 S44 S45 S46 S47 S49 S56 S58', 'EKONOMİ', 'Günlük 3 görev 40–60 altın, ödüller 30–200 sabit (KM3131). Takvim/ödül merkezi zamanlama regresyonu bu denetimde koşulmadı.', 'AÇIK — A1; regresyon DOĞRULANMADI'),
'S20': ('S59', 'SUNUCU', 'Sıralama yalnız sunucuda (migration 0005/0006); oyunda ekran yok (O33).', 'SUNUCU — A6'),
'S21': ('S01 S02 S65', 'ENGEL', 'Sunucu oturum/karakter RPC var; istemci bağlantısı yok; bulut ve iki cihaz yok.', 'ENGEL'),
'S22': ('S08 S61 S62 S63', 'SUNUCU', 'Posta yerel KISMİ; sohbet/arkadaş/takım sunucu gerekli; ilişki kapsamı O38.', 'SUNUCU/ONAY'),
'S23': ('S60 S38', 'SUNUCU', 'Lonca yok; yerel dünya bossu tek oyunculu (KM3104_WORLD yorumu: "no shared server").', 'KİLİTLİ — aşama 5'),
'S24': ('S41 S42 S50', 'SUNUCU', 'Solo Arena yer tutucu; onur/pazar yok. XP Arena PvE ayrı.', 'KİLİTLİ — aşama 5'),
'S25': ('S04 S12 S64', 'GÖRSEL', 'V29c/V29d parşömen arayüzü (O35). Referans görseli 47/222. 4 ekran genişliği raporları V29/V29b.', 'GÖRSEL — fiziksel BEKLİYOR'),
'S26': ('S01', 'ENGEL', 'Sürümler releases/ altında SHA/CRC; Drive yedeği yapılmadı (araç sınırı).', 'ENGEL — Drive'),
}
for r in rows:
    m = M[r['ID']]; r['Esleme_222'] = m[0]; r['Siniflama'] = m[1]; r['Mevcut_kanit_V29d'] = m[2]
    r['Commit_test_kaniti'] = K; r['Son_durum'] = m[3]
cols = list(rows[0].keys())
with open(os.path.join(out, '04_TAKIP_GUNCEL.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    c = csv.DictWriter(f, cols); c.writeheader(); c.writerows(rows)
# ters eşleme: 222 sistemlerinin her biri en az bir V29b satırına bağlı mı?
sys.path.insert(0, os.path.dirname(__file__)); import sistemler
used = {x for m in M.values() for x in m[0].split()}
ids = [s['id'] for s in sistemler.S]
miss = [i for i in ids if i not in used]
with open(os.path.join(out, 'ESLEME.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    c = csv.writer(f); c.writerow(['sistem_222', 'ad', 'V29b_satirlari'])
    for s in sistemler.S: c.writerow([s['id'], s['ad'], ' '.join(k for k, m in M.items() if s['id'] in m[0].split()) or 'YOK'])
print('satır', len(rows), 'V29b satırına bağlanmayan 222 sistemi:', miss); sys.exit(1 if miss else 0)
