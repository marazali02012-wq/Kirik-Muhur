# V28 XP ekonomisi: eğri, günlük tavan, XP Zindanı koşu tavanı, Sınav Mührü fiyatı

Bu klasörde iki iş var:
- **Kalibrasyon:** `calib.py` ve `degerlendir.py`.
- **Oyun yaması:** [`patch_v28_xp.py`](patch_v28_xp.py). Hash kilitli ve geri alınabilir; V27 `b7334fc1…` üzerine uygulanır.

Ana `index.html`, kayıt anahtarı `kirikMuhurQuestFlowV324Test` ve canlı sürüm değişmedi.

## Kararlar (V28 komutu madde 1, 2, 7)
| Kural | V27 | V28 |
|---|---|---|
| Seviye XP ihtiyacı | 95·Sv | `KM28.need[Sv]` = efor(Sv) × günlük kapasite(Sv) |
| Günlük seviye sınırı | 10 + 10·gün | `KM28.cap[gün]`: DÜZENLİ P50 yolunun %15 önü (gün 1 Sv20). Banka 10 seviye (değişmedi). |
| XP Zindanı ödülü | öldürme × (Sv·95·0,084·zorluk). 49–93 öldürmede zafer ödülünün 5–10 katı | koşu tavanı = zafer ödülü (`km3132DiffPrize`); öldürme başına tavan/40 |
| Sınav Mührü fiyatı | 40·Sv·k | k·min(40·Sv, 6000) (Sv≤150 aynı) |
| Peri | 47500 + 950·(P−1) | değişmedi |

## Eğri
- **Efor:** ihtiyaç ÷ kapasite.
  - Düğümleri Sv 1/50/100/200/300/400/500, değerleri {'1': 0.089792, '50': 0.092772, '100': 0.310123, '200': 0.349272, '300': 0.419126, '400': 0.502952, '500': 0.603542}.
  - Düğümler azalmaz. 200'den sonra her 100 seviyede ×1,2.
- **Örnek ihtiyaç:** Sv1 95 · Sv50 3185 · Sv100 23579 · Sv200 55298 · Sv300 86403 · Sv400 129906 · Sv499 185253.
- **Efor, 25 seviyelik bantlarda kesin artan:** [0.091, 0.092, 0.149, 0.258, 0.315, 0.325, 0.335, 0.345, 0.359, 0.376, 0.393, 0.411, 0.43, 0.451, 0.472, 0.493, 0.516, 0.541, 0.566].
- **En büyük komşu sıçrama:** %17.
  - Sıçramalar yalnız içerik basamaklarında: Sv16, Sv29/30 (Zor), Sv79/80 (Kâbus), Sv149/150 (Cehennem).
  - Bu seviyelerde kapasite de aynı oranda sıçrar.

## Simülasyon (1000 oyuncu, tohum 20261206, V28 tavanı)
| Profil | Sv200 gün P10/P50/P90 | Sv500 gün P10/P50/P90 | Peri 100 gün | tavanda gün |
|---|---|---|---|---|
| P30 | 50/50/52 | 194/197/201 | 39 | %0 |
| P60 | 50/50/51 | 187/188/191 | 39 | %0 |
| DUZENLI | 50/50/51 | 189/191/195 | 39 | %0 |
| YOGUN | 41/41/41 | 159/160/162 | 34 | %18 |
| DUZENSIZ | 102/117/136 | ulaşmıyor | — | %0 |
| VIP4 | 50/50/51 | 189/191/195 | 39 | %0 |
| VIP6 | 50/50/51 | 189/191/195 | 39 | %0 |
| DUZENLI_MUHUR | 44/44/45 | 173/175/179 | 36 | %0 |
| DUSUK_EKIP | 59/59/60 | 199/201/203 | 39 | %0 |

- **Madde 1 (180–210 gün): sağlanıyor.**
  - DÜZENLİ: 189/191/195.
  - Sv200 50 gün; ilk 200 seviye akıcı.
  - 200 sonrası her 100 seviye: 39 → 46 → 46 → 55 gün.
- **Sınav Mührü:** DÜZENLİ+MÜHÜR profili, P25 net altın ve eksi gün oranı.
  - V27 fiyatıyla: 201-300: 1128 (15%) · 301-400: -1638 (40%) · 401-500: -5130 (70%)
  - V28 tavanıyla: 201-300: 5097 (0%) · 301-400: 6375 (0%) · 401-500: 8067 (0%)
  - YOĞUN profil, V28 tavanıyla: 201-300: 25942 (0%) · 301-400: 27247 (0%) · 401-500: 27360 (0%)

## Kök neden (RED/KÖK NEDEN)
1. **İlk eğride efor düşüyordu.**
   - İlk sürüm `95·Sv·m(Sv)` biçimindeydi ve hedef günlere oturtulmuştu.
   - Efor Sv151–175'te ve Sv275–325'te düşüyordu. Ek olarak 25 seviyelik gün sayısı 9→7 iniyordu.
   - Kök neden: eforda kısıt yoktu. Bu, madde 2'deki "gereksinim düşmesin" kuralına aykırıdır.
   - Düzeltme: ihtiyaç = efor × kapasite biçimine geçildi ve efor düğümleri azalmaz yapıldı.
2. **Yumuşatılmış kapasite Sv150'deki basamağı gizliyordu.** Cehennem zorluğu Sv150'de kapasiteyi artırır; yumuşatma bunu sakladığı için efor 0,349 → 0,344 düştü. Kapasite artık yürüyen en büyük değerle hesaplanıyor, yumuşatma yok.
3. **Sv296'da yapay %18 sıçrama.**
   - Simülasyon, az öldürmeli Cehennem koşusunu daha yüksek ödeyen Zor koşusuna yeğliyordu.
   - Oyuncu daha çok ödeyen zorluğu seçer: Sv≥150'de `max(üst, Zor)` kullanıldı.
4. **Görsel denetim.** XP Zindanı ayrıntısında "her gün +10" yazıyordu; tavan artık tablo. Yerine yarının gerçek sınırı yazıldı: "Sv 379 · yarın Sv 381".

## Eski kayıt (seviye korunur)
- Seviye hiç düşmez.
- XP ve banka bir kez `need28(Sv)/(95·Sv)` oranıyla ölçeklenir; aynı ilerleme yüzdesi korunur.
- Ölçeklenen kayda `cap106.v = 28` işareti yazılır; ikinci açılışta yeniden ölçekleme olmaz (test 2.2).
- Doğum günü olmayan eski kayıtta doğum günü tablodan seçilir: bugünkü sınır mevcut seviyeyi kapsar.
- Sınırın üstündeki eski oyuncu seviyesini korur. XP need−1'de birikir ve sınır yetişene kadar bankaya gider (test 2.4).

## Test
| Test | Sonuç |
|---|---|
| [test_v28.js](test_v28.js): gerçek oyun, Chromium, gerçek dokunma. Beklenenler `v28_egri.json`'dan bağımsız hesaplanır. | 320 / 360 / 393 / 412 px: her genişlikte **34/34** ([kanit/](kanit/)) |
| RED: aynı test bozuk sürümlerde ([kanit/red](kanit/red)) | V27: KM28 yok, test 1.0'da durur. Koşu tavanı yok: 1 FAIL. v işareti yok (çift ölçekleme): 4 FAIL. Mühür tavanı yok: 1 FAIL. Eski XP ölçeklenmiyor: 2 FAIL. |
| Regresyon, V28 üzerinde 360 px ([kanit/regresyon](kanit/regresyon)) | V27 boss testi 44/44. 12 eski testin 10'u tam geçti. |

İki eski testin başarısızlığı V27 tabanında da aynıdır (`reg/ozet`), yani beklenen tasarım farkıdır:
- `offline_training` 19/20: Sv35'te günlük sınır çevrim dışı XP'yi kırpıyor.
- `calendar` 12/13: kişisel boss 3 → 2 hak (V27).

## Sınırlar
- Simülasyon gerçek oyuncu verisi değildir. Ölçülmüş koşular (49–93 öldürme) ve oyun formülleri kullanılır.
- DÜZENSİZ profil 330 günde Sv500'e ulaşmıyor. Bu tasarım gereğidir: günde 4 kez oynayan, ara veren oyuncu.
- Sunucu karşılığı ayrı commit'tedir (migration 0005).
