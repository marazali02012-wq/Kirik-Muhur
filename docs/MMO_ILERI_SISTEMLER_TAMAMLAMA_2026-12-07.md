# Kırık Mühür — İleri MMO sistemleri ve boşluk kapatma şartnamesi
07.12.2026 | AÇIK geliştirme işleri; oyun kodu değil. Kung Fu Saga ana referans, MIR4, Black Desert Mobile (BDM), Diablo Immortal tamamlayıcı. Tüm özgün ad, fiyat, açılış seviyesi, adet ve oran önerileri TEST ADAYI; kullanıcı kesin kararları ayrıdır. Referans görseli/ismi/fiyatı kopyalanmaz. [Ana liste](KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md), [füzyon](KFS_FUZYON_KURALLARI_2026-12-07.md), [çapraz referans](MMO_CAPRAZ_REFERANS_SISTEMLERI_2026-12-07.md), [lonca](LONCA_SISTEMI_VE_DEPO_2026-12-07.md), [ileri savaş](LONCA_ILERI_SAVAS_VE_IC_ZIRH_2026-12-07.md), [kesin şartname](KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md) korunur.

## Referans dizini
K1: [KFS 001–154](https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md).
K2: [KFS 155–222](https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/158_68_YENI_EKRAN_METIN_DENETIMI.md).
K3: [KFS resmi sürüm geçmişi](https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865?platform=watch) arama indeksinde dönüşüm, gizli silah, Moodsoul, Warsoul, 8 yıldız Bagua, Warlord's Tomb; tam sayfa bu tur açılamadı. 8 yıldız Bagua normal ekipmana genellenmez.
M1: [MIR4 eğitim](https://cs.mir4global.com/post/319), Constitution/Inner Force/Solitude/Potential ayrı gelişim.
M2: [MIR4 ruh](https://forum.mir4global.com/post/36), ruh dizilimi, hazine, aşkın gelişim.
M3: [MIR4 üretim](https://forum.mir4global.com/post/35), [eşya](https://cs.mir4global.com/post/34), [koleksiyon](https://forum.mir4global.com/post/37).
M4: [MIR4 sınıf değişimi tarihi örnek](https://forum.mir4global.com/post/344?loaded=1), karakter seviyesi ve bazı gelişimler korunur; kripto/NFT alınmaz.
M5: [MIR4 raid](https://cs.mir4global.com/post/42), [sohbet/posta](https://cs.mir4global.com/post/17).
B1: [BDM birleşik pazar](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=2), ayrı pazar emanet deposu ve vergi.
B2: [BDM sınıflar](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=9000), [30 Haziran 2026 notu](https://www.world.blackdesertm.com/Ocean/News/Detail?boardNo=4608); eski ascension/awakening ayrı yapısı güncel modelde birleşti, beceri özelleştirme var. [Eski sistem](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=46) tarihsel referans.
B3: [BDM peri](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=1544), bağ, etkinlik, gelişim, beceri ve görünüm.
B4: [BDM koleksiyon](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=30), [unvan](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=36), [bilgi](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=11).
B5: [BDM hazine](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=672), ipucuyla nadir malzeme toplama.
D1: [Diablo Immortal grup katkısı ve gem aktarımı](https://news.blizzard.com/en-us/article/24164206/rescue-a-shattered-sanctuary-from-diablo).
D2: [Diablo Immortal takım görevleri](https://news.blizzard.com/en-us/article/24135095/wield-untold-power-in-crucible-of-justice), [sezon ve PvP eşleştirme](https://news.blizzard.com/en-us/article/24316732/a-mysterious-stranger-arrives-in-westmarch).
D3: [Diablo Immortal pazar kısıtlamaları](https://news.blizzard.com/en-us/article/24247146/sate-your-forbidden-palate).
Kaynaklar mekanik örnektir; güncel KFS tam tarifleri ve oranları kamuya açık olarak doğrulanmadı. Kod denetiminin tabanı [S01–S67 matrisi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/SISTEM_MATRISI.csv); canlı sürüm yeniden test edilmedi.

## PZ — Pazar ve ticaret (A0/A6)
- [ ] PZ01: Sv60 aday; arama, yuva/kalite/yıldız/kademe filtresi, listele, al, satışlarım, sona erenler, tahsilat. B1, D3: sadece uygun eşyalar; bağlanmış/görev/kuşanılan eşya, VIP hakları, kişisel jeton yasak. İlk faz normal takasa uygun 2★ ekipman ve temel malzemeler; ileri füzyon ürünü ticareti açık karar.
- [ ] PZ02: sabit fiyatlı satış ilk faz, açık artırma ayrı ikinci faz. Eşya sunucu emanetine alınır; alıcı bakiyesi/çanta, satıcı net geliri ve eşya transferi tek transaction. 48 saat ilan, 10 aktif ilan, %5 satış vergisi aday. İptal/süre dolumu posta veya emanet iade; tam çantada kayıp yok. Açık artırmada teklif fonu kilidi, üst teklif iadesi, kapanış ve eşit teklif sırası; son saniye uzatma aday.
- [ ] PZ03: fiyat alt/üst bantları gerçek işlem verisinden; yeni eşya için geçici bant ve minimum veri; kendi karakterine satış, ilişkili hesap döngüleri ve sahte hacim denetimi. Lonca deposu ve pazar ayrı. Altın gerçek para olarak çekilemez; NFT, kripto, doğrudan para satışı yok.
- [ ] PZ04: iki alıcı son eşyayı aynı anda alır → tek kazanan; satın alma/iptal yarışında kayıp yok; fiyat/kimlik istemciden manipüle edilemez; pazar altın muhasebesinde yalnız vergi sink. 30/90/180 gün likidite, medyan fiyat, ilan satılma süresi ve altın enflasyonu ölç. Oyuncudan oyuncuya hediye transferi bu güvenlik tamamlanmadan açılmaz.

## SD — Sınıf dönüşümü, terfi, beceri
- [ ] SD01: K2 207 dönüşte yeni beceri/avatar/ekipman kademesi; M4 ve B2 yatırımı koruma ve beceri farklılaştırma. Mevcut guardian/scout/weaver sınıfları korunur. Sv60, 150, 200, 300, 400, 500 dönüşüm adayları; her birinde görev zinciri + güç eşiği + Mühür Nişanı. Terfi ekranı mevcut/sonraki stat ve eksik şart gösterir.
- [ ] SD02: her sınıf için hasar, savunma, destek/alan rolleri; mevcut becerilere ek en az iki sınıfa özgü ileri beceri adayı; otomatik sıra, hedef kuralı, mana, süre ve animasyon. Pasif kitaplar Sv50–500 arası kademeli, yetenek puanı 5 seviyede 1 (100'e kadar aday); Peri puanı ayrı. PvP hasarı ve PvE zamanları ayrı dengele.
- [ ] SD03: sınıf değiştirme taşı (Yol Değişim Mührü) nadir etkinlik/görev; mevcut seviyeyi, görev ve slot güçlendirmesini koru. Kuşanılmış sınıf-özel silah/ekipman eşlemesi atomik; çanta/depo ve bağ durumu bozulmaz; açık işlem veya savaş sırasında engel. Sınıf değişimi ile yeni ödül tekrar alınmaz.
- [ ] SD04: dönüşüm setleri Sv300+ aday, 2/4/6 parça bonusları; eşya rengi/yıldızı/kademesi ayrı. Sınıf değişimi, savaş, kayıt göçü ve Android görsel testleri.

## KS — Kutsal/kadim silah ve gizli silah
- [ ] KS01: K1 087/119 dört görev parçası, K3 gizli silah mevcut ancak tam tarifi bilinmiyor. Kutsal silah ilk açılış Sv70 aday; 4 bölge görevi (Mühür Kalbi, Kadim Kabza, Ruh Çekirdeği, Kılıç Yankısı). Parçalar görevle tek verilir; 4/4 aktivasyon, görünüm ve pasif/aktif etki.
- [ ] KS02: Kutsal silah 10 aşama × 10 gelişim adımı aday; Kutsal Öz (boss/kule), Kutsal Parşömen (görev/başarı) aşama geçişi. Beceri aşama 1/3/5/7/10 aday; tetik, hedef, bekleme, stat artışı gerçek motorla bağlı. Aynı koleksiyon ikinci kez bonus vermez; silah görünümü ile normal silah ayrıdır.
- [ ] KS03: Gizli silah Sv150 aday; üç özgün aile (Gölge İğnesi, Ay Bıçağı, Mühür Zinciri), Gizli Alaşım ile geliştirme, Teknik Tomarı ile beceri. Tek aktif seçim, koleksiyon bonusu sınırlı; normal saldırı/otomatik savaşla tutarlı. Enstrüman Sv250 aday, ayrı Ezgi Parçası ve süreli destek etkisi; yeni mekanik ancak motor destekliyorsa gösterilir.
- [ ] KS04: ileri kutsal silah/Peri silahı Sv500+; özel çekirdek ve parça birleştirme, eski yatırım transferi; güç farkı, beceri tetiği ve 30/90/180/365 gün malzeme tüketimi.

## SR — Savaş ruhları, ruh donanımı, dönüşüm koleksiyonu
- [ ] SR01: K3 Warsoul/Moodsoul iki ayrı kavram; M2 ruh ve hazine dizilimi. Kırık Mühür Savaş Ruhu (aktif/pasif savaş etkisi), Ruh Donanımı (ayrı 4 yuva), Dönüşüm Görünümü (aktif dönüşüm) ayrı veri/menü. Aday açılış Sv180/120/300.
- [ ] SR02: savaş ruhu adayları Muhafız, Avcı, Bilge; Ruh Çekirdeği ile geliştirme, Ruh Parçası ile aktivasyon. 10 aşama aday; tek aktif ruh, en fazla iki pasif destek test adayı. Aynı bonus iki kez toplanmaz, savaş gücüne gerçek katkı.
- [ ] SR03: ruh donanımı dört yuva (Ruh Silahı, Ruh Zırhı, Ruh Tılsımı, Ruh Yüzüğü aday); bölge bossları, Çoklu Savaş ve ileri zindan. Kırmızı 2★, üst yıldız füzyonu; pembe için ayrı Ruh Rünü. Bu katmanın tarif adedi ve 5★/çok renkli açılışı simülasyon konusu.
- [ ] SR04: dönüşüm görünümü/koleksiyonu özel görev parçalarından; süreli savaş dönüşümü varsa mana/enerji, bekleme, iptal ve ölüm şartları; sınıf dönüşümüyle karıştırma. M2 benzeri dizilim kayıtları savaş dışında değişir. İleri set, Peri kademesi ve PvP çarpanı testi.

## MD — Meridyen / iç güç
- [ ] MD01: mevcut altı düğüm (S29) korunur. M1'deki ayrı iç güç eğitimi örnek. Sv100/200/300/400/500 başına yeni halka, her halkada altı düğüm aday; sıra şartı, önce/sonra stat, gerçek maliyet. Saldırı/savunma/can ve motorun desteklediği kritik/zırh kırma.
- [ ] MD02: Akış Özü (elit/dünya bossu), Meridyen Mührü (halka sonu görev/ileri boss), ruh tozu (mevcut fazla kaynak) ayrı. Başlangıç deterministik; başarısızlık/sıfırlama yok. İlk altı düğümün eski yatırımı korunur. Sonraki halka Peri10+ aday.
- [ ] MD03: maliyet eğrisi halka/pozisyon ile artar; mevcut ruh tozu fazlası tüketilir fakat pet/kanatla aynı toz bütçesini iki kez sayma. 100/200/500 oyuncuda savaş ve kaynak dengesi. Açık olmayan düğüm basılmaz, yetersiz bakiye düşmez.

## KD — Kader ve mücevher
- [ ] KD01: K1 063–095, K2 190, K3 Bagua sürüm notu; mevcut altı kader türü/üç yuva ilerletilir. Kule 5/50/100/200/300/400/500 açılışlarına toplam 8 yuva hedef adayı; ilk üç yuva eski kuralları korunur. Ayrı kader çantası; eritme, çıkarma, yükseltme ve karşılaştırma.
- [ ] KD02: Kader Tozu (eritme), Çift Mühür Taşı (iki farklı uyumlu nitelik), Üçlü Mühür Taşı (ileri üçlü füzyon), Kader Çekirdeği (kule/Peri). Aynı nitelik istiflenmesi sınırlı; özel tarif başına giriş sayısı/ağırlık simülasyonu; KFS 8★ Bagua normal ekipman yıldız tavanını değiştirmez.
- [ ] KD03: mücevher için saldırı, savunma, can ve motor destekli nitelikler; ekipman kademesi 5/10/15 ek yuvalar aday. Aynı yuvada aynı taş türü tekrar yok. Taş çıkarma ve eski yatırım koruma; üç aynı seviye taş → üst seviye aday (%100); tavan 12 mevcut, Peri genişletme test. VIP'e özel zorunlu güç yuvası yok.
- [ ] KD04: kule ilk ödül tekrar edilemez; taş eritme/füzyon döngüsü bedava kaynak yaratmaz. Takılan taş tüketilemez; eski kayıt ve farklı cihaz testi.

## PR — Peri100 son oyun
- [ ] PR01: karakter Sv500 ve ana görev bitişi → Peri1; 100 ayrı seviye, beş yeni bölge bandı (1–20,21–40,41–60,61–80,81–100). B3 peri bağ/etkinlik/beceri/görünüm örneği, bizim Peri100 karakter ilerlemesi ile birebir aynı değildir. 500 önce kazanılmış her şey korunur.
- [ ] PR02: Peri XP eğrisi Sv200+ ağırlaşma hedefiyle uyumlu; Peri boss, zindan, teknik, ekipman ve kanat evrimi ayrı. Peri Esansı, Peri Mührü, Kadim Çekirdek kaynak/tüketim; Peri1/25/50/75/100 içerik eşikleri aday. Peri boss HP, süre, eşya kademesi ve drop tablosu aileye göre.
- [ ] PR03: Peri ekipmanının normal yuvalarla ilişkisi (yeni kademe mi ayrı katman mı) ekonomi ve UI testiyle karar; eşya yatırımı kaybolmaz. Doğrudan üst yıldız yok. Kule 500 kat tavanı kullanıcı kararı, yeni kule eklenmez.
- [ ] PR04: 100 seviyenin her bandında görev, yaratık, boss, kaynak ve ödül; 30–730 günlük profiller, Peri100 sonrasında koleksiyon/sezon/rekor; yapay XP tavanı veya sonsuz zorunlu ödeme yok.

## KO — Kostüm ve unvan, koleksiyon
- [ ] KO01: K1 015–021, K2 209–212, M3/B4 koleksiyon ve unvan. Kıyafet, silah görünümü, pelerin, aura, portre çerçevesi ve sohbet balonu; önizleme, etkinleştir, gizle, kaynak/şart. Stat bonusu varsa koleksiyon bazlı sınırlı, görünüm değiştirmeye bağlı tekrar bonus yok.
- [ ] KO02: keşif, boss, kule, lonca, üretim, PvP ve uzun süreli başarı unvanları. İlk kazanım tek, kalıcı ve sezonluk ayrılır; kozmetik ağırlıklı, güç bonusu varsa üst sınır. Sunucu sıralaması ile gerçekten kazanılmış unvanlar; sahte unvan yok.
- [ ] KO03: Koleksiyon Parçası, Görünüm Mührü; görev/boss/etkinlik kaynakları, set tamamlayınca tek ödül. Fazla parça dönüşümü; bağlı eşya pazar/depoya gitmez. 500+100 boyunca katalog ve kaynak gösterimi, Android şeffaflık/animasyon kontrolü.

## HZ — Hazine, anahtar, üretim
- [ ] HZ01: K2 213–215 puanlı hazine örneği, B5 ipucu ile nadir hazine. İlk faz 4/6 parçalı keşif rotaları; bölge avı, görev, zindan ve boss'tan farklı parçalar. İpucu ve ilerleme, tarif, garantili koleksiyon ödülü. Tek anahtar türü (Kadim Anahtar), Hazine Puanı ayrı defter.
- [ ] HZ02: seçmeli sandık önce; rastgele oyun içi anahtar sistemi sadece oranlar ve kapsam kesinleşince. Sabit puan takası, olasılık tablosu, tüm girdi/çıktı kayıtlı; ücretli şans paketi bu planla açılmaz. Rastgele havuzdan 3–5★ doğrudan verilmez. Üstün taş ayrı nadirlik.
- [ ] HZ03: üretim menüsü tarif filtreleri (bilet, taş, ekipman, etkinlik); girdi, çıktı, miktar, kaynak, gerekli seviye, önizleme. Etkinlik bitişi malzeme dönüşümü önceden açıklanır. İptal, tekrar tıklama, çanta dolu, saat kaydırma ve kaynak döngüsü testleri.

## TK — Takım ve ortak zindan
- [ ] TK01: K2 193–195 ortalama seviye ve kişisel ganimet, M5 raid, D1/D2 arkadaş/grup katkısı. 2 kişilik takım zindanı Sv100, 4 kişilik PvE Sv150 aday; 2/4/8 oyuncu yük sınamaları. Takım ara, davet, kabul, lider, hazır, başlat, ayrıl, yeniden bağlan.
- [ ] TK02: giriş hakkı ve ödül hakkı ayrı; ilk iki ödüllü koşu aday, yardım koşusu kaynak üretmez. Ortalama seviye ile boss zorluğu ve kişi başı ödül kademesi kendi seviyesine göre; düşük seviye taşıma istismarı engellenir. Tank/hasar/destek katkısı ve AFK şartı.
- [ ] TK03: takım boss HP/hasar sunucu, faz ve hedef göstergesi; boss/raid/normal modlar ayrı hak. Zindan türleri ekipman, XP, pet malzemesi, ileri Peri; lonca bossunun hakkı farklı. Kişisel ganimet, ortak depo yalnız lonca etkinliğinde. Bağlantı kaybı ve iki eşzamanlı ödül testi.

## SY — Sosyal, posta, arkadaş, sohbet
- [ ] SY01: M5 sohbet/posta, K1 010/115, K2 180. Dünya, lonca, takım, özel kanallar; sunucu üyelik ve engel kontrolü, hız limiti, susturma, şikayet, moderasyon ve kayıt süresi. Özel sohbet herkese açık log olmaz.
- [ ] SY02: arkadaş ekle/istek/kabul/engel/çıkar; çevrimiçi durum ve davet; gizlilik. Hediye ilk faz yalnız devredilebilir kozmetik ve belirlenmiş günlük kota; pazar dışı değerli eşya aktarımı ve sahte hesap çiftçiliği engellenir. Evlilik/çocuk sistemi kullanıcı kapsam kararı olmadan eklenmez.
- [ ] SY03: posta sistem/oyuncu bildirimleri ve ek; tek teslim makbuzu, tam çantada emanet, son tarih ve arşiv. Yeni isim kartı (Kimlik Mührü) ile benzersiz ad değişikliği, eski karakter ID ve lonca üyeliği değişmez.
- [ ] SY04: engellenen kullanıcı özel mesaj gönderemez; loncadan çıkan kanal geçmişini yeni erişimle göremez; aynı ek iki cihazdan alınamaz; uygunsuz ad/sohbet raporlanabilir.

## SZ — Sezon, arena ve sıralama
- [ ] SZ01: K1 102–118, K2 216, D2 sezon/sıralama/eşleştirme. 4 haftalık aday sezon, PvP derece, kule/karakter/pet/binek/kanat ve lonca ayrı kategoriler; sunucu kaynaklı snapshot, eşitlik (ilk ulaşan, sonra sabit ID). Bot eğitim rakipleri açık etiketli; gerçek sıralamaya katılmaz.
- [ ] SZ02: Arena 10 günlük hak aday (referans), eğitim PvE'den ayrı. Güç ve derecelendirme bandı, maç sonucu sunucuda, yeniden bağlanma, beraberlik, sahte maç/farm istismarı. Onur Jetonu yalnız doğrulanmış maç, katılım tabanı sınırlı; sezon galibiyet ve katılım ödülü ayrı. Lonca savaşları LW belgesinden gelir, hakları çakışmaz.
- [ ] SZ03: ücretsiz sezon görev yolu, haftalık hedef, son gün öncesi görünür süre, kozmetik ve sınırlı kaynak ödülleri; ücretli sezon/VIP fiyatı bu belgede belirlenmez. Sezon puanı reset, karakter XP/eşya/kalıcı unvan korunur. Ödül snapshot ve geç teslim makbuzu.
- [ ] SZ04: 10/20/40 oyuncu yük denemeleri, küçük/büyük nüfus, sıra ve güç farkı, alternatif hesap anlaşmalı maç, sezon kapanışı iki cihaz. Çapraz sunucu ancak gerçek altyapı hazırsa.

## Önceki açık işler: ayrıntı ve bağımlılık kontrolü
- [ ] EX01: Sv1–500 görev/harita, Peri100; her seviye bandında av ve boss kaynağı. Her 25 seviyede en az bir hikâye hedefi, özgün NPC/yaratık/harita ve doğal otomatik savaş. S06/S67.
- [ ] EX02: XP eğrisi Sv200 sonrası ağırlaşma, günlük toplam XP tavanı yok. K2 156/158: 20 saat offline kart bütçesi, 1,5× 60 dk iksir offline geçerli, en yüksek aktif/düşük dondurulur. Bizde mevcut 20 saati koru; bölge bazlı offline XP, süre kartı, temel ganimet ve tek teslim. 2× iksir 60 dk aday; çevrim içi/offline ayrı ölç. XP zindanı ve normal av dengesi.
- [ ] EX03: 8 boss sistemi, 1–500/Peri aile kataloğu; B1/B2/B3 ayrı seviye, hak, respawn, ekipman kademesi, malzeme listesi; Sv50 10dk/Sv100 30dk kullanıcı kuralı. B2 2/3/4 hak VIP0–3/4–5/6–7 aday bantları; VIP4 ücretsiz, kişisel B3 2 hak ve daha yüksek ekipman ihtimali. Diğer haklar kesinleşmemiş. 3–5★ doğrudan düşmez, 5 kırmızı 2★ füzyon; kule ve garanti uyumlu.
- [ ] EX04: pet/binek/kanat 10 aşama ×10 gelişim adayları; öz, beceri, ekipman, şekil; V30a aday ana oyuna alınmış sayılmaz. Lonca ve savaş ödülü malzeme ekonomisi ile birlikte simüle. 
- [ ] EX05: mağaza K1 033–038/K2 157–190; altın, onur, etkinlik ve lonca katkısı ayrı defter, günlük/haftalık/kalıcı limit. Ürün kartı kaynak/tüketici/seviye/adet/fiyat. Referans fiyatı kopyalama; ödeme sürekli olmayacak kesin şartname, gerçek ücretli eşikler ve fiyat açık karar. 
- [ ] EX06: gerçek A0 hesap/sunucu/oturum, iki cihaz senkronu, kayıt göçü; çevrim içi savaş, pazar, lonca ve takımlar buna bağlı. Sunucu otoritesi ve güvenlik testi olmadan canlı açılmaz.
- [ ] EX07: görsel denetim: dış HUD korunur, dikey otomatik oyun/joystick yok; her ekranın iç yerleşimi, ikon, model, animasyon, efekt, gerçek Android FPS/ısı/okunabilirlik; 320/360/393/412 genişlikler. Her sistem tek tek görsel ve işlevsel kabul.

## Malzeme ekonomisi ve özgün oran adayları
| Malzeme | Kaynak | Tüketici | İlk test oranı / miktar |
|---|---|---|---|
| Mühür Nişanı | terfi görevi/boss | sınıf/itibar | görev garanti; boss %8, 1 |
| Kutsal Öz | uygun boss/kule | kutsal silah | %10, 1 |
| Kutsal Parşömen | aşama görevi | kutsal beceri | görev garanti |
| Gizli Alaşım | gizli silah zindanı | gizli silah | %8, 1 |
| Teknik Tomarı | ileri görev/boss | beceri | %3, 1 |
| Ezgi Parçası | ileri zindan | enstrüman | %8, 1 |
| Ruh Parçası | ruh bossu/etkinlik | aktivasyon | %10, 1 |
| Ruh Çekirdeği | ruh bossu | ruh gelişimi | %5, 1 |
| Ruh Rünü | ileri ruh bossu | pembe ruh ekipmanı | %2, 1 |
| Akış Özü | elit/dünya bossu | meridyen | %10, 1 |
| Meridyen Mührü | halka görevi | halka geçişi | garanti, 1 |
| Kader Tozu | kader eritme | kader geliştirme | kaliteye göre miktar |
| Çift Mühür Taşı | kule/etkinlik | çift nitelik | %5, 1 |
| Üçlü Mühür Taşı | ileri kule/etkinlik | üçlü nitelik | %2, 1 |
| Kader Çekirdeği | Peri/kule | ileri kader | %2, 1 |
| Peri Esansı | Peri zindanı | Peri gelişimi | %8, 1 |
| Peri Mührü | Peri görev/boss | aşama | görev garanti, boss %3 |
| Kadim Çekirdek | ileri Peri boss | ileri ekipman | %1, 1 |
| Görünüm Mührü | başarı/etkinlik | kozmetik | eşik garanti |
| Kadim Anahtar | görev/etkinlik | hazine | görev garanti; av oranı ayrı test |
| Kimlik/Yol Değişim Mührü | özel görev/mağaza | ad/sınıf değiştirme | sabit takas, drop şart değil |
Tüm yüzdeler **özgün, test edilmemiş**, yalnız uygun içerikteki bir bağımsız çekiliş. Bir boss tüm satırları vermez. Temel B2 taş %15, öz %8; Rün Taşı %2, Prizma Rünü %0,5 önceki test adayları korunur. Her yeni malzemeye benzersiz kimlik, açık kullanım, gerçek tüketim, seviye, bağ durumu, yığın ve kaynak/limit bilgisi. Tüketicisi tamamlanmayan malzeme düşmez/satılmaz. Aynı işlevi olan mevcut malzeme yeniden adlandırılabilir, ikinci kopya açılmaz.

## Uygulama ve kabul sırası
P0: son kullanıcı kararları ve kayıt koruma; A0 güvenli oturum, hak, eşya/para defteri. P1: ekipman/füzyon ve kaynak ekonomisi; lonca+depo altyapısı paralel ancak ortak ledger tek. P2: XP/harita/boss, pet/binek/kanat; P3: meridyen/kader/kutsal silah/ruh/sınıf/Peri; P4: mağaza/pazar/hazine/koleksiyon; P5: takım/sosyal/arena/sezon ve ileri lonca savaşları. Oyun kodunu değiştirmeden önce mevcut çalışan dallar ve kabul kilitleri kontrol edilir. Her iş için ekran kanıtı, kod yeri, yeni tarif ve gerçek kaynak, normal/kenar/RED testi, görsel denetim ve commit SHA. 10.000 oyuncu × 730 gün simülasyonu; 30/90/180/365/730 günlük profiller, VIP0, düzensiz oyuncu ve farklı lonca büyüklüğü; P50/P90, enflasyon, kaynak stokları, füzyon süresi, XP ve tıkanma. 3–5★ doğrudan drop = 0; eski eşyalar silinmez. Gerçek Android, gerçek iki cihaz ve çevrim içi yük testi gerekli. Bu turda hiçbir kod veya simülasyon çalıştırılmadı; bütün işaretler açık, web kaynakları tam KFS reçetelerini doğrulamıyor.
