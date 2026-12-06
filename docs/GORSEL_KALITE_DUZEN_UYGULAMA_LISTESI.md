# Kırık Mühür — Görsel kalite ve düzen uygulama listesi
29.11.2026. 3.241 denetimi temel alınır. Kullanıcının kararı: önce görsel tasarımın temelini düzelt, sonra mevcut işlevsel sırayla beraber ilerle. Ana 01–15, M/R/Q/V ve T01–08 kabul maddeleri silinmez. 08.1 işlevsel sıra açık kalır; ayrı görsel sıra G01–G10 kullanılır. Bu belge mevcut oyun mekaniklerini değiştirme yetkisi vermez.

## Başlangıç ölçümü
3.241: 19 ekran, 76 ana panel yerleşim ölçümü, yatay taşma 0/76; 195 görünür düğmenin 36'sında img/svg/canvas/.km357icon, 159'unda bu tür görsel yok. 16/19 ekranda bu tür ikonlu düğme yok. 360px Rol 255, Yoldaş 216, Mücevher 138, Kule 134, Setler 90, Füzyon 88px ana kaydırma. Görsel sanat kabulü yok. Kaynak: qa/3.241/GORSEL_KALITE_DENETIMI.md (geliştirme dalı).

## Görsel ve düzen standardı (her ekranda)
- [ ] V-G01 Özgün mevcut KayKit 2.5D/piksel çizgisi; kaliteli ve tutarlı ikon, materyal, çerçeve, renk, ışık. Referans oyunun grafikleri kopyalanmaz. Görsel sanat kalitesi sadece CSS rengi ve emoji ile karşılanmaz.
- [ ] V-G02 Tek başlık, tek kapanış/geri yolu. Aynı işlev iki menü şeridinde tekrar edilmez. Bağlı alt sekmeler aynı kategori içinde doğrudan geçer; diğer kategoriler açıkça ayrı. Gelecekteki bilinmeyen sekmeler gerçek kanıt olmadan eklenmez.
- [ ] V-G03 Ana sistem düğmesi görsel ikon + kısa okunabilir Türkçe etiket; tüm yazılar ikonla değiştirilmez. Önemli değerler, maliyet, miktar, kilit ve güvenlik uyarıları metinle korunur. İkon türü ve anlamı eşleşir, aktif/pasif/kapalı durum ayırt edilir.
- [ ] V-G04 Karakter, pet, binek, ekipman veya boss ekranında gerçek görsel ana odak. İstatistikler gruplanır; ana bilgi ilk bakışta, ayrıntı tek kontrollü panelde. İç içe kutu ve tekrar azaltılır.
- [ ] V-G05 Dikey 320×568,360×800,393×852,412×915; taşma/örtüşme/safe-area yok. Ana dokunma hedefi tercihen en az 44×44 CSS px, daha küçükse gerçek kullanım ve aralık ayrıca doğrulanır. Uzun listeye tek amaca uygun kaydırma, alt ana eylem ulaşılabilir. Metin küçültülerek sahte iyileştirme yapılmaz.
- [ ] V-G06 Animasyon, kontrast, hizalama, okunabilirlik, karakter/dekor ölçeği, katman ve mevcut performans bütçesi korunur. Fiziksel düşük donanımlı Android FPS/ısı/bellek ayrı şart.
- [ ] V-G07 Her ekran için orijinal referans + web görseli + mevcut gerçek ekran + yeni gerçek ekran; aynı durum/ölçüde karşılaştırma. Replica Recon/Test/Diff, Superpowers, Playwright. Otomatik benzerlik ve kod testi sanat onayı değildir. Kullanıcıya gerçek oyun görüntüsü gösterilir.

## Uygulama sırası
| Sıra | Ekranlar | Yapılacak iş | Durum |
|---|---|---|---|
| G01 | Ortak tasarım temeli | Mevcut ekran denetiminden ortak ikon ailesi, aktif/kilitli sekme, çerçeve, boşluk ve başlık kuralları; gerçek bir pilot ekranda doğrula | Başlandı; plan ve temel denetim hazır |
| G02 | Açılış, kayıt, karakter oluşturma | Büyük özgün sahne/model, görsel sınıf seçimi, kısa giriş; kayıt ve uyarılar korunur | Açık |
| G03 | Ana dünya, HUD, eğitim | Sabit küçük şeffaf görev paneli, portre/HP/MP/XP, küçük düzenli ikonlar, açık savaş merkezi; joystick ve çiçek kurallarını koru | Açık |
| G04 | Rol, karakter, çanta, ekipman | Büyük canlı model, savaş gücü, XP, düzenli statlar; ilgili sistemler ikonlu yatay sekmeler, 6 sütun çanta ve gerçek yuvalar | Açık; G01 pilotu Rol |
| G05 | Demirci, mücevher, set, füzyon | Eşya/taş/çıktı görselleri, maliyet ve tarif, gerçek uygunluk/kilit, kısa etiket, gereksiz menü tekrarını kaldır | Açık |
| G06 | Görev, ödül, beceri, gelişim, posta | Ödül ikonları, gerçek hedef, beceri görselleri ve kısa açıklama; tek sonuç ve geri akışı | Açık |
| G07 | Pet, binek, kanat, harita | Büyük model, mevcut/sonraki değer, gerçek oturuş ve animasyon; harita okunabilir hedefler | Açık |
| G08 | Boss, kule, zindan, arena | Ayrı özgün ortam ve seçim görselleri, hak/süre/ödül, savaş HUD ve sonuç | Açık |
| G09 | Etkinlik, sosyal, ileri sistemler | Takvim, ödül ve gerçek durumlar; sunucu olmayan işlevler etkin gösterilmez | Açık |
| G10 | Genel görsel/işlevsel cihaz kabulü | Tüm ekran durumları, fiziksel Android, doğal oynanış, kayıt, performans ve kullanıcı görsel kabulü | Açık |

G08 notu (V18, 05.12.2026): Kule Mühür Devi savaş görseli 3D atlasa geçti; sanat onayı bekliyor. [Rapor](../qa/FBX18-Kule-Muhur-Devi/RAPOR.md)

## İlk uygulama — G01 pilot / G04 Rol
- [x] 3.241 gerçek ekran temel denetimi ve yeni standart kaydı.
- [ ] Rol ekranının referans görüntüsü, mevcut gerçek ekranı ve menü bağlantılarını karşılaştır.
  - **V17 G01 Rol pilotu (05.12.2026):** Mevcut `km-g01-visual-pass`'in Kahraman ekranındaki boşlukları kapatıldı. 6 istatistik kutusuna ve Terfiler/Kostüm/Kanat düğmelerine KayKit-60 ikonları eklendi, tekrar eden glifler kaldırıldı. Kutu ve düğme konumları V16 ile piksel piksel aynı; 320, 360, 393 ve 412'de 28/28. V17 `f45f98a8…`, [rapor](../qa/G01-Rol-Pilot/RAPOR.md). Sanat kabulü kullanıcıda; fiziksel Android açık.
- [ ] Mevcut rol işlevlerini koruyarak ortak özgün ikonları, model/güç/stat hiyerarşisini ve tek geri yolunu uygula. Yeni sistem ekleme.
- [ ] Önce eski sürümde kabul testini çalıştır, sonra yeni kodda dört boyut ve gerçek geçişleri doğrula. Görsel ve kod testleri ayrı raporlanır.
- [ ] Kaynak yamasını, test ve önce/sonra kanıtını ayrı geliştirme dalına kaydet; tek index.html içeren ZIP teslim et. Ana oyun index.html değişmez.

Referanslar: kullanıcının KFS Rol ve Çanta ekranları; https://www.malavida.com/en/soft/avatars-saga/android/ ; https://www.bluestacks.com/blog/game-guides/avatars-saga/avs-beginner-guide-en.html ; https://www.appquantum.com/news/february-2023/appquantum-deconstructs-dragon-trail-hunter-world-what-makes-this-classic-mmorpg-tick.html . Bunlar yerleşim ilkeleridir, birebir sanat kopyası değildir.

## Gerçek görsel varlık çizim sırası
[G01 çizim listesi](G01_CIZIM_LISTESI.md) — ilk varlık A01 ana panel çerçevesi. Ayrı üretim, optimizasyon ve gerçek oyun entegrasyon kabulü zorunlu.
