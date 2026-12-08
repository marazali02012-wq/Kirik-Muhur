# V30a P0 • NPC görev diyaloğu ve sağ ikonlar

- Dal: `handoff/claude-v30-20261207`. Taban birleşik füzyon HTML SHA256 `5c3e74f83f4eb9a062254fc4c30bd6399d2790b2bc09fb24972d3d9b018f2c80`.
- Kök: `#km3118Dialogue` sağa 8 px'e kadar uzanıyordu; görünür `#km3106Rail` iki sütunun üzerine biniyordu. Önceki görev durdurma ekranında gözlendi. Chromium 142 RED 360: dört simgede görsel örtüşme, fakat simge tıklama hedefi çalışıyordu.
- ALT3: ikonları taşımak yerleşimi değiştirir, metni kesmek bilgiyi gizler. Yalnız görünür ray varken diyaloğun sağ sınırı 105 px, metin sarılıyor. Görev, kayıt, ekonomi, düğmeler ve ana dal aynı.
- TEST: kontrollü test, aynı uzun diyalog, 320/360/393/412 **4/4**. Simge örtüşmesi sıfır, aralık 8 px, metin kesilmedi, dört kontrolün dokunma merkezi korunuyor, sayfa hatası yok. [Önce/sonra gerçek ekran](Once-Sonra.webp) · [sonuçlar](sonuclar.json).
- Referans: [Kung Fu Saga](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) ve repo düzen kaydı; varlık kopyalanmadı. Bir CSS stili dışında HTML baytları aynı; geri dönüş için `km-p0-dialogue-rail` stilini kaldır.
- [Tam TEST ZIP](https://drive.google.com/file/d/1LyQE8c2wAkcbo9UqdKLALDtpeuacl3uz/view): 53211513 B, tek index.html, CRC32 `27f5f587`, ZIP SHA256 `3af48778ea273e47ef090edc7c527a04b685cb8496e14ba1e1aa7e3d3913e09f`, HTML SHA256 `cf1d61cef21770a8ab49f8763b03edc9594156b60ac0055e0b89404835341198`. Yerel CRC/HTML ve Drive SHA/boyut/klasör doğrulandı.
- Kalan: [tam görev zinciri](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47984596850) önceki birleşik HTML içindir. Bu CSS adayında tam zincir veya fiziksel Android testi yapılmadı. Yayın kabulü yok.
