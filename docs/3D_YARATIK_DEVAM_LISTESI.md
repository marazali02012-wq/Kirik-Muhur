# Kırık Mühür · fantastik 3D varlık devam listesi
Bu liste ana P0 görev sırasının yerine geçmez. Yalnız sanat ve mevcut oyun içi çizim. Her varlıkta referans, özgün 3D, gerçek önce/sonra, görsel kontrol, oyundaki çizim, SHA ve tam ZIP. Gerçek Android testi yapılmadı.

- [x] Mühür Kolosu ve Ruh Tilkisi: ayrıntılı 3D test sürümünde (`7be3a50`).
- [x] Kül Lordu: ayrıntılı yeni 3D model Q01 test adayına bağlandı; aşağıdaki doğrulama.
- [x] Kadim Kolos: dört ayaklı yeni 3D dünya bossu test adayına bağlandı; ikinci doğrulama aşağıda.
- [ ] Diken Kurdu: sıradaki özgün yaratık.
- [ ] Gölge, Taş Nöbetçi, Kül Kıvılcımı.
- [ ] Yankı, Kristal ve Demir Teras yaratıkları.
- [ ] Kule/mahzen boss aileleri.
- [ ] Ay Işığı Geyiği V4: model prototipi hazır (`1666b28`); gerçek altı karakterin kaynakları/ekipmanı ve eyer sekiz yön doğrulaması açık, mevcut binek korunuyor.

# FBX15-Q01 · Kül Lordu yeniden tasarım
Ana referans: [Kung Fu Saga](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) ve depodaki 101/144–149 kayıtları. Referans yaratık veya varlık kopyalanmadı. Önceki kaya silüeti yerine kül seramik maskesi, dövülmüş göğüslük, kömür renkli kıvrımlı giysi, sırt ocağı ve asa tasarlandı. İlk görsel turda gövdeden ayrışan ince süsler kaldırıldı. 3D üçgen: 536 → 3608. İki GLB Khronos: 0 hata/0 uyarı.
- Q01 kaynak HTML: `31950202045195c15758d9718632320281fd27b251a160a73a37a08b583b037d`. Aday HTML: `75a3e4acc607702b153740ea15b559fe20a08b3c2e0e7d30c798494b35dd4a2c`. Tam oyun ZIP 49289506 bayt, SHA-256 `5ff91357527a06513b4930807d12acb4578abed1dd872672f5cc52dc124ae7a9`.
- Yalnızca `KM_CAST_ART['kul-lordu']` girdisi değişti; diğer 20 varlık ve sanat tablosu dışındaki tüm kod baytları aynı. Kaynak/oyun mantığı korunur.
- 176 alfa kare, sekiz yön, altı hareket, kenar kırpması 0. 320/393 Chromium'da yeni atlasın 176 karesi her genişlikte çizildi. 393 önce/sonra ve 320 adayda gerçek boss menüsü ve giriş aynı: `ash_elite`, Kül Geçidi, bir hedef, 1265 can. Kontrollü giriş ve gerçek görsel, tam maç veya fiziksel Android testi değildir. Play Store, ana dal ve canlı yok.
- Sırada Kadim Kolos. Ay Işığı Geyiği V4 oyuna entegre değil; altı uygun binici kaynağı doğrulanmadı. Diken Kurdu, diğer yaratıklar ve kule/mahzen boss aileleri açık.

Özel Drive tam oyun ve kanıt paketleri tekrar indirilip bayt düzeyinde doğrulandı. QA/3D paket SHA-256 `fc611a33142ae09e50c6e618fc5b5424c32f6063a3f04011a4577c4a663c42aa`. Özel bağlantılar sohbet ve özel Activity dışında paylaşılmaz.

## FBX15-Q01 · Kadim Kolos yeniden tasarım
Ana referans [Kung Fu Saga](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) ve depodaki 101/144–149 boss kayıtları. Büyük bossun tek bakışta ayrılması için özgün sfenks silüeti, dört eklemli bacak, ayrı safir göktaşı plakaları ve segmentli kuyruk. Kül Lordu ve Mühür Kolosu görünümü değişmedi. 3D üçgen 632 → 4766, Khronos iki modelde 0/0.
- Kaynak HTML `75a3e4acc607702b153740ea15b559fe20a08b3c2e0e7d30c798494b35dd4a2c`, aday HTML `43ddf566b5c9b5b7b874e8d00c208350d1f4cd4d01564d9ca56c815f5a69595f`. Tam tek index.html ZIP 49331730 bayt, SHA-256 `a524d1f2c543be78f60a06bea2d7911808fe7134ad0b376a74c686c559cced2a`.
- Yalnız Kadim Kolos sanat girdisi; diğer 20 model girdisi ve tablo dışındaki bütün baytlar aynı. 176 alfa kare, altı hareket ve sekiz yön; kenar kırpması yok.
- 320 ve 393 piksel Chromium; 176 gerçek çizim x 2 boyut, önce/sonra dünya bossu girişinde `world_colossus`, tek hedef, 1716 can korundu. Yerel dünya bossu; çok oyunculu sunucu, tam maç veya fiziksel Android testi değildir.
- Sıradaki: Diken Kurdu. Ana dal, canlı ve Play Store değişmedi.

Oyunun ve 3D kanıtın özel Drive kopyaları yeniden indirilip doğrulandı. QA ZIP SHA-256 `16ebd6666b4d64c4a59b891ad166e7bb6c8e0a2265c1b1b0eb72833a5e190706`.
