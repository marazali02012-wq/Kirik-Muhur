# Bütün sistemler — eski 61 görev korunarak yeni öncelik

Bu dosya önceki P0–P8 kapsamının tamamını taşır; eski sıra **yeni sıra değildir**. `00_BASLA_CLAUDE.md`, `01_CEVRIMICI_ALTYAPI_ONCELIK.md` ve `02_KUNGFU_XP_LVL_ZINDAN.md` öncelik ve teknik kabul açısından bağlayıcıdır. P7 temel altyapı A0'da, ileri çok oyunculu içerik A6'da yapılır. P8 güvenlik ve görsel testleri her aşamada uygulanır. A1 XP ve P4 görevleri paralel olabilir. A0 engelliyse güvenli bağımsız A1 işlerini sürdür. Buradaki boş kutular geçmişteki başarıları silmez; güncel GitHub'daki gerçek kanıtla eşleştir ve yalnız eksik kısmı tamamla. P0–P8 referansları eski kimlikleri ifade eder.

## P0 — Güvenli temel ve sürüm birleştirme (önce) — Yeni sıra: A0/A1
- [ ] **P0-01** — Son Claude dalı ile QA dalındaki XP giriş/orta savaş/sonuç kayıt yamalarını karşılaştır; bağımsız testlerden geçen değişiklikleri ortak sürüme kontrollü al. Ayrı QA prototipini doğrudan üretim kabulü sayma.
- [ ] **P0-02** — XP Arena/Zindan: sekme kapanması, hak veya bilet kaybı, iki kayıt kopyası, tek ödül, çift istek, kazanç/yenilgi/süre dolumu, seviye atlama, gerçek savaşa geri dönüş. V16 giriş iadesi politikası kullanıcı onayı bekliyor; sınırsız ücretsiz iade açma.
- [ ] **P0-03** — Görev başlatma/durdurma/devam, otomatik rota, NPC teslimi, çanta doluyken ödül, kayıt başarısızlığında geri alma, yeni oyun ve sürüm göçü; önceki güvenlik mekanizmaları korunacak.
- [ ] **P0-04** — T01–T08 ortak erişim, geçerli bölge, önkoşul, kaynak/ödül kimliği ve kayıt güvenliği. Eski sürüme dönüşte yanlış kayıt canlandırma engellenecek. Gerçek sunucu yokken iki cihaz senkronu tamamlandı denmeyecek.
- [ ] **P0-05** — Q01–Q04 doğal ana/yan görev, tüm sınıf/cinsiyetler, beceri, ölüm/dirilme, portal, zindan dönüşü. Mevcut geçilmiş testleri tekrar üretimde regresyon olarak çalıştır; yeni açıkları kapat.

## P7 — Gerçek çevrim içi sistemler (KFS-E18,E21–E22,E31–E35) — Yeni sıra: A0/A6
Sunucu altyapısı ve yetkiler gerçekten mevcutsa uygula. Mevcut yerel oyun bozulmayacak; ücretli servis satın alınmayacak; sahte çevrim içi özellik yok.
- [ ] **P7-01** — Gerçek hesap, giriş, sunucu seçimi, otoriter kayıt, iki cihaz senkronu, oturum doğrulaması, kopma/yeniden bağlanma ve güvenli göç.
- [ ] **P7-02** — Dünya/özel sohbet, arkadaş, posta, engelleme/raporlama, gerçek takım/davet/kaptan, sosyal samimiyet ve hediyeler. Kişisel veriler ve işlemler sunucu yetkisiyle korunacak.
- [ ] **P7-03** — Lonca: oluşturma/katılma, lider/yetki, katkı, günlük etkinlik, lonca bossu, lonca savaşı ve lider devir kuralları. Gerçek üye yokken sahte üye yazma.
- [ ] **P7-04** — Gerçek PvP Arena (XP Arena PvE'den ayrı), eşleşme, onur, sıralama, sonuç, günlük ödül ve anti-hile. Bot varsa açıkça etiketle.
- [ ] **P7-05** — İki kişilik ve takım zindanı: gerçek oda, davet, seviye ölçeği, giriş/ödül hakkı ayrımı, kişi bazlı ödül, kopma ve tek teslim.
- [ ] **P7-06** — Ortak dünya bossu: otoriter can, hasar/katkı, yenilenme, kişisel ganimet, giriş ve öldürme hakkı ayrımı.
- [ ] **P7-07** — Takım turnuvası, çoklu savaş, çapraz sunucu zindan/savaş, kamp etkinliği, lonca düellosu, sezonluk sıralama ve ödül; referansın bilinmeyen saat ve kurallarını uydurma.
- [ ] **P7-08** — Pazar/müzayede, gerçek eşya sahipliği, bakiye, satış ve atomik transfer. İleri kaynaklar (Onur Mağazası set taşı, turnuva kristali, canavar/iç zırh malzemesi) bu gerçek içeriklerle bağlanacak.
- [ ] **P7-09** — Ad değiştirme, sınıf değiştirme taşı: kimlik ve kayıt korunmalı, terfi ile karıştırılmamalı; ekipman ve yetkiler güvenli dönüştürülmeli. İlişki/evlilik/çocuk içerikleri yalnız kanıt ve açık kapsam onayı varsa uygulanır; ayrıntıları bilinmiyorsa araştırma kuyruğunda kalır.

## P1 — Günlük oynanış ve ödül döngüsü (Claude'un mevcut sıradaki işi) — Yeni sıra: A1/A2
- [ ] **P1-01** — G04 Ödül Merkezi: günlük giriş, haftalık giriş, seviye, görev, başarı, etkinlik ödülleri; hak edildi/teslim edildi/kaçırıldı ayrımı; tek teslim, dolu çanta, yeniden giriş. Gerçek olmayan ödül gösterme.
- [ ] **P1-02** — G01 Etkinlik Takvimi: günlük/haftalık saat çizelgesi, yaklaşan/aktif/biten etkinlik, geri sayım, gerçek erişim, haklar, Türkiye saati ve ileride otoriter sunucu saati. Kaynaklardaki çelişkili gün/saatleri kopyalama.
- [ ] **P1-03** — Günlük aktivite puanı, kilometre taşları, haftalık av ve görev ödülleri; mevcut V13 günlük avı koru. Referanstaki 20 turlu görev örneğini kendi ekonomi dengesiyle değerlendir; mekanikleri birebir değer kopyalamadan uygula.
- [ ] **P1-04** — Akın bileti / daha önce temizlenmiş uygun içeriklerin hızlı tamamlanması; gerçek giriş hakkı, tek ödül ve bilet kaydı.
- [ ] **P1-05** — Kaçırılan kaynak/ödül kurtarma; geçmişte hak edilmeyen ödülü üretme. Gün/hafta yenilemesi ve saat geri alma güvenliği.
- [ ] **P1-06** — Farm Kartı, çevrim dışı eğitim süresi, EXP iksiri, üst iksirin önceliği ve alt iksirin süre dondurması. V10 çevrim dışı eğitimini koru; gerçek farm kaynağı, süre tavanı, yeniden giriş ve çift XP önleme. Sunucu zamanı gerektiren nihai kabul ayrı kalır.
- [ ] **P1-07** — Başarı, unvan, koleksiyon, ilerleme rehberi ve hak edilen ödüller. Mevcut unvan mekaniklerini önce denetle, yalnız eksik katmanı ekle.

## P2 — Ekipman, demirci ve karakter nitelikleri (KFS-E01–E06) — Yeni sıra: A2
- [ ] **P2-01** — Mevcut 10 yuva / bacaklık, aksesuar, çanta/depo, sınıf/cinsiyet uyumu ve eşya seviyeleri doğrulansın. Açık yuva sayısı son kullanıcı talimatına uygun olsun; toplam kapasiteyle karıştırılmasın. Mevcut eşyalar silinmesin.
- [ ] **P2-02** — R1–R10 ekipman kademesi, yıldız, nadirlik, + yükseltme birbirinden bağımsız olsun. Kullanıcı renk kuralı: 1★ beyaz, 2★ turuncu, 3★ kırmızı, 4★ yeşil, 5★ çok renkli. Erkek/kadın ve tüm kademe/eşya türlerinde aynı; mevcut V8 düzeltmesini koru.
- [ ] **P2-03** — Normal ekipman/aksesuar/silah için doğru ayrı füzyon tarifleri; yanlış eşya tüketimi, yetersiz malzeme, başarısız kayıt, set ve sahiplik güvenliği. Üç yıldız kırmızıdan ileri kutsal donanıma geçiş ayrı malzeme ve katman olarak P5 ile bağlansın. Bilinmeyen başarı oranını uydurma.
- [ ] **P2-04** — Mevcut mücevher sistemini genişlet: yuva açılması, uygunluk, çoklu nitelikler, kademeler ve gerçek edinim. Saldırı/savunma taşı yanlış slota takılmasın; taş sökme, yükseltme, birleştirme ve kayıt testleri.
- [ ] **P2-05** — Gerçek set taşları, seçimli set taşı kutusu, set koleksiyonu ve bonus. Mevcut 6'lı set bileşimi için kullanıcı onayı gerekir; Onur Mağazası gibi gerçek kaynak olmadan sahte kutu verme.
- [ ] **P2-06** — Üstün nitelikler: mevcut kritik ve zırh kırma korunacak. İsabet/kaçınma, kritik hasarı/direnci, hasar azaltma ve diğer referansla doğrulanan nitelikleri gerçek savaş formüllerine bağla. Önce denge/tavan tasarımı; salt stat yazısı yeterli değil.
- [ ] **P2-07** — Kahraman düzeni/itibar/ustalık jetonları, unvan ve ad kartı: gerçek kazanım, etkinleştirme, pasif güç ve koleksiyon. Sınıf terfisi ile karıştırma.

## P6 — Ekonomi, envanter ve mağaza (KFS-E23–E30) — Yeni sıra: A2/A5
- [ ] **P6-01** — Gerçek kaynak matrisi: altın, toz, bağlı altın, normal altın, gümüş, onur, etkinlik puanı ve diğer onaylı malzemeler. Her kaynağın üreticisi, tüketicisi, sınırı, miktarı ve kayıt kimliği. Kaynağı olmayan ürün aktif olmasın.
- [ ] **P6-02** — Günlük/haftalık/kalıcı limitli mağazalar, farklı para birimi, miktar seçimi, satın alma/kullanım seviye şartı; gerçek bakiye, dolu çanta, atomik işlem ve geri alma. Özel ödeme/VIP sistemi onaysız açılmaz.
- [ ] **P6-03** — Seçmeli ve rastgele sandıkların ayrılması; gerçek içindekiler, parçalar, tarifler ve tekrar açma engeli. Açık ödül tablosu; gerçek para ile rastgele çekim oranı/ödeme politikası onaysız uygulanmaz.
- [ ] **P6-04** — Hazine avı, oyun içi kazanılan anahtarlar, puan ve belirli ödül takası; referans kuralları kanıtlı olmalı. Ücretli çekim/harcama ayrı kullanıcı kararı ve mağaza koşullarına bağlı.
- [ ] **P6-05** — Ekipman parçalama, malzeme birleştirme, toplu işlem, depo, ödül postası, gerçek geçmiş, güvenli yeniden açılış. Kaynak ve eşya kaybı olmadan ilerleme.
- [ ] **P6-06** — Seviye bantları boyunca ekonomiyi simüle et ve doğal oynanışla kalibre et. Gereksiz ödeme duvarı, sonsuz altın/XP, kaynak tıkanması, aşırı hızlı boss öldürme ve güç farkını raporla. Ücretli yükselme noktaları, ürün, fiyat ve VIP kullanıcı onayı olmadan belirlenmesin.

## P3 — Pet, binek, kanat, görünüm (KFS-E07–E10) — Yeni sıra: A3
- [ ] **P3-01** — Mevcut pet/binek görev açılışı, savaş etkisi, seviye ve biniş hızını koru; evrim, aşama/yıldız, ayrı beceri ve yükseltme malzemeleri. Pet hapı, binek hapı, Mürekkep Bambu benzeri doğrulanmış kaynaklara özgün isim ve gerçek edinim.
- [ ] **P3-02** — Pet/canavar donanımı: boynuz, diş, göz, pençe ve zırh gibi referans katmanları; yıldızlar, ayrı malzeme, kutu/ganimet, kuşanma, ileri füzyon. İnsan ekipmanına karıştırma.
- [ ] **P3-03** — Binek ekipmanı ve kristal taş ilerlemesi; gerçek kaynakları takım turnuvası/etkinlik ile bağla. Binek oturuşu, savaş geçişi, çarpışma ve kayıt regresyonu.
- [ ] **P3-04** — Kanat seti/şekli ve temel pasifleri koru; ileri yıldız, evrim, özel şekil ve boss düşüşlü etkinleştirme eşyası, kanat esansı, yüzde bazlı nitelikler. Görünümü gizlemek kazanılmış bonusu hatalı değiştirmesin.
- [ ] **P3-05** — Büyü, Kutsal Asker, Savaşçı Özü ve kanat görünüm koleksiyonlarının ayrı sahiplik/etkinleştirme/önkoşul/bonus ilişkileri. Mevcut kostüm koleksiyonu korunacak, yeni karakter çizim üretimine sapılmayacak.

## P4 — Dünya, görev, boss, kule, zindan (KFS-E15–E22) — Yeni sıra: A1/A4
- [ ] **P4-01** — 46. ana görev sonrasını özgün hikâye ve bölgelerle genişlet. 1→500 normal seviye ve 500 sonrası 100 peri seviyesinin gerçek doğal ilerleme zinciri: XP eğrisi, ekipman erişimi, görev, kaynak, boss ve kilitler birbirine bağlansın. Seviye doğrudan ayarlamak doğal ilerleme testi değildir.
- [ ] **P4-02** — Uçan Ayakkabı V11'i koru; yan görev hedefi ve gerçek dükkân kaynağı. Ücretsiz normal rota korunmalı.
- [ ] **P4-03** — XP Zindanı ve XP Arenası dört zorluk V9/V14, Hazine Mahzeni V12, Zindan Bileti V15: yeniden yapma. Açık denge sorunlarını ölç (özellikle arenanın 1–9 saniyede bitmesi); ayrı zorluk, ilk zafer/tekrar, hak, bilet, önerilen güç ve yenilgi kurallarını dengele.
- [ ] **P4-04** — Pet gelişim zindanı, ekipman/set zindanı, ileri hikâye zindanları, kaynak zindanı zorlukları, uçurum/katmanlı zorluk ve kesintisiz mücadele: mevcut olanı genişlet, eksik olanı ekle. Her içerik için özgün harita/HUD, gerçek düşman, süre ve ödül.
- [ ] **P4-05** — Kişisel boss bileti ve 2 bilet giriş koşulu: mevcut kontrolleri doğrula, günlük kaynağı/ganimeti/hakları birbirinden ayır. Boss merkezi, elit, bireysel, yerel dünya bossları, barış ve ileri katlar; ayrı canlanma, takip, önerilen güç ve gerçek düşüş tablosu. Ortak boss için P7 sunucu gerekir.
- [ ] **P4-06** — 500 katlı Mühür Kulesi ve her 5. katta büyük boss kuralı korunacak. 10 boss türü kullanımı, kat portresi, 1→500 doğal denge, ilk zafer, kat kaydı, kader yuvası, 500 sonu Peri açılışı ve Peri 100 tavanı gerçek akışla test edilsin. V7 kontrollü 500. kat testini doğal tam kule testi diye sunma.
- [ ] **P4-07** — Kader taşları: mevcut tak/çıkar, yükselt, erit, füzyon korunacak; çok nitelikli kader, özel birleştirme taşı ve gerçek kaynak ekonomisi. Kule kazanımı ve ileri düşüş matrisi.
- [ ] **P4-08** — Zindanda kopma/ölüm/yeniden doğma/çıkış, önceki dünya görevi, günlük hak, gerçek sonuç ve ödül; tüm içeriklerde P0 güvenlik standartları.

## P5 — İleri karakter gelişimi ve son oyun (KFS-E03,E05,E10–E14) — Yeni sıra: A5
- [ ] **P5-01** — Mevcut dokuz terfi ve pasif yetenek ağacını koru; birinci dönüş/ikinci sınıf ve ileri terfilerde gerçek NPC sınavı, yeni beceri, kademe erişimi ve stat. Sadece seviye artırıp terfi yazısı vermek yeterli değil. İleri yetenek ağacı dengesi ve beceri kaynakları.
- [ ] **P5-02** — İlahi Mühür temelini dört parçalı kutsal silah ve ileri kutsal ekipman katmanına bağla; gerçek açılma görevleri, malzeme, sahiplik ve savaş etkisi.
- [ ] **P5-03** — Meridyen Yolu mevcut altı düğümü koru; ileri düğümler ve boss kaynakları, gerçek pasif nitelikler. Ruh Donanımı dört temel parça sistemini genişlet.
- [ ] **P5-04** — Savaş Ruhları: ayrı seri/tür, boss ganimeti, açılma, geliştirme, set/bonus ve etkili savaş pasifi. Ruh donanımı ile aynı mekanikmiş gibi göstermeden.
- [ ] **P5-05** — Gizli silah; ilahi enstrüman; iç zırh; ilahi yaratık; antik hazine; dönüşüm ve özel beceri/set. Her biri için gerçek erişim koşulu, edinim, tüketim, istatistik, savaş etkisi, sahiplik ve kayıt. İsim benzerliğini mekanik kanıtı sayma; mevcut uygulama varsa yalnız eksik kısmını tamamla.
- [ ] **P5-06** — İç zırh temel ve aksesuarları, ruh boncuğu, soğuk dövme, ileri füzyon ve özel taşlar; canavar/binek ekipmanından bağımsız katman. İleri taşların gerçek etkinlik/boss kaynaklarını P7 ile bağla.
- [ ] **P5-07** — Peri gelişimi: 500 normal seviyeden sonra dönüşüm, 1–100 peri XP, güç ve içerik erişimi; tavan, dönüşümün tek ödülü, kayıt, geri yükleme. Kullanıcının 500+100 kuralını referans oyunun farklı seviyeleriyle karıştırma.

## P8 — Gerçek mobil kabul, görsel denetim ve teslim — Yeni sıra: A7 (her aşamada)
- [ ] **P8-01** — Açılış, onarma/yükleme, gerçek kaydın bozulmadan geri yüklenmesi; sürüm göçü ve yedek geri yükleme testi. T01–T08 son kabul.
- [ ] **P8-02** — Her değişiklikte 320×568, 360×800, 393×852, 412×915 dikey boyutlarda gerçek ekran ve mümkünse kısa video. Taşma, okunabilirlik, dokunma hedefi, panel ve karakter çakışması. Önce/sonra karşılaştır; Replica Recon/Test/Diff erişilebiliyorsa kullan, yoksa açıkça bildir.
- [ ] **P8-03** — Kullanıcının otomatik oynanış ve hızlı çiçek menüsü kararlarını koru. Joystick konusunda eski ve yeni belgelerde çelişki varsa son açık kullanıcı talimatı ve aktif kaynak esas; kendiliğinden yeni kontrol biçimi ekleme.
- [ ] **P8-04** — Fiziksel Android (öncelik düşük/orta donanımlı cihazlar): en az 10–15 dk yoğun savaş/boss, FPS, bellek, ısınma, çökme, uygulama kapanışı, yeniden açılış ve kayıt. Kararlı 30 FPS hedef; 60 FPS yalnız cihaz uygunsa. Yapılamıyorsa bekliyor olarak kaydet.
- [ ] **P8-05** — Tüm gerçek sistemlerde normal akış, kilit, kaynak yetersizliği, sınır, çift tıklama, kayıt reddi, yenilgi, kopma ve tekrar giriş. Eski çalışan 50/50 VM regresyonu ve ilgili doğal motor testleri korunmalı; test beklentisini hatayı gizlemek için gevşetme.
- [ ] **P8-06** — Her başarılı sürümde tam çalışan `index.html`, tek HTML içeren tam ZIP, yama/kaynak, test sonuçları, ekranlar, açık hatalar, SHA-256, CRC ve sonraki adım GitHub'da kaydedilecek. Gerekiyorsa 30 MB altı parçalara böl; tam arşiv de mümkünse korunacak. Drive yedeğini geri okuyup doğrula. Başarısız yüklemeyi başarılı gösterme.
- [ ] **P8-07** — Ana dal, canlı oyun ve Play yalnız kullanıcı açık onayından sonra; imza, paket ve yayın kontrolleri ayrı. Test adayını yayınlanmış gösterme.

