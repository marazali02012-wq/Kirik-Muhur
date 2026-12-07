# C01 — Ekipman, yıldız ve füzyon (Claude paralel iş) — RAPOR
07.12.2026 (2. tur: yalnız 2★, Peri100, savaş etkisi, Rün araştırması, sunucu test yaması) · **DURUM: İZOLE TEST GEÇTİ · KABUL BEKLİYOR** · Ana oyuna alınmadı, yayın hazır değildir. P0 kabulü açık.

## 1. Başlangıç ve kaynak doğrulama
- Dal: `claude/new-session-asfkbr` (oturum dalı; devir paketinin önerdiği `claude/equipment-boss-economy-20261207` adı yerine bu oturumun izinli dalı kullanıldı). `handoff/claude-v30-20261207` @ `db98ca696873c01eb6f074125fb391a2b33c4f65` bu dala birleştirildi (devir paketiyle eşleşti). Eski dal içeriği handoff'taki 6 belgeyle birebir aynıydı; hiçbir şey silinmedi.
- Kaynak zinciri bu ortamda yeniden hesaplandı:
  - `part00+part01` → ZIP `eabc3259…2466` (CRC `eddcbb4a`) → V30a HTML `7815ef66…7b7d`
  - `patch_gate_wait.py` → **`8ba4e037…07e9`** (devir paketindeki V30a P0 HTML SHA ile aynı) = C01 tabanı.
- Main (uzak `42102c87`, bu oturumda push yapılmadı), `handoff/claude-v30-20261207`, kök `index.html`, P0 dosyaları, `online/` (istemci adaptörü, göçler, testler) **değiştirilmedi**.

## 2. Gerçek motor bulguları (kod okuma + ölçüm)
- 10 yuva (`KM332_SLOT_ORDER`), 24 kademe Sv1→500 (`KM3163_REQ`), nadirlik 1–5, yıldız yalnız Kadim'de (`KM3164_STARS` 1★ K3+, 2★ K4+, 3★ K5+, 4★ K12+, 5★ K20+).
- Mevcut füzyon `km3162` 2★→3★'ü zaten **5 girdi + aynı yuva + aynı kademe + aynı silah sınıfı** ile yapıyor; bu uyumluluk uydurulmadı, motordan alındı. Güçlendirilmiş/kuşanılmış/depo/posta/başlangıç eşyaları dışarıda.
- **Kurala aykırı 5 gerçek hata (taban, Chromium ile ölçüldü):** boss B1/B2/B3 Sv35+ 3★; kule 500 katta 3★×41, 4★×21; kule günlük ödülü 3★×206, 4★×104; 3★→4★ "Pembe" füzyonu Rün Taşı olmadan çalışıyor; 4★→5★ taşsız açık. Sunucuda `loot_roll` Sv300 4★/Sv500 5★, parça ve garanti 3–5★. Ayrıntı: [DROP_KAYNAK_MATRISI.md](DROP_KAYNAK_MATRISI.md).
- İki çelişen renk tablosu: motor `KM3164_STARS` 2★/3★ = Kızıl; arayüz `KM_GEAR_STAR_NAMES` 2★ = **Turuncu**, 4★ = Yeşil. Kullanıcının "kırmızı 2★" kararı motor tablosuyla uyumlu.

## 3. Aday (kod)
| Dosya | Görev | SHA256 |
|---|---|---|
| `km_c01_core.js` | DOM'suz çekirdek: renk ekseni, doğrudan yalnız 2★, tarif kataloğu + doğrulayıcı, girdi kontrolü, tek makbuzlu geri alınabilir füzyon | `230c8874…a986` |
| `km_c01_adapter.js` | V30a bağlayıcı: aynı adla sarma (silme yok) + Peri K25–K28 | `e0417e1e…d089` |
| `km_c01.css` | Renk ekseni çerçevesi + yeni ekran öğeleri | `039f6d3f…5758` |
| `patch_c01.py` | Yalnız `8ba4e037` tabanına, `</body>` önüne tek blok; deterministik, ters kontrol | `bee38c4e…6169` |
| `server/c01_yildiz_siniri.sql` (+`.down.sql`) | Sunucu göç ADAYI (online/ dışında) | `50ea211e…7c70` |
| `server/online_test_beklenti_c01.patch` | 3 eski sunucu testi için ayrı beklenti yaması (uygulanmadı) | `ffedd735…6b0f` |

Davranış:
1. `km27Loot`, `km3107Loot`, `km3163DailyGear` → yıldızlı ise **yalnız 2★** (1/3/4/5★ → 2★; K<4 → 0★). Yöntem ekonomi simülasyonuyla seçildi ([sim/EKONOMI_2YILDIZ.md](sim/EKONOMI_2YILDIZ.md)). Nadirlik/yuva/kademe/altın/malzeme aynı (sunucuda özgün fonksiyonla 5000 zarda birebir kanıtlandı).
2. Eski menüde rar 8/9 (3★→4★, 4★→5★) kilitli: "Rün Taşı / prizmatik tarifi onay bekliyor". rar 7 makbuzlu C01 işlemine yönlendirilir.
3. **Ayrı "YILDIZ FÜZYONU" menüsü** (Donanım füzyonu ekranından `★ Yıldız füzyonu`): tarif sekmeleri, 10 yuva sayaçlı, kademe seçimi, 5 girdi yuvası, çıktı önizleme, maliyet (mevcut formül), hızlı ekle, makbuz kutusu. Rün Taşı ve Prizmatik sekmeleri açık parametreleri "onay bekliyor" olarak gösterir; düğme yok.
4. Renk ekseni: yeni füzyon çıktısına `color` ve `c01` makbuzu eşya nesnesinde yazılır (yeni kayıt anahtarı yok). Eski eşyanın rengi okunurken motor tablosundan türetilir, **kayda yazılmaz**. Arayüz etiketi: eski "Turuncu 2★" → "Kırmızı 2★".
5. Sunucu: `gear_rules.direct_star_cap=2`, `loot_roll` yıldızlı zarı 2★'a çevirir, `grant_kadim` 3★+ `KM_LOCKED`, garanti en çok 2★. Var olan `km_item` satırlarına dokunulmaz.

## 4. Testler (gerçek sonuçlar)
| Paket | Ortam | Sonuç |
|---|---|---|
| Çekirdek RED/GREEN (`test/core.test.js`) | Node 22 test runner | **28/28** (14 RED girdi senaryosu dahil) |
| Mutasyon RED (`test/mutate.sh`) | 15 kural tek tek bozuldu (1★ ve düşük kademe dahil) | **15/15 öldürüldü** |
| Chromium C01 (`test/c01_browser.js`) yamalı 360/393/412 | Playwright Chromium, gerçek oyun fonksiyonları ve düğmeleri | **22/22 × 3 genişlik** (Peri B16–B18 dahil), sayfa hatası 0 |
| Chromium taban (RED) 360 | yamasız `8ba4e037` | **5 KALDI** (B01, B01b, B02, B03, B04) — gerçek hata kanıtı; B18b geri dönüş GEÇTİ |
| Savaş motoru mücevher/set (`test/c01_savas.js`) | yamalı / taban | **18/18** / **17/17** (S18 Peri tabanda yok) |
| Regresyon V27 boss | taban / yamalı | 44/44 / **44/44** |
| Regresyon V29b B2 malzeme | taban / yamalı | 19/19 / **19/19** |
| Sunucu C01 (`server/c01_server.test.js`) | yerel PostgreSQL 16 | RED **0/8** → GREEN **8/8** → down sonrası **0/8** |
| Mevcut `online/test/*.test.js` | aday yokken / aday ile | 102/102 / **99/102** — 3 test geçersiz kalan 3–5★ beklentisini sınıyor: [TEST_BEKLENTI_ONERISI.md](TEST_BEKLENTI_ONERISI.md) |
| Aynı paket + ayrı beklenti yaması | geçici kopya | aday yokken 99/102 → aday ile **102/102** |

Kapsanan RED senaryoları: 4 ve 6 girdi, yanlış renk/yıldız (1★, 3★)/nadirlik/yuva/kademe/K<5, aynı eşya iki kez, kuşanılmış, çantada olmayan, güçlendirilmiş, var olmayan kimlik, onaysız tarif (4 aile), yanlış aile taşı, yetersiz altın, kayıt yazılamaması (tam geri alma; istemci ve gerçek oyunda), çift tıklama (jeton REPLAY + meşgul + gerçek düğmede üçlü tıklama → tek çıktı), dolu çanta (çıktı çantaya, posta yok), yeniden yükleme (çıktı/renk/makbuz korunur, aynı girdilerle tekrar → red), eski kayıt (4★/5★ korunur, renk yazılmaz).

**Kontrollü fikstür açıklaması:** Chromium testinde seed `qa/09.1-Yoldas-Kanat/seed.json` (Sv1, 16 görev) kullanıldı; seviye (60/300/500), altın/toz ve test eşyaları `km332Make` ile test içinde atandı. Bu doğal oynanış değildir. Ganimet zarları hem zorlanmış hem gerçek RNG ile ölçüldü.

Ekran kanıtı (gerçek render, `kanit/ekran/`): `yildiz-fuzyon-{bos,hazir,makbuz,sonrasi,run-tasi-kilitli}-{360,393,412}.png`, `eski-fuzyon-giris-*`, `eski-menu-rar8-kilit-*`. 360/393/412 yatay taşma yok (B14). Görsel: mevcut `.km3162` panel dili ve ikonları kullanıldı; yeni görsel varlık yok. Kung Fu Saga görseli kopyalanmadı; referans karşılaştırması bu turda yapılmadı (ekran yeni bir menü değil, mevcut füzyon düzeninin alt ekranı).

## 5. Tam aday ve yeniden üretim
- Aday HTML: **SHA256 `e36b9f3af495296b0df1d14a8a521987f262340a20a33473f295e34be7da9d56`**, 71.102.668 bayt, CRC32 `51db3415`. (İlk tur `192dd7b9…` geçersiz.)
- Tek `index.html` ZIP (deterministik, sabit tarih): **SHA256 `25f7d9cedcf338ded7071c22ce5c6cc1e216b239174b9318fbcd9ebccf878f9f`**, 53.256.255 bayt, CRC32 `41304c40`; `testzip` temiz; iki üretim birebir.
- ZIP GitHub'a konmadı (53 MB, devir kuralı gereği şart değil). Yeniden üretim + tüm hash doğrulaması: `qa/C01-Ekipman-Fuzyon/build_candidate.sh ÇIKTI_KLASÖRÜ` (bu ortamda baştan sona çalıştırıldı, 5 hash OK).
- Drive yedeği: yapılmadı (aday; kabul değil). Fiziksel Android: **BEKLİYOR**. Bulut Supabase / iki cihaz: **YOK**, yalnız yerel PostgreSQL emülasyonu.

## 6. EQ01–EQ04 durumu
| Alt iş | Durum |
|---|---|
| 10 yuva | Mevcut motorda var (doğrulandı) |
| Kademe / renk / yıldız ayrı eksen | Renk ekseni eklendi — İZOLE TEST GEÇTİ |
| 1–500 kademe | Mevcut 24 kademe Sv500'e kadar (doğrulandı) |
| Peri100 ekipman devamlılığı | **İZOLE TEST GEÇTİ (aday eşikler)** — K25–K28 Peri 25/50/75/100; normal Sv kademesi K24'te kalır; kuşanma, füzyon ve set Peri kilitli; yeniden yükleme korunur; taban sürüm eşyayı silmez (K24'e sıkıştırır). Eşik ve adlar **O-C01-P1** |
| Gerçek kuşanma / stat | Füzyon çıktısı `km332Apply` yıldız çarpanıyla stat alıyor (K6 3★ kılıç ATK +169); 2★ silah kritik %2 `deal()` içinde ×1,5 ölçüldü (S14) |
| Kaynaklar | Kaynak matrisi tamam; doğrudan 3–5★ kapatıldı |
| Mücevher ve set bonusları | **İZOLE TEST GEÇTİ** — gerçek `baseStats`/`deal()`/`enemyTick()`: set 2/4/6 parça ATK/DEF/Can = 3K/3K/20K birebir; Yakut ATK+2L ve delme L/2 %; Safir/Zümrüt; uyumsuz yuva, nadirlik 1, 7–10. yuva, karışık kademe ve Sv<4 etkisiz; düşman vuruşu kaybı set/Safir DEF ile formülle birebir azalır |
| 5 kırmızı 2★ → kırmızı 3★ | İZOLE TEST GEÇTİ |
| Rün Taşı / pembe / prizmatik | Katalog + doğrulayıcı hazır, **üretime kapalı (onay bekliyor)**. Araştırma: [RUN_PRIZMA_ARASTIRMA.md](RUN_PRIZMA_ARASTIRMA.md) — referansta taş 3★ kırmızıyı **3★** kutsala çeviriyor (yıldız korunur) |

## 7. Açık kararlar (kesin olmayan değer uydurulmadı)
- ~~O-C01-1 Doğrudan 1★~~ **KAPANDI** (kullanıcı, 2. tur): 1★ düşmez; K4+'ta 2★, K<4'te 0★.
- ~~O-C01-2 Sınırlama yöntemi~~ **KAPANDI**: simülasyonla A (yıldızlı zar → 2★) seçildi; B (yalnız 2★ zarı) 2★ arzını düşürdü. Yan etki: 7 günde doğrudan 3★ yok, ilk 3★ füzyonu orta profilde ~29. gün.
- **O-C01-P1 Peri kademe eşikleri/adları:** Peri 25/50/75/100 → K25–K28, adlar yer tutucu ("Peri 25"…), stat mevcut `km3163Base` formülünün devamı. Peri bosslarından düşüş C02'de.
- **O-C01-3 Renk adları:** 1★ = Turuncu/Altın, 2★–3★ = Kırmızı, eski 4★ = Pembe, 5★ = Prizmatik (motor tablosu). Eski arayüzdeki "Turuncu 2★ / Yeşil 4★" artık gösterilmiyor (kayıt değişmedi). Onay gerekli.
- **O-C01-4 Sunucu parçaları (O39):** 3★+ parçalar artık eşya üretemez; parça modeli zaten kapalı. 3★+ parçaların akıbeti (iade/füzyon girdisi) kararı.
- **O-C01-5 Pembe/prizma tarifi:** girdi adedi, hedef yıldız, Rün Taşı adedi ve kaynağı, başarı oranı, seviye koşulu; pet (Canavar Rünü) ve iç zırh (İç Zırh Rünü) ayrı. 9×3★ kesin değil.
- **O-C01-6 Güçlendirilmiş eşya:** mevcut motor `+ench` eşyayı füzyondan çıkarıyor; aktarım istenip istenmediği.
- **O-C01-7 Maliyet:** mevcut formül (40·K·7 altın, 2·K·7 ruh tozu; K6 = 1680/84) korundu; yeni değer önerilmedi.
- **O-C01-8 Eski 4★/5★:** taşsız füzyonla elde edilmiş eşyalar korunuyor; ileride pembe tarifi açılınca bunların karşılığı (renk/yıldız) kararı.

## 8. P0 ile çakışma ve güvenli entegrasyon sırası
- Hiçbir P0 dosyası değişmedi. Yama sardığı fonksiyonlar: `km27Loot, km3107Loot, km3163DailyGear, km3162Recipe, km3162Fuse, km3162UI, km3164Quality, km3164Color, kmGearStarAttr, km332Register, km3163Tier, km381Allowed, km332Equip`; `KM332_TIER`/`KM3163_REQ` dizilerine 4 Peri kademesi eklenir. P0 bu fonksiyonları değiştirirse yama aynı kalır ama yeniden test zorunlu.
- Sıra (P0 kabulünden sonra, kullanıcı onayıyla): 1) kabul edilen P0 HTML SHA'sını `patch_c01.py BASE`'e yaz, yamayı uygula, `c01_browser.js` 360/393/412 + V27 + V29b; 2) sunucu göçünü `0009` olarak ekle ve 3 test beklentisini [öneriye](TEST_BEKLENTI_ONERISI.md) göre güncelle; 3) Drive yedeği + fiziksel Android.
- Veri göçü riski: yok (yazma göçü yapılmadı). Geri dönüş: yamasız sürüme dönülürse C01 çıktıları normal 3★ Kadim olarak kalır; `color`/`c01` alanları `km332Register` tarafından yok sayılır; Peri K25+ eşyalar K24'e sıkıştırılır (B18b), eşya kaybı olmaz.
