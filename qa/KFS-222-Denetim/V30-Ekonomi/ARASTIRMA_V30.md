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

## Ek tur (06.12.2026, V30 ekonomi): App Store sürüm notları

Kaynak: apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865, sürüm geçmişi (HTTP 200).
- Alıntılar 125 karakter kuralıyla kısaltıldı.
- Referans adları yalnız kanıt için burada durur; **oyuna girmez**.
- Aynı arama kelimeleriyle yapılan 3 web aramasında KFS'ye ait pet/binek/kanat/füzyon/mağaza rehberi bulunamadı. Çıkan sonuçlar başka oyunlara aitti ve kullanılmadı.

| Sürüm / tarih | Alıntı (kısaltılmış) | Sistem mantığı → Kırık Mühür karşılığı |
|---|---|---|
| 1.7.9014 · 28.04.2023 | "Defeat the Conqueror's Palace boss to get the 12 parts of Dominus Emperor Suit" | **Boss → set parçası.** Belirli bir boss, belirli setin parçalarını düşürür. KM: boss-v2 ailelerine set bağı (O40-c). Hedefli edinim B modeline (O39) uyar. |
| 1.7.9014 | "Warlord's Tomb Gameplay Cross server gameplay, drop equipment!" | **Sunucular arası zindan ekipman düşürür.** KM: S48 sunucular arası, KAPSAM: sunucu (A0 sonrası). |
| 1.7.9014 | "Defeat the boss of each map to get Anima." | **Her harita bossu ayrı bir gelişim malzemesi verir.** KM: boss-v2'de her aileye 1 öz (0008 b2_extras) → uyumlu. |
| 1.7.9014 | "Fighter Coins can be exchanged for rare rewards" | **Mod para birimi → takas mağazası.** KM: S47 mağaza, ayrı para (onur/lonca) planı. |
| 1.8.4000 · 16.10.2023 | "8-star … mergering", "Power of Four 1-star Set", "Flocking 4-star … Gear" | **Yıldız 5'te bitmiyor** (8★ birleştirme) ve setler yıldız kademeli. KM: 5★ üstü yok (KM27_STARMIN 5 öğe). Uzun oyun için set yıldızı ayrı eksen olabilir (O40-d, ILERI). |
| 1.8.5000 · 21.12.2023 | "New Pink 1-3stars quality … Gears", "Added the pet gear dismantle feature" | **Yeni nadirlik + yıldızlar sürümle eklenir. Pet ekipmanı söküm (dismantle) → malzeme.** KM: V30 B modelinde söküm → parça (0007 km_gear_salvage) aynı mantık. Pet ekipmanı yok (S14 ILERI). |
| 1.8.7001 · 23.02.2024 | "Added New Set: Five Element Dragon", "Added Demonic Abyss Layer 8" | **Setler ve kat sayısı sürümle büyür** (canlı oyun içerik akışı). KM: kule katları 500'e kadar mevcut. |
| 1.8.8001 / 1.8.9001 · 2024 | "Added the Transformation Set system." | **Dönüşüm/görünüm seti ayrı sistem.** KM: S41 kostüm, kısmi. |
| 1.7.4.001 … 1.9.7011 | "The highest level of gems has been raised to 12;" | Mücevher tavanı 12 (önceki turla aynı bilgi). Tavanlar sürümle yükseltilir. **Bu, V30a yoldaş tavanını Sv'ye bağlayan kararla tutarlı.** |

**Tasarım çıkarımları (özgün sayılar, referans oran ve fiyatı kopyalanmaz):**
1. Hedefli edinim (boss→set parçası, söküm→malzeme) KFS'de sürümlerle eklenmiş. O39 B modeli bu yönle uyumlu.
2. KFS'de yıldız ekseni 5★'ta bitmiyor. KM 5★'ta bitiyor ve simülasyonda tam 5★ 1s oyuncu için gün ≈522'de (kule −2) geliyor.
   - 730 gün sonrası için ek eksen gerekir (set yıldızı / geliştirme tavanı / Peri ekipmanı).
   - Karar O40-d, şimdilik ILERI.
3. Pet/binek/kanat yükseltme ayrıntısı (başarı, şans, tavan) hiçbir kaynakta bulunamadı.
   - V30a eğrisi tamamen özgün.
   - Kaynakta da "tavanı sürümle yükselt" dışında bir kural yok.
