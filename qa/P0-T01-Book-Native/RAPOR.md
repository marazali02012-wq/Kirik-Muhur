# P0 Pasif kitap öğrenme
V30a TEST · `handoff/claude-v30-20261207` · taban `9713b02a889732d3229703a32212da77c70e5e99`.

**Kök neden:** IndexedDB işlemi geri alındığında senkron önbellek başarısı yeterli kabul ediliyordu. Eski oyunda RED: Kor Yazması öğrenilmiş görünüyordu, saldırı 136→142 oldu ve düğme kapandı; gerçek kayıt boştu.

**ALT3:** Düğme kilidi tek başına düzeltmez; geri alma sonrası telafi yazımı iki sonucu ayırabilir. Kitap listesi ve nitelikler geçici kopyada hazırlanır, kalıcı kayıt onayı sonrası oynanışa geçer. Onay yoksa kullanıcı tekrar deneyebilir. Hak, denge, şema ve önceki önizleme değişmedi. Geri dönüş: Mühür Disiplinleri tam TEST ZIP.

**TEST:** Chromium 142, gerçek oyun butonu, 1 RED ve 2 GREEN, 360/412 px. Ret: bonus yok, düğme yeniden etkin. Onay: +6 saldırı bir kez, yeniden açılışta kitap ve bonus aynı. Denge Yazması koşulları eksikken kapalı, Kor Yazması tekrar alınamaz. Geri düğmesi beceri ekranına dönüyor. Test yalnız Kor Yazması üzerinde; Mühür Yankısı farklı kayıt yolunda ve sırada.

**Düzen referansı:** [Aktif daldaki düzen belgesi](../../docs/KIRIK_MUHUR_REFERANS_ARAYUZ_DUZENI_2026-12-07.md); [referans dalındaki yazılı ekran denetimi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/e826d1e223a3d7e11a56c2c3898cf353bf5b3cac/referanslar/kung-fu-saga/158_68_YENI_EKRAN_METIN_DENETIMI.md) ve [Kung Fu Saga resmî mağaza sayfası](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) kontrol edildi. Üst başlık ve geri, seçili kitap bilgisi/koşul, tek öğrenme düğmesi ve alttaki kitap listeleri aynı. 126 stil bloğu bayt bayt aynı. [Gerçek ekranlar](KITAP-KAYIT.webp) elle denetlendi; Replica otomatik diff ve fiziksel Android yok.

**Paket:** [Tam TEST ZIP](https://drive.google.com/file/d/1BxfARRMXtNNvu1fwXfq7p6XyRJihUS0A/view) · [SHA/CRC](PAKET.json). Uzak Drive hash ve boyut eşleşti. Ana dal ve canlı değişmedi.
