# Kırık Mühür · fantastik 3D varlık devam listesi
Bu liste ana P0 görev sırasının yerine geçmez. Yalnız sanat ve mevcut oyun içi çizim. Her varlıkta referans, özgün 3D, gerçek önce/sonra, görsel kontrol, oyundaki çizim, SHA ve tam ZIP. Gerçek Android testi yapılmadı.

- [x] Mühür Kolosu ve Ruh Tilkisi: ayrıntılı 3D test sürümünde (`7be3a50`).
- [x] Kül Lordu: ayrıntılı yeni 3D model Q01 test adayına bağlandı; aşağıdaki doğrulama.
- [x] Kadim Kolos: dört ayaklı yeni 3D dünya bossu test adayına bağlandı; ikinci doğrulama aşağıda.
- [x] Diken Kurdu: beş animasyonla test adayına bağlandı; aşağıdaki doğrulama.
- [x] Birinci Orman Gölgesi (shade1): yeni model gerçek Q01 ile doğrulandı.
- [x] İkinci ve Üçüncü Orman Gölgesi: ayrı 3D görünümler ve gerçek Q01 doğrulaması.
- [x] Taş Nöbetçi: özgün model, Kırık Tapınak ve Q01 denetimi.
- [x] Kül Kıvılcımı: özgün uçan köz modeli, Kül Geçidi ve Q01 denetimi.
- [x] Yankı Muhafızı: özgün rezonans halkalı model Kristal Harabeleri’nde doğrulandı.
- [ ] Kristal Bekçisi ve Demir Teras yaratıkları.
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
- Bu aşamadan sonra Diken Kurdu tamamlandı. Ana dal, canlı ve Play Store değişmedi.

Oyunun ve 3D kanıtın özel Drive kopyaları yeniden indirilip doğrulandı. QA ZIP SHA-256 `16ebd6666b4d64c4a59b891ad166e7bb6c8e0a2265c1b1b0eb72833a5e190706`.

## FBX15-Q01 · Diken Kurdu
- [Kung Fu Saga resmî referansı](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt): küçük ekranda okunacak özgün kambur yele, kavisli kabuk dikenleri, alçak kuyruk ve mafsallı çene/pati. Model veya doku kopyalanmadı. 1480 → 3124 üçgen, önceki/yeni GLB Khronos 0 hata/0 uyarı.
- 144 kare, 8 yön, 5 hareket, alfa kesilmesi yok. 320/393 Chromium'da tüm kareler çizildi, konsol sayfa hatası ve yatay taşma yok. Orman oyun çizicisinde beş kurt çizildi ve kimlikleri, canları, konumları önce/sonra aynı. Yalnız `diken-kurdu` sanat girdisi farklı, diğer 20 varlık ve tablo dışı kod baytları aynı.
- HTML: `73b9f5901229ade906daec9ef65c7873f6f793840d53ac980088b42c6b7a4144`. Tek index.html ZIP SHA-256 `4a12a4f9ecb7acecb3c13e4d2f36cfb947ffd7e2917023abf25c9955cc3ae9d9`, CRC sağlam. GLB/Blender/QA paketi SHA-256 `31c25488e1b52b258f23cbc0218dc7f9e2defcb85424febbe126111ef5bac1c6`. Özel Drive arşivi ve görsel yeniden indirilip hash eşleşti.
- Sırada Gölge. Fiziksel Android testi, canlı ve Play Store yok.

## FBX15-Q01 · Birinci Orman Gölgesi
- [Kung Fu Saga](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) ana referans. Özgün parçalı tül, seramik maske ve pençe hareketleri. 1494 üçgen, Khronos 0 hata/0 uyarı, 8 yönde 5 hareket, 144 alfa kare, kırpma yok.
- Yalnız `shade1` çizimi ve yeni atlas. Diğer 21 atlas ve kanca dışındaki tüm kod baytları aynı. 320/393 gerçek Chromium: `shade1` yeni atlasla, `shade2` ve `shade3` eski rolleriyle çiziliyor; beş orman/Yankı varyantı bu atlasa düşmüyor, eski çizim yeni atlas gelmeden de korunuyor. Konum, can ve kimlik aynı.
- Taze kayıt ve normal arayüzle Q01: üç av ve Bilge’ye dönüş; 63 → 133 altın, tek `mission-0` makbuzu, yeniden girişte aynı, iki çift teslim çağrısı reddedildi.
- HTML `285bc1f1f7ed168598a7394e5e0bb6585a24fab0b56fe07b67de96f7917199f4`. Tek index.html ZIP SHA-256 `334b0feeed4d5155ff8600b9636e2e9c0060164075329b4335271015f6dcc737`, CRC sağlam. Kaynak/GLB/QA SHA-256 `2bb6db85f6ad2aa2aa0e8d42ef8a51d9bcce1bc94c5a603259e6e8e3394492bd`. Özel Drive'daki üç dosya yeniden indirilip doğrulandı.
- Sırada Gölge II (`shade2`, hızlı düellocu) ve Gölge III (`shade3`, büyücü); ayrı 3D biçimler. Sonra Taş Nöbetçi. Fiziksel Android, ana dal, canlı ve Play Store yok.

## FBX15-Q01 · İkinci ve üçüncü orman gölgesi
Kung Fu Saga ana referans, 101 ve 144–149 kayıtları stil/okunabilirlik için; varlık kopyası yok. Gölge II çift hilal, kızıl atkı ve öne eğik koşuşlu düellocu; Gölge III çan pelerin, açık mavi kol ve yüzen yeşim fenerli büyücü. Ortak iskelet şablonu veya renk değişimi değil; ayrı Blender sahnesi ve özgün GLB.
- II 1.192 ve III 1.280 üçgen, Khronos 0/0. 2 × 144 alfa kare, sekiz yön, beş hareket; kesilme yok. 320/393 Chromium'da toplam 576 kare çizim kontrolü ve oyun içinde gerçek hedef çizimi. Model yüklenemezse önceki çizim devralıyor. Bölgesel varyantlar bu atlaslara bağlanmıyor.
- Yalnız shade2/3 atlası ve var olan çizim kancasında kimlik eşlemesi. İlk Gölge dahil 22 mevcut atlas ve kanca dışı tüm oyun baytları aynı. Can, konum, sınıf ve davranış aynı.
- Q01 temiz kayıt ve doğal akış: üç av → 63 altın → Bilge ve tek ödül → 133 altın → aynı makbuz ve bakiye ile yeniden giriş. İkinci teslim reddi iki kez doğrulandı.
- HTML b1d245fd96f5f6d274e0243fe7498eddde0349445a0ff47eeedd27c512a08b54. Tek index.html ZIP, 50.045.731 bayt, SHA-256 85955dbac52ffe683ef83b60125d02477148b782830c1430fdd8e95474105280; CRC geçti. Replica erişilebilir araç olarak bulunmadı; yerel Chromium ve gerçek görsel önce/sonra kullanıldı. Fiziksel Android veya canlı yok.

- Özel tam ZIP, QA ve karşılaştırma yeniden indirilip doğrulandı. QA SHA-256 `19fb1b5ae112d23c8e0448d794f62d61b8f0a46056540c4b248ae1c6d5388c6e`. Sırada Taş Nöbetçi.

## FBX15-Q01 · Taş Nöbetçi
Kung Fu Saga ana referans. Özgün füme taş levhalar, amber mühürlü sivri kalkan, asimetrik taş topuz ve katmanlı miğfer; Mühür Kolosu ile ayrı ölçek ve rol. 2.118 üçgen ve Khronos 0 hata/0 uyarı.
- 144 alfa kare, 8 yön, 5 hareket, kesilme yok. 320/393 Chromium'da gerçek Kırık Tapınak çizimi, 144 kare her genişlikte. Denetimli önce/sonra sent1 ve sent2 dahil dört mevcut nöbetçinin kimliği, canı ve konumu aynı. Demir Teras kılıççısı ve asker boss farklı çizicide kaldı; atlas kullanılamazken eski nöbetçi çizildi.
- 24 diğer sanat girdisi aynen korundu; yalnız yeni atlas ve sprite kimliği seçimi değişti. Temiz kayıtla doğal Q01 üç av, 63 → 133 altın, tek makbuz, yeniden giriş ve iki yinelenen teslim reddi geçti. İkinci görev veya fiziksel Android kabulü değildir.
- HTML 65832a4770ce2f5f3c8c4f755a81bab56c60ce24cd6133444ef68b3d97c02cb1. Tek index.html ZIP SHA-256 24a6feb179461442aa9df46c3e5f4de59c42f90e2a00178f582ddb2b218ab3b9, 50.270.192 bayt, CRC sağlam. Ana dal, canlı ve Play Store yok.

- Özel tam aday ZIP, QA ve görsel tekrar indirildi ve hash doğrulandı. QA SHA-256 `96d19c58e95bab8171466c64b0d7cc2844d2ca1abd679ead3a25ffdbb739ed3c`. Sırada Kül Kıvılcımı.

## FBX15-Q01 · Kül Kıvılcımı
- Özgün çatallı alev kanatları, yanan merkez ve ayrı kıvılcım kuyruğu. 808 üçgen, Khronos 0/0; 8 yön, 5 hareket, 144 alfa kare. Kırpma yok.
- 320/393 Chromium'da gerçek Kül Geçidi ve tüm 144 kare. Yedi Kül Kıvılcımı kimlik/can/konum/saldırı/savunma/hız eşit. Görünür üçü yeni atlasta; eski görsel geri dönüş ve yabancı bölge/tür izolasyonu geçti. Diğer 25 atlas ve bu seçici dışındaki oyun kodu aynı. Doğal Q01 63→133, tek ödül, yeniden giriş, yinelenen teslim reddi.
- HTML `75958d01093324d5832d8996f11eba85b13c251b36e2ad1076fb19b515e8cf14`. 50.488.034 bayt tek index.html ZIP SHA-256 `433215914732e88886f0557a056e6dae41b600b05a5f59bc6e3d137a3967d08f`, CRC sağlam. Özel Drive'dan yeniden indirildi. [Test ve yapım kaynakları](../qa/FBX15-Q01-Kul-Kivilcimi/RAPOR.md). Yeni fiziksel Android/Play Store/canlı yok.
- Sırada Yankı Muhafızı (Kristal Harabeleri), ardından Kristal Bekçisi ve Demir Teras.

## FBX15-Q01 · Yankı Muhafızı
- Özgün taş maske, açık bronz rezonans halkası ve iki uçuş perdesi. 1.420 üçgen, 8 yön, 5 hareket, 144 alfa kare, Khronos 0/0; kenar kesilmesi yok.
- 320/393 gerçek oyun Chromium'u; dört Yankı Muhafızının kimliği, canı, konumu ve savaş değerleri aynı. 33. görev eşiği altında yok, 34'te dört; Kristal Bekçileri ve diğer bölgeler değişmedi. Eski echo154 geri dönüşü, ölüm çizimi ve 26 diğer atlas eşitliği. Q01 taze kayıt 63→133 ve tek ödül, yeniden giriş, tekrar reddi.
- HTML `f4af863d2684b9322c027372fe9fe1973f9ef5e42ae5ee3ddde752fbcd553085`; 50.730.154 bayt tek index.html ZIP SHA-256 `8e7a6f9fa8708fe895f22d076f174f373941c6dae7ae60a1d7cc75263a605425`. Üç özel Drive dosyası geri indirildi. [Testler ve kaynaklar](../qa/FBX15-Q01-Yanki-Muhafizi/RAPOR.md). Fiziksel Android, canlı, ana dal ve Play Store yok. Sırada Kristal Bekçisi.

## FBX15-Q01 · Kristal Bekçisi
- Özgün üç ayaklı ametist taç, hareketli eklemler ve parlak iç çekirdek. 1.176 üçgen; 144 alfa kare, sekiz yön, beş hareket; Khronos 0 hata / 0 uyarı.
- 320/393 gerçek Chromium: 33→34 eşiği, üç crystalGolem; 483 HP/42 ATK/21 DEF/hız 40/konum/kimlik aynı. Diğer bölge/ID, Yankı Muhafızı, 27 eski atlas ve çizim kancaları dışı oyun aynı. Eski atlas geri dönüşü, ölüm ve doğal Q01 tek ödül/reload geçti.
- Özel tek HTML ZIP: 51.084.129 bayt, SHA-256 `83fee61c0d344d866953ce2c8effb1ced1b4f5d1a695b51e9e6f3dd9bb356c6d`; HTML `8d1ef3c8cb34524e071670688be440891c21222e490c43356006272d7790cc5d`. Özel QA `c4cb85fa8c4639fd939db6779b4af0f645d3a47a37afa0e4ae05dc68295509f5`. Drive read-back, ZIP CRC ve sahip izinleri doğrulandı. Özel bağlantılar Activity'de. [Rapor](../qa/FBX15-Q01-Kristal-Bekcisi/RAPOR.md). Fiziksel Android yok. Sırada Demir Nöbetçisi ve Rün Bekçisi.

## FBX15-Q01 · Demir Nöbetçisi
- Özgün çelik/bakır mafsallı otomat; piston bacaklar, çatallı siper ve kanca bıçak. 1.344 üçgen, 144 alfa kare, 8 yön, 5 hareket, Khronos 0 hata / 0 uyarı.
- 320/393 gerçek Chromium: Demir Teras görev eşiği 39→40, dört terraceBlade aynı 548 HP/49 ATK/24 DEF/55 hız ve konum. Eski warrior geri dönüşü ve ölüm geçti; üç Rün Bekçisi, diğer ID/bölge, 28 eski atlas ve çizim kancaları dışı oyun aynı. Doğal Q01 tek ödül, yeniden yükleme ve iki yinelenen teslim reddi geçti.
- Tam tek özel ZIP 51.383.519 bayt SHA-256 `48367b0fb0927054c07a5dceaa83735d6f6486fa6a136aadc31f8af409897ae7`; HTML `739cb1d20bf66907451b95f592fbb0cacac5d82b4a724d71275460ea2aa1f31c`; özel QA `d9e6ba2557f28dd18fd6b5e2a621b558e2f65a24d42d163140a6d67da6d8c597`. Üç Drive dosyası geri indirildi, CRC ve sadece sahip izinleri doğrulandı. Özel bağlantılar Activity'de. [Rapor](../qa/FBX15-Q01-Demir-Nobetcisi/RAPOR.md). Fiziksel Android yok; sırada Rün Bekçisi.

## FBX15-Q01 · Rün Bekçisi
- Özgün, dört ayrı rün kanatlı, parlak çekirdekli emaye döküm levha; 1.040 üçgen, 144 alfa kare, 8 yön, 5 hareket, Khronos 0 hata / 0 uyarı.
- 320/393 gerçek Chromium, ironterrace 39→40 eşiği 0→3, üç terraceRune aynı 593 HP/55 ATK/26 DEF/45 hız ve konum. Demir Nöbetçisi ve 29 eski atlas korundu. Ayrı bölge/ID, eski mage geri dönüşü ve ölüm testi geçti. Taze Q01 üç av, tek ödül, reload ve iki yinelenen teslim reddi.
- Tam tek özel ZIP 51632117 bayt, SHA-256 `e81e273664f8746c9bf21125885f8fe8917083dcfda03aa2d61fae3cbb39f943`; HTML `d3327e200c3bb4a98968e728d7c1a91cfceb022a914c6c376de9ed60ff155dc0`, kaynak QA `712f454fe46d5e094986372a3695a6ff52e26ab2b8dd54611e0503d4622bd13c`. Üç Drive dosyası geri indirildi, CRC ve yalnız sahip doğrulandı. Özel bağlantılar Activity'de. [Rapor](../qa/FBX15-Q01-Run-Bekcisi/RAPOR.md). Fiziksel Android yok. Sırada Kule'de Kemik Nöbetçisi (ilk kat); Mahzen ayrıca.

## FBX15-Q01 · Kule Kat 1: Kemik Nöbetçisi
- 1.862 üçgen, özgün açık kaburga/çene, yeşim zırh ve törensel Kule anahtarı. 8 yön, 5 hareket, 144 alfa kare, Khronos 0 hata / 0 uyarı.
- Gerçek 320/393 Chromium Kule lobisi ve Mücadele Et ile ilk maç: 715 HP/16 ATK/7 DEF/45 hız ve konum aynı. Yalnız kanonik Kule familyası `soldier:minion` ve gerçek boss çizimi; başka kimlik, kat ailesi, Mahzen ve 30 eski atlas korunuyor. Eski km355Draw fallback ve gerçek ölüm kuyruğu geçti.
- Kontrollü oyuncu vuruşu → gerçek hasar/ödül: 45→95 altın, tek zafer, kat 2 açıldı, yinelenen ödül reddedildi. Taze doğal Q01 tek ödül/reload geçti. Tam doğal Kule açılışı ve fiziksel Android yok.
- Özel tek ZIP 51885533 bayt SHA-256 `e879830c6fbe29ddc029522b2aff2be7a59365ac0c10f48471730d16bbc65662`; HTML `1c204f9c38a47ba2454aa41dcd87f3f6baa27e15fe49eb297a89bba2373c047f`, QA `d6413918d6b64c75df88ecf392e78df73ef9b93ff9f6d8ea52bdbe9de4b56152`. Üç Drive dosyası geri indirildi, ZIP CRC ve yalnız sahip doğrulandı. Özel linkler Activity'de. [Rapor](../qa/FBX15-Q01-Kemik-Nobetcisi/RAPOR.md). Sırada Kule Kat 2 Gölge Bıçağı.

## FBX15-Q01 · Kule Kat 2: Gölge Bıçağı
- 1.422 üçgen, özgün açık renk maske, çapraz kuşak, ayrı kristal kamalar ve uçuşan kumaş; Orman Gölgeleriyle paylaşılmaz. 8 yön, 5 hareket, 144 alfa kare, Khronos 0 hata / 0 uyarı.
- 320/393 gerçek Kule lobisi ve Mücadele Et. Gerçek Kat 2: 915 HP/18 ATK/7 DEF/45 hız ve konum korundu. Eski çizici, ölüm kuyruğu, Kemik Nöbetçisi, 31 önceki atlas ve başka kat/kimlik/Mahzen izolasyonu doğrulandı.
- Kontrollü vuruş gerçek tek +70 ödül ve Kat 3 açılışı (45→115, yinelenen ödül reddi). Doğal taze Q01 ilk üç görev tek ödül/reload ile geçti: 133, 348, 426. Fiziksel Android ve doğal tüm Kule tırmanışı yok.
- Özel tek ZIP 52171918 bayt, SHA-256 `17d74da4d95d06b04898e8dde6445f445cf659405a6d1edacbfa9050d816ee98`; HTML `28f464c7020b5d498b1c967752a34e30c7afd1154d1fe6b1f2c34b62b616609d`, QA `76da1c5a34ace60c7636604e4fc2c861220028d0690ddb48c4c3365477dd60dd`. Üç özel Drive dosyası geri indirildi, CRC ve yalnız sahip doğrulandı. Linkler Activity'de. [Rapor](../qa/FBX15-Q01-Kule-Golge-Bicagi/RAPOR.md). Sırada Kat 3 Rün Askeri.

## FBX15-Q01 · Kule Kat 3: Rün Askeri
- Özgün kiremit-yeşim yürüyen muhafız ve iki kanatlı mühür kitabı. Demir Teras Rün Bekçisi değişmedi. 1.558 üçgen, 8 yön, 5 hareket, 144 alfa kare, Khronos 0 hata / 0 uyarı.
- 320/393 gerçek Kule lobisi/tıklaması ve Kat 3 arena. 1115 HP/21 ATK/7 DEF/45 hız ve konum aynı. Kemik Nöbetçisi, Gölge Bıçağı, 32 eski atlas, diğer kat/kimlik/Mahzen, eski sprite fallback ve gerçek ölüm yolu korundu. Kontrollü büyü hazırlığı kitap animasyonunu çizdi.
- Gerçek hasar/ölüm/ödül, 45→135 altın, tek +90 ve Kat 4 açılışı; iki yinelenen işlem reddi. Yeni HTML taze Q01 ilk üç doğal görev, tek ödül/reload: 133, 348, 426. Fiziksel Android ve tüm doğal Kule tırmanışı açık.
- Özel tek ZIP 52426958 bayt SHA-256 `602986f841ac76323bde08f9cf75a4976807877a129a056f5534ec84cc69c8ee`, HTML `748a03696359ecf985c4d2b018a3f4ad091783ee29bd6c1b10a3794416fce443`, QA `a93f3d4a8628678234a619f88dfcbff5edc2706bd22d5e99b8f4d5a5f2e339ac`. Üç özel Drive dosyası geri indirildi, CRC ve yalnız sahip doğrulandı. Linkler Activity'de. [Rapor](../qa/FBX15-Q01-Kule-Run-Askeri/RAPOR.md). Sırada Kat 4 Demir Muhafız.
