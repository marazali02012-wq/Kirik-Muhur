# P0 Çevrim Dışı Eğitim kayıt onarımı
V30a P0 Çevrimdışı Eğitim TEST · `handoff/claude-v30-20261207` · taban `82785ef118d1ef7b103a2d316d68493dbb8e678e`.

**Kök neden:** `km121Claim` yerel önbellek güncellenince gerçek IndexedDB işlemini beklemeden başarılı dönüyordu. RED: IndexedDB yazımı geri alındı; arayüz +120 XP gösterdi, açık oyun ve önbellek 120 dakikayı silip 2 yeşim parçası ekledi. Kalıcı kayıt aynı kaldı.

**ALT3 ve yapılan:** Yalnız düğmeyi kilitlemek geri yüklemeyi çözmez; başarısızlıktan sonra telafi yazısı çift ödül riski doğurur. XP, seviye, Peri, yeşim ve birikmiş süreyi geçici kopyada hazırlayıp tek IndexedDB işlemiyle onaylayan yöntem seçildi. Sonuç ancak işlemden sonra gösterilir. Formül, eşik, XP dengesi ve kayıt şeması değişmedi. Önceki başarı için ayrıca miktar göstermeyen menü düzeni korunuyor. Geri dönüş: önceki tam TEST ZIP.

**Test:** Chromium 142, 360/412 px, gerçek “Eğitimi Topla” düğmesi. 1 RED, 4 GREEN kaydı. Başarısız yazımda 120 dk ve para/XP aynı; bekleyen onayda ikinci tıklama reddedildi; normal başarılı tek tahsil +120 XP ve +2 yeşim; kapatıp açınca aynı kayıt, yeni ödül yok. Geri saat reddi. Peri 99→100 sınırında kalan +1 XP verildi; tavan doluyken 60 dk korunuyor. Av kartı regresyonu geçildi. Başlangıçtaki test hataları ayrıca: varsayılan yeşim alanı kayıt JSON'unda yoktu; testte varsayılan değer eklendi. Playwright atama ifadesinin döndürdüğü native put işlevini çağırdı (Illegal invocation); test sarmalayıcısı düzeltildi. Üretim kodu bu iki test hatası için değiştirilmedi.

**Görsel:** [Gerçek ret / onay ekranı](EGITIM-KAYIT.webp). 360/412 kontrol edildi, otomatik Replica diff yok. [Kung Fu Saga resmî mağaza sayfası](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) gündelik gelişim döngüsü referansı; IndexedDB davranışına kaynak değil.

**Paket:** [Tek HTML TEST ZIP](https://drive.google.com/file/d/15ITImsF-0fn-UN4wnMQ6dxpAT-aDTzvd/view) ve [SHA/CRC](PAKET.json), uzak Drive doğrulandı. Fiziksel Android, main ve canlı değişmedi. P0 açık. Sonraki inceleme: Sv500 Peri dönüşümündeki senkron başarı.
