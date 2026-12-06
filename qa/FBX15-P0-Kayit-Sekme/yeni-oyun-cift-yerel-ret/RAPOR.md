# FBX15 P0 — Yeni oyun sırasında aynı anda iki yerel kayıt reddi

Gerçek Chromium 360×800 ve 393×852, offline sahici test profili. Taban `2d87c7de53e07364dc3e79ef44b68aa027e219e2`. Orijinal test ZIP ve HTML SHA değişmedi: `9445288701dcdfe99b9417348ab7165d1c0c2791e858b8f8b077cef65b5ff692` ve `880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213`. Gerçek oyuncu verisi yok.

Ayarlar > Yeni Oyun > gerçek onay; ana yerel kayıt hem silinemez hem geri yazılamaz. İki ölçüde yerel asıl baytlar değişmedi; IndexedDB yeniden yazıldı ve 16 görev/4509 altın/tek makbuz korundu. Geçici yeni oyun işareti aynı oturumda kaldı; gerçek kapatıp açışta iki kopya birebir eşitlendi ve işaret kalktı. İki çift teslim denemesi reddedildi, sayfa hatası yok. Başarı sayısı 2/2; farklı test edilen birleşik arıza dışında genellenmez.

[Ekranlar](ekran.jpg) · [Sonuçlar](results.json) · [Tekrar edilebilir tarayıcı testi](test.py). Oyun kodu değişmedi. İşlem sırasında sekme sahiplik devri ve fiziksel Android açık; P0 tamamlanmadı.
