# FBX15-P0 · XP PvE sonuç ekranında eski tam HP çizimi

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Açık madde | Ana liste "XP PvE sonuç HUD'ı. Yenilgi modalının altında önceki tam HP çizimi kalıyor." |
| Temel | V3 `c22315f4…` (Yeni-Oyun-Niyeti) |
| Aday | V4 HTML `41671ace6aaef0141776184a0b7730a12f8bd1ec7e445c8e42ab0892e58affbf` (69.981.371 bayt). [Hash kilitli yama](patch_pve_hud.py), 1 değişiklik, 31/31 JS sözdizimi temiz. |

## Kök neden
`km388Finish` öldürücü darbeyle aynı karede oyunu duraklatıp sonuç penceresini açıyor. HP/MP/XP çubukları yalnız `syncUI()` ile yazılıyor ve duraklamada bir daha çağrılmıyordu. Sonuç: gerçek can 0 iken arka HUD 237/237 ve dolu çubuk.

## ALT3
1. Her karede, duraklamada bile `syncUI()` — gereksiz DOM işi, düşük donanımlı Android'de maliyet. Reddedildi.
2. Yalnız yenilgi dalında HP metnini elle yazmak — süre dolması/zafer ve MP/XP tutarsız kalırdı. Reddedildi.
3. **Uygulanan:** Karşılaşma bittiği anda (zafer/yenilgi/süre; XP, boss, kule, dünya bossu) tek `syncUI()` çağrısı. Kayıt, ödül ve dönüş mantığına dokunulmadı.

## TEST
Chrome for Testing 158, playwright-core, dokunmatik 360×800 (XP Zindanı) ve 393×852 (XP Arena). Gerçek menü/giriş düğmeleri, gerçek düşman vuruşu; yalnız ölümcül vuruşu üretmek için düşmanın saldırısı yükseltildi (önceki testle aynı yöntem).

| Kontrol | V3 | V4 |
|---|---|---|
| Yenilgide HUD metni/çubuğu | 237/237, dolu → **RED** 2/2 | 0/237, %0 → **GREEN** 2/2 |
| Yenilgi: XP/altın yok, tek hak düşer, dünya kaydı korunur, yeniden açılış aynı | geçti | geçti |
| Savaş duraklatma regresyonu (6 koşul) | — | geçti |
| Dirilme rotası regresyonu (360/393) | — | geçti |
| Arşiv VM (ödül, ganimet, ekipman, demirci, mücevher, füzyon) | 50/50 | 50/50 |
| Sayfa hatası | 0 | 0 |

## /GÖRSEL-DENETİM
[Önce/sonra](gorsel/pve-hud-once-sonra.jpg) ve [HUD yakın plan](gorsel/pve-hud-yakin.jpg): yalnız HP değeri ve çubuk doluluğu değişti; pencere, renk, yerleşim aynı. Replica Diff aracı yok; Pillow kırpma ve elle karşılaştırma.

## Sınırlar
Boss/kule/dünya bossu yenilgisi aynı `km388Finish` yolundan geçiyor ancak bu turda ayrı tarayıcı testiyle koşulmadı. Fiziksel Android yok. TEST ZIP bir sonraki birleşik adayla (geçit etiketi düzeltmesi) birlikte paketlenecek; V4 HTML depo zincirinden birebir üretilebilir: V3 + `patch_pve_hud.py`.
