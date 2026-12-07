# Kırık Mühür — Kung Fu Saga eksik sistem ve alt mekanik takip listesi
Tarih: 07.12.2026 | Durum: AÇIK İŞLER / doğrulama bekliyor.

## Kapsam ve kanıt
6 Aralık 2026 tarihli Claude V29d denetimi 67 sistem içerir: 12 tam, 31 kısmi, 2 giriş var mekanik yok, 13 yok, 8 sunucu bekliyor, 1 kapsam dışı. Bu sayılar oyun bitiş yüzdesi değildir. V30/V30a test adayları ana index.html'e alınmış sayılmaz. Denetim raporunda 222 referansın 47'sinin görseli mevcut; kalan 175 için yazılı kayıt kullanılmıştır. Canlı Kung Fu Saga istemcisinde bu oturumda menüler açılmamıştır. Kesin olmayan ayrıntılar doğrulanacak; oranlar, görseller ve isimler kopyalanmayacak.

Kaynaklar:
- [67 sistem matrisi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/SISTEM_MATRISI.csv)
- [222 ekran denetimi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/DENETIM_222.md)
- [V30 ekonomi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md)
- [Onay bekleyenler](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/docs/ONAY_BEKLEYENLER.md)
- [001–154 referans](https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md)
- [155–222 referans](https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/158_68_YENI_EKRAN_METIN_DENETIMI.md)

## A. Ekipman ve karakter (S09–13, S18–26, S28–34)
- [ ] EQ01: 10 yuva mevcut: silah, kask, kıyafet, pantolon, eldiven, ayakkabı, kolye, tılsım, yüzük, küpe. 1–500 ve Peri100 boyunca kademe, görsel aile, kuşanma şartı ve düşüş kaynağı eşleştir.
- [ ] EQ02: Rastgele üstün nitelikler; eşya karşılaştırması, kritik/zırh kırma ve diğer statların gerçek savaş motoruna etkisi. Kaydet/yükle doğrulaması.
- [ ] EQ03: Mücevherlerde çoklu yuva, kademe kilidi, saldırı/savunma taşları, yükseltme/birleştirme/çıkarma; kaynak ve tüketim.
- [ ] EQ04: İleri yıldız füzyonu, aynı yuva parçaları, özel geçiş taşları, set taşı kutuları, set bonusu ve yalnız 2★ yıldızlı boss ganimeti; 3–5★ yalnız füzyon. Önceki renk tablosu son kullanıcı kararı ile çakışıyor: kırmızı 2★ ve 3★, pembe ileri kalite için Rün Taşı; renk/yıldız/kademe ayrı. Tam renk ve tarif matrisi [füzyon belgesinde](KFS_FUZYON_KURALLARI_2026-12-07.md).
  - [ ] EQ04-SET / B-SET (son kullanıcı kararı): Normal Set Taşı ve XP Set Taşı ayrı türler. Aynı sete uygun 5 taş/uygulama tamamlanınca saldırı (ATK) veya savunma (DEF) set bonusu etkinleşecek; ekranda 0/5–5/5, etkin bonus ve sonraki hedef görünecek. XP etkisinin kesin miktarı, 5 taşın tek eşyada mı farklı set parçalarında mı toplandığı ve taş yükseltme reçetesi referansla doğrulanacak; varsayım üretime alınmaz. Araf benzeri ayrı boss bölgesi (geçici özgün ad: Mühür Vadisi), Boss ekranının ayrı sekmesi, set taşı ganimeti, hak/süre/seviye koşulları, ödül ve güvenli tüketim. KFS 008/165/205 ekranları set taşı kategorisi, seçilebilir taş kutusu ve kişisel boss ganimetini; https://www.dudcode.com/game/kung-fu-saga/ Purgatory Boss bölgesinin varlığını; https://apps.apple.com/tr/app/kung-fu-saga-martial-path/id1660688865 ileri set sistemlerini destekler. Tam 5 taş/XP mekanizması KFS'de bağımsız doğrulanmadı; 5 şartı kullanıcı talimatıdır. Kod ve test açık. Tek demirci sekmesi, gereksiz modal yok; bonus tekrar uygulanamaz, uyumsuz taş reddedilir, kayıt kesintisinde tüketim geri alınır.
    - Son kullanıcı açıklaması (07.12): Set taşları küçük parçalar halinde ve ekipman yuvasına özgü toplanır (ör. miğfer taşı). Bir tam set taşı için örnek kademe gereksinimleri R5=16, R6=24, R7=90 küçük parça (R7 için önce söylenen 70 sonradan 90 olarak düzeltildi). 5 tam taş/uygulama şartı küçük parça adediyle karıştırılmaz. Diğer kademelerin parça gereksinimleri, XP/normal türüne göre farklılık ve bonus oranları henüz belirlenmedi. Parçalar yanlış yuvada harcanamaz; dönüşüm ve set bonusu atomik ve tekrar işlem güvenli olmalı. Kod ve test açık.
    - Set parça miktarları güncel denge adayı (07.12): R5=16, R6=24, R7=90, R8=180, R9=360, R10=720, R11=1080, R12=1440, R13=1800, R14=2160, R15=2520, R16=2880, R17=3240, R18=3600, R19=3960, R20=4320, R21=4680, R22=5040, R23=5400, R24=5760. R5–R9 kesin kullanıcı değerleri (R8=180, R9=360); R10–R24 kullanıcı tarafından tasarıma bırakıldı. R10=720, sonrasında +360/kademe; sürekli ikiye katlama R24'te 11.796.480 parça gerektireceğinden uygulanmaz. Her sayı bir ekipman yuvasına ait bir tam taş için küçük parça maliyetidir; beş aynı kademedeki tam taş toplamı 5 katıdır. R1–R4 set açılımı henüz kesin değil. Normal/XP türleri ayrı, miktarları şimdilik aynı aday. Boss günlük parça verimi ve ekonomi simülasyonu ile R10–R24 ayarlanabilir; R5–R9 sabit. Oyun kodu ve test henüz açık.
    - İkinci set geliştirme katmanı — Eşsiz Set Taşı (son kullanıcı talimatı): normal set taşından daha üst kalite; geçici görsel renk sarı/altın, ATK ve savaş gücü bonusu. Normal set maliyeti korunur, aynı R kademesi ve uygun ekipman yuvası için ek eşsiz taş malzemesi tüketilerek eşsiz kaliteye yükseltilir. Örnek R8: 180 normal küçük parça karşılığı oluşturulan normal set taşı + 25 eşsiz küçük parça (25 denge adayı; kullanıcı 20/25/30/40 örneklerini verdi). Normal taş önceden üretilmişse 180 parça ikinci kez alınmaz. R kademesi ile set kalitesi ayrı; yükseltme mevcut set ilerlemesini ve kazanılmış özellikleri silmez. Eşsiz maliyet tablosu, bonus yüzdeleri ve XP setiyle ilişkisi henüz kesin değil; XP türü silinmez veya eşsiz ile birleştirilmez. Araf benzeri boss bölgesinde eşsiz taş daha nadir ganimet adayı. Beşli set, yanlış yuva/tür reddi, atomik tüketim, tekrar istek ve kayıt kesintisi testleri zorunlu. Kod ve test açık.
  - [ ] Güçlendirme: tekli ve 10 seviyelik işlem, mevcut/sonraki stat ve maliyet, R kademesine bağlı tavan, eşya değişiminde yatırım koruma, atomik harcama. KFS ekran 030 + oyuncu kaydı: R2 tavanı +10, örnek 9.900 gümüş/seviye; üst kademe daha yüksek tavan. Bunlar KFS değerleri, KM'ye aynen taşınmaz.
  - [ ] Set taşı: çantada ayrı filtre (KFS 008), altı temel parça için seçilebilir taş kutusu (165), kişisel boss aksesuar set taşı ganimeti (205); uygun yuva/kademe, set parça sayısı, aktif/pasif bonus, çıkarma/değiştirme ve çift tüketim testi. Onur mağazası da kaynak adayı. Kesin set eşikleri ve oranları henüz doğrulanmadı. Demirci içinde Güçlendirme / Mücevher / Set / Füzyon sekmeleri, ayrı açılır pencere zinciri yok.
    - Web dayanağı: https://medium.com/@anonnftgroup/kung-fu-saga-beginner-guide-part-3-first-skytower-fate-chest-and-the-forge-80b5d3f8a05a ; https://www.dijipin.com/haber/kung-fu-saga/kung-fu-sagada-en-iyi-ekipman-setleri-nasil-olusturulur .
- [ ] EQ05: İç zırh ayrı katmanı; referans altı ana parça ve dört aksesuar, ayrı sandıklar, ruh boncuğu ve soğuk dövme malzemesi, ileri füzyon. Kırık Mühür yuva sayısı ayrıca tasarlanacak.
- [ ] EQ06: Kader taşı ek yuvaları, ayrı çanta, eritme, yükseltme, çıkarma, ikili/üçlü nitelikli füzyon ve özel taş. Kule katlarıyla açılım.
- [ ] EQ07: Meridyen halkaları, ruh donanımı ileri kademeleri, ilahi/kadim silah dört parçalı koleksiyon, gizli silah, enstrüman, savaş ruhları, büyü ve kutsal asker koleksiyonları.
- [ ] EQ08: Sınıf dönüşümleri, yeni beceri/avatar/ekipman kilitleri, dönüşüm setleri, ustalık nişanı ve terfi şartları. Sınıf değiştirme atomik ve sunucu doğrulamalı.
- [ ] EQ09: Aktif/pasif beceriler ve yetenek ağacı 500 seviyeye uygun; mevcut beceri tavanı 10, yetenek 45 puan. Peri donanımı, bossu, teknikleri ve son oyun hedefleri.
- [ ] EQ10: Kostüm, silah görünümü, pelerin, çerçeve, aura/formasyon, sohbet balonu, unvan ve ayrı koleksiyon bonusu. Görünüm ile kuşanılan gerçek ekipmanı ayır.

## B. Pet, binek, kanat (S14–17, S32)
- [ ] PET01: Mevcut Ruh Tilkisi yanında pet çeşitleri, kazanım/çağırma/gizleme, model ve şekil koleksiyonu; mevcut/sonraki stat, açılış koşulu, beceri hasarı ve bekleme süresi.
- [ ] PET02: Aşama/yıldız/evrim, pet malzemeleri ve kaynakları; mevcut Sv10 tavanının aşılması. V30a 100 seviyelik test adayı, entegrasyon bekler.
- [ ] PET03: Canavar ekipmanı: boynuz, diş, göz, pençe, zırh; ayrı envanter, sandık, yıldız, geliştirme, füzyon, parçalama. İnsan ekipmanına takılamaz.
- [ ] MNT01: Binek türleri, kazanım, bin/in, gerçek oturuş ve hareket animasyonu; aşama/yıldız/evrim; hız ve diğer stat dengesi.
- [ ] MNT02: Binek becerileri ve geliştirme/kutsama malzemeleri (referansta beş beceri, üç malzeme görünür; isim ve oranların tamamı doğrulanmamış).
- [ ] MNT03: Ayrı binek ekipmanı ve kristal taşla geliştirme; iki kişilik binek kapsamı ve sunucu gerekliliği ayrı değerlendirilecek.
- [ ] WNG01: Kanat kazanım/kuşanma/gizleme, aşama ve yıldız, kanat özü; V30a geliştirme adayı ana oyun kabulü bekler.
- [ ] WNG02: Kanat becerileri, set/şekil kategorileri, boss düşüşlü nadir kanat, aktivasyon eşyası, tekrar düşüş tüketimi ve kalıcı bonus. Referans örnekleri yalnız mekanik kanıtı, isim/görsel kopyalanmaz.

## C. Boss, zindan, kule, dünya, XP (S06, S27, S35–42, S67)
- [ ] B01: Dünya/elit, gelişim, kişisel boss ve diğer planlı boss türleri; toplam sekiz boss sistemi hedefi. Her aile için seviye, HP/güç, harita, giriş, hak, yeniden doğma, garantili/olasılıklı ganimet ve günlük kayıt.
- [ ] B02: Boss ekipman kaynağı mevcut Sv150 sınırını aşmalı; V30 boss-v2 22 yeni aile Sv160–500 ve 3 Peri taslak. Set parçaları, nadir kanat, geliştirme taşı, evrim malzemeleri, 2★ boss ganimeti ve 3–5★ yalnız füzyon yolları test edilip entegre edilecek; eski doğrudan üst yıldız V30 önerisi geçersiz.
- [ ] B03: Önceki kullanıcı şartı Sv50 boss 10 dk, Sv100 30 dk; diğer süreler ve altın maliyetleri ölçüme bağlı. Acemi zindan ve seviye bantları (1–50, 50–150 vb.) ayrı; VIP4 gelişim zindanı ücretsiz/3 hak, VIP6 4 hak; standart 2 hak; kişisel boss 2 hak ve daha yüksek ekipman olasılığı. Diğer VIP değerleri kararlaştırılmadan uydurulmayacak.
- [ ] D01: Hikâye zindanı süreli dalga+boss, kaynak zindanları zorluk ve tekrar ödülü, pet malzemesi zindanı, çok katmanlı uçurum, kesintisiz mücadele. Altın zindanı mevcut, ekipman zindanı Sv100 sınırını aşmalı.
- [ ] D02: XP zindanı bilet/ilham, iksir etkisi, gerçek dalga zorluğu, akın/çıkış/ödül ve yeniden giriş güvenliği. XP 200 sonrası ağırlaşacak; V29 tavansız XP test adayı. Yeni günlük XP tavanı onaysız eklenmez.
- [ ] D03: Takım zindanı giriş ve ödül hakkı ayrımı, ortalama seviye, kişisel ganimet; sunuculu lonca/çapraz sunucu bossları, PvP ve takım etkinlikleri.
- [ ] T01: 500 kat, her 5 katta boss mevcut; kader yuvası ve ilk/tekrar ödüller, sıralama, kule ganimet ekonomisi. V30 kule yıldızı -2 önerisi yeni doğrudan üst yıldız yasağına göre yeniden değerlendirilecek; mevcut boss ganimeti kule tarafından anlamsızlaştırılmamalı.
- [ ] Q01: 46 ana görev yaklaşık Sv50'de bitiyor; 50–500 bölge görevleri, yaratık çeşitleri, NPC ve harita açılımları, Peri100 zinciri.
- [ ] XP01: 500 normal seviye + 100 Peri hedefi; 200 sonrası ihtiyaç/kazanım eğrisi, farklı günlük oynama profilleriyle ölçüm.

## D. Ekonomi, etkinlik, ödüller (S43–58)
- [ ] E01: Günlük 20 tur görev, aktiflik puanı, seviye ölçekli ödüller, 7 günlük ve aylık giriş, Sv15 sonrası seviye ödülleri.
- [ ] E02: Altın/ruh tozu/etkinlik/onur defterleri, ücretsiz oyun içi mağaza, günlük/haftalık kota, seçmeli/rastgele sandıklar, ödül merkezi ve kaynak kurtarma.
- [ ] E03: XP iksirleri, farm kartı, çevrimdışı eğitim, akın kapsamı, etkinlik takvimi, festival/üretim tarifleri ve başarı puanları.
- [ ] E04: Hazine avı/anahtar/puan takası ayrı kapsam kararı; şans oranları doğrulanmadan açılmaz. Ücretli paket/VIP satışı bu denetimde kapsam dışı.
- [ ] E05: Her malzemeye kaynak ve tüketici matrisi. V30 av altını dahil edildiğinde altın açığı iddiasını düzeltmiştir; asıl ölçülen sorun ruh tozu fazlası. Pet/binek/kanat evrimi tüketicileri ve ekipman ekonomisi bütünleşik simülasyon gerektirir.
- [ ] E06: B1 ekipman/set/kanat, B2 geliştirme taşı/evrim/kanat özü ve ekipman, kule kader, XP zindanı XP, arena onur gibi bağlantılar tasarım/test ile kesinleştirilecek. Oranlar referanstan kopyalanmayacak.

## E. Çevrim içi, görsel ve kalite (S01–02, S08, S38, S41–42, S59–65)
- [ ] O01: A0 gerçek bulut bağlantısı, oturum/karakter yuvaları, sunucu seçimi/duyuru/onarım, kayıt göçü ve iki cihaz senkronu.
- [ ] O02: Sıralamalar (seviye/güç/kule/pet/binek vb.), ödüllü arena/PvP, posta, lonca, takım, arkadaş/hediye, sohbet, turnuva ve sunucular arası savaş; sahte online oyuncu yok. İlişki/evlilik ayrı kapsam kararı.
- [ ] O03: Ad değiştirme, gerçek ses/görüntü/dil ayarları ve işlevsiz menülerin temizlenmesi.
- [ ] V01: Her ekranın özgün düzeni, ekipman/kanat/pet/binek modeli ve önizleme, animasyon, efekt, okunabilirlik, mobil performans. Kalan 175 özgün görsel elde edilirse yeniden görsel denetim.
- [ ] QA01: Fiziksel Android, gerçek sunucu ve iki cihaz testleri; yerel/emülatör testleri bunların yerine geçmez.

## Kabul ve takip kuralı
Her iş için referans ekran/kanıt, mevcut sürüm ve kod konumu, açılış şartı, malzeme kaynağı ve tüketici, gerçek savaş etkisi, kayıt/göç, arayüz, test (normal/kenar/istismar) ve commit SHA kaydedilecek. Durumlar: AÇIK / KISMİ / TEST ADAYI / ONAY BEKLİYOR / ANA OYUNDA DOĞRULANDI. Yalnız kabul testi geçen ve ana oyunda doğrulanan iş kapatılır. Mevcut çalışan sistemler korunur; önceki şartname ve 3A–3E kabul kilitleri değiştirilmez. Bu belge yeni denge kararı veya kod değişikliği değildir.


## Ek ayrıntılı şartnameler — 07.12.2026
- [Füzyon ve son kullanıcı kuralları](KFS_FUZYON_KURALLARI_2026-12-07.md)
- [MMO çapraz referans](MMO_CAPRAZ_REFERANS_SISTEMLERI_2026-12-07.md)
- [Lonca ve ortak depo](LONCA_SISTEMI_VE_DEPO_2026-12-07.md)
- [İleri savaş ve iç zırh](LONCA_ILERI_SAVAS_VE_IC_ZIRH_2026-12-07.md)
- [İleri MMO sistemleri, 51 açık alt iş](MMO_ILERI_SISTEMLER_TAMAMLAMA_2026-12-07.md)
Alt maddeler ana listenin ayrıntılarıdır; tamamlanma sayısı olarak toplanmaz. Bütün işaretler gerçek kod, test ve kabul kanıtı gelene kadar açık kalır.
