# P0 GREEN: Onaylı Yeni Oyun, eski sekme kapansa da geri dönmüyor (atomik sıfırlama niyeti)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` (main + `kirik-muhur-3-224-superpowers-qa` + `kirik-muhur/fbx15-p0-savas-duraklatma` birleşimi) |
| Kapatılan RED | [Eski sekme kapanınca onaylı Yeni Oyun geri dönüyor](../yeni-oyun-sekme-kapanisi-red/RAPOR.md), commit `28c1826` |
| Oyun temeli | V2 HTML `880ed0bd…85213`. Drive'a gerek kalmadan depodaki Dirilme-Rotası HTML'i (`08b69bf7…`) + `cift-ret/patch_handoff_retry.py` ile **birebir** yeniden üretildi. |
| Aday | V3 HTML `c22315f4…bef1cef` (69.981.348 bayt). [TEST ZIP parçaları ve hash](../../../releases/FBX15-P0-Yeni-Oyun-Niyeti/BIRLESTIRME.md) |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_reset_intent.py): 6 metin değişikliği, yalnız kayıt motoru. 31/31 JS sözdizimi temiz. |

## Kök neden
`km328Reset` IndexedDB'deki ana kaydı tek işlemde siliyor, localStorage kopyasını ve "yeni oyun" işaretini ise bu işlemin JS `oncomplete` işleyicisinde temizliyordu. İki depolama alanı tek atomik işlemle yazılamaz; arada dayanıklı bir "sıfırlama onaylandı" kaydı yoktu. Native commit ile JS işleyicisi arasında sekme kapanırsa yeni sahip sekme yalnız localStorage'daki eski kahramanı görüp IndexedDB'ye geri aynalıyordu.

## ALT3
1. **Önce localStorage'a niyet işareti yazmak:** IndexedDB işlemi iptal olursa işaret yanlış kalır ve "hiç IndexedDB kopyası yoktu" ile "silme tamamlandı" ayırt edilemez. Reddedildi.
2. **localStorage'ı önce silmek:** IndexedDB işlemi iptal olursa tek kopya kalır, kayıt kaybı riski. Reddedildi.
3. **Uygulanan:** Silme ile **aynı IndexedDB işleminde** `kirikMuhurQuestFlowV324Test.sifirlamaNiyeti` = `{v:1, at, local:<sıfırlama anındaki localStorage baytları>}` yazılır. İkisi birlikte commit olur ya da hiçbiri olmaz. Açılışta, tek kayıt sahibi alındıktan sonra:
   - IndexedDB'de kayıt **varsa** niyet eskimiştir → silinir, kahraman korunur.
   - IndexedDB kaydı yok ve localStorage **boş veya kaydedilen baytlarla birebir aynı** ise sıfırlama tamamlanır (işaret + yerel silme), niyet silinir.
   - localStorage farklı bir kahraman taşıyorsa veya niyet bozuksa **çelişki** → kahraman korunur, niyet silinir, oyuncuya bildirim.
   - localStorage okunamıyorsa niyet saklanır, mevcut güvenli açılış engeli çalışır; erişim gelince tekrar denenir.
   - Her başarılı IndexedDB kayıt yazımı aynı işlemde eski niyeti siler.

## TEST, X10 ve RED TEAM
Chrome for Testing 158.0.8127.88, Playwright (Python), dokunmatik mobil görünüm 360×800 ve 393×852, çevrim dışı. Hızlandırılmış zaman yok; hata enjeksiyonu yalnız tarayıcı depolama çağrılarında.

| Kontrol | V2 (eski) | V3 (aday) |
|---|---|---|
| RED: IndexedDB commit sonrası eski sekme JS işleyicisi çalışmadan kapanıyor (360, 393) | **2/2 eski 16 görev / 4509 altın / tek makbuz geri geldi** | **2/2 temiz yeni oyun**, yeniden açılışta da temiz |
| Native iptal + eski sekme kapanışı (360, 393) | 2/2 kahraman korundu | 2/2 kahraman korundu |
| Önceki sıfırlama testleri: başarı, işaret reddi, silme reddi, IndexedDB iptali (×2 genişlik) | 8/8 | 8/8 |
| Çift yerel ret (×2) · sekme devri başarı/iptal (×2) | 2/2 · 4/4 | 2/2 · 4/4 |
| Açık kurtarma iptal/ret/iki kopya (×2) | 6/6 | 6/6 |
| Çift bozuk JSON/makbuz, IndexedDB/yerel boşluk (×2) | 8/8 | 8/8 |
| Niyet kenar durumları E1–E7 (×2) | — | **14/14** |
| Arşiv VM regresyonu (ödül, ganimet, rollback, ekipman, demirci, mücevher, füzyon) | 50/50 | 50/50 |
| Doğal 75 sn oyun (gerçek karakter oluşturma, otomatik görev), yeniden açılış, gerçek Ayarlar → Yeni Oyun | görev 3 / 426 altın / Sv3 | aynı; 360'ta da aynı |
| Sayfa hatası | 0 | 0 |

E1 farklı yerel kahraman (çelişki) korundu · E2 IndexedDB kaydı varken eski niyet silindi · E3 bozuk niyet yok sayıldı · E4 localStorage okunamazken açılış engellendi, niyet ve kahraman korundu · E5 commit edilmiş niyet temiz yeni oyunla tamamlandı · E6 sekme içi yerel silme reddinde iki kopya korundu, niyet kalmadı · E7 tam sıfırlama ve sonrasında yeni kahraman kaydında niyet kalmadı. [Ölçümler](kanit.json).

Not: Testlerin ilk koşusunda iki test düzeneği hatası (E6'da onay penceresinden önce okunan ara durum; çift-bozuk betiğinde eksik `os` importu ve sabit `/tmp/chromium` yolu) görüldü; oyun hatası değildi, düzenek düzeltildi ve her iki sürüm aynı koşullarda yeniden koşuldu.

## /GÖRSEL-DENETİM
Değişiklik yalnız kayıt motorunda. 393×852 doğal oyun, Ayarlar ve Yeni Oyun sonrası ekranlarda V2/V3 piksel farkı **0** ([yan yana](ekran/dogal-oyun-once-sonra-393.jpg)). RED senaryosunda V2 "Kayıtlı kahraman · MACERAYA DEVAM ET" ve eski oyun sahnesine dönüyor, V3 "Yeni macera" ekranını gösteriyor ([önce/sonra](ekran/sekme-kapanisi-once-sonra.jpg)). Yerleşim, renk, taşma ve HUD değişmedi. Replica Diff aracı bu ortamda yok; karşılaştırma Pillow piksel farkı ve elle inceleme ile yapıldı.

## FACT CHECK ve sınırlar
- Drive'daki sentetik profil (`d8de7b…`) bu oturumdan erişilemedi (Google giriş sayfası). Aynı ölçütte (16 görev, 4509 altın, tek `mission-4` makbuzu, `km203AuditSave` = ok) yeni sentetik profil gerçek karakter oluşturma ekranı ve oyunun `save()` fonksiyonu ile üretildi: [mkseed.py](mkseed.py), [seed.json](seed.json) `6d431701…`. Oyuncu kaydı değil; kahraman seviyesi 1 kaldı. Doğal Chrome profili isteyen bozuk-kopya, okuma-reddi, tek-kopya, cift-ret ve es-zamanlı testleri aynı nedenle **koşulamadı**.
- Kung Fu Saga [Play sayfası](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) bu tur yeniden okundu: sunucu hesabı tabanlı; yerel Yeni Oyun/sekme davranışı referansa atfedilmedi. Referans görsel kopyalanmadı.
- Kalan risk: sekme içi sıfırlama yerel adımda reddedilir **ve** ardından gelen IndexedDB yeniden yazımı da aynı anda reddedilirse, bir sonraki açılış onaylanmış sıfırlamayı tamamlayabilir (kullanıcı sıfırlamayı onaylamıştı; kayıp değil, gecikmeli tamamlanma). Tek IndexedDB işlemi dışındaki tarayıcı çökmesi ve gerçek disk hataları sentetik enjeksiyonla temsil edildi.
- **Fiziksel Android, gerçek WebView/APK, ana dal, Play ve canlı yayın yapılmadı.** Genel P0 kabulü açık.

## Tekrar
`index.html` (V3 veya V2), `seed.json` ve bu klasördeki `*.py` dosyalarını bir klasöre koy; `CHROME=/yol/chrome sh run_regression.sh`, `python3 test_intent_edges.py 360|393`, `python3 test_natural_smoke.py index.html 393 cikti/`. Arşiv VM: `KM_QA_HTML=/yol/index.html node --test qa/3.{224,226,228,233,234,235,236,237,238}/tests/*.test.cjs` ([TAP](legacy-vm-v3.tap)).
