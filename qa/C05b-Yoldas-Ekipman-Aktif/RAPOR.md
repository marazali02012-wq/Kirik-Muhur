# C05b — Yoldaş ekipmanı, aktif beceriler, VIP haftalık kart (İZOLE ADAY)

**Durum:** İZOLE TEST GEÇTİ · KABUL BEKLİYOR. Ana oyuna alınmadı; yayın hazır değil.

## Kapsam ve kurallar

- **Taban:** C05 adayı, HTML SHA256 `fec62af4…7fc19`.
- **Dal:** `claude/new-session-asfkbr`.
- **Dokunulmayanlar:**
  - ana `index.html`, main, ChatGPT'nin P0 dalı ve `online/`;
  - kayıt anahtarı (SAVE_V32);
  - kayıt kaybı hatası (O-C03-T1). Bu hata ChatGPT P0 dalında düzeltilecek; C05b bu hataya müdahale etmez.
- **Yeni kayıt alanı:** yalnız `cmp505`. `kmC05bSan` ile katı süzülür.
- **Ekipman ayrımı:** İnsan ekipmanı, `inventory`/`equipment` ve mevcut malzemeler (`mat29`) değişmez. Pet ekipmanı ayrı bir çantadadır.
- **Referans:** Kung Fu Saga yalnız sistem mantığı için kullanıldı. KFS'deki yapı şöyledir:
  - pet ekipmanı 5 yuvadır (boynuz/diş/göz/pençe/zırh), ayrı envanterde tutulur;
  - yıldız, güçlendirme, füzyon ve ayrıştırma vardır;
  - binek ekipmanı kristal taşla geliştirilir.

  Adlar (Ay Boynuzu, Yaban Özü, Ay Kristali, Tilki Fırtınası…), değerler ve görünüm özgündür.
- **Değerler:** Tüm oranlar **ADAY**. VIP değeri simülasyonla seçildi.
- **VIP:** Gerçek para, ödeme, VIP satışı ya da çevrim içi sistem eklenmedi. VIP yalnız sunucu yetkisiyle anlam kazanır; `km27Vip()` çevrim dışında 0 döndürür. Testlerde VIP bir fikstürdür.

## 1. Eksikler ve karşılıkları

| İstek | C05 tabanında | C05b |
|---|---|---|
| 1. Pet ekipmanı (boynuz/diş/göz/pençe/zırh) | Yok | 5 yuva (Ay Boynuzu, Kor Dişi, Sezgi Gözü, Gölge Pençesi, Pul Zırhı). Açılış: tilki Sv 1/1/10/20/30. |
| 2. Geliştirme, yıldız, füzyon, ayrı envanter | Yok | Ayrı **Yaban Çantası** (40). Geliştirme +0…+10 (altın + Yaban Özü). Yıldız 0…3★. Yıldız füzyonu (3 eşya → +1★) ve nadirlik füzyonu (3×3★ → üst nadirlik). Ayrıştırma → Yaban Özü. |
| 3. Aktif/pasif beceriler | Pasif: C05 evre becerileri (15) | Aktif: **Tilki Fırtınası** (pet), **Geyik Hücumu** (binek), **Gök Pençesi** (kanat). Hepsi yoldaş/kanat Sv20'de açılır. |
| 4. Binek ekipmanı ve geliştirme taşları | Yok | 4 yuva (Gece Eyeri, Gümüş Dizgin, Ay Nalı, Rüzgâr Koşumu). Geyik Sv 1/10/20/30'da açılır. +0…+20, **Ay Kristali** + altınla. Başarısızlık yoktur. |
| 5. VIP kart avantajı haftalık kotada çalışsın | Kusurlu: VIP4+ günde 2 kart alabilir, ama haftalık sınır 2 olduğu için haftalık kazanç 0 (J11 RED). | Haftalık sınıra VIP eki: VIP0..10 = `[0,0,0,0,1,1,2,2,3,3,3]` (sim seçimi). VIP4 → 3/hafta, VIP7 → 4, VIP10 → 5. Günlük VIP +1 artık gerçekten kullanılır. |
| 6. Denge korunsun | — | Tam ekipman (Mor 3★ +10, binek +20) güç +%5,6. Gök Pençesi boss DPS +%1,5. Dükkân altını haftalık av altının ≤ %9'u. Bkz. §4. |

## 2. Değerler (ADAY, `km_c05b_adapter.js` → `KMC05B`)

**Pet eşyası değeri:**

> taban[nadirlik] · (1 + 0,05·sv) · (1 + 0,15·yıldız)

Nadirlikler: Sade, Yeşil, Mavi, Mor.

| Yuva | Etki | Taban (Sade/Yeşil/Mavi/Mor) | En üst (Mor 3★ +10) |
|---|---|---|---|
| Boynuz, Diş, Pençe | Tilki hasarı | %1 / 1,5 / 2 / 2,5 | %5,44 (×3 = %16,3) |
| Göz | Saldırı (seviye temeline oran) | %0,3 / 0,5 / 0,7 / 1 | %2,18 |
| Zırh | Can (seviye temeline oran) | %0,6 / 1 / 1,4 / 2 | %4,35 |

- **Seviye temeli:** sınıf + seviye (`c.attack+3(Sv−1)` vb.). Ekipman yüzdesi bu temel üzerinden hesaplanır, böylece her seviyede aynı oranda kalır.
- **Geliştirme maliyeti** (sv → sv+1): (1+sv)·birim altın + (1+⌊sv/4⌋) Yaban Özü. Birim C03'tekiyle aynıdır: 50+⌊Sv/5⌋.
- **Ayrıştırma:** taban[1,2,3,5]·(1+yıldız) + ⌊sv/2⌋ Yaban Özü. Takılı eşya ayrıştırılamaz ve füzyonda tüketilmez.

**Binek ekipmanı** (seviye başına): Eyer can %0,2, Dizgin savunma %0,3, Nal saldırı %0,12, Koşum can %0,2.
- Seviye 20'de: can %8, savunma %6, saldırı %2,4.
- Geliştirme maliyeti (sv → sv+1): (1+⌊sv/5⌋) kristal + (1+⌊sv/2⌋)·birim altın.

**Kaynaklar:**
- **Boss zaferi** (`km3107Grant`; B1/B2/B3, kişisel, seçkin, boss):
  - %25 pet eşyası. Nadirlik karakter seviyesine göre: Sv1 [60,30,10,0], Sv100 [30,40,25,5], Sv300 [10,35,40,15].
  - %40 Ay Kristali.
  - Çanta doluysa eşya kaybolmaz, Yaban Özü'ne çevrilir.
- **Dükkân** (altın, kotalı):
  - Yaban Hediye Kutusu: 6 birim, günde 1, haftada 5.
  - Ay Kristali: 2 birim, günde 3, haftada 15.

**Aktif beceriler** (oyun saatiyle; duraklatmada saymaz; bekleme süresi kayda yazılmaz):

| Beceri | Açılış | Bekleme | Etki | Bağlantı |
|---|---|---|---|---|
| Tilki Fırtınası | Tilki Sv20 | 12 sn | Tilki vuruşu, ana hedef dışındaki en çok 3 düşmana (120 px) %60 sıçrar | `km335PetExtra` sarıcısı. Mevcut Sv3 %50 yan vuruşu ayrıca işler. |
| Geyik Hücumu | Geyik Sv20 | 15 sn | Binekteyken ilk vuruş ×1,5 (vuruşla otomatik iniş) | `deal()` sarıcısı, `km336Fight` inişinden önce |
| Gök Pençesi | Takılı kanat Sv20 | 20 sn | Boss vuruşu ×1,4 | `deal()` sarıcısı. Mühür Darbesi çarpanıyla bileşik. |

## 3. Teknik

**Yama** (`patch_c05b.py`; taban SHA doğrulamalı, tek çapa, ters kontrollü):
1. kayıt `cmp505`;
2. yükleme `cmp505`;
3. yeni oyunda sıfırlama;
4. C04 Deneyim dükkânı satırındaki haftalık payda `l.wCap` olur (VIP eki görünür);
5. `<script id="km-c05b">`.

**Sarıcılar** (ad üzerinden; motor yeniden yazılmadı): `km337CompStats`, `km334PetDmg`, `tick`, `km335PetExtra`, `deal`, `km3107Grant`, `save`, `kmC04ShopLeft`, `km3129Comp`, `km3134UI`.

**İşlem modeli:** altın → `cmp505` → katı kayıt. Kayıt yazılamazsa altın, malzeme ve `cmp505` geri alınır (J12). Saat geri alınırsa işlem reddedilir (J14).

## 4. Simülasyon (`sim/sim_c05b.py` → `sonuc_c05b.md`)

| Ölçüm | Sonuç |
|---|---|
| Güç (km324Power), Yeşil 0★ / Mavi 2★+5 / Mor 3★+10 | +%1,4 / +%2,8 / +%5,6 (Sv50–500 arası sabit; oran temelli) |
| Tilki hasarı (tam) | +%16,3. Tilki toplam hasarın küçük payıdır. C05 evre becerileriyle birlikte Sv91'de pet DPS ×1,37 × 1,163. |
| Gök Pençesi | Boss DPS +%1,52 |
| Geyik Hücumu | Sürekli savaşta üst sınır +%2,5; pratikte dövüş başına bir kez |
| Tilki Fırtınası | Tek hedefte 0; 4+ düşmanda tilki çıktısı +%31,5 |
| 5 yuva Mor 3★ | Sv300+ ≈ 85 hafta, Sv100 ≈ 248 hafta. Uzun vadeli hedef; günde 3 boss zaferi varsayımı (TAHMİN). |
| Binek +20 × 4 | ≈ 8,5 hafta (200 kristal) |
| Dükkân altını / haftalık av altını | Sv100 %4,8 · Sv300 %6,1 · Sv500 %9 |
| VIP kartı | Bir kartın haftalık XP payı en kötü %1,61 |

**VIP adayları.** Ölçüt (ADAY):
- VIP10 üstünlüğü ≤ %5;
- VIP4 üstünlüğü ≤ %2;
- haftada ≤ 7 kart;
- VIP arttıkça azalmayan.

| Aday | VIP10 | Uygun |
|---|---|---|
| A | %1,6 | evet |
| **B (seçilen)** | **%4,84** | **evet** |
| C | %8,1 | hayır |
| D | %8,1 | hayır |

Sim, adaptör değerinin seçilen adayla aynı olduğunu doğrular (çıkış kodu).

## 5. Test (gerçek Chromium, `test/c05b_browser.js`)

**C05b sonuçları:**
- **16/16** × 320/360/393/412, ayrı ayrı çalıştırıldı (`kanit/log/c05b_*.log`).
- **RED:** C05 tabanında 1/16 (`c05b_360_base_RED.log`). J11 tabanda VIP4/7/10 için de haftada 2 kart ölçüldü (kusur kanıtı).

**Testlerin kapsamı:**

| Test | Kapsam |
|---|---|
| J01 | Modül yüklü; kayda yalnız `cmp505` eklenir |
| J02 | RED TEAM süzgeç: tekrar eden kimlik, bilinmeyen yuva, çöp, sınır dışı değer, yanlış yuvaya takılı kimlik, çanta > 40 |
| J03 | Gerçek `baseStats` / `km334PetDmg`; yuva kilidi |
| J04 | Geliştirme maliyeti, en üst sınır, öz yetersiz |
| J05 | Yıldız ve nadirlik füzyonu; takılı eşya korunur |
| J06 | Ayrıştırma |
| J07 | Binek yuvası, kristal maliyeti, `baseStats` etkisi |
| J08 | Dükkân kotası ve nadirlik zarı |
| J09 | Gerçek `km3107Grant` boss ödülü; boss olmayan koşu ödül vermez; dolu çanta |
| J10 | Gerçek `tick` / `deal` ile üç aktif beceri ve bekleme süreleri (`km215Damage` ile birebir) |
| J11 | VIP haftalık kart, gerçek `kmC04Buy` |
| J12 | Katı kayıt hatasında geri alma |
| J13 | Yeniden yükleme kalıcılığı |
| J14 | Saat geri alma |
| J15 | Arayüz: C05 panelinin altında ve Oyuna dön üstünde; taşma/kırpma yok; düğmeler ≥ 40 px; gerçek tıklamayla füzyon ve geliştirme; VIP7 dükkân satırı "hafta 4/4" |
| J99 | Sayfa hatası yok |

**Regresyon** (C05b HTML üzerinde; `kanit/log/reg_*.log`):

| Paket | Sonuç |
|---|---|
| C01 | 22/22 |
| C01 savaş | 19/19 |
| C02 | 20/20 |
| C03 | 25/25 |
| C04 | 21/21 |
| V27 | 44/44 |
| V29b | 19/19 |
| V30 yoldaş | 10/10 (tek başına) |
| C05 | **10/12** — iki fark beklenen davranış değişikliğidir, hata değil (aşağıda) |

C05 testindeki iki farkın açıklaması:
- **H01:** "kayda yeni alan eklenmez" ölçütü C05 içindir; C05b bilerek `cmp505` ekler.
- **H06:** Boss vuruşu artık yeni aktif becerilerle çarpılıyor. Test binekteyken vurur: Sv5 kanatta Geyik Hücumu ×1,5 (2350/1562 = 1,50), Sv71 kanatta Gök Pençesi ×1,4 (2375/1692 = 1,40).

**Kayıt yarışı (bilinen O-C03-T1; müdahale edilmedi):**
- 4 genişlik paralel çalıştırıldığında J13, 320 ve 393'te kaldı; V30 yoldaş Y07 de 3'lü paralel yükte kaldı. Her ikisinde de hemen yeniden yüklemede daha eski kayıt seçildi.
- Tek başına çalıştırmada tümü geçti.
- Paralel kayıtlar `kanit/log/*_paralel*.log` dosyalarında.
- Kök neden C03 raporunda; düzeltme ChatGPT P0 dalında.

**Görsel denetim** (`kanit/ekran/`, 16 PNG: pet / binek / kanat / VIP × 4 genişlik):
- İlk turda 320 px'te takılı eşya kartında iki düğme adı 3 satıra sıkıştırıyordu.
- Düğmeler kart altında ayrı satıra alındı ve yeniden doğrulandı.

**Fiziksel Android:** BEKLİYOR (erişim yok).

## 6. RED TEAM özeti

| Saldırı | Sonuç |
|---|---|
| Kurcalanmış `cmp505` (J02) | Süzülür |
| Takılı eşyayı füzyonda yakmak (J05) | Reddedilir |
| Takılı eşyayı ayrıştırmak (J06) | Reddedilir |
| Boss ödülünü iki kez almak | Taban `run.reward` koruması nedeniyle ikinci çağrı `null` döner; sarıcı ödül eklemez |
| Saat geri alma (J14) | Reddedilir |
| Kayıt hatası (J12) | Tam geri alınır |

- **Altın üretme döngüsü yok:** Yaban Özü ve kristal satılamaz. Kutu fiyatı (6 birim) içinden çıkan eşyanın öz değerinden yüksektir.
- **Bilinen sınır:** Aktif bekleme süreleri oturumluktur; yeniden yükleme süreleri sıfırlar. Yeniden yükleme, bekleme süresinden uzun sürdüğü için etkisi küçüktür; sunucu sürümünde sunucu saatine taşınmalı (C06).

## 7. Açık / ADAY kalanlar

- Pembe nadirlik ve özel füzyon taşı (KFS'deki kutsal taş benzeri) **AÇIK**. Etkinlik ve kaynak kararı kullanıcıda.
- Yoldaşlara özgün yeni model ve çizim **AÇIK**: mevcut çizimler kullanıldı.
- Tüm sayılar ADAY. Günde 3 boss zaferi varsayımı TAHMİN; gerçek oynanış ölçümüyle güncellenmeli.

## 8. Yeniden üretim

```
qa/C05b-Yoldas-Ekipman-Aktif/build_candidate.sh ÇIKTI_KLASÖRÜ   # C01→…→C05→C05b, 15 hash OK
```

| Dosya | Boyut | SHA256 | CRC32 |
|---|---|---|---|
| c05b.html | 71.202.972 | `b92c66bc97b91ee07e3b928e7b72215fa34eeeea8321ca9ef68da7009d4432cd` | `e50885e6` |
| Kirik_Muhur_C05b_V30a_YoldasEkipman_ADAY.zip | 53.287.259 | `ed324c8ccf8ceb0220568ecc728514fd0c7416cb96bcc53fd4f9671f13849be8` | `7d0ac41e` |
| km_c05b_adapter.js | — | `d62297135797095d0fc7b3013244fc68d6efc3bb669b04d2226e9767c0c0f98a` | — |
| patch_c05b.py | — | `a02e8b33b7184ca55851bd46da8e5eb96c4d4313d75c47ebaa7c0f630b0a54cb` | — |
