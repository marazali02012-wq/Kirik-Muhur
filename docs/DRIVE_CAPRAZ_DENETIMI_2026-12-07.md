# Drive çapraz denetimi — 07.12.2026
Kapsam: Google Drive/Kirik Muhur Yedekleri ve doğrudan alt klasörleri; 19 eski sürüm alt klasörü, FBX Orijinal, KayKit Orijinal. Dosya listesi ve seçilmiş kaynakların gerçek byte/CRC/SHA kontrolü; tüm eski sürümlerin bütün kodları açılmadı. Hiçbir Drive dosyası değiştirilmedi/silinmedi.
## Envanter
- 00_GUNCEL_TEST_ADAYI: 1 ZIP.
- 01_ESKI_SURUMLER: 92 öğe; V10–V25 her birinde 8 p00–p07 parçası görünür (16 sürüm, içerik hash doğrulaması açık); V11_TEST ayrı klasöründe yalnız d05; P0_V27_TEST_parcali boş. Claude alt klasöründe 6 öğe.
- 02_TEST_KANITLARI: 24 öğe, doğal XP zafer/yenilgi/timeout, görev/ödül ve FBX QA.
- 03_GORSELLER_VE_3D: 64 öğe; FBX Orijinal 4 ve KayKit Orijinal 9 öğe. Ortak FBX klasörünün alt envanteri bu raporda doğrulanmadı.
## Gerçek ZIP/HTML doğrulaması
| Dosya | ZIP SHA256 | HTML SHA256 | CRC / kapsam |
|---|---|---|---|
| 00_GUNCEL_TEST_ADAYI/Kirik_Muhur_V30a_P0_TEST.zip | 3559df038c2299921a5a67ee146a7fdf324c143f891cf3e8f20bd351c32757af | 8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9 | temiz, Claude başlangıç tabanı |
| Kirik_Muhur_V30a_P0_Odul_Postasi_TEST.zip | e0d85ade91b099fd39a40eb6f3051521e39ba9bc8e1f5a0dab1ddd9867ac1725 | 86f567f090bec9244e61ceea677dbd107736bd126767568105d782b8e45875d9 | temiz, daha yeni posta ACK; depo ACK ve UI zinciri yok |
Güncel aday klasörü eski; en son P0 depo ve arayüz zinciri Drive'da tam paket olarak görünmüyor. Yeni birleşik adayın kabulünden sonra ayrı tam ZIP veya <=30 MB parçalar, manifest ve kaynak commit eklenmeli; eski yedekler korunmalı.
## Claude yedekleri
C01–C05 manifestinde 30 part00–05 satırı, klasör listelemesinde 0 parça; Drive'da yeniden birleştirilebilir dosyalar doğrulanamadı. C05b özeti yükleme başarısızlığını açıkça belirtiyor. GitHub sabit commit d44d4489f293d613a4a0435fd90c9bf0c14567ca ve build_candidate.sh zinciri esas alınmalı. C06/C07 özetleri yalnız yerel PG16 kabulünü gösteriyor. Drive c07_lonca.sql gerçek SHA256 d38362185ccce843bf8f357a25e8013d146b6a57785db538bffc9f179efe040e, C07 manifest ile aynı; canlı Supabase göçü yapılmadı.
## Görsel ve 3D
- Kirik_Muhur_21_Animasyonlu_GLB.zip SHA256 8da5f6a92fd5201a92380fd474a60106f9d58458fff2a117ef1723352d59fc2a; ZIP CRC temiz, 21 GLB başlığı doğru, 6–7 animasyon/model, 0 skin/model. Parça hiyerarşisi animasyonu; kemik deformasyonu olarak kabul edilmez.
- FBX Orijinal 01–03 ZIP: üç arşiv SHA ve CRC sağlam; envanter 34/34 byte hash eşleşmesi. 32 tek FBX + Longbow Locomotion Pack (13 FBX) + Sword and Shield Pack (50 FBX); iki iç ZIP CRC temiz. Toplam 95 FBX dosyası, animasyon benzersizliği veya mevcut rig uyumu doğrulanmadı. KayKit 9 paket mevcut (lisans/varlık/rig denetimi açık).
- Library kunfu referans.zip (Drive dışı): 68 JPEG, CRC temiz. G01 kadın/erkek ekipman, R1–R10, yıldız, 60 KayKit görseli, 3D çevre, muhafız, Kolos/Tilki ve geyik V4 dosyaları arşivde mevcut; tamamının içerik denetimi açık.
## Karar
1. Güncel GitHub P0 + UI ve Claude C01/C02 uyumluluk adayı geliştirme kaynağı; eski ZIP ile üzerine yazma yok.
2. C01–C05b yeniden üretilebilir yedek zinciri eksikliği giderilecek; kabul edilmemiş adaylar yayın olarak etiketlenmeyecek.
3. Görsel aşamada mevcut FBX, GLB, KayKit ve özgün art yeniden kullanılabilir; önce rig, lisans, render ve cihaz performansı ölçülür. Her GLB'nin animasyonlu olması gerçek skinned karakter olduğu anlamına gelmez.
4. Eski doğal XP QA kaynakları port edilerek güncel P0 adayında çalıştırılır. V10–V25 parça CRC/SHA ve tüm eski arşivlerin içerik farkı ayrı açık.
