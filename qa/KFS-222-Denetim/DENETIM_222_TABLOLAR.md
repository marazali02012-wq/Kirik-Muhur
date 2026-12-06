# 222 KFS denetimi — üretilmiş tablolar

Kaynak: `SISTEM_MATRISI.csv`, `kanit/ekonomi_500.json`, `denetim_sonucu.json`. Kontrol 178, hata 0.

## TAM (12)

### S03 — Hikâye kartı, bölüm geçişi, bölge sineması

- **Referans ekran:** 004 027 071 142
- **Kod konumu:** KM201_CHAPTERS (bölüm kartları), KM3147_CHAPTERS, ana hikâye 46 görev.
- **Doğrulanan işaret:** KM201_CHAPTERS ; KM3147_CHAPTERS
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** Mevcut Q01 doğal zincir testleri (qa/P0-Q01-Dogal-Zincir).
- **Aşama:** —

### S04 — Dış HUD ve sistem açılış ikonları

- **Referans ekran:** 005 046 067 114 134
- **Kod konumu:** HUD: harita/çanta/karakter/beceri/görev, boss/zindan/arena/etkinlik, çiçek menü (yükselt/sadık/gelişim). Açılış koşulları km203Rule ile gerçek.
- **Doğrulanan işaret:** km3106BossBtn ; km3124EventBtn ; flowerMenu ; km203Rule
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** qa/V29-Gorsel-Icerik HUD piksel farkı 0 (V29d).
- **Aşama:** —

### S05 — NPC konuşması, ödül bildirimi, otomatik devam

- **Referans ekran:** 006 007 049 061 062
- **Kod konumu:** km325 ödül kuyruğu (km325RewardOk), NPC teslim; çift ödül engeli.
- **Doğrulanan işaret:** km325RewardOk ; km325RewardOpen
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** qa/FBX15-P0-Odul-Sirasi, Q02 ödül sırası testleri.
- **Aşama:** —

### S07 — Çanta, depo, eritme, düzenle

- **Referans ekran:** 008 009 070 132
- **Kod konumu:** Çanta 84 / depo 72 (KM200_RULES kademeli açılış), tür sekmeleri, Erit (km199SmeltPlan), Düzenle.
- **Doğrulanan işaret:** KM200_RULES ; KM364_DEPOT_CAP ; km199SmeltPlan
- **Eksik:** Dekor/set taşı sekmesi yok (veri yok).
- **Çözüm:** S12/S25 verisi gelince sekme eklenir.
- **Kabul testi:** qa/3.231 çanta testleri.
- **Aşama:** —

### S20 — Pasif beceri kitapları (kule/seviye şartlı)

- **Referans ekran:** 077
- **Kod konumu:** KM194_BOOKS 12 kitap, Sv50+ ve kule katı şartı.
- **Doğrulanan işaret:** KM194_BOOKS
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** Mevcut pasif testleri.
- **Aşama:** —

### S21 — Disiplin hedefleri (savunma eşiği) ve meydan okuma kitabı

- **Referans ekran:** 031 075 076
- **Kod konumu:** KM3166_TRIALS 8 disiplin, Sv20→500, savunma 35→1000.
- **Doğrulanan işaret:** KM3166_TRIALS
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** Mevcut disiplin testleri.
- **Aşama:** —

### S22 — Demirci / güçlendirme (yuva bazlı)  `[EKONOMI]`

- **Referans ekran:** 030 074
- **Kod konumu:** km335Cost: 20×(Sv+1)×kademe altın, 1+Sv toz; tavan min(100, 5×kademe) (km3163Cap); yuvaya işlenir.
- **Doğrulanan işaret:** km335Cost ; km3163Cap
- **Eksik:** EKONOMİ: Sv500 (kademe 24) 10 yuva +100 = 24,24 milyon altın; günlük sabit altın kaynakları ≈9 bin (ekonomi_500.json).
- **Çözüm:** Maliyet eğrisini kademe yerine yuva seviyesine bağla veya yüksek kademe için ayrı taş (Geliştirme Taşı — B2 zaten düşürüyor) iste; altın kısmını tavanla.
- **Kabul testi:** ekonomi_500.py: Sv500 tam güçlendirme / günlük kaynak ≤ 365 gün; düşük seviye maliyetleri değişmez.
- **Aşama:** A2

### S27 — Mühür Kulesi (500 kat), ilk zafer, kader açılımı

- **Referans ekran:** 055 056 057 058 059 068
- **Kod konumu:** KM3105_TOWER 500 kat, her 5. kat büyük boss, ödül km3107Loot (kat formülü).
- **Doğrulanan işaret:** KM3105_TOWER ; km3105Next
- **Eksik:** Kule sıralaması (S59).
- **Çözüm:** —
- **Kabul testi:** qa/11-Kule-500-Peri.
- **Aşama:** —

### S40 — Kişisel boss ve bilet

- **Referans ekran:** 157 203 204 205 · önceki: KFS-E19
- **Kod konumu:** B3 (KM27_DEFS z=3), KM3103_DAILY_TICKETS, 2 bilet giriş (qa/P4).
- **Doğrulanan işaret:** KM3103_DAILY_TICKETS
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** qa/P4-Kisisel-Boss-Bileti, V27.
- **Aşama:** —

### S49 — Ödül merkezi

- **Referans ekran:** — (yalnız önceki denetim) · önceki: G04
- **Kod konumu:** event131 hazır/alındı/süresi geçti, Hepsini al.
- **Doğrulanan işaret:** KM3131_REWARDS
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** qa/G04-Odul-Merkezi.
- **Aşama:** —

### S54 — Çevrim dışı eğitim

- **Referans ekran:** 156 · önceki: KFS-E23
- **Kod konumu:** KM121: Sv10, en çok 1200 dk (20 saat), 5 dk eşiği, XP km121Rate.
- **Doğrulanan işaret:** KM121 ; km121Rate ; km121Claim
- **Eksik:** Süre kartı yok (ekonomi kararı).
- **Çözüm:** —
- **Kabul testi:** qa/12.1-Cevrimdisi-Egitim.
- **Aşama:** —

### S55 — Uçan ayakkabı (görev hedefine ışınlanma)

- **Referans ekran:** 161 · önceki: KFS-E15
- **Kod konumu:** KM1010, en çok 99.
- **Doğrulanan işaret:** KM1010 ; km1010Why
- **Eksik:** —
- **Çözüm:** —
- **Kabul testi:** qa/10.1-Ucan-Ayakkabi.
- **Aşama:** —

## KISMİ (31)

### S02 — Karakter seçimi ve yuvaları

- **Referans ekran:** 045
- **Kod konumu:** 3 sınıf (guardian/scout/weaver), cinsiyet ve saç seçimi; tek kayıt yuvası (SAVE_V32).
- **Doğrulanan işaret:** KM331_NAMES ; KM3135_NAMES ; SAVE_V32
- **Eksik:** Birden çok karakter yuvası yok (bilinçli: kayıt mimarisi değişmeden sahte yuva eklenmez).
- **Çözüm:** Çoklu yuva yalnız sunucu hesabıyla (km_character tablosu); yerelde tek yuva kalır.
- **Kabul testi:** Sunucuda 2 karakter → giriş ekranında 2 yuva, birinin kaydı diğerini etkilemez; yerel kayıt anahtarı değişmez.
- **Aşama:** A0

### S06 — Ana/yan görev, toplama, gelişim yolu hedefleri  `[ILERI]`

- **Referans ekran:** 026 047 073 074 088 090 091
- **Kod konumu:** 46 ana görev, 12 yan görev (KM324_SIDE_TASKS), gelişim hedefleri KM3142_GOALS (2→4 ekipman +10; ref 074/091 mantığı).
- **Doğrulanan işaret:** KM324_SIDE_TASKS ; KM3142_GOALS ; KM323_STORY
- **Eksik:** Ana hikâye 46. görevde (≈Sv50) biter; Sv50–500 arasında ana görev yok. Görev #14 (bölge zincirleri) açık.
- **Çözüm:** Bölge 2–7 için özgün görev zincirleri (BOSS-E08 planı), her zincir kendi bölge bossuna ve kilit açılışına bağlı; görev XP'si KM29 eğrisinin %25–35'i.
- **Kabul testi:** Sv50→500 her 25 seviyede en az 1 ana görev; zincir sonu ödülü tek; kayıt yeniden açılınca sayaç aynı.
- **Aşama:** A4

### S08 — Posta

- **Referans ekran:** 010
- **Kod konumu:** Yerel "Ödül postası": dolu çantada kazanılan ekipman saklanır. Sunucu postası yok.
- **Doğrulanan işaret:** Ödül postası · oyun içi: mail=Sunucu gerekli
- **Eksik:** Sistem mesajı, ekli ödül, saklama süresi (sunucu).
- **Çözüm:** A6: km_mail tablosu, tek teslim makbuzu (km_receipt).
- **Kabul testi:** Aynı posta ödülü iki cihazdan alınamaz; süre dolunca ödül kaybolmaz, arşive düşer.
- **Aşama:** A6

### S09 — Eşya kartı, karşılaştırma, rastgele üstün nitelik

- **Referans ekran:** 012 200 · önceki: KFS-E04,E06
- **Kod konumu:** Eşya kartı/karşılaştırma (km215Stats); kritik ve zırh kırma gerçek formülde.
- **Doğrulanan işaret:** km215Stats ; km215Damage · yokluğu doğrulanan: Üstün özellik
- **Eksik:** Eşya başına rastgele üstün nitelik (ör. %saldırı, düşme şansı) yok.
- **Çözüm:** Yalnız savaş motorunun desteklediği iki nitelikle (kritik, zırh kırma) 0–3 rastgele satır; ganimet anında sunucu/yerel tohumla sabitlenir.
- **Kabul testi:** Aynı eşya kaydedilip açılınca nitelikler aynı; karşılaştırma farkı gerçek hasarla eşleşir (km215Damage).
- **Aşama:** A2

### S10 — Rol ekranı, temel/üstün özellikler

- **Referans ekran:** 013 152 208 · önceki: KFS-E04
- **Kod konumu:** Kahraman defteri: saldırı/savunma/can/mana/hız + kritik/zırh kırma.
- **Doğrulanan işaret:** km3143Rank ; km3143Costume ; km3143Wing
- **Eksik:** İsabet, kaçma, kritik direnci, hasar azaltma yok (savaş motorunda karşılığı yok; eklenmemesi doğru).
- **Çözüm:** Yeni nitelik ancak savaş formülüne eklenince gösterilir; önce hasar azaltma (savunmadan ayrı) tasarımı.
- **Kabul testi:** Gösterilen her nitelik km215Damage çıktısını değiştirir; 0 değerli nitelik gösterilmez.
- **Aşama:** A2

### S11 — İtibar/ustalık ilerlemesi (Wuxun) ve kahraman jetonu

- **Referans ekran:** 014 176 · önceki: KFS-E05
- **Kod konumu:** Terfiler: 9 kademe Sv15→500 + ana görev şartı (KM3135_RANKS), stat ödülü.
- **Doğrulanan işaret:** KM3135_RANKS
- **Eksik:** Terfi malzemesi ve güç eşiği yok; itibar ayrı ilerleme değil.
- **Çözüm:** Terfiye özgün "Mühür Nişanı" malzemesi (boss B1/B2 ganimeti) ve güç eşiği; malzeme yoksa terfi kilitli.
- **Kabul testi:** Malzeme 0 → terfi düğmesi kapalı, sebep yazılı; terfi sonrası nişan doğru adet düşer.
- **Aşama:** A5

### S12 — Dekor koleksiyonu (kıyafet, silah görünümü, formasyon, çerçeve, balon, pelerin)  `[ILERI]`

- **Referans ekran:** 015 016 017 018 019 020 025
- **Kod konumu:** Kostüm: 2 pelerin, yalnız görünüm (KM3134_C). Diğer 5 kategori yok; koleksiyon bonusu yok.
- **Doğrulanan işaret:** KM3134_C · yokluğu doğrulanan: Formasyon ; Çerçeve ; Balon · oyun içi: costumes=Mekanik hazırlanıyor
- **Eksik:** Koleksiyon bonusu, kategori sekmeleri, elde etme kaynağı.
- **Çözüm:** 4 kategori (pelerin, silah görünümü, çerçeve, aura halkası); her öğe küçük kalıcı bonus; kaynak boss/kule/başarı. Görünüm statı değiştirmez, koleksiyon bonusu ayrı.
- **Kabul testi:** Öğe aç → bonus bir kez eklenir; gizle görünümü kaldırır ama bonusu kaldırmaz; kayıt göçü eski 2 pelerini korur.
- **Aşama:** A3

### S14 — Pet (yoldaş): seviye, yıldız, beceri, şekil, evrim/ekipman  `[ILERI]`

- **Referans ekran:** 022 023 024 106 173 · önceki: KFS-E07
- **Kod konumu:** Ruh Tilkisi (KM337, 4. görev), Sv1–10 (KM334_CMAX=10), 3 beceri Sv3/6/9; maliyet km334Cost 40×Sv altın.
- **Doğrulanan işaret:** KM337 ; KM334_CMAX ; km334Cost ; km334PetDmg · oyun içi: petevo=Mekanik hazırlanıyor
- **Eksik:** Seviye tavanı 10, karakter 500. Evrim, pet ekipmanı, şekil yok. İkinci pet yok.
- **Çözüm:** Pet tavanı aşama×yıldız (10 aşama × 10 yıldız) — KM29_MAT "Tilki Evrim Özü" (B2 düşüşü zaten var) aşama geçişini besler.
- **Kabul testi:** Sv10 → evrim düğmesi; Evrim Özü yeterli → aşama +1, beceri gücü artar; özü yetersiz → hiçbir şey düşmez.
- **Aşama:** A3

### S15 — Binek: kazanım, sürüş, seviye, ekipman, evrim  `[ILERI]`

- **Referans ekran:** 048 050 051 052 105 188 · önceki: KFS-E08
- **Kod konumu:** Ay Işığı Geyiği (8. görev), sürüş hız çarpanı (km334MountMul), Sv1–10.
- **Doğrulanan işaret:** km334MountMul ; KM3169_RIDE_ART · oyun içi: mountevo=Mekanik hazırlanıyor
- **Eksik:** Tavan 10; binek ekipmanı ve evrim yok. "Geyik Evrim Özü" (B2 düşüşü) yalnız binek seviye yükseltmesinde ruh tozunun yerine 1 adet harcanır (km334CanUp/km334PetUp); binek Sv10 olunca malzemenin kullanım yeri biter → İLERİ+EKONOMİ.
- **Çözüm:** Binek evrimi: Geyik Evrim Özü tüketen aşama sistemi (S14 ile aynı motor); 10. seviye sonrası özün yeni tüketicisi.
- **Kabul testi:** Binek Sv10 iken mount_evo > 0 → evrim aşaması mümkün ve mat29.mount_evo doğru azalır; Sv<10 iken mevcut toz ikamesi değişmez.
- **Aşama:** A3

### S16 — Kanat: kazanım, yükseltme, gizle, şekil, beceri, boss şekilleri  `[ILERI]`

- **Referans ekran:** 072 078 151 196 197 198 209 · önceki: KFS-E09
- **Kod konumu:** 3 kanat (KM3134_W) Sv5/10/18 + 10. görev, tavan 10 (KM3134_MAX), gizle, şekil (km3157 yalnız görünüm). Kanat Özü B2 düşüşü.
- **Doğrulanan işaret:** KM3134_W ; KM3134_MAX ; KM207_WING_MISSION
- **Eksik:** Tavan 10; kanat becerisi yok; boss düşüşlü kanat şekli koleksiyonu yok; Kanat Özü tüketicisi yalnız yükseltme mi doğrulanmalı.
- **Çözüm:** Kanat aşaması (her 10 seviye bir aşama, aşama Kanat Özü ister) + boss B1 bölge 4–7 nadir kanat şekli (0/1 etkinleştirme, kalıcı bonus).
- **Kabul testi:** Şekil eşyası 0/1 → etkinleştir → bonus 1 kez; aynı şekil ikinci kez düşerse yığılmaz, Kanat Özü'ne dönüşür.
- **Aşama:** A3

### S18 — Birinci dönüş / sınıf ilerlemesi ve sınıf değiştirme

- **Referans ekran:** 172 207 · önceki: KFS-E11,E12
- **Kod konumu:** Terfiler stat verir (KM3135_RANKS); sınıf adı kademeyle değişir (KM3135_NAMES 3 kademe). Sınıf değiştirme yok.
- **Doğrulanan işaret:** KM3135_NAMES ; KM3135_RANKS · oyun içi: class2=Mekanik hazırlanıyor ; transform=Mekanik hazırlanıyor
- **Eksik:** Dönüşte yeni beceri/avatar/ekipman kademesi açılımı yok; sınıf değiştirme (atomik, ekipman dönüşümü) yok.
- **Çözüm:** Dönüş = terfi 3 (Sv60) ve 6 (Sv200): yeni beceri + görünüm; sınıf değiştirme yalnız sunucu onaylı atomik işlem (A6).
- **Kabul testi:** Dönüş sonrası yeni beceri listede; sınıf değişiminde kuşanılmış ekipman dönüşür, çanta değişmez, işlem yarıda kalırsa geri alınır.
- **Aşama:** A5

### S19 — Aktif beceriler, otomatik sıra, yetenek ağacı  `[ILERI]`

- **Referans ekran:** 011
- **Kod konumu:** 4 beceri (KM333_DEFS), seviye tavanı 10 (KM333_MAX), otomatik sıra 3 yuva; yetenek ağacı puanı Sv/5, en çok 45 (km3135Earn).
- **Doğrulanan işaret:** KM333_DEFS ; KM333_MAX ; KM3135_TAL ; km3135QuickTal · oyun içi: talent=Mekanik hazırlanıyor
- **Eksik:** Beceri tavanı 10 ve yetenek puanı 45 → Sv225 sonrası yeni puan yok; Sv8 sonrası yeni aktif beceri yok.
- **Çözüm:** Beceri tavanını terfi kademesine bağla (kademe×10); dönüşlerde 2 yeni beceri; yetenek puanı tavanı 100 (Sv500).
- **Kabul testi:** Sv225→230: yeni puan gelir; beceri tavanı terfi sonrası artar; mevcut kayıttaki beceri seviyeleri korunur.
- **Aşama:** A5

### S23 — Mücevher (elmas) işleme

- **Referans ekran:** 060 107 133 183 · önceki: KFS-E02
- **Kod konumu:** 3 tür (KM3133_TYPES), 12 seviye (KM3133_MAX), Sv4; yuva başına 1 mücevher.
- **Doğrulanan işaret:** KM3133_TYPES ; KM3133_MAX
- **Eksik:** Yuva başına çok mücevher, kademe şartlı ek yuva yok (VIP yuvası kopyalanmaz).
- **Çözüm:** Ekipman kademesi 5/10/15 ile 2./3./4. mücevher yuvası; aynı tür aynı yuvada bir kez.
- **Kabul testi:** Kademe 4 eşyada 2. yuva kilitli, kademe 5'te açık; eşya değişince mücevher çantaya döner.
- **Aşama:** A2

### S24 — Ekipman füzyonu, yıldız/renk, özel geçiş taşları

- **Referans ekran:** 135 136 137 138 174 175 186 · önceki: KFS-E03
- **Kod konumu:** km3162Recipe; KM3164_STARS 1–5★ (Altın, Kızıl, Pembe, Prizmatik); tarif 3/5 girdi, başarı %100 (deterministik).
- **Doğrulanan işaret:** km3162Recipe ; KM3164_STARS
- **Eksik:** Özel taşla sınıf geçişi (ör. 3★ kızıl → kutsal) ve parça→eşya füzyonu (5 parça) yok.
- **Çözüm:** "Parça füzyonu" (aynı yuva 5 parça → eşya) B1 bölge 5–7 ganimetiyle; olasılık yok, sabit tarif.
- **Kabul testi:** 5 parça → 1 eşya; 4 parça → düğme kapalı; işlem atomik.
- **Aşama:** A2

### S25 — Setler ve set taşı

- **Referans ekran:** 165 · önceki: KFS-E06
- **Kod konumu:** Demirci › Setler sekmesi (mevcut set bonusu).
- **Doğrulanan işaret:** ⛨ Setler
- **Eksik:** Seçmeli set taşı kutusu yok.
- **Çözüm:** Seçmeli kutu: açmadan önce yuva seçimi; kaynak onur/başarı (S48).
- **Kabul testi:** Kutu aç → seçilen yuvaya taş; iptal → kutu kaybolmaz.
- **Aşama:** A5

### S26 — Kader taşları: yuva, yükselt, erit, füzyon, çıkar  `[ILERI]`

- **Referans ekran:** 063 064 065 092 093 094 095 190 · önceki: KFS-E14
- **Kod konumu:** KM3146_STONES 6 taş (biri çift nitelikli), 3 yuva (kule 1/3/5 kat), km3146Price, km3158 erit/üret defteri.
- **Doğrulanan işaret:** KM3146_STONES ; km3146Slots ; km3158Ledger
- **Eksik:** Yuva sayısı 3 (kule 500 kata kadar artmıyor) → İLERİ; çok nitelikli füzyon tarifi yok.
- **Çözüm:** Yuva: kat 5/50/100/200/300/400/500 ile 3→8; iki taş + özel taş → çift nitelik füzyonu.
- **Kabul testi:** Kat 50 zaferi → 4. yuva; füzyon girdileri düşer, çıktı tek.
- **Aşama:** A5

### S28 — İlahi silah, gizli silah, enstrüman, kadim silah koleksiyonu

- **Referans ekran:** 079 087 109 119 · önceki: EK05
- **Kod konumu:** İlahi Mühür (28. görev). Gizli silah, enstrüman ve 4 parçalı koleksiyon yok.
- **Doğrulanan işaret:** İlahi Mühür · oyun içi: hiddenweapon=Mekanik hazırlanıyor ; instrument=Mekanik hazırlanıyor
- **Eksik:** 4 parçalı ana-görev koleksiyonu (ref 087/119) ve gizli silah.
- **Çözüm:** Kadim silah koleksiyonu: 4 parça, her biri bölge zinciri sonu (S06) ödülü; set bonusu.
- **Kabul testi:** 3/4 parça → kısmi bonus yok, 4/4 → bonus; parça ikinci kez verilmez.
- **Aşama:** A5

### S29 — Meridyen (boss kaynaklı nitelik düğümleri)  `[ILERI]`

- **Referans ekran:** — (yalnız önceki denetim) · önceki: WEB-157
- **Kod konumu:** KM3149_NODES 6 düğüm, kaynak elit+dünya boss zaferi.
- **Doğrulanan işaret:** KM3149_NODES
- **Eksik:** 6 düğüm Sv500 için kısa.
- **Çözüm:** Düğüm halkaları (her halka 6 düğüm, Sv100 başına 1 halka).
- **Kabul testi:** Halka 2 Sv100 öncesi kilitli.
- **Aşama:** A5

### S30 — Ruh donanımı  `[ILERI]`

- **Referans ekran:** — (yalnız önceki denetim) · önceki: WEB-156/161
- **Kod konumu:** KM3151_ITEMS 4 parça, 34. görev.
- **Doğrulanan işaret:** KM3151_ITEMS · oyun içi: spirit=Kilitli · 34. ana görev ödülü · İlahi Mühür
- **Eksik:** 4 parça, tavan KM3151_CAP=5.
- **Çözüm:** Bölge bossu başına parça seti.
- **Kabul testi:** —
- **Aşama:** A5

### S34 — Peri (500 sonrası 100 seviye)  `[ILERI]`

- **Referans ekran:** — (yalnız önceki denetim) · önceki: 001
- **Kod konumu:** KM3165 Peri 1–100, km3165Need; sunucu km_peri_ascend.
- **Doğrulanan işaret:** km3165Need ; km3165San
- **Eksik:** Peri donanımı/bossları/teknikleri yalnız plan (KM3166_PLAN perigear/periboss/periskill/perifinal).
- **Çözüm:** Bölge 7 (Peri Diyarı, KM27_REG) boss ailesi + peri donanım kademesi.
- **Kabul testi:** Peri 1 öncesi bölge 7 kilitli (km27RegLocked).
- **Aşama:** A5

### S36 — XP zindanı (deneme alanı), bilet, ilham

- **Referans ekran:** 122 123 124 125 129 130 160 · önceki: KFS-E16,E17
- **Kod konumu:** KM3132_XPD, 4 zorluk (KM3132_DIFF), günde 2 hak, Sınav Mührü (KM1103: 10 kırık → bilet).
- **Doğrulanan işaret:** KM3132_XPD ; KM3132_DIFF ; KM1103 · yokluğu doğrulanan: İlham
- **Eksik:** Savaş içi ilham (altınla hasar artışı) yok.
- **Çözüm:** İlham: yalnız altınla, koşu başına en çok 10 kez, +%10 hasar; sunucu doğrulamalı (km_run).
- **Kabul testi:** İlham 11. kez reddedilir; altın yetersizse düşmez; yenilgide iade yok, kayıtta tek.
- **Aşama:** A4

### S37 — Kaynak zindanları ve zorluk kademeleri  `[ILERI]`

- **Referans ekran:** 191 192 · önceki: KFS-E16
- **Kod konumu:** Hazine Mahzeni (KM1101_RES, Sv25, 2/gün, altın 150+8×Sv), Demir Mahzen (KM3167_GEAR).
- **Doğrulanan işaret:** KM1101_RES ; KM3167_GEAR
- **Eksik:** Kaynak zindanlarında zorluk seçimi yok (yalnız XP içeriğinde var; zorluk XP çarpanı ×1–1,8 ve yalnız bir kerelik ilk zafer altın/toz verir, tekrar ödülü değişmez); pet malzemesi zindanı yok; Demir Mahzen kademesi Sv100'de sabitleniyor (km3107Loot) → İLERİ.
- **Çözüm:** KM3132_DIFF zorluklarını kaynak zindanlarına da uygula; Demir Mahzen kademe sınırını kaldır.
- **Kabul testi:** Sv300 oyuncu Demir Mahzen'den kademe>9 eşya alır; zorluk Sv şartı uygulanır.
- **Aşama:** A4

### S39 — Dünya/elit boss katmanları, yeniden doğma, ganimet günlüğü

- **Referans ekran:** 082 143 144 145 146 147 148 149 150 199 201 202 206 · önceki: KFS-E18,E20
- **Kod konumu:** Yerel: Kül Lordu (elit), Kadim Kolos (dünya, 1800 sn doğma); V27 B1/B2 bölge 1–7 aileleri (KM27_DEFS), ganimet günlüğü 30 kayıt (km27Log). Sunucu: km_boss_* tabloları.
- **Doğrulanan işaret:** KM27_DEFS ; km27Log ; KM3104_WORLD ; KM3102_ELITE · oyun içi: worldboss=Sunucu gerekli
- **Eksik:** Bölge 3–7 için 19 boss ailesi eksik (qa/V29-Denetimler); ortak dünya bossu istemciye bağlı değil.
- **Çözüm:** BOSS-E08 planındaki 19 aile; ortak boss A6.
- **Kabul testi:** Her bölgede ≥3 aile; hak bitince hasar 0 (sunucu testi boss.test.js).
- **Aşama:** A4

### S43 — Günlük görevler, aktiflik puanı, günlük ödül görevi  `[EKONOMI]`

- **Referans ekran:** 096 097 098 220 221 222 · önceki: KFS-E28
- **Kod konumu:** KM3131_TASKS 3 görev/100 puan, haftalık 700; günlük av emirleri KM122 (3 emir).
- **Doğrulanan işaret:** KM3131_TASKS ; KM3131_REWARDS ; KM122
- **Eksik:** Ödül altını sabit (30–100) → Sv100+ için anlamsız; 20 turluk günlük görev yok (#14); etkinlik türü 3.
- **Çözüm:** Günlük ödüller km29Scale ile seviyeye ölçeklensin; aktiflik kaynakları XP/kaynak zindanı, boss, kule eklensin.
- **Kabul testi:** ekonomi_500.json: günlük ödül/Sv seviye maliyeti oranı Sv1 ve Sv500'de aynı bantta.
- **Aşama:** A1

### S44 — Akın (temizlenmiş içerik hızlı tamamlama)

- **Referans ekran:** 099 163 · önceki: KFS-E28
- **Kod konumu:** KM206 sweep: Hazine/Demir Mahzen, yalnız ilk zafer sonrası.
- **Doğrulanan işaret:** km206Sweep
- **Eksik:** XP zindanı ve kişisel boss için akın yok.
- **Çözüm:** Akın ödülü = son zaferin %80'i; hak düşer.
- **Kabul testi:** qa/P1-Akin-Hizli-Tamamlama.
- **Aşama:** A1

### S45 — Etkinlik takvimi (saat×gün)

- **Referans ekran:** 127 220 221 222 · önceki: KFS-E29
- **Kod konumu:** G01 takvim: haftalık giriş takvimi + Türkiye saati (km205Clock).
- **Doğrulanan işaret:** km205Clock
- **Eksik:** Saatli etkinlik yok (çevrim içi etkinlikler sunucu).
- **Çözüm:** Yerel saatli etkinlik (ör. 2 saatlik Hazine saati) sunucu saatiyle.
- **Kabul testi:** qa/G01-Etkinlik-Takvimi.
- **Aşama:** A1

### S46 — Giriş ödülleri: 7 gün, aylık, toplam giriş

- **Referans ekran:** 032 042 066
- **Kod konumu:** Günlük giriş ödülü + haftalık 3/5 giriş (KM3131_REWARDS).
- **Doğrulanan işaret:** KM3131_REWARDS · yokluğu doğrulanan: Aylık giriş
- **Eksik:** Yeni oyuncu 7 günü ve ay içi 2/7/14/21/28 eşikleri yok.
- **Çözüm:** Aylık giriş defteri (gün sayısı, eşik ödülleri, kaçırılan gün geri alınmaz).
- **Kabul testi:** Saat geri alınınca gün sayısı artmaz (km3131Blocked).
- **Aşama:** A1

### S47 — Seviye ödülleri  `[ILERI+EKONOMI]`

- **Referans ekran:** 043 044 080
- **Kod konumu:** KM335_LVREW yalnız Sv5/10/15.
- **Doğrulanan işaret:** KM335_LVREW
- **Eksik:** Sv15–500 arası seviye ödülü yok.
- **Çözüm:** Her 25 seviyede ödül (kademe ekipmanı + malzeme), Peri her 10 seviye.
- **Kabul testi:** Sv25 ödülü tek; eski kayıtta geçilmiş seviyeler ödül merkezinde "hazır".
- **Aşama:** A1

### S51 — Para birimleri ve ayrı defterler

- **Referans ekran:** 177 · önceki: KFS-E25
- **Kod konumu:** Altın, ruh tozu, Sınav Mührü, Uçan Ayakkabı, B2 malzemeleri (KM29_MAT).
- **Doğrulanan işaret:** KM29_MAT ; km213WalletPlan · yokluğu doğrulanan: Onur jetonu ; bağlı altın
- **Eksik:** Onur/etkinlik puanı yok (mağaza ve arena gelince).
- **Çözüm:** S50/S41 ile birlikte.
- **Kabul testi:** Her para birimi ayrı defter satırı.
- **Aşama:** A2

### S64 — Ayarlar (ses, görüntü, dil, çevrim dışı tercih)

- **Referans ekran:** 154
- **Kod konumu:** Portre → ayarlar: grafik ayarları; "Ses motoru ve diğer diller henüz hazır değil".
- **Doğrulanan işaret:** Ayarları aç ; DİL VE SES
- **Eksik:** Ses motoru yok.
- **Çözüm:** Ses gelince gerçek aç/kapat; işlevsiz düğme eklenmez.
- **Kabul testi:** —
- **Aşama:** A7

### S67 — Dünya haritası, rota, bölge 5–7 içeriği  `[ILERI]`

- **Referans ekran:** 026 053
- **Kod konumu:** 7 bölge haritası, hedefe yürü; bölge 5–7 kilitli; açık dünyada 4 sıradan yaratık türü (KM326_CREATURES).
- **Doğrulanan işaret:** KM317_WORLDS ; KM326_CREATURES
- **Eksik:** Sv50 sonrası açık dünya bölgesi ve yaratık çeşidi yok.
- **Çözüm:** Bölge 5–7 açık dünya (KM27_REG aralıkları) + bölge başına 2 yaratık türü.
- **Kabul testi:** Bölge 5 Sv301+ açılır; yaratık XP'si km29Scale.
- **Aşama:** A4

## EKSİK (2)

### S35 — Hikâye zindanı (dalga + boss, süreli)

- **Referans ekran:** 029 101
- **Kod konumu:** Ayrı hikâye zindanı yok; hikâye bossları açık dünyada (KM326_CREATURES story:true).
- **Doğrulanan işaret:** KM326_CREATURES · oyun içi: storydungeon=Mekanik hazırlanıyor
- **Eksik:** Süreli dalga zindanı ve çıkış/ödül ekranı.
- **Çözüm:** Mevcut km388 zindan motoru ile bölge zinciri sonu "hikâye mahzeni" (tek giriş, ilk zafer ödülü).
- **Kabul testi:** Görev zafer olmadan tamamlanmaz; çıkışta görev sayacı korunur.
- **Aşama:** A4

### S41 — Arena (rakip listesi, günlük hak, sıra ödülü)

- **Referans ekran:** 116 117 139 140 141 216 · önceki: KFS-E31
- **Kod konumu:** XP Arena PvE (KM3132_XPA, günde 3). Solo Arena plan; PvP sunucu.
- **Doğrulanan işaret:** KM3132_XPA · oyun içi: soloarena=Mekanik hazırlanıyor ; arena=Sunucu gerekli
- **Eksik:** Rakip kartı, sıra değişimi, günlük ödül kapanışı.
- **Çözüm:** Solo Arena: bot rakipler AÇIKÇA etiketli, yerel sıra; gerçek PvP A6.
- **Kabul testi:** Bot rakip "Eğitim rakibi" etiketli; hak 10→9 bir kez düşer.
- **Aşama:** A6

## YOK (13)

### S13 — Unvanlar

- **Referans ekran:** 021
- **Kod konumu:** Yalnız plan girişi (KM3123_PLANNED "title").
- **Doğrulanan işaret:** — · oyun içi: title=Mekanik hazırlanıyor
- **Eksik:** Unvan verisi, kazanım kaynağı, bonus.
- **Çözüm:** Başarı sistemine (S48) bağlı unvanlar; tek aktif unvan, bonus sabit.
- **Kabul testi:** Başarı tamamla → unvan açılır, kuşan → bonus 1 kez; değiştir → eski bonus düşer.
- **Aşama:** A5

### S17 — Şekil koleksiyonları (büyü, kadim asker, savaşçı özü)

- **Referans ekran:** 210 211 212 · önceki: KFS-E10
- **Kod konumu:** Plan girişi "Savaş ruhları" (warspirit).
- **Doğrulanan işaret:** — · oyun içi: warspirit=Mekanik hazırlanıyor
- **Eksik:** Koleksiyon, aktivasyon eşyası, döngü/kademe.
- **Çözüm:** S16 şekil motorunu 3 yeni katalogla genişlet; her öğe boss/kule kaynaklı.
- **Kabul testi:** Her katalogda öğe aç → bonus; dönüş kilidi (S18) açılmadan ileri kademe kapalı.
- **Aşama:** A5

### S31 — İç zırh katmanı (ayrı ekipman, sandık, soğuk dövme)

- **Referans ekran:** 166 167 168 169 170 187 · önceki: KFS-E13
- **Kod konumu:** Yalnız KM3166_PLAN satırı "İç zırh Sv75+".
- **Doğrulanan işaret:** KM3166_PLAN · yokluğu doğrulanan: innerArmor ; İç zırh yuvası
- **Eksik:** Tüm katman.
- **Çözüm:** Sv75+: 6 iç zırh yuvası, kaynak Demir Mahzen (B1 gearvault) ganimeti; soğuk dövme yalnız iç zırh malzemesi tüketir.
- **Kabul testi:** İç zırh malzemesi normal ekipmana harcanamaz; katman kaydı eski kayıtta boş başlar.
- **Aşama:** A5

### S32 — Canavar (pet) ekipmanı ve yüksek kutu

- **Referans ekran:** 185 189 · önceki: KFS-E07, EK02
- **Kod konumu:** Yok (petevo plan).
- **Doğrulanan işaret:** — · oyun içi: beast=Mekanik hazırlanıyor
- **Eksik:** Pet ekipmanı 5 yuva, parçalama.
- **Çözüm:** S14 evrimiyle birlikte; pet ekipmanı insan ekipmanından ayrı envanter.
- **Kabul testi:** Pet eşyası insan yuvasına takılamaz.
- **Aşama:** A5

### S33 — Dönüşüm ve dönüşüm setleri

- **Referans ekran:** — (yalnız önceki denetim) · önceki: WEB-163, EK04
- **Kod konumu:** Plan girişi transform.
- **Doğrulanan işaret:** — · oyun içi: transform=Mekanik hazırlanıyor
- **Eksik:** Tümü.
- **Çözüm:** Sv300+ (KM3166_PLAN satırı) — S18 dönüşünden sonra.
- **Kabul testi:** —
- **Aşama:** A5

### S48 — Başarılar (kategori puanı, eşik ödülü)

- **Referans ekran:** 040 041 120
- **Kod konumu:** Yalnız plan (KM3166_PLAN achievements).
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Başarı puanı
- **Eksik:** Tümü.
- **Çözüm:** Kategoriler: gelişim, yoldaş, günlük, mücadele; puan gerçek kayıtlardan (bossLife, tower, forge).
- **Kabul testi:** Puan kayıt değerlerinden yeniden hesaplanınca aynı.
- **Aşama:** A5

### S50 — Mağazalar (günlük sınırlı, altın, onur, etkinlik, haftalık)

- **Referans ekran:** 033 034 035 036 037 038 118 · önceki: KFS-E26
- **Kod konumu:** "Dükkan" plan girişi; mağaza yok.
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Satın Al · oyun içi: shop=Mekanik hazırlanıyor
- **Eksik:** Katalog, günlük/haftalık/kalıcı kota, ayrı para birimi.
- **Çözüm:** Ücretsiz para birimleriyle (altın, ruh tozu, sonra onur) mağaza; ürünler yalnız mevcut gerçek eşyalar; ödeme yok (T06).
- **Kabul testi:** Kota dolunca satın alma reddi; çanta doluysa altın düşmez; aynı istek iki kez işlenmez.
- **Aşama:** A2

### S52 — Sandıklar / kutular (seçmeli, rastgele)

- **Referans ekran:** 184 · önceki: KFS-E27
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Sandığı aç
- **Eksik:** Tümü.
- **Çözüm:** Önce seçmeli kutu (olasılıksız); rastgele kutu oran tablosu görünür olmadan eklenmez.
- **Kabul testi:** Açılış tek teslim.
- **Aşama:** A2

### S53 — EXP iksiri ve dünya seviyesi bonusu

- **Referans ekran:** 126 156 158 · önceki: KFS-E24
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · yokluğu doğrulanan: İksir ; iksiri
- **Eksik:** Süreli XP çarpanı, en yüksek çarpan önceliği, düşük iksirin dondurulması.
- **Çözüm:** İksir eşyası (×1,5 / ×2, 1 saat), sadece en yüksek etkin, diğeri donar; çevrim dışı eğitimde geçerli; kaynak günlük/etkinlik. Dünya seviyesi bonusu yalnız sunucu (A6).
- **Kabul testi:** İki iksir: yüksek olan işler, düşüğün süresi azalmaz; saat ileri alınınca süre ekstra azalmaz.
- **Aşama:** A1

### S56 — Kaynak kurtarma (kaçırılan günlük)

- **Referans ekran:** 128 · önceki: KFS-E28
- **Kod konumu:** Yok ("kurtar" yalnız kayıt kurtarma bağlamında).
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Kaynak Kurtar
- **Eksik:** Dünkü kullanılmayan hak defteri.
- **Çözüm:** Gün kapanışında kullanılmayan hak km3131 defterine yazılır; altınla %50 kurtarma, yalnız dün.
- **Kabul testi:** Gerçek defter yoksa kurtarma 0.
- **Aşama:** A1

### S57 — Hazine avı, anahtar, puan takası

- **Referans ekran:** 121 179 184 213 214 215 · önceki: KFS-E30
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Hazine Avı
- **Eksik:** Tümü.
- **Çözüm:** Onaysız şans/ödeme yok: yalnız oyun içi anahtar + sabit puan takası (oran yok). Karar O-listesine.
- **Kabul testi:** —
- **Aşama:** KARAR

### S58 — Sınırlı/festival etkinlikleri, üretim (takas tarifi)

- **Referans ekran:** 081 085 086 · önceki: EK01
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Festival ; Sınırlı Etkinlik
- **Eksik:** Dönemsel etkinlik motoru.
- **Çözüm:** Haftalık dönem + puan eşiği (km3131 motoru).
- **Kabul testi:** —
- **Aşama:** A5

### S65 — Ad değiştirme

- **Referans ekran:** 182 · önceki: KFS-E35
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · yokluğu doğrulanan: Ad Değiştir
- **Eksik:** —
- **Çözüm:** Sunucu benzersizlik kontrolü ile (A6); karakter kimliği değişmez.
- **Kabul testi:** —
- **Aşama:** A6

## SUNUCU (8)

### S01 — Duyuru, sunucu seçimi, yükleme/onarım

- **Referans ekran:** 001 002 003 155 · önceki: KFS-E36, EK06
- **Kod konumu:** Yerel: km3114 giriş ekranı, tek kayıt; km3177 güvenli kopya/kurtarma. Sunucu: online/ km_session_open, km_create_character (A0).
- **Doğrulanan işaret:** km3114Start ; km3177Block ; SAVE_V32 · oyun içi: account=Sunucu gerekli
- **Eksik:** Oyun içinde sunucu listesi, durum (iyi/meşgul/bakım), duyuru penceresi ve "onar" yok. Sunucu tarafı oturum/karakter var ama istemci bağlı değil.
- **Çözüm:** A0 istemci bağlantısı: giriş ekranına yalnız gerçek sunucudan gelen bölge listesi ve duyuru. Onar = sürüm/kayıt bütünlüğü kontrolü (km3177), ilerleme silmez. Sunucu yoksa liste gösterilmez.
- **Kabul testi:** Sunucu kapalı → liste yok, yerel oyun açılır. Sunucu açık → liste ve duyuru sunucudan; onar sonrası kayıt SHA aynı.
- **Aşama:** A0

### S38 — Takım zindanları (2 kişilik, ortalama seviye)

- **Referans ekran:** 100 193 194 195 · önceki: KFS-E21,E22
- **Kod konumu:** İstemci "Sunucu gerekli".
- **Doğrulanan işaret:** — · oyun içi: coopdungeon=Sunucu gerekli ; team=Sunucu gerekli
- **Eksik:** Oda, davet, giriş/ödül hakkı ayrımı.
- **Çözüm:** A6: km_run genişletmesi (çok oyunculu oda).
- **Kabul testi:** Giriş hakkı ve ödül hakkı ayrı sayaç; kopan oyuncu ödülü bir kez alır.
- **Aşama:** A6

### S42 — Takım turnuvası, kamp savaşı, çapraz sunucu, diriltme hapı

- **Referans ekran:** 153 171 178 217 218 219 · önceki: KFS-E32
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · oyun içi: crosswar=Sunucu gerekli ; crossdungeon=Sunucu gerekli
- **Eksik:** Tümü.
- **Çözüm:** A6 sonrası; kaynak gün çelişkisi (217 vs 218) kopyalanmaz.
- **Kabul testi:** —
- **Aşama:** A6

### S59 — Sıralamalar

- **Referans ekran:** 069 102 103 104 107 108 113
- **Kod konumu:** Sunucu: seviye sıralaması ve sezon ödülü (km_rank_level, km_rank_claim_reward). İstemci "Sunucu gerekli".
- **Doğrulanan işaret:** — · oyun içi: rank=Sunucu gerekli
- **Eksik:** İstemci bağlantısı; güç/kule/pet/binek kategorileri.
- **Çözüm:** A6: aynı km_rank motoruna kule katı ve güç kategorisi.
- **Kabul testi:** Sunucu ranking.test.js; sahte oyuncu yok.
- **Aşama:** A6

### S60 — Lonca

- **Referans ekran:** 089 181 · önceki: KFS-E34
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · oyun içi: guild=Sunucu gerekli
- **Eksik:** Tümü.
- **Çözüm:** A6.
- **Kabul testi:** —
- **Aşama:** A6

### S61 — Sosyal: arkadaş, hediye/çiçek, cazibe, ilişki, casus

- **Referans ekran:** 054 110 111 112 159 162 164 180 · önceki: KFS-E33
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · oyun içi: friends=Sunucu gerekli
- **Eksik:** Tümü; evlilik/çocuk kapsamı onay ister.
- **Çözüm:** A6, kapsam kararı O-listesine.
- **Kabul testi:** —
- **Aşama:** KARAR

### S62 — Takım kurma

- **Referans ekran:** 100
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · oyun içi: team=Sunucu gerekli
- **Eksik:** —
- **Çözüm:** A6.
- **Kabul testi:** —
- **Aşama:** A6

### S63 — Sohbet

- **Referans ekran:** 115
- **Kod konumu:** Yok.
- **Doğrulanan işaret:** — · oyun içi: chat=Sunucu gerekli
- **Eksik:** —
- **Çözüm:** A6 (denetim/engelleme ile).
- **Kabul testi:** —
- **Aşama:** A6

## KAPSAM_DISI (1)

### S66 — Ücretli paketler, yükleme hedefleri, VIP satışı

- **Referans ekran:** 028 039 083 084 131 · önceki: T06
- **Kod konumu:** Bilinçli olarak yok; VIP yalnız sunucuda kural (km27Vip()=0 yerelde).
- **Doğrulanan işaret:** km27Vip
- **Eksik:** —
- **Çözüm:** Uygulanmaz.
- **Kabul testi:** İstemci VIP yazamaz (V27 testi).
- **Aşama:** —

## Ekonomi tablosu (10 yuva, kademeli güçlendirme yolu)

| Sv | Kademe | Güç. tavanı | Kademeli yol altın | Günlük sabit altın | Gün (yalnız sabit gelir) | B1 öldürme (o seviyede) |
|---|---|---|---|---|---|---|
| 1 | 1 | 10 | 11,000 | 400 | 27.5 | 11,000 |
| 25 | 5 | 25 | 237,000 | 1,100 | 215.5 | 13,000 |
| 50 | 6 | 30 | 405,000 | 1,980 | 204.5 | 11,160 |
| 100 | 8 | 40 | 940,000 | 2,780 | 338.1 | 13,120 |
| 150 | 10 | 50 | 1,807,000 | 3,580 | 504.7 | 17,000 |
| 200 | 12 | 60 | 3,086,000 | 4,380 | 704.6 | 21,960 |
| 300 | 16 | 80 | 7,200,000 | 5,980 | 1204.0 | 34,560 |
| 400 | 20 | 100 | 13,922,000 | 7,580 | 1836.7 | 50,500 |
| 500 | 24 | 100 | 13,922,000 | 9,180 | 1516.6 | 48,480 |
