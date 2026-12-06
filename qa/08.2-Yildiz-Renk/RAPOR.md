# 08.2 Ekipman yıldız/renk kuralı: füzyon menüsü çantayla aynı adı kullanıyor (V8)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V7 `24c21db2…` → V8 `5b1eb20e…` ([paket](../../releases/08.2-V8-Yildiz/BIRLESTIRME.md)) |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_star_names.py): füzyon tarif menüsünde tek ifade. Tarif sayıları, yıldız çarpanları ve kademe sınırları değişmedi. 31/31 JS sözdizimi temiz. |

## Kural ve FACT CHECK
Kural ([G01 çizim listesi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/g01-gorsel-varliklar/docs/G01_CIZIM_LISTESI.md), kesin şartname "kademeler, yıldızlar, renkler ve füzyon tarifleri birbirine bağlı"): 1★ beyaz, 2★ turuncu, 3★ kırmızı, 4★ yeşil, 5★ çok renkli. R kademesi rengi seçmez.

Oyunda çanta hücresi, eşya kalitesi ve detay etiketi bu kuralı `kmGearStar` ile uyguluyordu. **Kök neden:** füzyon tarif menüsü tek başına eski `KM3164_STARS[].n` adlarını okuyordu: Altın, Kızıl, Kızıl, Pembe, Prizmatik. Aynı ekranda tarif "Prizmatik 5★", çıktı kartı "Çok renkli 5★" yazıyordu. V8 menüyü `kmGearStar(n).name` ile aynı kaynağa bağladı.

## TEST
[test_star_colour.py](test_star_colour.py): her yıldız için iki R kademesinde (en düşük izinli ve R24) gerçek `km332Make` eşyası, gerçek Çanta ekranı ve gerçek Donanım Füzyonu ekranı; menüde 5–9 tariflerinin her biri seçilip çıktı kartı okunuyor.

| Kontrol | V7 | V8 |
|---|---|---|
| Kalite etiketi "Beyaz 1★ … Çok renkli 5★" (10 eşya) | geçti | geçti |
| Çanta hücresi `data-km-s` ve R etiketi (10 eşya) | geçti | geçti |
| Aynı yıldız farklı R kademesinde aynı renk; 2/3/4★ birbirinden farklı | geçti | geçti |
| Füzyon menüsü 1–5★ adları kuralla aynı | **5 RED** | geçti |
| Füzyon çıktı kartı adı = menü adı | geçti | geçti |
| Sayfa hatası | 0 | 0 |
| Toplam (360 ve 393) | **27/32** | **32/32** |
| Arşiv VM regresyonu | — | 50/50 ([TAP](legacy-vm-v8.tap)) |

## /GÖRSEL-DENETİM
[360: çanta, V7 füzyon, V8 füzyon](gorsel/yildiz-ozet-360.jpg) · [V8 393](gorsel/fuzyon-v8-393.jpg). Çantada 1★ beyaz, 2★ turuncu, 3★ kırmızı, 4★ yeşil, 5★ çok renkli çerçeve R3/R24 ve R12/R24'te aynı. Menü metni aynı genişlikte sığıyor; yerleşim değişmedi.

## Sınırlar
- `KM3164_STARS[].c` renkleri artık hiçbir yerde okunmuyor; davranış etkisi yok, bozmamak için silinmedi.
- **Fiziksel Android yapılmadı.**
