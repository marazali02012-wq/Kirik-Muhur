# P0 Sv500 Peri dönüşümü
V30a P0 PeriDönüşüm TEST · `handoff/claude-v30-20261207` · taban `20322c862addbcf6ee506ccb48ca3e6a8af28039`.

**Kök neden / RED:** Gerçek dönüşüm düğmesinde IndexedDB geri alınsa bile senkron önbellek başarı sayılıyordu. Ekran Peri 1, oyuncu bonuslu, yerel önbellek Peri 1, kalıcı disk Sv500 kaldı.

**ALT3:** Düğmeyi kilitlemek tek başına yetmez; sonradan telafi yazmak iki farklı sonuç riski taşır. Geçici oyuncu kopyasında Peri 1 ve istatistikler hazırlanır, tek kalıcı kayıt onaylanınca aktarılır. Mevcut HP/MP korunur; ücret, denge, Peri sınırı ve kayıt şeması değişmedi. Önizleme davranışı korundu. Geri dönüş: önceki TEST ZIP.

**TEST:** Chromium 142, 360 ve 412 px. 1 beklenen RED, 2 GREEN ve 412 px çevrimdışı Peri tavanı regresyonu. Yerel depolama reddinde Sv500, 80 HP, 40 MP ve bonuslar korundu. Onay bekletilince ikinci deneme reddedildi. Onay sonrası tek Peri 1, 0 XP, +25 azami HP, +8 azami MP, +4 saldırı, +2 savunma; gerçek yeniden açılış aynı. İlk GREEN zorlu eşitlik kontrolü açılıştaki doğal MP yenilenmesi nedeniyle başarısız oldu; kalıcı kayıt için tam eşitlik korunarak yalnız RAM yenilenmesi ayrıldı. Oyun kodu bunun için değiştirilmedi. Konsol sayfa hatası yok.

**Görsel:** [Kayıt reddi / onayı gerçek oyun ekranı](PERI-KAYIT.webp). Düğme ve bilgiler dar ekranda korunuyor. [Kung Fu Saga resmî mağaza sayfası](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) genel RPG ilerlemesi için yeniden bakıldı; özel Peri kayıt davranışına kanıt değil. Replica otomatik diff yok, elle denetlendi.

**Paket:** [Tek index.html içeren TEST ZIP](https://drive.google.com/file/d/1RiUEMtppZiHrC8Syo2C9vVcs_0MeWfm2/view) ve [SHA/CRC kaydı](PAKET.json). Uzak Drive boyut/hash aynı. Fiziksel Android, canlı ve main üzerinde işlem yok.
