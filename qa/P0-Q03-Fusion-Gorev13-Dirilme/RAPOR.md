# V30a P0 • Görev indeksi 13 ölüm / yeniden doğma

- Dal: `handoff/claude-v30-20261207`. Aynı birleşik aday, HTML SHA256 `5c3e74f83f4eb9a062254fc4c30bd6399d2790b2bc09fb24972d3d9b018f2c80`. Oyun, kayıt veya denge kodu değişmedi.
- Chromium 142'de 360×800 ve 412×915: **2/2 kontrollü test**. Başlangıç Sv9, görev indeksi 13, Kül Geçidi, can 1, düşmana yakın. Düşmanın hasar, menzil ve oyun davranışı değiştirilmedi; ölüm gerçek Kül Kıvılcımı vuruşuyla oluştu.
- Arka plana dokunma ve Escape düğmeyi kaybettirmedi. Gerçek yeniden doğma düğmesi Fener Köyü'ne 180/180 canla döndürdü. Tarayıcıyı yeniden açınca Sv9, görev 13, 2.540 altın ve 14 makbuz aynı; çift ödül veya JS hatası yok. [360 sonucu](360.json), [412 sonucu](412.json), [gerçek oyun ekranları](Olum-Yeniden-Dogma.webp).
- İlk 2 tur yanlış negatif: test görünmez durumdaki DOM düğmesini görünür sandı. Zaman aşımında oyun zaten canlı ve köydeydi. [İlk sonuçlar](ilk-test.json) korundu; kontrol görünür pencereyi ölçüyor, oyun değişmedi.
- [Tam TEST ZIP](https://drive.google.com/file/d/1Kj9oB3GlKCsgKCavjotACEcBbgxksW0U/view) aynı, 53260787 bayt; CRC32 `156bd3b6`; ZIP SHA256 `d7400be8bcb644402583f6f37151bcb66e6d6148f648da5d65f66d39804a36bb`.
- Yeniden çalıştırma: `CHROME=/path/to/chrome python death13.py index.html 360 out`. Sonraki: [tam doğal görev zinciri](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47984596850) sonucu, ardından varsa gerçek açıklar; fiziksel Android ve genel P0 kabulü yapılmadı.
