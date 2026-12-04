# Kırık Mühür FBX15-P0 · Gözcü görevi ödülü ve Ruh Tilkisi sırası
Aktif dal kirik-muhur-3-224-superpowers-qa. Kaynak taban 47861da, HTML 748a03696359ecf985c4d2b018a3f4ad091783ee29bd6c1b10a3794416fce443. Yerel test ve kontrollü yama, ana dal/Play/canlı yok.

## Hata ve neden
Doğal seviye 4 → iki av → Gözcü Nera. Eski sürüm +90 altın ve tek mission-3 makbuzunu hemen yazdı (505→595); işlem sonrası pet açılışı ekranı öne gelip asıl görev panelini 7.93 sn engelledi. Aynı test eski HTML'de bu nedenle başarısız. Sebep, kayıt tamamlanır tamamlanmaz açılan km335Reveal katmanının km325RewardTick'i engellemesi.
- Seçenekler: iki ekranı üst üste açmak (reddedildi), pet ekranını kesmek (reddedildi), mevcut pet ekranını yalnız kaydedilmiş ana görev panelinin sonrasına almak (uygulandı). Yeni kayıt alanı, ödül, görev, ekonomi veya görsel yok. Kayıt hatasında gösterim sırasına hiçbir şey eklenmez.
- Kod: `work/patch_reward_order.py` yalnız 3 sabit kaynağa dokunur; ters dönüş tüm diğer baytları aynen doğrular. Atlaslar ve mevcut kayıt anahtarları değişmedi. Asıl ödül yine otomatik kaydedilir; paneli kapatma ödeme onayı değildir.

- Son aday yalnız Ruh Tilkisi sunumunu geciktirir. Kontrollü binek testi iki sürümde aynı: tek 94 altın, tek makbuz, önce Ay Işığı Geyiği ekranı ve sonra görev paneli; mevcut binek eğitimi değişmedi. İlk genel adayın binek öğreticisiyle zamanlama riski nedeniyle daraltıldı.

## Sonuç
- 360/393 gerçek Chromium: Gözcü ödülü ilk izleme örneğinde görüldü (0.0/0.0 sn örnek farkı, milisaniye garanti değil). Ruh Tilkisi açılışı görev paneli kapandıktan sonra ayrı, kaydedilmiş pet ve altın aynı. Doğal seviye 4: gelişim avını durdur, yeniden gir, sürdür, avla; XP hakkı 45→75/95.
- Aynı HTML üzerinde taze profil ilk üç hikâye görevi tek ödül/kayıt: [133, 348, 426]. Sonraki üç görev her iki genişlikte: Gözcü 595, Ruh Parçaları 691, Tapınağın Yitik Yazıtı 959. İlk ruh parçası 1/3'te durdur, yeniden aç, aynı konum/ilerleme ve takipten sürdür, 3/3 ve tek +96. Yazman Tara'da ayrı +118 görev / +150 seviye 5 ödülü ve iki ayrı makbuz; ikinci gösterimde bakiye değişmedi. İlk toplam testinde +150 sayılmadığı için test yanlış alarm verdi; iki ödülü ayrı ölçen test geçti.
- Kontrollü kayıt reddi: 505 altın, pet kapalı ve makbuz yok kaldı; arayüz kuyruğu boş. Yeniden deneme 595, pet açık ve tek görev makbuzu. Her doğal görevde yeniden giriş ve ikişer yinelenen teslim reddi; sayfa hatası yok.
- /GÖRSEL-DENETİM: aynı 393×852 kontrollü teslimin gerçek önce/sonra kareleri. Repo içi MIT Replica Layout Diff, aynı görev panelindeki düzen için %96.8 (tüm oyun veya Kung Fu Saga benzerliği puanı değil). Panel metni, +90, XP/toz ve düğme korundu. KFS resmî Play ile referans 022 pet ödülü/açılış sırası incelendi, görsel kopya yok.
- HTML SHA-256 149c3fba207251d58e12077b9011b2cdac6f43707e4cf9737a3df8cb8146d6bb (69970247 bayt); tek index.html ZIP SHA-256 7d5275374b7fcbc62f4aaddfc3fbf68cb81908ecca8da01a8e19d3369fe9f736 (52427104 bayt). CRC ve özel Drive tekrar okuma kontrol edilir. Fotoğraf ve QA ayrıca.
- Q01/08.1 bütünü açık; sonraki 7. görev Kırık Mühür Taşları. İlk altı doğal görev bu sürümde doğrulandı, fiziksel Android yok. Kat 4 P0 sıra kapısının arkasında.
