# V29b — B2 Gelişim Zindanı gerçek malzemeleri (rapor)

V28 komutu madde 5: B2 ödülü ekipman + geliştirme taşı + kanat malzemesi.
- V28 tabanında taslak olarak yazılmıştı (`qa/V28-XP-Ekonomi/patch_v28_b2.py`, test edilmemişti).
- V28 iptal edildi. Yama V29 (`c950fd3e…`) üzerine taşındı ve test edildi: `patch_v29b_b2.py`.

## Kural
**Havuz.** Her B2 boss iki tür malzeme verebilir. Havuz sunucu `km_boss_catalog.b2_extras` ile aynıdır (test 1.0):

| Boss | Türler |
|---|---|
| KM-B020 | Geliştirme Taşı · Tilki Evrim Özü |
| KM-B035 | Geliştirme Taşı · Mücevher |
| KM-B050 | Geliştirme Taşı · Kanat Özü |
| KM-B065 | Geliştirme Taşı · Geyik Evrim Özü |
| KM-B080 | Mücevher · Tilki Evrim Özü |
| KM-B100 | Geliştirme Taşı · Kanat Özü |
| KM-B125 | Mücevher · Geyik Evrim Özü |
| KM-B150 | Kanat Özü · Tilki Evrim Özü |

**Zar.**
- Her tür için bir zar atılır, olasılık %35 (`KM27_LOOT['2'].ex`, V27 ile aynı).
- Başarılı zar 1 adet malzeme verir. V27'de aynı zar ruh tozu ekliyordu; artık ruh tozu tabanı yalnız taban + Sv/50 kademesidir.
- Zar sayısı ve olasılık değişmedi.

**Kullanım.** Her adet bir yükseltme adımının ruh tozunu öder. Altın aynen ödenir. Malzeme varsa önce o kullanılır.

| Malzeme | Ne yükseltir |
|---|---|
| Geliştirme Taşı | Ekipman |
| Kanat Özü | Kanat |
| Tilki Evrim Özü | Ruh Tilkisi |
| Geyik Evrim Özü | Binek |
| Mücevher | Taş çantasına 1. seviye mücevher eklenir (saldırı / savunma / can) |

**Kayıt.**
- Yeni alan `mat29` isteğe bağlıdır. Kayıt anahtarı değişmez.
- Eski kayıtta alan yoksa bütün malzemeler 0 başlar.
- Kurcalanmış değer temizlenir: negatif ve kesirli değer 0 olur, 9999'u aşan değer 9999'a indirilir, bilinmeyen alan atılır.

## TEST (bu oturumda çalıştırıldı)
| Paket | Sonuç |
|---|---|
| `test_v29b.js` × 320/360/393/412 | **19/19 × 4** |
| V27 boss testi V29b üstünde | 44/44 |
| V29 XP testi V29b üstünde | 25/25 |
| RED: hibe yok | Yakalandı (2.2) |
| RED: taş kullanılmaz | Yakalandı (3.1, 3.5) |

Ayrıntılar:
- **Gerçek B2 zaferi** (KM-B050): Geliştirme Taşı +1 ve Kanat Özü +1. Malzemeler zafer ekranında görünür, kayıtta ve yeniden açılışta korunur.
  - Bu testte zar sentetik olarak sabitlendi (`km27Rand`). Oran testi 1.2 ise gerçek rastgele sayıyla 40 000 zar attı ve %35 ±1,5 puan içinde kaldı.
- **Ekipman:** taş varken adım ruh tozu harcamaz ve taş 1 azalır. Taş bitince toz ödenir.
- **Kanat:** 1→2 adımı özle tozsuz geçer, 2→3 adımı 10 toz ister. Altın iki adımda da ödenir.
- **Ruh Tilkisi / binek:** evrim özü bir adımı tozsuz öder.
- **Mücevher:** 3 hibe çantaya 3 adet 1. seviye mücevher ekledi.

## /GÖRSEL-DENETİM
`kanit/b2-menu-320.jpg` ve `kanit/b2-zafer-320.jpg` (412 de var):
- B2 menüsünde çanta satırı ve kural notu kırılarak sığıyor.
- Zafer ekranında "1 Geliştirme Taşı" ve "1 Kanat Özü" kutucukları altın, toz ve ekipmanın yanında, taşma yok.

## Bu sürümde değişmeyenler (açık kararlar)
- **Sınav Mührü fiyatı:** V27 değeri (40·Sv) korunur. V28'in fiyat tavanı önerisi `O27` olarak onay bekliyor.
- **B3 oranları:** V27 ile aynı. V27 testi 44/44 oran bölümünü içerir.
- **Yeniden doğma:** Sv50 10 dk, Sv100 30 dk korunur (boss testi 3.5).
- **Ekonomi:** malzeme bir adımın tozunu öder, altını ödemez. Toplam toz arzı V27'deki ek zarla aynı olasılıkta kalır; değer farkı simüle edilmedi (açık iş).
