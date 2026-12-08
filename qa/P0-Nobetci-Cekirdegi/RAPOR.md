# V30a P0 — Nöbetçi Çekirdeği
Dal: `handoff/claude-v30-20261207`. Oyun kaynağı değişmedi. Aday HTML SHA256 `ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f`. [Tam ZIP](https://drive.google.com/file/d/10Ixt-qbM-tuFQTz2mkdnbWAHdcEsWHwh/view) 53.261.258 bayt, SHA256 `03ed0cb54b527ba5e5d5dde7478c7b76f11995574233e36d609bd0b0c301202b`, CRC32 `5f030f05`.

320×568 ve 412×915 Chromium, temiz profil, oyuncunun düğmeleri, zaman/değer enjeksiyonu yok. İlk üç ana görevden sonra Demirci Oran → orman → Kırık Tapınak → 2 ayrı Taş Nöbetçi → Fener Köyü'nde teslim.
- Her koşuda 90 altın, 110 toplam XP, 3 ruh tozu. Sv3 → Sv4; toplam XP 523 → 633, yerel XP 234 → 50. Dönüşte alınan bir savaş ganimeti görev ödülüne katılmadı.
- Her koşuda iki yeniden açılış: tek görev makbuzu, 536 altın, Sv4 ve ödül penceresi tekrarlanmıyor. JavaScript oyun hatası yok.
- İlk iki komut üçüncü ana görevde gerçek Devam düğmesini kullanmadığından zaman aşımına uğradı; loglar saklandı. Sonraki iki koşu oyunda tamamlandı; V2 doğrulayıcısı seviye değişiminde yerel XP çıkarıp yanlış RED verdi. Ham tarayıcı kayıtları, adayın kendi XP eğrisiyle çalışan bağımsız doğrulayıcıdan 2/2 geçti. Doğrulayıcıya verilen +90 altınlı sahte kanıt doğru reddedildi (oyun testi değildir). Yeni tarayıcı komutu V3 bu iki ölçüm hatasını düzeltir; burada syntax denetlendi, V3'ün ayrı tam canlı koşusu yapılmadı.
- [Gerçek 412 px sonuç karesi](odul-412.webp). [Kung Fu Saga resmî mağazası](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) referans olarak incelendi; bu projenin ödül ayarlarını kanıtlamaz.
- Fiziksel Android, P0 genel kabulü açık. Sırada Köyün Erzakları: aynı NPC'de Fener Yağı da açıkken doğru görev ve ödül. Ana dal/Play değişmedi.
