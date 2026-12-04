# FBX15 P0 — Açıkça onaylanan yeni oyunda depolama hatası
 
Aktif QA tabanı: `97adb5f9712a9cba84ef65e7b292746d4a97ab3c`; diğer çalışma dalı `89a54773decfcaa98b3afe68ff389673a47123bf`. [Tam V2 test paketi](https://drive.google.com/file/d/1F8JoeQDuGOGzpgkJbOi0wHOfHvhX3naW/view) geri indirildi. Tek index.html, CRC başarılı. ZIP SHA-256 `9445288701dcdfe99b9417348ab7165d1c0c2791e858b8f8b077cef65b5ff692`, 52.474.149 bayt; HTML SHA-256 `880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213`. Oyun dosyası değişmedi.

360×800 ve 393×852 çevrimdışı Chromium/dokunmatik. Doğal sentetik kayıt: 16 ana/12 yan, 4.509 altın, tek beşinci görev makbuzu. Gerçek Ayarlar → Yeni Oyun → onay tıklaması. Canlı kullanıcı kaydı yok.

| Durum | Sonuç (iki ekran boyutu) |
| --- | --- |
| IndexedDB silme işlemi iptal | İki asıl kopya bayt bayt aynı, yeni oyun işareti yok. |
| Sonraki yerel işaret yazımı reddedildi | İki asıl kopya eski ilerlemeye döndü, işaret kalmadı. |
| Sonraki asıl yerel silme reddedildi | İki asıl kopya eski ilerlemeye döndü, işaret iyileşen aynalama ile kalktı. |
| İzinli açık sıfırlama | İki asıl kopya boş, işaret 1, gerçek yeniden açılışta Yeni Macera. |

Hata vakalarında gerçek sekme kapanışı/yeniden açılışı, iki asıl kopyada 16 görev/4.509 altın/tek makbuz, iki yinelenen teslim reddi ve sıfır sayfa hatası. İlk başarılı sıfırlama testi Playwright navigasyon yarışı nedeniyle ölçüm almadı; tarayıcı yeniden yüklemesine açık bekleme eklendi, oyun koduna dokunulmadı. İlk üç olumsuz durumda kullanıcının ilerlemesini koruyan işlem sırası doğrulandı; eşzamanlı yeni sekme devri veya süreç tam bu sırada öldürülürse aynı sonucu çıkaramayız.

[Gerçek ekranlar](ekran.jpg) · [Sonuçlar](results.json) · [Tekrar edilebilir test](test.py). Hata bildirimi Ayarlar arka planında loş; okunabilirlik, veri kaybı değil. [Kung Fu Saga mağaza görseli](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) incelendi; pazarlama karesi yerel sıfırlama davranışına kanıt değildir. Fiziksel Android, çift hata ve genel P0 kabulü açık. Sırada iki kayıt alanının reset esnasında birlikte yazı/silme reddi ve sekme devri; gerçek kullanıcı profili sıfırlanmaz.
