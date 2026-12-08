# V30a P0 — Günlük giriş ve etkinlik ödüllerinin kalıcı kaydı

Aktif dal `handoff/claude-v30-20261207`; birleşik taban `c16618d8c663fb54637bb271deeefb8938f2355c`, HTML SHA256 `af3c2274aee29e128ba3456891ed56cbf1f9ee945a87b9b72ab7e3b81ce71f52`.

- **RED 360/412:** Gerçek AL/HEPSİNİ AL düğmelerinde kalıcı yerel IndexedDB işlemi reddedilince oyun yine ödül alındı gösteriyordu. Tekli: 30 altın + 3 toz + 1 ayakkabı, toplu: 400 altın + 40 toz + 1 ayakkabı ve 7 makbuz yalnız ekranda/önbellekte; disk eskide.
- **Kök neden ve ALT3:** Yalnız toast'ı geciktirmek yanlış bakiye/makbuzu düzeltmez; tüm kayıt sistemini değiştirmek gereksiz risk. Tekli ve toplu ödül aynı mevcut ödül planını geçici kopyada hesaplıyor, terminal native onay sonrası bakiyeyi, ayakkabıyı ve makbuzları birlikte yansıtıyor. Fiyat, puan, günlük/haftalık koşullar, saat sınırı veya ödül miktarı değişmedi.
- **GREEN 360/412:** Ret sıfır değişim, bekleyen ikinci talep engelli, onaylı tekrar yalnız bir kez işlendi ve yeniden açılınca aynı. Geri cihaz saati reddedildi. 412 ek test: ayakkabı kapasitesi 99/99 iken diğer altı ödül alındı, giriş ödülü ve ayakkabı bekledi. Haftalık 240 puan ödülü haftalık makbuzda bir kez yazıldı, bir sonraki hafta eski hak kullanılamadı. Önceki beceri onarımının 360 regresyonu tekrar geçti.
- [Önce/sonra gerçek oyun](ETKINLIK-ONCE-SONRA.webp), [ham sonuç](ETKINLIK-SONUC.json), [paket SHA ve CRC](ETKINLIK-PAKET.json). [Kung Fu Saga mağaza referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) kontrol edildi; gerçek oyun/ödül mekaniği kopyalanmadı. Ayrı Replica ve fiziksel Android testi yok.
- Geri dönüş: önceki beceri kayıt adayı. Sırada Günlük Av Emirleri (`km122Claim`) ve kalan P0 ödül/ödeme yolları. Ana dal ve canlı değişmedi.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1gGXPALV59yD0AiNV8XfDt7yPp0U6dsK4/view?usp=drivesdk), 53256119 bayt, ZIP SHA256 `65879346d1b545995c908e8504b43af1d2196a3d1a73667c5d02291c2b1128a1` Drive ile eşit; HTML SHA256 `4f1da4e5d300e8c95a902b2eaa444092410bd30c8b31cb3e2b52dabd1b09f375` ve CRC `cd83ced0` doğrulandı.
