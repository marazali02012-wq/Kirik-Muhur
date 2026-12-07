# KIRIK MÜHÜR — Ana geliştirme yol haritası (07.12.2026)

Tek ana sıra; ayrıntılar mevcut şartnamelerde, yeni paralel rapor zinciri yok. Durum: başlangıç haritası, tamamlanmış oyun değil. Önce tüm sistemlerin bağımlılık ve seviye haritası; ardından sırayla gerçek kod, test, güvenlik, referans düzeni; yeni sanat/animasyon en son. Önceki kesin kullanıcı kuralları üstün. Ana dal değiştirilmez.

## Oyuncu yolculuğu
| Seviye bandı | İçerik omurgası (kesin olmayan açılışlar adaydır) |
|---|---|
| 1–50 | Eğitim, ana görev, otomatik av/savaş, çanta/depo/posta, karakter, temel ekipman, güçlendirme, beceri, pet/binek, acemi B1 ücretsiz, kule ve kader başlangıcı |
| 51–100 | Ekipman R kademeleri, yıldız füzyonu, mücevher, kanat, set taşı için uygun R, set boss bölgesi, kişisel boss, gelişim bossu, lonca, pazar, sınıf terfisi, kutsal silah ve iç zırh başlangıç adayları |
| 101–150 | Takım zindanı, ileri boss aileleri, meridyen, gizli silah, ruh donanımı, lonca seferi ve savaş vadisi |
| 151–200 | Çoklu Savaş, iç zırh/soğuk dövme, savaş ruhu, ileri set ve pet/binek donanımı, ortak boss, ekipman kalitesi |
| 201–300 | XP belirgin ağırlaşır; enstrüman, kale kuşatması, çapraz sunucu, yeni bölgeler ve zindanlar, ileri sınıf becerileri |
| 301–400 | Derin füzyon, ileri set ve kutsal ekipman, lonca hâkimiyeti, sezonlar, yüksek kademe boss/zindan/kader |
| 401–500 | R24=Sv500 mevcut aday; son normal bölgeler, 500 kat kule tavanı, ileri raid ve son hikâye |
| Peri 1–100 | Beş 20 seviyelik bölge bandı, Peri XP/teknik/boss/zindan/donanım, mevcut yatırımı koru; son oyun sezon/rekor/koleksiyon |

Bantlar tasarım sırası; mevcut kesin açılış seviyesi varsa korunur. R1–R24 tam tablo ayrı mevcut belgede, Sv500 hedefi 180–210 günlük düzenli ücretsiz oyuncu için. Kesin açılışların tamamı, kaynak tüketim ve bonus tabloları henüz test edilmedi.

## Uygulama sırası ve kapılar
| ID | Sistem grubu | Bağımlılık / tamamlanma sınırı |
|---|---|---|
| M00 | Ana sistem haritası | 67 sistem matrisi + 51 ileri alt iş + güncel set/boss kararları, eski M/R/Q/V listelerinin her maddesi eşlenir; eksik/çelişki açık tutulur |
| M01 | Hesap, güvenlik, kayıt, sunucu temeli | Kimlik/rol, cihaz senkronu, işlem makbuzu, göç, tekrar/yarış/abort, sunucu saati; gerçek bulut ve iki cihaz |
| M02 | Çanta/depo/posta, ortak UI düzeni | Kapasite, filtre, eşya detay/geri dönüş, atomik transfer ve posta; mevcut aday regresyonu başarılı, nihai kabul açık |
| M03 | Karakter, savaş statı, ekipman ve demirci | 10 yuva, sınıf, R1–24, 1–5★, kalite, +, mücevher, füzyon, normal/XP/eşsiz set, 5'li bonus; iç zırh ayrı; mevcut set hesap kodu bağımsız aday |
| M04 | Harita, görev, hareket, beceri, XP | Sv1–500 ve Peri100 görev/harita, NPC, av, dönüşüm, otomatik savaş, offline, XP iksiri, 200 sonrası eğri |
| M05 | Boss, kule, zindan | 8 boss türü hedefi, B1/B2/B3 kesin hakları; set bölgesi (Mühür Vadisi geçici), pet/ruh/Peri/ortak içerikler; kalan boss türlerinin sayım eşlemesi açık. 500 kat, 5 katta boss, ekipman/XP/kaynak/takım zindanları, kişisel ganimet |
| M06 | Pet, binek, kanat, kader, ileri güç | Evrim, yetenek, ayrı donanım, meridyen, ruh, kutsal/gizli silah, enstrüman, koleksiyon ve Peri. M03–05 ile kaynak bağlantısı |
| M07 | Ekonomi ve günlük/haftalık içerik | Malzeme kaynak→tüketici, normal/XP/eşsiz set ekonomisi, sandık, mağaza, onur, günlük/haftalık, görev, başarı, takvim, hazine ve üretim; pazar atomik alım/satım; ödeme kapsamı ayrı |
| M08 | Lonca ve sosyal | Kurma, üye/rol, ortak depo/kasa, bağış, görev, araştırma, mağaza, sefer/boss, arkadaş, sohbet/moderasyon, takım; sunucu temeli M01 |
| M09 | Çoklu savaş ve rekabet | Arena, takım, lonca düellosu, savaş vadisi, iki kamp Çoklu Savaş, kale, ittifak, çapraz sunucu savaş/boss, sıralama ve sezon; iç zırh kaynakları. Gerçek sunucu otoritesi |
| M10 | Entegrasyon ve denge | 30/90/180/365/730 gün ekonomi; tüm kaynaklar, tekrar ödül, PvE/PvP, cihaz kopması, güvenlik, referans yerleşimi, oyun baştan sona |
| M11 | Sanat, animasyon, efekt ve çıkış | Özgün modeller/ikonlar, harita dekoru, performans, fiziksel Android, paket/Drive ve mağaza kabulü |

M03/M05/M06 karşılıklı içerik bağımlılıkları: önce veri sözleşmesi ve yerel tüketici, sonra gerçek kaynak, ardından bütünleşik doğrulama. Bir grubun kısmi alt işi tamamlanmış sistem sayılmaz. Yeni ana sistem eklenmeden mevcut maddeyle eşlenir.

## Çapraz oyunlarla boşluk denetimi
Kung Fu Saga ana referans: mevcut 222 kayıt, 67 sistem matrisi; tüm orijinal ekranlar mevcut değil.
- Black Desert Mobile resmi rehber: https://www.world.blackdesertm.com/Ocean/Wiki ve https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=11 — bilgi/keşif ve koleksiyon; mevcut başarı/koleksiyon ve bölge görevleriyle M04/M06 içinde karşılaştır. https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=23 — lonca bölge kontrolü M09.
- MIR4 resmi rehber https://forum.mir4global.com/post/43 — kaynak katları ve giriş sayaçları M05/M07; https://forum.mir4global.com/post/758?lang=en — sunucular arası sefer koşulları M09. Mevcut hakları değiştirme.
- Diablo Immortal resmi geliştirici yazıları https://news.blizzard.com/en-us/article/24096019/command-wind-and-sea-as-the-tempest ve https://news.blizzard.com/en-us/article/24164206/rescue-a-shattered-sanctuary-from-diablo — ileri seviye/zorluk ve geride kalan oyuncunun gelişim engeli M04/M10. Geç başlayanlar için kaynak denge analizi; yeni zorunlu sistem veya otomatik üst yıldız ödülü eklenmez. Tarihsel örnekler, güncel oyunun birebir tablosu değil.
- Mevcut MU, BDM, Diablo ekipman, MIR4 lonca referansları ve ayrıntılı çapraz referans dosyası korunur.

## Değişmez kabul
Dikey otomatik oyun, joystick yok; ana sistemler ayrı, sekme geçişleri az dokunuş, gereksiz tam ekran kaplama/pencere zinciri yok. Her güncellemede referans yerleşim → gerçek ekran → kontrol; görsel sanat üretimi sona. Veri güvenliği her kapıda; online işlevler sahte olmaz. Normal/XP set ve eşsiz yükseltme, R5–R9=16/24/90/180/360 kesin, R10–24 ve eşsiz maliyet adayları qa/EQ04-Set-Stones/set-costs.mjs; 5 tam set kuralı, bonus ve drop oranları açık. Boss yıldızlı drop 2★; 5 kırmızı 2★→3★. Çelişen eski renk ve füzyon tabloları kesinleştirilmeden göç yok.

## Mevcut alt kaynaklar
- KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md
- KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md
- KFS_FUZYON_KURALLARI_2026-12-07.md
- R1_R24_EKIPMAN_KADEME_DOGRULAMA_2026-12-07.md
- MMO_CAPRAZ_REFERANS_SISTEMLERI_2026-12-07.md
- MMO_ILERI_SISTEMLER_TAMAMLAMA_2026-12-07.md
- LONCA_SISTEMI_VE_DEPO_2026-12-07.md
- LONCA_ILERI_SAVAS_VE_IC_ZIRH_2026-12-07.md

M00 henüz kesin tamam değil: tüm eski ID'lerin birebir kapsam eşlemesi, tam açılış ve kaynak matrisi, çelişki ve bütünleşik denge testleri açık. Bu dosya tek ana harita; ayrıntılar mevcut dosyalarda kalır. Kod değişikliği veya canlı test iddiası yok.
