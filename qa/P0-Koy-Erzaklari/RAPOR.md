# V30a P0 — Köyün Erzakları, aynı NPC’de iki görev

`handoff/claude-v30-20261207`, doğal Chromium 320×568 ve 412×915. Oyun dosyası değişmedi. Aday HTML SHA256 `ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f`. [Tam ZIP](https://drive.google.com/file/d/10Ixt-qbM-tuFQTz2mkdnbWAHdcEsWHwh/view), 53.261.258 bayt, SHA256 `03ed0cb54b527ba5e5d5dde7478c7b76f11995574233e36d609bd0b0c301202b`, CRC32 `5f030f05`.

- Temiz profilde ilk üç ana görev gerçek düğmelerle. Bilge Işın’da Fener Yağı ve Köyün Erzakları aynı anda alınabilir. Menüden doğrudan Köyün Erzakları seçildi; aynı iki dünya noktası yalnız seçili göreve ilerleme yazdı (0→1→2).
- İki koşuda da Köyün Erzakları teslimi: +70 altın, +120 toplam XP (475→595; Sv 3→4), +2 ruh tozu. Ana görev indeksi 3 kaldı. IndexedDB onaylı tek makbuz.
- İki yeniden açılışta 496 altın, Sv4 ve tek Köyün Erzakları makbuzu korundu. Fener Yağı’nın makbuzu yok ve alınabilir durumda; bu koşuda Fener Yağı teslim edilmedi. [320 JSON](320.json) · [412 JSON](412.json) · [Test komutu](test-supply.py).
- [Oyun ödül görüntüsü](odul-412.webp) incelendi. [Kung Fu Saga resmî referansı](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) değişiklik için kanıt sayılmadı; tasarım değiştirilmedi.
- Sırada aynı kayıtta Fener Yağı’nı sonradan seçip iki ayrı ödülün doğrulanması. Fiziksel Android ve genel P0 açık. Ana dal, Play ve ekonomi değişmedi.
