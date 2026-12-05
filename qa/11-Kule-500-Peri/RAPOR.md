# 11.x Mühür Kulesi 500 kat, her 5. katta büyük boss, 500 sonrası Peri (V7, kod değişikliği yok)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Sürüm | V7 `24c21db2…` ([paket](../../releases/08.1-V7-Malzeme/BIRLESTIRME.md)) |
| İstek | Kullanıcı: 500 katlı kule, her 5 katta boss, 500. kattan sonra peri sistemi |

## FACT CHECK: kodda ne var
- `KM3105_TOWER`: 500 ayrı kat (`tower_1…tower_500`). Her 5. kat (100 kat) **büyük boss** (Mühür Devi, Taş Yargıcı, Köz Hükümdarı, Ufuk Kolosu dönüşümlü); diğerleri altı asker boss türü. Kat 500: Sv500, güç 8.500, Ufuk Kolosu.
- Sıralı açılış (`km3105Next`), seviye + hikâye + güç kapısı (`km3159Qualified`), kat ödülü (`km3107Loot`): büyük boss katı ek altın/toz ve 4–5 nadirlik (yıldızlı) ekipman verir. Günlük kule ödülü kat sayısına göre en fazla 10 kader özü.
- Peri (`km3165*`): Sv500'de normal XP kapanır; Kahraman ekranındaki "Peri dönüşümü" ile Peri 1–100. Her Peri seviyesi +4 SAL, +2 SAV, +25 CAN, +8 MP. Peri XP yalnız ana/yan görev, XP arenası ve XP zindanından gelir; normal av vermez. Sv500 ekipman şartları korunur.

## TEST
[test_tower_peri.py](test_tower_peri.py). Chrome for Testing 158, dokunmatik 360×800 ve 393×852. Sentetik profil: 499 kat temizlenmiş, Sv500, 40 hikâye makbuzu (kayıt denetimi `ok`). Oyuncu kaydı değil.

| Kontrol | 360 | 393 |
|---|---|---|
| 500 benzersiz kat; büyük boss tam olarak her 5. katta (100) | geçti | geçti |
| Seviye ve güç gereksinimi hiç düşmüyor; her büyük boss ödülü önceki kattan yüksek | geçti | geçti |
| Kayıt denetimi 40 makbuzla `ok`; sıradaki kat 500 | geçti | geçti |
| Güç 7.511 < 8.500 iken etiket "Güç …" gösteriyor (kapı çalışıyor); güç tamamlanınca açık | geçti | geçti |
| Peri öncesi Sv500'de XP kapalı | geçti | geçti |
| Kule ekranı sayfa 50: "Kat 500 ◆ Büyük boss … Açık"; gerçek **MÜCADELE ET** ile giriş | geçti | geçti |
| Gerçek savaş (Ufuk Kolosu 66.161 HP, hero vuruşları 5.247), bitiş gerçek tick ile; ödül 12.580 altın + 507 toz + 1 ekipman **tek kez** | geçti | geçti |
| "500/500 kat tamamlandı", sonraki kat yok, ilerle düğmesi yok; günlük ödül 10 öz | geçti | geçti |
| Peri dönüşümü gerçek düğmeyle: Peri 1, +4/+2/+25/+8; ikinci dönüşüm reddi; XP yeniden açık | geçti | geçti |
| Peri XP: 47.510 XP → Peri 2 (+10 artık), av XP 0, Sv 500 kalıyor | geçti | geçti |
| Yeniden açılışta Peri, 500 kat ve statlar aynı · sayfa hatası 0 | geçti | geçti |
| Toplam | **19/19** | **19/19** |

Not: Sentetik Sv500 sıçraması oyunun Sv5/10/15 seviye ödüllerini ilk koşuda ölçümün ortasında ödedi (test düzeneği hatası, oyun hatası değil). Düzenek bu ödülleri oyunun kendi `km335CheckLevelRewards` akışıyla önceden ödeyip DEVAM ile kapatıyor; ardından aynı koşulda yeniden koşuldu.

Kısaltılmış bölüm: boss HP'si savaşın ilk saniyelerinden sonra 1'e düşürüldü, kalan bitiş gerçek oyun döngüsü ve hero saldırısıyla oldu. 500 katın her birinin tam savaşla oynanması bu testte yok; denge (her katın gerçek süre/zorluk eğrisi) ayrı açık madde.

## /GÖRSEL-DENETİM
[393 özet: kule sayfası, Kat 500 savaşı, zafer, Peri](gorsel/kule-500-peri-393.jpg) · [kule 360](gorsel/kule-sayfa-50-360.jpg) · [Peri 360](gorsel/peri-360.jpg). Ufuk Kolosu modeli, boss can çubuğu, süre, kat bilgisi, ödül kartları ve Peri ekranı okunur; taşma yok. Görsel değişiklik yapılmadı.

## Açık kalanlar
- 1→500 doğal oynanış eğrisi (her katın gerçek süre ve kazanma oranı) ölçülmedi; denge turu gerekiyor.
- Peri 100 sonrası tavan ("Peri 100 · tavan") yalnız kodda görüldü, tarayıcıda Peri 100'e çıkılmadı.
- **Fiziksel Android, gerçek WebView/APK yapılmadı.**

## Tekrar
`CHROME=/yol/chrome python3 test_tower_peri.py index.html seed.json 393 cikti/` (ve 360).
