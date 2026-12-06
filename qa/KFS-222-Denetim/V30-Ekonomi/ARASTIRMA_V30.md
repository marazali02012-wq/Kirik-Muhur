# KFS araştırma turu — 06.12.2026 (V30 ekonomi için)

**Kural:** Bulunan sayılar Kırık Mühür'e kopyalanmaz. Yalnız sistemin varlığı ve mantığı kanıt olarak kullanılır. Tarih ve güven düzeyi her satırda belirtilmiştir.

## Okunan kaynaklar

| Kaynak | Durum | Kanıt | Güven |
|---|---|---|---|
| [dudcode — Kung Fu Saga](https://www.dudcode.com/game/kung-fu-saga/) | Açıldı. Alt sayfa yok; yalnız sayfa içi bağlantılar | EXP İksiri: "1 saat %50 XP". Çevrim dışı kartı: "+2 saat". Kişisel boss jetonu: "her girişte iki". Boss yenileme kartı: dünya / araf / boss merkezi / çapraz sunucu haritalarında. Kanat ve dublör özü: "kullanım başına 50 EXP". Protoss yükseltme hapı: yıldız artırır, şekil değiştirir | Üçüncü taraf eşya açıklaması, tarihsiz |
| [BlueStacks başlangıç rehberi](https://www.bluestacks.com/blog/game-guides/avatars-saga/avs-beginner-guide-en.html) (04.09.2023) | Açıldı | Gümüş: ucuz kaynak, Gümüş Dükkânı. Bedava külçe: B-Külçe dükkânında niş kaynak; ücretli külçe ayrı. Pet ve binek ilerlemesi: yükseltme + evrim. Nadir pet ve binek şans çekilişinden | Rehber |
| [App Store sürüm geçmişi](https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865) | Açıldı | Mücevher en yüksek seviye 12 (v1.9.7011). Pembe 1–3★ ekipman, 4★ ekipman. Set sürümlerle eklenmiş: "Five Element", "Power of Four 1-star", "Transformation Set". Pet ekipmanı sökme (v1.8.7001). 9. sınıf değişimi (v1.8.4000) | Birincil ürün metni; oran yok |
| [GamingonPhone rehberi](https://gamingonphone.com/guides/avatars-saga-beginners-guide-and-tips/) | Arama sonucu | Onur puanı: PvP'den gelir, özel eşya ve ekipman satıcısında harcanır. Lonca puanı: lonca dükkânı | Rehber, arama özeti |
| [Minute Tactics kodlar](https://www.minutetactics.com/codes/kung-fu-saga-promo-codes) | Arama sonucu | Binek, pet ve ilahi silah yükseltmesi güç kaynağı | Düşük |
| Medium başlangıç serisi bölüm 3 ve 5 (forge/füzyon, kule) | **403**, erişilemedi | — | — |

## Bulunamayanlar (bilinmiyor; uydurulmadı)

- Mağaza günlük ve haftalık satın alma sınırları.
- Boss düşme oranları.
- Pet, binek ve kanat seviye tavanları ve evrim aşama sayısı.
- Füzyon tarifleri ve başarı oranları.
- Set taşı değerleri.

Aranan sorgular:
- "Kung Fu Saga" pet evolution mount wing upgrade guide
- "Kung Fu Saga" fusion star equipment boss drop set stone honor shop

Sonuçların çoğu benzer adlı başka oyunlara aitti (Crystal Saga, Aura Kingdom); bunlar kullanılmadı.

## Tasarıma etkisi (yalnız sistem mantığı)

1. **Pet, binek ve kanat referansta "seviye + evrim/yıldız" iki katmanlı.** Uzun ömür için seviye tavanı tek başına bitmiyor; evrim ayrı malzemeyle ilerliyor. Plan (S14–S16): Sv'ye bağlı seviye tavanı + her 10 seviyede evrim aşaması (öz tüketir).
2. **Ayrı para birimi ve ayrı dükkânlar.** Gümüş, bağlı ve bedava külçe, onur, lonca. Plan: S50/S51 ayrı defterler; ücretli para yok (T06).
3. **EXP iksiri süreli çarpan, çevrim dışı kartı süre uzatma.** Plan S53: günlük toplam XP sınırı **eklenmez**. İksir yalnız süreli çarpan; çevrim dışı süre bankası mevcut 1200 dk kuralına ek.
4. **Mücevher üst seviyesi 12.** Bizdeki `KM3133_MAX = 12` ile aynı; değişiklik gerekmez.
