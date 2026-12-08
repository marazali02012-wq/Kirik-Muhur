# V30a P0 — Tekli ve toplu eşya eritme kalıcı kayıt onayı

Devir dalı `handoff/claude-v30-20261207`. Oyun kaynağı, kostüm/kanat adayının değişmeyen HTML'si `2a6d069ff92dd37f0beefa3e917b359fbc0036b240f57b54d4a3b373f5dabcb6`, önceki kanıt `b336e10d573abc5655b1719f218980bbb690163c`. Gerçek oyun çantası düğmelerinden test edildi; hiçbir oyuncu hesabı veya canlı sürüm kullanılmadı.

- **Kök neden/RED:** `save(false,null,true)` yerel yazıyı başarı sayıyordu. Native ret altında tekli eritme 2000→2005 altın/100→101 toz ve bir eksik eşya; toplu 2000→2015/100→103 ve iki eksik eşya gösteriyordu. Native kayıt eski. Toplu “2 eşya eritildi” diyordu.
- **ALT3:** Yalnız bildirimi susturmak eşya/cüzdan kaybını bırakır. Kalıcı kayıt altyapısını baştan değiştirmek geniş regresyon riski. Mühür ve koleksiyonda kullanılan, geçici kopyadan gerçek commit bekleme yöntemini iki eritme yolunda paylaştırdık. Eşya tanımı ve görsel bildirim committen sonra güncellenir. Eritme oranları, uygunluk ve korunan eşya kuralları aynı.
- **GREEN:** 360 ve 412 Chromium'da tekli ve toplu ret, başarılı tekrar, çantadaki daha yüksek nadirlik/kuşanılmış iki öğenin korunması ve sonraki açılış. Native, yerel ve oyun eşit. Önceki mühür üretimi (360) ve kostüm/kanat (412) regresyonu.
- **Başarısız koşu açık:** İlk GREEN denemesinde abort güvenliydi fakat test kancası, Playwright değerlendirmesinden bağlı olmayan `IDBObjectStore.put` döndürünce “Illegal invocation” üretti. Test kancası düzeltildi, oyun kodu değişmedi; ilk veri `SMELT-FIXTURE-FIRST.json` dosyasında.
- [Önce/sonra gerçek oyun ekranı](ERITME-ONCE-SONRA.webp), [test sonucu](ERITME-SONUC.json), [paket SHA/CRC](ERITME-PAKET.json). [Kung Fu Saga resmî mağaza referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) kontrol edildi; görünüm değiştirilmedi, ayrı Replica çalışmadı.
- Geri dönüş: yamayı uygulamadan önceki tam kostüm/kanat adayı. Sırada demirci yuva yükseltme ve kalan senkron ekonomi yolları; üç sekme/ani kapanma ve fiziksel Android açık. Main ve canlı aynı.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1Q8a90fvs0YbhwUwMWIXVFZ0JWINEk_Z-/view?usp=drivesdk), 53255141 bayt, ZIP SHA256 `ff310771de551496584e6569e9d4eda27f581daa92ea5bd936599dbe6e20759b` Drive ile eşit; HTML `ac3d3dc590b75f11c798a6746d6fc06e884881e9fe5c73d1cbe736aef38a6cba` ve CRC `77bdb85f` doğrulandı.
