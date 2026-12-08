# P0 — Nöbetçi Çekirdeği: savaşta durdur, yeniden aç, devam et

- V30a P0 Yan Görev Ödülü, dal `handoff/claude-v30-20261207`, denetim tabanı `94be0ecd9dad7928dbd3cd1f464603bbd215e725`.
- Değişenler: bu QA raporu, Playwright testi, iki JSON, gerçek oyun kareleri ve ana çalışma listesi. Oyun kodu ve denge değişmedi; ana dal ve canlıya dokunulmadı.
- Aynı [tam test ZIP'i](https://drive.google.com/file/d/10Ixt-qbM-tuFQTz2mkdnbWAHdcEsWHwh/view), 53.261.258 B, CRC32 `5f030f05`, ZIP SHA256 `03ed0cb54b527ba5e5d5dde7478c7b76f11995574233e36d609bd0b0c301202b`, doğrulanan HTML SHA256 `ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f`.

## Sonuç: 2/2 gerçek Chromium akışı
| Dokunmatik görünüm | Av durdurulunca | Aynı profili açınca | Teslim ve sonraki iki açılış |
|---|---|---|---|
| 320×568 | 4,2 sn boyunca 1/2, hareket yok | 3 sn 1/2, otomatik başlama yok; HUD'dan Devam Et | 2/2, tek yerel veritabanı onaylı makbuz, 536 altın |
| 412×915 | 4,2 sn boyunca 1/2, hareket yok | 3 sn 1/2, otomatik başlama yok; HUD'dan Devam Et | 2/2, tek yerel veritabanı onaylı makbuz, 536 altın |

İlk üç ana görevden doğal olarak geçildi. Test oyuna kayıt, hasar, XP ya da zaman enjekte etmez. Tapınakta sayaç 1/2 iken HUD'da DURDUR'a basıldı; koordinat, manuel durum, görev, ödül makbuzu ayrı kontrol edildi. Açılış sonrası düşman oyuncuya vurabilir (412: 186→170 HP); bu, oyuncunun otomatik saldırıyı başlatması değildir. HUD'da DEVAM ET ile ikinci nöbetçi yenildi ve Demirci Oran'a dönüldü. Savaş ganimetinden ayrı teslim ödülü +90 altın, +110 toplam XP, +3 ruh tozu; Sv3→4. Tarayıcı hatası 0. Yeniden açılış aynı Chromium profilinde sayfanın yeniden yüklenmesidir; fiziksel Android veya OS süreç öldürme değildir.

İlk 320 koşusu testte yanlış bölge beklentisi yüzünden durdu: görev veren köyde, hedef Tapınak (`arena`). Kontrol hedef bölgesi üzerinden düzeltildi; 320 yeniden koştu, 412 ile birlikte iki düzeltilmiş koşu da çıkış kodu 0. Oyun hatası olarak sayılmadı.

[320 ham kayıt](320.json) · [412 ham kayıt](412.json) · [Gerçek oyun kareleri](akis.webp). Görsel denetimde av, manuel kontrol/Devam Et ve ödül paneli ayrı karelerde okundu. [Kung Fu Saga mağaza referansı](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) yalnız ekran/akış referansı; eşdeğer zamanlama veya kopyalanan varlık iddiası yok.

Yeniden çalıştırma: `CHROME=/path/to/chrome python test-core-pause.py /path/to/index.html 412 ./out` (Playwright Python; 320 de desteklenir). Kalan: aynı düşmanı sayan iki aktif yan görev, cihaz kapanışı ve fiziksel Android/P0 genel kabulü. Sırada Taş Nöbeti ve Nöbetçi Çekirdeği arasında hedef sayacı ayrımı.
