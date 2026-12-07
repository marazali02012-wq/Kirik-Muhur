# P0 boss ödülü — CI yeniden açılış denetimi
07.12.2026 | Bağımsız hata incelemesi; oyun kodu değişmedi.
Kaynak commit: 94c90e8deeb62791135038f982e9fa98cfb1441f.
- Başarılı ödül onayı: https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47796656355
- Başarısız boss CI: https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47796656650
- İki iş: 146551988277 (412 px), 146551988599 (360 px). ZIP SHA/CRC, yama zinciri ve gerçek Node RED 2/7 GREEN 7/7 adımı geçti; Chromium yeniden açılış eşitliği başarısız.

## İki işte aynı ölçüm
| An | Altın | Toz | Envanter | Boss zaferi |
|---|---:|---:|---|---:|
| Giriş kayıtlı | 2500 | 3 | sword, armor, boots | 0 |
| Zorlanan IDB abort sonrası | 2500 | 3 | sword, armor, boots | 0 |
| Aynı ödülün tekrar kaydı | 2535 | 6 | sword, armor, boots, g1 | 1 |
| Çıkış ve yeniden açılış | 3485 | 30 | sword, armor, boots, g1, g2, g3 | 1 |

Ödül 35 altın, 3 toz, g1. Abort sonrası eski kayıt değişmedi; çıkış/ikinci bitiriş reddedildi; yeniden deneme tek g1 ve tek zafer kaydetti. Açılış sonrası +950 altın, +24 toz, g2/g3 oluştu. JavaScript pageerror yok. Boss zaferi 1 kaldı. Farkın kaynağı kanıtlanmadı; açılış/görev/seviye ödülü olasılığı araştırılmalı. Mevcut testin son eşitlik assertion'ı gevşetilmemeli.

## Sıradaki teşhis ve kabul
1. Çıkış öncesi ve sonrası IDB, localStorage ve bellek durumunu ayrı ölç.
2. Reload sonrası başlangıç butonuna dokunmadan kalıcı kaydı ölç; başlangıç/karakter ekranı geçişi ve oyun modu sonrası tekrar ölç. Olası ödül makbuzu/görev/çanta farklarını kaynak kodla ilişkilendir.
3. Boss g1 ve zafer sayacının tam bir kere işlendiğini koru; diğer +950/+24/g2/g3 kaynakları kanıtlanmadan normal kabul etme. Meşru açılış ödülü ise ayrı deterministik beklenen fark ve ikinci reload tekrar-ödül testi ekle; değilse kök neden yaması yap.
4. Aynı 360/412 Chromium senaryoları ve önceki regresyonlar tekrar geçmeli; uygulama kapanması sırasında bellekteki ödül kaybı, XP zindanı ve fiziksel Android ayrıca açık.
Bu rapor test günlüklerinin denetimidir; yeni test çalıştırılmadı, ana index, ekonomi, mevcut test ve oyun sürümü değiştirilmedi. Replica ve gerçek cihaz denetimi yapılmadı. Resmi referans sayfası yeniden kontrol edildi: https://play.google.com/store/apps/details?id=com.rxsjus.an.watt .
