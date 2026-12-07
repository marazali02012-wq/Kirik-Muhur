# C02 — Sekiz boss sistemi, kişisel boss, Sv500/Peri100 ganimeti, haklar, VIP, yeniden doğma — RAPOR
07.12.2026 · **DURUM: İZOLE TEST GEÇTİ · KABUL BEKLİYOR** · Ana oyuna alınmadı, yayın hazır değildir. P0 ve C01 kabulü açık.

## 1. Başlangıç
- Dal `claude/new-session-asfkbr`, başlangıç commit'i `e7467380` (C01 2. tur). Uzaktaki main `42102c87`, `handoff/claude-v30-20261207` ve ChatGPT P0 dalı **değiştirilmedi**. `online/` altında hiçbir dosya değişmedi.
- Taban: C01 adayı HTML `e36b9f3a…9d56` (C01 zinciri `build_candidate.sh` ile yeniden üretilir). C02, C01'in iki kuralına bağlıdır: doğrudan yalnız 2★ ve Peri K25–K28.
- Kaynak şartname: `docs/KOMUT_BOSS_ZINDANI_06122026/01–05` ve devir paketi C02 maddesi.

## 2. Gerçek durum (ölçüm, C02 öncesi)
Önceki çalışmalar (`05_GOREV_TAKIBI.csv`) B1/B2/B3, Sv50/Sv100 süreleri, haklar, VIP, kart ve sunucu boss-v1 kataloğunu zaten yerel test edilmiş halde tutuyordu. **Eksik olan:**
1. İstemcide yalnız 8 aile (Sv20–150) vardı. Bölge 3–7 (Sv151–500 ve Peri) boştu; giriş `empty` dönüyordu (taban RED G02/G03).
2. Sunucunun `boss-v2` taslak kataloğu (0008, O40) istemcide yoktu: Sv160–500 için 19 aile ve 3 Peri ailesi. İstemci ile sunucu tutarsızdı (parite RED P02/P03/P06).
3. Kişisel Boss Sv150'de bitiyordu; Sv500 kişisel boss yoktu.
4. Peri ganimeti yoktu. Peri bossları sunucuda K24 veriyordu ve C01'in K25–K28 Peri kademelerinin hiçbir düşüş kaynağı yoktu.

## 3. Aday (kod)
| Dosya | Görev | SHA256 |
|---|---|---|
| `patch_c02.py` | C01 HTML'ine 3 çapalı değişiklik + 1 blok; deterministik, ters kontrol | `3b46412d…3d59` |
| `km_c02_adapter.js` | Peri kapısı, Peri kademesi, Peri kart etiketi, Kişisel Boss bölge filtresi | `0a42d958…dbe3` |
| `server/gen_c02_sql.py` → `c02_peri_boss.sql` (+`.down.sql`) | Sunucu göç ADAYI (online/ dışında), 0004 fonksiyonlarına birer satır | `0d62f356…2cf4` |
| `eski_test_beklenti_c02.patch` | V27 1.6 ve V29b 1.0 eski beklentileri için ayrı yama (uygulanmadı) | `29e58584…692d` |

Davranış:
1. **Boss kataloğu:** `KM27_FAM` artık 30 aile içeriyor (8 + 19 + 3 Peri). Kimlik, ad, Sv, yeniden doğma ve bölge sunucu `boss-v1 ∪ boss-v2` ile birebir aynı (`test/c02_parite.test.js` SQL dosyasını okuyarak karşılaştırır). **Ad uydurulmadı**; adlar sunucu taslağından alındı. Görsel olarak mevcut özgün boss görselleri dönüşümlü kullanılır (yeni varlık yok; ayrı model işi açık, bkz. §6).
2. **Bölgeler:** 1–7'nin hepsinde boss var. Ücret ve VIP muafiyeti mevcut tablodan geliyor (0/550/700/800/900/950/950; VIP4…9 ücretsiz). B2 hakları VIP0–3 için 2, VIP4–5 için 3, VIP6+ için 4. VIP8+ tanımsız olduğu için 4'te kalır. **İstemci VIP yazmaz** (`km27Vip()=0`; kural yalnız saplama ile ölçüldü).
3. **Kişisel Boss (B3):** 27 boss Sv20–500. Peri bossları hariç (sunucu `in_b3=false`). Günlük 2 ortak hak; bilet kuralı değişmedi. Liste **bölge filtresi** ile gösterilir; varsayılan oyuncunun açtığı en yüksek bölge. Bu yalnız görünürlüğü etkiler, giriş kuralını değiştirmez (G10c).
4. **Yeniden doğma:** B1 = B2 aynı aile süresi. Sv50 600 sn ve Sv100 1800 sn **kesin**. Sv160 3600 sn'den Sv400+ 7200 sn'ye kadar **taslak** (sunucu 0008). Süre hiçbir bossta seviye arttıkça azalmaz.
5. **Sv500 ganimeti:** K24, yıldızlıysa yalnız 2★ (C01 kuralı).
6. **Peri100 ganimeti (ADAY O-C02-P1):**

   | Boss | Savaş için Peri | Düşen kademe |
   |---|---|---|
   | Peri Kökü | Peri 1+ | K25 |
   | Çiy Işığı | Peri 25+ | Peri <50 iken K26, Peri ≥50 iken K27 |
   | Ay Pervanesi | Peri 75+ | K28 |

   Ganimet boss'a bağlıdır: Peri 100 oyuncu Peri Kökü'nden yine K25 alır, düşük bossu kesip üst kademe toplayamaz. Böylece K25–K28'in her birinin bir boss kaynağı olur. Kartta "Peri 25+ · K27" ya da "kilitli" yazar.
7. **Sunucu adayı:** `peri_rules` yapılandırması, `peri_boss_need/tier/peri_loot` yardımcıları (istemciye kapalı); `km_boss_fight_start` Peri eşiğini (`KM_LOCKED`) ve `km_boss_fight_finish` Peri kademesini uygular. Yanıt, `km_item` kodu/attrs ve ganimet geçmişi aynı kademeyi yazar.

## 4. Testler (gerçek sonuçlar)
| Paket | Ortam | Sonuç |
|---|---|---|
| Parite (`test/c02_parite.test.js`) | Node; istemci HTML ↔ `online/` göçleri | aday **9/9**; C01 tabanı **4 RED** (P02, P03, P04, P06) |
| Chromium C02 (`test/c02_browser.js`) | 320/360/393/412, gerçek oyun fonksiyonları, gerçek dokunma, gerçek otomatik savaş | **20/20 × 4 genişlik**; bir önceki sürüm iki tam turda 18/18 × 4 |
| Chromium taban (RED) | C01 HTML, aynı test | **16 KALDI / 5 GEÇTİ** (G01 bölge sınırı, G04 VIP kuralı, G08b, G11 kule, G99 zaten tabanda doğru) |
| Sunucu C02 (`server/c02_server.test.js`) | yerel PostgreSQL 16 | RED **1/5** → GREEN **5/5** → mevcut paket **102/102** → geri alma **1/5** |
| Sunucu C01+C02 birlikte | yerel PG16 | aday testleri **13/13**; mevcut paket 99/102 (yalnız C01'in bilinen 3 beklentisi; C01 yamasıyla 102/102) |
| C01 Chromium + savaş testi C02 üstünde | 360 | **22/22**, **19/19** (C01 değişmedi) |
| Regresyon V27 / V29b (değiştirilmemiş) | C02 üstünde | **43/44**, **18/19**: beklenen kural farkı (aşağıda) |
| V27 / V29b ayrı beklenti yamasıyla | C02 üstünde | **44/44**, **19/19** |

**Beklenen kural farkları (gizlenmedi):**
- V27 1.6 "boss olmayan bölge (3) para almaz" artık yanlış: bölge 3'te C02 ile 4 boss var ve giriş 700 altın alıyor.
- V29b 1.0 istemci havuzunun yalnız 8 v1 ailesine eşit olmasını bekliyor; artık 30 aile var ve hepsi sunucu b2_extras ile birebir (P03).

Ayrı yama: [eski_test_beklenti_c02.patch](eski_test_beklenti_c02.patch) (`git apply --check` temiz; uygulanmadı).

**Bu turda bulunup düzeltilen hatalar (KÖK NEDEN):**
1. **Görsel denetim:** Kişisel Boss filtresinde `hidden` özniteliği `.km27card` CSS `display` kuralı tarafından eziliyordu; 1. bölge kartları görünüyordu. Test yalnız özniteliğe baktığı için geçiyordu (yanlış GEÇTİ). Düzeltme: `.km27card[hidden]{display:none!important}`, test gerçek görünürlüğü ölçüyor. Eski yama yeni testte **KALDI** ([RED-gizli-kart-hatasi-sonuc-360.json](kanit/log/RED-gizli-kart-hatasi-sonuc-360.json)), yeni yamada GEÇTİ.
2. **Kararsız test:** Savaş sonrası otomatik savaş açık kalıyordu. Oyuncu dünyada görev bitirince ödül penceresi açılıyor ve sonraki `km388Start` rastgele reddediliyordu. Düzeltme: savaş sonrası otomatik savaş kapatılıyor; açık ödül penceresi gerçek düğmeyle kapatılıp yeniden deneniyor.
3. **Test düzeneği:** `km388Start(undefined)` varsayılan Mühür Denemesi'ni açıyordu. Bu yüzden tabanda yok olan boss için "savaş başladı" görünüyordu. Düzeltme: boss varlığı önce kontrol ediliyor.
4. **Ganimet ayrıştırma:** Savaş sırasında tamamlanan görev ödülleri (K3/K4) yeni eşya listesine karışıyordu. Boss ganimeti artık boss günlüğündeki eşya adıyla eşleştiriliyor.

**Kontrollü fikstür açıklaması:** Seed `qa/09.1-Yoldas-Kanat/seed.json`.
- Seviye, Peri seviyesi ve altın test içinde atandı.
- Savaşta boss canı 1'e indirildi (sentetik); ölümcül vuruşu oyunun kendi otomatik savaşı yaptı.
- Ganimet zarı gerçek savaşta `km27Rand` saplamasıyla ekipman düşecek şekilde sabitlendi. Ayrıca 20000 gerçek RNG zarı ölçüldü.
- VIP yalnız kural ölçümü için saplandı.
- Sunucu testinde B1 ekipman şansı test süresince %100 yapıldı, sonra geri alındı.

Bunların hiçbiri doğal oynanış değildir.

Ekran kanıtı (`kanit/ekran/`, gerçek render):
- `b1-bolge3-*`: bölge 3, 4 boss.
- `b1-peri-bolge7-*`: Peri eşiği ve kademe etiketi.
- `b3-kisisel-sv500-*`: varsayılan 6. bölge.
- `b3-kisisel-bolge2-*`: dokunmayla 2. bölge.

320/360/393/412 genişliklerinde yatay taşma yok; düğmeler ≥44 px. Kung Fu Saga görseli ya da adı kullanılmadı.

## 5. Tam aday ve yeniden üretim
- Aday HTML: **SHA256 `f8842e6ec294da63a627dc8f101dc59aa4b054a67c9875e10b9be8b991e32478`**, 71.110.002 bayt, CRC32 `d95678f2`.
- Tek `index.html` ZIP (deterministik): **SHA256 `962efc377fab83816cc8b9df2ebd55b9d21c591a12ebfc7ef2f5c5caaf16f3ff`**, 53.258.849 bayt, CRC32 `54182335`.
- ZIP GitHub'a konmadı (53 MB). Yeniden üretim ve 7 hash doğrulaması: `qa/C02-Boss-Zindan/build_candidate.sh ÇIKTI` (bu ortamda baştan sona çalıştırıldı, hepsi OK).
- Drive yedeği: yapılmadı (aday). Fiziksel Android: **BEKLİYOR**. Bulut Supabase ve iki cihaz: **YOK**.

## 6. Açık kararlar (uydurulmadı / aday)
- **O-C02-P1 Peri eşikleri ve kademe eşlemesi:** Peri 1/25/75 ve K25/K26–27/K28 adaydır. Yalnız 3 Peri ailesi var (sunucu 0008); 4 kademeyi kapsamak için Çiy Işığı iki kademe veriyor. Alternatifi dördüncü bir Peri ailesidir; bunun için ad gerekir ve uydurulmadı.
- **O40 (mevcut):** boss-v2 kataloğu sunucuda TASLAK ve `catalog_version` hâlâ `boss-v1`. İstemci adayı v2'yi kullanıyor. Entegrasyonda sunucu v2'ye geçmeli; aksi halde Sv151+ bölgeler sunucuda `empty` döner.
- **Yeniden doğma Sv160–500:** 3600 → 7200 sn taslak. Kesin olanlar yalnız Sv50 600 sn ve Sv100 1800 sn.
- **Görsel:** 22 yeni aile mevcut 3 boss görselini döndürüyor. Şartname "aynı modelin yalnız HP artırılmış kopyası olmasın" diyor; ayrı model/varlık işi **AÇIK**. Yetenek döngüsü ve alan saldırısı farkı da yok (mevcut `km27Def` formülü).
- **Harita:** bölgeler mevcut arena/kül geçidi sahnesini kullanıyor (önceki V27 raporunda da açık).
- **VIP8+ B2 hakkı:** şartnamede taslak 5/6/7; geçerli VIP üst sınırı belirlenmediği için açılmadı (4'te kalır).
- **B2 ücreti:** `b2_fee_mode=free` (önceki açık karar B206).

## 7. P0 ile çakışma ve güvenli entegrasyon sırası
- Değiştirilen motor metni: `KM27_FAM` sonu, `KM27_DEFS` satırı ve `KM29_B2X` sonu (çapa sayısı 1 doğrulanır). Sarılan fonksiyonlar: `km27Locked`, `km27Loot`, `km27Menu`. P0 bunları değiştirirse yama durur (çapa hatası) ve yeniden test zorunlu olur.
- Sıra (kullanıcı onayıyla): P0 kabulü → C01 → C02 istemci → sunucu `catalog_version=boss-v2` + C01 göçü + C02 göçü → iki test beklenti yaması → V27/V29b/C01/C02 testleri → Drive → fiziksel Android.
- Geri dönüş: C02 yamasız sürüme dönülürse Sv151+ boss ilerlemesi (`bossLife` kayıtları) yok sayılır. K25+ eşyalar C01 tarafında korunur (C01'e de dönülürse K24'e sıkıştırılır, silinmez). Kayıt anahtarı eklenmedi.
