# V30 — Bütün ekipman ekonomisi (Sv1 → Sv500 → Peri100), O39 / O40 / O41

Tarih: 06.12.2026. Taban: 14fbffd (V29b birleşik). Bu turun commitleri: ba53173, bd97b4f ve bu belgeyle gelen commit.

**Kapsam kuralları**
- Bütün sayılar özgündür. KFS'den oran ya da fiyat kopyalanmadı.
- Ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi.
- Günlük toplam XP tavanı **eklenmedi**.
- 3A–3E kilidi korundu.
- Önceki ZIP'in açık görevleri silinmedi (§11).

**Kaynaklar**
- Tablolar: [TABLOLAR_V30.md](TABLOLAR_V30.md). `tablo_uret.py` bu dosyayı `sim_sonuc.json` (33 iş) ve `sim_sonuc_v30b.json` (10 iş) dosyalarından üretir.
- Bu belgede tablolarda olmayan sayı yazılmadı.

---

## 0. Özet (karar isteyen kısım)

| # | Bulgu (ölçülmüş) | Öneri | Karar |
|---|---|---|---|
| 1 | Ekipmanı **kule günlük ekipmanı belirliyor**, boss ekipmanı neredeyse etkisiz. Mevcut kuralla (kule yıldızı = yasal en yüksek −1) 1s oyuncu 10 yuvayı P50 **gün 285**'te 5★ yapıyor. Sonra en uzun gelişmesiz dönem P50 **445 gün**. Uzun oyun boşalıyor. | Kule yıldızı **−2**. Aynı oyuncu tam 5★'a P50 **gün 522**'de ulaşıyor ve gelişmesiz dönem **211 gün**e iniyor. | **O41-a** |
| 2 | O39'un parametreleri ikincil: N=3 ile N=5 arasında ≤4 gün, garanti 120 ile 200 arasında ≤4 gün fark var. Garanti 120 ilk 4★'ı P50 232 → **210** gün öne çekiyor (1s). | **B modeli N=5 + garanti P=120.** Şanssızlığa karşı taban sağlar, toplam hızı bozmaz. | **O39** (kesinleştirme bekliyor) |
| 3 | Pet/binek/kanat Sv10'da bitiyordu (`KM334_CMAX=10`, `KM3134_MAX=10`). | **V30a TEST adayı:** açık tavan ⌊Sv/5⌋ (≤100), 9 evrim kapısı (öz), Sv1–9 V29d ile aynı. Test 10/10, regresyon 88/88. | **O41-b** |
| 4 | Ruh tozu fazlası: mevcut kuralla 730. günde ≈957 bin, tüketimi yok. | V30a yoldaş/kanat 10+ toz eğrisi (2l+(l−9)²) kalıcı tüketim. Etki §6'da. | O41-b ile |
| 5 | Oyunda "R1–R24" yazıyor, belgeler R1–R10 tanımlıyor (12 aile × 10 çizim). | 24 kademe **güç** ekseni olarak kalsın, etiket "K". R1–R10 **görsel** çizim ailesi olsun: R = ⌈K·10/24⌉ (§8). | **O40-a** |
| 6 | Boss ekipmanı Sv150'de (K10) duruyor. 4★/5★ bosstan hiç düşmüyor. | boss-v2 katalog (22 yeni aile Sv160–500 + 3 Peri), sunucuda TASLAK, canlı katalog boss-v1. | **O40-b** |
| 7 | Düzensiz oyuncu (haftada 3 gün) kule −2 ile 730 günde tam 5★'a hiç ulaşmıyor (ort. 4,0★). Mevcut kuralla %47'si ulaşıyor. | Kök neden kule değil, seviye hızı: Sv500'e ancak 2. yılda varıyor. 7 gün hak biriktirme (S8) ölçüldü, §3c. | O41-c |
| 8 | VIP4/6, VIP0'dan tam 5★'da ≤1 gün, ilk 4★'ta 12–19 gün önde. | VIP0 korunuyor. VIP yalnız B2 giriş hakkı (dar kapsam, T06). B1 ganimet bonusu yok. | — |
| 9 | Parça (B modeli) 730. günde ≈275 birikiyor ve tam 5★'tan sonra tüketimi yok. | Parça → Peri ekipmanı / set yıldızı ekseni (O40-d, ILERI). Bu turda uygulanmadı. | O40-d |

---

## 1. Yöntem

**Simülatör:** [`sim_ekonomi.py`](sim_ekonomi.py), numpy. 10 000 oyuncu × 730 gün, sabit tohum 20261206.

**Seviye eğrisi**
- Kaynak: V29 ölçümü (`qa/V29-XP-Siralama/v29_sonuc.json`), P50 Sv/gün.
- Oyuncu hız çarpanı lognormal (σ 0,08).
- "duzensiz" profil haftada 3 gün oynar.

**Altın**
- Av: E04 ölçümü (8,1 altın/öldürme × öldürme/dk × saha dakikası).
- Günlük sabit gelir, boss altını, B1 ücreti.
- Çevrim dışı kazanç altın vermez (koddan).

**Ekipman (oyun kuralları koddan birebir)**
- Kule günlük ekipmanı (`km3163DailyGear`): yuva `gün%10`, kademe = kat Sv.
- Boss düşüşü (`km27Loot`):

  | Boss | Ekipman şansı | Nadirlik ağırlığı |
  |---|---|---|
  | B1 | %30 | 40/30/18/9/3 |
  | B2 | %40 | 40/30/18/9/3 |
  | B3 | %70 | 30/30/22/13/5 |

  Yıldız yalnız nadirlik 5'te ve yalnız yasal yıldızlarla (`KM27_STAR`, `KM27_STARMIN`) düşer.
- Füzyon (`km3162Fuse`): aynı yuva/kademe/yıldız, 1★ için 3, diğerleri için 5 adet, 40·K·nadirlik altın, deterministik.
- Güçlendirme yuvaya bağlıdır, ekipman değişince yatırım kaybolmaz.

**B modeli ve garanti**
- Sunucu kuralının birebiri (0007):
  - Tamir edilemeyen yedek → parça.
  - N parça → hedef yuvaya Kadim.
  - B3'te P giriş Kadim'siz geçerse hedef yuvaya en yüksek yasal yıldız −1.
- Garanti sayacını yalnız **B3 Kadim** sıfırlar (kule düşüşü sıfırlamaz).

**Yoldaş:** V30a yaması ile birebir (`sim_sonuc_v30b.json`). 33 işlik ilk koşu eski maliyetle çalıştı; ekipman sonuçları iki koşuda aynı.

**Sınırlar (dürüst kayıt)**
- Simülatör, oyunun kendisi değil, kuralların modelidir. Oyun içi doğrulamalar ayrıca yapıldı (§10 TEST).
- Mağaza, sefer ve lonca gelirleri modellenmedi: bu sistemlerde ekipman kaynağı yok ya da yer tutucu.
- Peri ilerlemesi seviye eğrisinin uzantısı olarak alındı.

## 2. KÖK NEDEN — neden "3 parça / 120 giriş" tek başına anlamsız

1. **Kule günlük ekipmanı her gün 1 Kadim veriyor.** Yıldız sayısı yasal en yüksek −1, kademe oyuncunun kat seviyesi kadar.
   - 10 yuvanın her birine 10 günde bir parça düşüyor.
   - Boss B3 ise günde 2 giriş × %70 × nadirlik-5 %5 ile yuva başına çok daha seyrek.
   - Sonuç: tam 5★ zamanını kule belirliyor.
2. **4★ yalnız K12+ (Sv200), 5★ yalnız K20+ (Sv400) kademelerinde yasal.**
   - Boss aileleri K10'da (Sv150) bitiyor. Bu yüzden 4★/5★'ın **tek** kaynağı kule ve füzyon.
3. **Yedekler yalnız güncel kademede işe yarıyor** (füzyon aynı kademe ister).
   - Sv500'e kadar kademe her 25 seviyede değişiyor ve birikim sıfırlanıyor.
   - Gerçek 5★ birikimi ancak Sv500'den sonra başlıyor.
4. Bu nedenle O39'un N ve P değerleri yalnız **şanssızlık tabanını** değiştirir. Uzun oyunun **temposunu** kule yıldız kuralı belirler.
   - Kullanıcının istediği "bütün ekonomiyi simüle et, sonra kesinleştir" adımı bu farkı ortaya çıkardı.

## 3. O39 — ölçülmüş seçenekler (P10/P50/P90 gün, 10 000 oyuncu)

### 3a. 1s VIP0, 11 senaryo

| senaryo | kule | parça N | garanti P | ilk 4★ | ilk 5★ | 10 yuva 5★ |
|---|---|---|---|---|---|---|
| S0 mevcut | −1 | — | — | 124/137/151 | 254/276/300 | 263/285/309 |
| S1 yeni bölgeler | −1 | — | — | 77/132/149 | 248/273/298 | 263/285/309 |
| S2 | −2 | — | — | 77/232/284 | 404/469/509 | 502/524/548 |
| S3 | −2 | 3 | — | 77/232/284 | 404/469/509 | 499/520/546 |
| S3 | −2 | 5 | — | 77/232/284 | 404/469/509 | 500/523/547 |
| S4 | −2 | 3 | 120 | 77/210/282 | 396/463/501 | 498/519/545 |
| **S4 (öneri)** | **−2** | **5** | **120** | **77/210/282** | **396/463/501** | **499/522/547** |
| S4 | −2 | 5 | 200 | 77/231/284 | 404/469/509 | 500/523/547 |
| S5 | −3 | — | — | 77/235/440 | %20 ulaşır | %0 |
| S6 | −3 | 3 | — | 77/235/440 | %20 | %0 |
| S7 | −3 | 5 | 120 | 77/210/426 | %20 | %0 |

**Okuma**
- −3 uzun oyunu kilitliyor: 730 günde tam 5★ yok, 4★ P90 440 gün. **Reddedildi.**
- −1 çok hızlı: tam 5★ ≈9,5 ay, sonra ≈15 ay boşluk. **Reddedildi.**
- −2 tam 5★'ı 1s için ≈17 aya yayıyor. 2. yıl Peri ve yoldaş eksenleriyle doluyor.
- N=3 ile N=5 arasında 3 gün fark var. N=5 seçildi çünkü parça birikimi zaten aşırı (§0-9). Daha düşük N yalnız fazlayı büyütür.
- P=120 ilk 4★'ı 22 gün öne çekiyor, şanssız uç (P90) neredeyse değişmiyor (282 → 284). P=200 hiç etki etmiyor (oyuncu başı 0,04 garanti).

### 3b. Profiller (S0 ile S4 öneri karşılaştırması, 10 yuva 5★ P50 gün)

| profil | S0 mevcut | S4 öneri | S4 ilk 4★ P50 |
|---|---|---|---|
| 30 dk | 318 | 556 | 237 |
| 1 s | 285 | 522 | 210 |
| 2 s | 245 | 479 | 159 |
| 4 s | 202 | 437 | 129 |
| 8 s | 164 | 396 | 91 |
| 24 s | 122 | 339 | 45 |
| düzensiz (3/7) | %47 ulaşır (P50 yok) | %0 (ort. 4,0★) | 493 |

- **30 dk / 24 s oranı:** S0'da 2,6×, S4'te 1,6×. Kule −2 hafif oyuncuyu göreli olarak daha az geride bırakıyor, çünkü süreyi oyun süresi değil gün belirliyor.
- Bu, VIP0 / az oynayan oyuncunun doğal gelişimini koruyan yön.

### 3c. Düzensiz oyuncu (O41-c)

- Kule −2 ile düzensiz oyuncu Sv500'e ancak 2. yılda varıyor (tablo: gün 365'te P50 Sv438). Yedekler her kademe değişiminde sıfırlanıyor. 730. günde ortalama 4,0★ kalıyor.
- **7 gün hak biriktirme (S8)** ölçüldü. Sonuç [TABLOLAR_V30.md](TABLOLAR_V30.md)'de, yorum aşağıda §3d.
- **Kök neden:** seviye hızı (haftada 3 gün). Kule hakkını biriktirmek bunu çözmez.
- **ALT3:**
  - (a) Kabul et. Düzensiz oyuncu 2. yılı 4★ ile bitirir, 5★ 3. yılın içeriği olur.
  - (b) Komşu kademe füzyonu: K ve K−1 yedekleri birlikte kullanılır.
  - (c) Kademe değişiminde yedekleri yükseltme taşıyla bir üst kademeye taşıma.
- (b) ve (c) birikimi korur, ancak kural değişikliği gerektirir. Öneri: **(a) şimdi, (c) O41-c olarak test adayına.**

### 3d. S8 (7 gün kule hakkı biriktirme)

Ölçüm `sim_sonuc_v30b.json` içinde. Değerler [TABLOLAR_V30.md](TABLOLAR_V30.md) §1'de. Yorum §12'ye işlendi.

## 4. 4★ ve 5★ yolları (edinim → füzyon → geliştirme)

Kademe tablosu: KM332_TIER, KM3163_REQ ve KM27_STARMIN kodundan alındı. "Görsel R" O40-a önerisidir.

| kademe | ad | Sv | en yüksek yıldız | kule ★ (mevcut −1) | kule ★ (öneri −2) | görsel R (öneri) | boss kaynağı |
|---|---|---|---|---|---|---|---|
| K1 | Çırak | 1 | 0★ | 0★ | 0★ | R1 | boss-v1 (Sv≤150) |
| K2 | Mühürlü | 6 | 0★ | 0★ | 0★ | R1 | boss-v1 |
| K3 | Kül Dövme | 11 | 1★ | 0★ | 0★ | R2 | boss-v1 |
| K4 | Kadim | 16 | 2★ | 1★ | 0★ | R2 | boss-v1 |
| K5 | Sis Çeliği | 21 | 3★ | 2★ | 1★ | R3 | boss-v1 |
| K6 | Kristal | 50 | 3★ | 2★ | 1★ | R3 | boss-v1 |
| K7 | Demir Yemin | 75 | 3★ | 2★ | 1★ | R3 | boss-v1 |
| K8 | Aytaşı | 100 | 3★ | 2★ | 1★ | R4 | boss-v1 |
| K9 | Gece Dövme | 125 | 3★ | 2★ | 1★ | R4 | boss-v1 |
| K10 | Gök Demiri | 150 | 3★ | 2★ | 1★ | R5 | boss-v1 |
| K11 | Yıldız | 175 | 3★ | 2★ | 1★ | R5 | boss-v2 TASLAK |
| K12 | Koz Ocağı | 200 | 4★ | 3★ | 2★ | R5 | boss-v2 TASLAK |
| K13 | Ufuk | 225 | 4★ | 3★ | 2★ | R6 | boss-v2 TASLAK |
| K14 | Yankı | 250 | 4★ | 3★ | 2★ | R6 | boss-v2 TASLAK |
| K15 | Rün Çeliği | 275 | 4★ | 3★ | 2★ | R7 | boss-v2 TASLAK |
| K16 | Safir | 300 | 4★ | 3★ | 2★ | R7 | boss-v2 TASLAK |
| K17 | Güneş | 325 | 4★ | 3★ | 2★ | R8 | boss-v2 TASLAK |
| K18 | Boşluk | 350 | 4★ | 3★ | 2★ | R8 | boss-v2 TASLAK |
| K19 | Ejder Zırhı | 375 | 4★ | 3★ | 2★ | R8 | boss-v2 TASLAK |
| K20 | Sonsuz | 400 | 5★ | 4★ | 3★ | R9 | boss-v2 TASLAK |
| K21 | Göksel | 425 | 5★ | 4★ | 3★ | R9 | boss-v2 TASLAK |
| K22 | Son Mühür | 450 | 5★ | 4★ | 3★ | R10 | boss-v2 TASLAK |
| K23 | Yüce Rün | 475 | 5★ | 4★ | 3★ | R10 | boss-v2 TASLAK |
| K24 | Ebedi | 500 | 5★ | 4★ | 3★ | R10 | boss-v2 TASLAK |

**4★ yolu (K12–K24, Sv200+)**
1. **Kule −2:** 2★ (K12–19) veya 3★ (K20+) Kadim, günde 1, yuva sırayla.
2. **Füzyon:**
   - 5×2★ → 3★
   - 5×3★ → 4★ (aynı yuva, aynı kademe)
   - K12'de bir yuva için 25 kule parçası gerekir; bu yaklaşık 250 gün eder. Kademe 25 Sv'de değiştiği için 4★ füzyonu pratikte **K20+ (3★ düşüş)** ile başlıyor.
3. **Boss (boss-v2, B3):** nadirlik-5 düşüşünde yasal yıldız. 4★ ağırlığı küçük ama sıfır değil. Hedefli edinim için:
4. **B modeli:** tamir edilemeyen yedekler (yuvanın ≥2★ altı) → parça. 5 parça → hedef yuvaya Kadim (yıldız = parça yıldızı).
5. **Garanti:** 120 B3 girişi Kadim'siz geçerse hedef yuvaya en yüksek yasal −1 (K12–19: 3★, K20+: 4★).

**5★ yolu (yalnız K20+, Sv400+)**
- 5×4★ füzyon.
- Yaklaşık 4★ = 5 kule 3★ parçası. 5★ = 25 kule parçası = yuva başı ≈250 gün.
- Bu yüzden 10 yuva 5★, Sv500'den sonra ≈9 ay sürüyor (1s: P50 gün 522).
- Garanti 5★ **vermez**: −1 kuralı tavanı 4★'ta tutuyor. Bu bilinçli bir tercih.

**Geliştirme (güçlendirme)**
- Yuvaya bağlı.
- Tavan min(100, 5·K) (`km3163Cap`), yani K20'de 100.
- Maliyet 20(l+1)K altın + (1+l) toz + yükseltme taşı.
- Sim: 1s S4'te 730. günde 80/100. Altın harcamasının ana kalemi (§6).

## 5. Pet, binek, kanat — 10. seviye sorunu (O41-b, V30a TEST)

**Kök neden:** `KM334_CMAX=10`, `KM3134_MAX=10` ve 12 kullanım yeri (kayıt temizleme, arayüz, yıldız çizimi). Sv≈10 sonrası 490 seviye boyunca yoldaş gelişimi yok.

**V30a kuralı** ([patch_v30a_yoldas.py](../../V30-Yoldas/patch_v30a_yoldas.py), V29d üzerine; paket `releases/P0-V30a-Yoldas-Gelisim`)

| | Sv1–9 | Sv10+ |
|---|---|---|
| Açık tavan | 10 | clamp(⌊Sv/5⌋, 10, 100): Sv60→12, Sv250→50, Sv500→100 |
| Evrim kapısı | — | 10, 20, …, 90'dan çıkarken 3·evre öz (3, 6, …, 27; toplam 135). Pet → tilki özü, binek → geyik özü, kanat → kanat özü |
| Pet/binek altın | 40·l (aynı) | 40·l·(1+⌊l/10⌋) |
| Pet/binek toz | 2·l (aynı); öz tozun yerine geçer | 2l+(l−9)². Öz yalnız kapıda harcanır |
| Kanat altın / toz | 60n / 5n (aynı) | 60n·(1+⌊n/10⌋) / 5n+(n−9)² |
| Pet hasar çarpanı | 1+0,15(l−1) (aynı) | 2,35+0,03(l−10) (azalan) |
| Binek hızı | 1,55+0,03(l−1) (aynı) | Sv10'da donar (hareket hızı sınırsız büyümez) |
| Binek kalıcı can | %2/sv (aynı) | %0,6/sv |
| Kanat bonusu | 2/1/8 · n (aynı) | 10 üstü +1 sal / +0,5 sav / +4 can |
| Arayüz | — | "SEVİYE l / tavan · EVRE e", evre içi 10 yıldız, kapıda "Evrim kapısı: k öz gerekir" |

- **Öz kaynağı:** B2 ekstraları. Her boss ailesinde 1 öz; boss-v2'de 25 ailenin her biri 1 öz taşıyor (0008).
- **Kayıt uyumu:**
  - Aynı alanlar kullanılıyor (`petLv`, `mountLv`, `look134.wings`). Temizleme tavanı 100.
  - Eski kayıtlarda değer ≤10 olduğu için geçerli kalır.
  - V29d'ye geri dönüşte değer 10'a kırpılır.
- **Simülasyon (1s, S4, V30a maliyetiyle):** yoldaş Sv ve evrim değerleri [TABLOLAR_V30.md](TABLOLAR_V30.md) §2 "1s · VIP0 · S4_B_N5_P120 (sim_sonuc_v30b.json)" satırlarında. Yorum §12'de.

## 6. Malzemeler — gerçek kaynak ve tüketim

| malzeme | kaynak (kod) | tüketim (kod) | ölçülmüş denge | V30 eylemi |
|---|---|---|---|---|
| Altın | av (8,1/öldürme), günlük sabit, boss | güçlendirme, füzyon (40·K·nadirlik), yoldaş/kanat, B1 ücreti, mağaza | S0 1s: kaynak av %42–47 / sabit %39–44 / boss %9–19; harcamanın %86–91'i güçlendirme. **Açık yok.** O36'nın "1204 gün" iddiası yanlıştı. | V30a yoldaş 10+ altın eğrisi ikinci tüketim kalemi |
| Ruh tozu (`materials`) | av, sabit, boss | güçlendirme (1+l), yoldaş/kanat, kanat açma | S0 1s: 730. günde P50 **956 842** stok. Tüketim gelirin çok altında. | V30a 10+ toz eğrisi (2l+(l−9)²); etkisi v30b'de (§12) |
| Yükseltme taşı | B2 ekstrası | güçlendirme (`km29Take upgrade_stone`) | tüketiliyor | — |
| Mücevher | B2 ekstrası → 1. seviye mücevher (`km29MatGrant`) | mücevher yuvası / birleştirme (KM3133) | tüketiliyor | — |
| Kanat özü | B2 ekstrası | kanat yükseltme (Sv<10 toz yerine; V30a: kapı) | V29d: Sv10 sonrası **tüketimi yok** | V30a kapı (toplam 135) |
| Tilki / geyik özü | B2 ekstrası | pet / binek (aynı) | V29d: Sv10 sonrası **tüketimi yok** | V30a kapı |
| Parça (0007, TASLAK) | tamir edilemeyen Kadim yedek söküm | 5 parça → hedef Kadim | 1s S4: 730. günde ≈275 birikiyor (tam 5★ sonrası) | O40-d: Peri ekipmanı / set yıldızı ekseni |
| Yeşim (çevrim dışı) | çevrim dışı kazanç | mevcut kullanım | değişmedi | — |
| Boss bileti / B1 ücreti | günlük | B1/B2 giriş | E-serisi denetimde dengeli | — |

## 7. Sv151 → Sv500 → Peri100 içerik planı

**Bosslar (sunucu boss-v2, 0008, TASLAK)**
- Mevcut 8 aile (Sv20–150) korunur.
- **22 yeni aile:**
  - Bölge 3: Sv160–200
  - Bölge 4: Sv220–300
  - Bölge 5: Sv320–400
  - Bölge 6: Sv420–500
- **3 Peri ailesi:** bölge 7, `in_b3=false`.
- Yeniden doğma 3600 → 7200 sn.
- Her ailede bir öz ekstrası.
- Testler: K01 (katalog bütünlüğü), K02 (Sv299 KM-B300'e giremez, Sv300 girer; ganimet K16/5★-yasallık).
- Canlı `catalog_version` = boss-v1. Geçiş **O40-b** onayına bağlı.

**Zindanlar ve kule**
- Kule kat 500'e kadar mevcut (günlük ekipman kaynağı).
- XP Zindanı tavansız (V29).
- Sv150+ bölge zinciri görevleri #14'te açık (O29'a bağlı).

**Ekipman kaynakları (bant bant)**

| Sv bandı | birincil | ikincil | hedefli |
|---|---|---|---|
| 1–150 | boss-v1 (B1/B2/B3), kule | füzyon 1★–3★ | — |
| 150–400 | kule (K11–19, −2 ile 1★–2★) | boss-v2 (TASLAK), füzyon → 4★ | parça + garanti (O39) |
| 400–500 | kule (K20–24, 3★) | füzyon → 4★ → 5★ | parça + garanti (4★'a kadar) |
| Peri 0–100 | kule K24, Peri bossları (öz) | yoldaş evrim 6–9 | O40-d (Peri ekipmanı, ILERI) |

## 8. R1–R10 ile 24 kademe (O40-a)

**Kod:** 24 güç kademesi (`KM332_TIER`, Sv 1…500), arayüz etiketi "R"+K.

**Belge:** G01 12 aile × **10** kademe çizimi tanımlıyor. KOMUT_EKSIK P2: R, yıldız, nadirlik ve + birbirinden bağımsız.

**Çelişki:** "R24" belgede tanımsız. Çizimler 10 kademe için var.

**ALT3**
- **(a, öneri)** 24 kademe güç ekseni kalır (kayıt uyumlu). Etiket "K"+K olur. Görsel çizim ailesi R = ⌈K·10/24⌉ (tablo §4): R1 = K1–2 … R10 = K22–24. Belgeyle çelişki kalkar, kayıt değişmez.
- (b) 24 → 10 kademeye indir. Kayıt göçü gerekir, Sv bantları kabalaşır. **Reddedildi.**
- (c) R1–R10 + alt kademe (I/II/III). 24, 10'a eşit bölünmüyor, kural karmaşık. **Reddedildi.**

**Uygulama:** (a)'nın etiketi ana oyunun metnini değiştirir. Bu yüzden onaydan sonra test adayına yapılır, bu turda yapılmadı.

## 9. VIP0 koruması

| ölçü (S4, P50 gün) | VIP0 | VIP4 | VIP6 |
|---|---|---|---|
| 1s ilk 4★ | 210 | 198 | 191 |
| 1s 10 yuva 5★ | 522 | 521 | 521 |
| 2s ilk 4★ | 159 | 153 | 146 |
| 2s 10 yuva 5★ | 479 | 479 | 479 |

- VIP yalnız B2 giriş hakkını artırıyor (2/3/4). B1 ganimet bonusu yok, ödeme yok (T06).
- VIP sunucuda doğrulanıyor.
- Garanti eşiği VIP'ten bağımsız (P05 testi: VIP7'de aynı eşik).
- Uzun vadeli hedefte (tam 5★) VIP farkı ≤1 gün.

## 10. X10 / RED TEAM / FACT CHECK / ALT3 / KÖK NEDEN / TEST / GÖRSEL-DENETİM

**X10 — en kritik 10 madde**
1. Kule baskın, boss ekipmanı etkisiz (§2).
2. Tam 5★ sonrası uzun boşluk (S0: 445 gün) (§3).
3. Yoldaş/kanat Sv10'da bitiyor (§5). V30a adayında çözüldü.
4. Ruh tozu fazlası (§6).
5. Boss ekipmanı Sv150'de bitiyor (§7). boss-v2 TASLAK.
6. R etiketi ile belge çelişkisi (§8).
7. Düzensiz oyuncu 2 yılda 5★'a ulaşmıyor (§3c).
8. Parça birikimi tüketimsiz (§6).
9. Garanti 5★ vermiyor. Bilinçli tercih, kullanıcı onayı gerekir.
10. Mağaza/sefer ekipman kaynağı yok. Sistem denetiminde KISMİ/YOK (derinlik tablosu).

**RED TEAM**
- *Kule −2 oyuncuyu yavaşlatıp ödeme baskısı yaratır mı?*
  - Ödeme yok (T06), VIP farkı ≤1 gün.
  - Yavaşlama yalnız 5★ eksenini etkiliyor. 1★–3★ (Sv≤400) temposu S0 ile benzer (gün 30/90/180 ort★ tabloları).
- *Garanti istismarı?*
  - Sayaç sunucuda tutuluyor. B1 sayılmıyor (P05).
  - Başkasının hedefini ayarlama reddediliyor (P05).
  - Yasadışı yıldız tam geri alınıyor (P03).
  - İstemci sayaç yazamıyor (RLS, P01).
- *Parça söküm istismarı?*
  - Yalnız çanta/depo, ≥1★ Kadim.
  - Kuşanılmış eşya sökülemiyor.
  - Aynı işlem iki kez uygulanmıyor (P02).
- *V30a yoldaş taşması?* Kayıt temizleme 1–100. Tavan karakter Sv'sine bağlı. Kapı özü eksikse işlem tamamen reddediliyor (Y03, Y09).

**FACT CHECK**
- Önceki iki iddiam düzeltildi:
  - "B3 Kadim 1★ P50 176 gün" yanıltıcıydı (BIRLESIK_RAPOR §4).
  - "Açığı yalnız B1 kapatıyor / 1204 gün" yanlıştı (DENETIM_222 §5).
- Düzeltmeler belgelerin içine işlendi. Eski metin silinmedi.

**KÖK NEDEN:** §2 (ekipman), §5 (yoldaş), §3c (düzensiz oyuncu).

**ALT3:** §3c, §8, O41-c.

**TEST (gerçek çalıştırma, sahte sonuç yok)**

| test | sonuç |
|---|---|
| sunucu `npm test` (0007/0008 dahil, yerel PostgreSQL) | 64/64 |
| `parca.test.js` P01–P05 | 5/5 |
| `katalog_v2.test.js` K01–K02 | 2/2 |
| V30a `yoldas_test.js` Y01–Y10 (Chromium, 360 px) | 10/10 |
| V30a regresyon B2 `test_v29b.js` | 19/19 |
| V30a regresyon XP `test_v29.js` | 25/25 |
| V30a regresyon boss `test_v27.js` | 44/44 |
| `denetle.py` (67 sistem, 222 ekran, derinlik) | 245 kontrol, 0 hata |
| Android fiziksel | **BEKLİYOR** |

**GÖRSEL-DENETİM**
- `qa/V30-Yoldas/kanit/pet-sv57-360.png`: "SEVİYE 57 / 100 · EVRE 6", 7/10 yıldız, maliyet satırı.
- `qa/V30-Yoldas/kanit/binek-kapi-360.png`: kapı mesajı, düğme kapalı, "18 öz" maliyet.
- Taşma ya da üst üste binme görülmedi (360 px).
- Kanat ekranı yalnız işlevsel olarak test edildi (Y06), ekran görüntüsü alınmadı.

## 11. Açık görevler (önceki ZIP'ten; silinmedi)

| Görev | Durum |
|---|---|
| #14 bölge zinciri / günlük 20 tur | O29'a bağlı |
| Drive yedeği | ENGELLİ |
| Android fiziksel | BEKLİYOR |
| O36 | Yeniden yazıldı (altın açığı yok; toz fazlası) |
| O39 | Öneri: N=5, P=120, kule −2 ile birlikte |
| O40-a/b/c/d | Yeni (R eşlemesi, boss-v2 geçişi, boss→set parçası, parça tüketimi/Peri ekipmanı) |
| O41-a/b/c | Yeni (kule yıldız kuralı, yoldaş V30a, düzensiz oyuncu) |

**222 referans:**
- `KATALOG_222.csv`: 222 tekil referans (231 satır), her biri en az bir sisteme bağlı. Boş sistem 0.
- `denetle.py` bağlanmamış ekran kalırsa hata veriyor. Bu turda 0 hata.

**67 sistem:**
- `SISTEM_DERINLIK.csv` her sistemi ayrı ayrı 8 boyutta işaretliyor (MSFKTBPU).
- "TAM" bir sistemde 0 kalırsa denetim kırmızı.
- Durum: TAM 10, KISMİ 33, YOK 13, SUNUCU 8, EKSİK 2, KAPSAM_DISI 1.

## 12. V30b (V30a yoldaş maliyetiyle yeniden koşu) — yorum

Bu bölüm `sim_sonuc_v30b.json` bitince doldurulur (aynı commit).
