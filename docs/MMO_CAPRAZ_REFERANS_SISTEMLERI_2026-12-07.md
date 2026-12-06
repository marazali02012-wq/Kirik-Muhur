# Kırık Mühür — MMO çapraz referans ve boşluk kapatma planı
07.12.2026 | Kung Fu Saga ana referans; Black Desert Mobile, MIR4 ve Diablo Immortal tamamlayıcı. Bu belge uygulanmış kod değil, kaynaklı tasarım ve test kuyruğudur. [Ana 38 iş](KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md), [kullanıcı füzyon kuralları](KFS_FUZYON_KURALLARI_2026-12-07.md) korunur.

## 1. Kaynaklar (resmi rehberler öncelikli)
- BDM kalite üretimi ve yatırım koruması: https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=901 ; https://www.world.blackdesertm.com/Ocean/News/Detail?boardNo=3872
- BDM geliştirme/aktarım kapsamı ve kısıtları: https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=14 ; https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=2117
- BDM pet, binek, peri: https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=602 ; https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=59 ; https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=687
- BDM çevrim dışı av: https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=43
- MIR4 üretim ve birleşim: https://forum.mir4global.com/post/35 ; https://cs.mir4global.com/post/2028 ; https://forum.mir4global.com/post/36
- MIR4 boss raid: https://forum.mir4global.com/post/42 ; ödül/bilet/iksir örnekleri https://forum.mir4global.com/post/2418
- Diablo Immortal eşya ilkeleri: https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal (erken tasarım duyurusu, güncel ayrıntı olarak alınmaz); https://news.blizzard.com/en-us/article/24246210/put-a-stop-to-the-taking
- Diablo Immortal rank transfer (bağımsız): https://www.wowhead.com/diablo-immortal/guide/rank-transfer-items-gear
- KFS referans: https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/158_68_YENI_EKRAN_METIN_DENETIMI.md
- KM mevcut oranlar: https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/V29b-Birlesik/loot.csv
- KM XP: https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/V29-XP-Siralama/RAPOR.md
- KM ekonomi: https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md

## 2. Sistem sistem boşluk → kaynak → önerilen çözüm
| ID | Açık boşluk | Referans mekanik | Özgün KM çözümü (test adayı) |
|---|---|---|---|
| CR01 | Pembe sonrası kalite | BDM önceki kalite ekipmanı ve özel parçalarla üst kalite üretir; belirli tariflerde yatırımı korur | 5 kırmızı 2★ → kırmızı 3★ (kesin). Pembe ve çok renkli geçiş için Rün Taşı ve Prizma Rünü (öneri), renk ile yıldız ayrı. Girdi sayısı, kademe ve süre simülasyonla belirlenir. |
| CR02 | Yatırım kaybı | Diablo rank aktarımı aynı eşya türü/yuva ile; BDM belirli tariflerde kristal ve büyü aktarımı | Mevcut yuva +güçlendirmesi korunur. Taşlar, statlar ve set kimliğinin aktarım matrisi. Silme, geriye düşürme yok. |
| CR03 | Tekrar eşyaların değeri | Diablo eşya eritme, BDM eski eşya emilimiyle boyut parçası | Aynı yuva/kademe füzyonu; uyumsuz fazla eşya eritme ile Kademe Parçası adayı. Beş parça hedef 2★ önerisi ayrı test. 3–5★ doğrudan garanti verilmez. |
| CR04 | Şanssız oyuncu | MIR4 belirli başarısız birleşimlerde biriken garanti puanı | İlk tercih mevcut deterministik füzyonu korumak. Şanslı füzyon eklenirse koruma/garanti ayrı karar; eşya yok etme yok. |
| CR05 | Pet Sv10 tavanı, beceri ve ekipman | BDM aynı nesil pet değişimi ve av XP'si; MIR4 ruh taşı/ruh hazinesi | V30a evrim adayını temel al; pet av XP, beceri ve beş ekipman yuvası. Canavar Rünü, Ruh Lokması (öneri). |
| CR06 | Binek ekipmanı ve ileri aşama | BDM görevle binek edinimi, nesil ilerlemesi ve farklı beceriler | Binek evrim özü mevcut; yeni Binek Kristali ile ayrı ekipman geliştirme. Hız tavanı ve farklı binek becerileri; hareket/oturuş testi. |
| CR07 | Kanat, ruh, peri | KFS kanat şekli ve özel taş; BDM peri beceri ve özellik gelişimi | Kanat özü mevcut, ileri kanat şekli ve ayrı beceri, Peri100 donanımı. Ruh Rünü, Peri Esansı (öneri); pet/binek kaynağıyla karışmaz. |
| CR08 | Çevrim dışı av içeriği | BDM bölge seçimine bağlı XP ve ganimet; güncel sistemde ayrı süre ve kaynak bütçesi | KM 20 saat üst sınırı korunur; seçilen açık bölgeye bağlı XP, temel malzeme ve normal ganimet. Boss ganimeti, ücretsiz ekstra hak ve yüksek yıldız yok. Süre kartı tüketimi, iksir önceliği ve tek teslim. |
| CR09 | XP ekonomisi | KFS 1,5× iksir çevrim dışı geçerli, en yüksek iksir çalışır; MIR4 süreli Vigor Pill ve görev biletleri | 1,5×/60 dk (referans), 2× süre ve kaynak taslak. Sv200 sonrası ağırlaşma, 500+100 hedefi, yapay günlük XP tavanı yok. İksir, normal av, görev ve zindan ayrı ölçülür. |
| CR10 | Boss giriş, ödül ve güç şartı | MIR4 boss raid güç eşiği ve görevden bilet; KFS boss katmanları ve kişisel haklar | B1/B2/B3 havuz ve sayaç ayrı, mevcut kullanıcı hakları korunur. Önerilen güç bilgi amaçlı; zorunlu eşik ayrıca tasarım kararı. |
| CR11 | Mağaza ve günlük malzeme | MIR4 günlük/haftalık farklı ürün limitleri; KFS altın/onur/etkinlik mağazaları | Mevcut oyun altını, ruh tozu; onur ve etkinlik jetonu yalnız gerçek kaynak açılınca. Ürün başına günlük/haftalık kota, kaynak ve tüketim yolu. Ücretli sistem kopyalanmaz. |
| CR12 | İleri mücevher/kader/ruh/iç zırh | MIR4 ayrı Magic Stone/Spirit Treasure, BDM farklı kalite malzeme; KFS özel füzyon taşları | İç Zırh Rünü, Çift Mühür Taşı, Ruh Rünü ayrı tarifler; normal Rün Taşıyla değiştirilemez. |
| CR13 | VIP | KFS VIP giriş hakları; başka MMO'ların ücret modeli alınmaz | B1 acemi ücretsiz, sonraki bölge altın veya VIP muafiyeti; B2 2/3/4 hak (VIP0–3/4–5/6–7), B3 2 hak. VIP8+ ve B2 ayrıca ücret ayrıntısı açık. Aynı ganimet havuzu VIP0'a açık, sunucu yetkili. |

## 3. Özgün malzeme kataloğu — sistem ve kaynak (taslak, kodlanmadı)
| Malzeme | Durum | Önerilen kaynak | Tüketici |
|---|---|---|---|
| Altın, ruh tozu | Mevcut | Av/görev/boss | Güçlendirme, ücret, gelişim |
| Geliştirme Taşı | Mevcut, nadir sınıfı isteniyor | B2 ilgili aile | Ekipman geliştirme |
| Kanat Özü | Mevcut, nadir | B2 ilgili aile | Kanat evrimi |
| Tilki Evrim Özü / Geyik Evrim Özü | Mevcut, nadir | B2 ilgili aile | Pet/binek evrimi (Sv10 sonrası V30a tüketici adayı) |
| Rün Taşı | Yeni isim, kullanıcı | Uygun yüksek kademe B1/B3, nadir | Kırmızı→pembe normal ekipman |
| Prizma Rünü | Yeni öneri | İleri boss, parça veya etkinlik | Pembe→çok renkli kalite |
| Kademe Parçası | Yeni öneri; mevcut parça taslağını kontrol et | Fazla ekipman eritme | Hedef yuva 2★ üretimi; üst yıldız garantisi yok |
| Canavar Rünü | Yeni öneri | Pet bossu | Pet ekipmanı kalite füzyonu |
| Binek Kristali | Yeni öneri | Binek kaynak içeriği/turnuva | Binek ekipmanı |
| Ruh Lokması | Yeni öneri | Pet kaynak zindanı | Pet temel gelişimi |
| İç Zırh Rünü / Ruh Rünü | Yeni öneriler | İleri boss/kaynak zindanı | Kendi katmanında füzyon |
| Çift Mühür Taşı | Yeni öneri | Kule/etkinlik | Çok nitelikli kader |
| Peri Esansı | Yeni öneri | Peri bossu | Peri gelişimi |
| Av Süresi Kartı | Yeni öneri | Günlük, görev, mağaza | Çevrim dışı süre yükleme (20 saati aşmaz) |
| Bilgelik İksiri / Büyük Bilgelik İksiri | Yeni öneri | Görev, etkinlik, mağaza | 1,5×/2× XP; 2× süresi açık |
| Akın Bileti | Ayrı eşya ihtiyacı doğrulanacak | Görev/etkinlik | Önceden kazanılmış zindan hızlı tamamlama, hak harcar |
| Sınav Mührü ve parçası / Kişisel Boss Bileti | Mevcut aday | Av/günlük/füzyon | Ayrı giriş işlemleri |
| Onur / Etkinlik Jetonu | Eksik | Gerçek arena/etkinlik | Kendi mağazası |

## 4. Oran analizi — henüz onaylanmamış test matrisi
KFS kesin düşme yüzdeleri bu kaynaklarda bulunmadı. Başka MMO'nun fiyat/olasılıklarını kopyalama. V29d B1 %30, B2 %40, B3 %70 herhangi ekipman; B2 iki aileye özgü malzeme için ayrı %35 zar. Kullanıcı yeni malzemeleri nadir istiyor. Aşağıdaki özgün ilk simülasyon matrisi, boss başına *bağımsız* olasılık (uygun boss, açık tüketici, 1 adet); tüm bosslara aynı malzemeyi dağıtma.
| Malzeme | Düşük | Temel | Yüksek |
|---|---:|---:|---:|
| Ekipman geliştirme taşı (B2) | %10 | %15 | %20 |
| Kanat/binek/pet evrim özü (B2) | %5 | %8 | %12 |
| Rün Taşı (uygun B1/B3) | %1 | %2 | %3 |
| Prizma Rünü (ileri, uygun B1/B3) | %0,3 | %0,5 | %1 |

Temel aday, her uygun öldürmede bir malzeme için beklenen bekleme (1/p): taş 6,67, öz 12,5, rün 50, prizma 200 öldürme. B3 günde 2 girişte prizma ortalama 100 gün **yalnız her iki giriş uygun boss ve bir çekiliş ise**; P90 yaklaşık 230 gün. Bu değer katı bir tasarım kararı değil; gerçek tüketim adetleri ve alternatif kaynaklar belirlenmeden kodlanmayacak.
2★ ekipman oranı toplam ekipman oranından ayrı hesaplanır: p(ekipman) × p(yıldızlı uygun kalite|ekipman) × p(2★|uygun) × p(yuva). İlk 150 seviye mevcut aday kalibrasyonu ile başla; 151–500 ve Peri için 24 kademe ve yeni aile havuzları ayrı test. 3–5★ doğrudan drop = 0; kule ve garanti yolu da kontrol. 5 kırmızı 2★ aynı uyumlu gruptan 1 kırmızı 3★ kesin. 4/5 tarifleri henüz kesin değil.
 
## 5. TEST / kabul ve öncelik
- P0: mevcut main, Claude adayları ve son kullanıcı kuralları farkını çıkar; eski V30 4/5 yıldız doğrudan drop ve üst yıldız garanti varsayımı iptal. Tüketicisi olmayan malzeme üretme.
- P1: her boss kimliği, seviye, 24 kademe, 10 yuva ve ayrı B1/B2/B3 tablosu; kaynak başına 10.000+ çekiliş, çok nadir olayda yeterli örneklem/CI; toplam ekipman ile koşullu oranı karıştırma.
- P2: 30 dk, 1/2/4/8/24 sa ve düzensiz profillerde 30/90/180/365/730 gün; günlük hak, respawn, uygun boss kesim sayısı, altın/toz/öz stokları, hedef yuva P50/P90. VIP0 gerçekçi ilerlemeli. Günlük XP tavanı ekleme.
- P3: füzyon işleminde girdi tüketimi/çıktı tek ve atomik; kayıp, çift tıklama, hata ve eski kayıt göçü testleri; kullanıcı seçmediği eşyayı eritme. Yanlış katman rünü reddedilir.
- P4: çevrim dışı süre + iksir + bölge XP/ganimet; saat geri/ileri, iki cihaz ve çift toplama koruması. Sunucuda doğrulama, gerçek Android testleri.
- P5: her ürün kartında özgün isim, nadirlik, kaynak, tüketici, seviye şartı, adet, gerçek fiyat/kota ve kullanım kısayolu. Yeni fiyatlar ve tarifler simülasyonla belirlenir.
- P6: kanat/pet/binek/ileri ekipman ayrı iş; 67 sistem matrisine çapraz bağla, 38 ana maddeyi kapatmadan kabul etme. Tamamlandı demek için gerçek uygulama ve test kanıtı gerekir.

**Sınırlar:** Diğer MMO'larda pembe/çok renkli KFS tarifinin birebir karşılığı veya KFS kesin oran tablosu bulunmadı. Bu araştırma kaynaklı mekanik seçenekler ve özgün adaylar sunar. Oran simülasyonu henüz çalıştırılmadı; hesaplanan geometrik bekleme koşulludur. Canlı oyun/ana index değiştirilmedi.