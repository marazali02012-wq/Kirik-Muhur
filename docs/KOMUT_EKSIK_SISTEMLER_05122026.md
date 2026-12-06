# KIRIK MÜHÜR — KUNG FU SAGA EKSİK SİSTEMLERİ TAMAMLAMA KOMUTU

Tarih: 05.12.2026
Hedef: Kırık Mühür'ün mevcut çalışan mekaniklerini koruyarak Kung Fu Saga referansındaki karakter güçlenme, içerik, kaynak ekonomisi ve çevrim içi sistemleri tamamlamak. Özgün isimler, özgün sanat ve mevcut dikey oyun mimarisi korunacak. Arena Forge Pro ve Forge Studio'ya dokunulmayacak.

## 0. Başlangıç ve çalışma disiplini

GitHub: https://github.com/marazali02012-wq/Kirik-Muhur
Claude'un son doğrulanan çalışma dalı: `ccr-73eb4179-ft2htl`
Son doğrulanan Claude commit'i: `e760379dfbb94a621f82d39b9a993ddec96908b5` (05.12.2026, 21:45 TSİ; V19 TEST).
Diğer önemli dal: `kirik-muhur-3-224-superpowers-qa` (son incelenen `eba392e8314b1d0785b414365b67dfa2978799ca`).
V19 HTML SHA-256: `d8dd64e0924def597ad5f1c1b4a67b1c4ecf23e6608b0bcb66face4fcc3742a2`.
V19 ZIP SHA-256: `fdab1425135efe664df9b86be00e7944076143f8c9a1ebea914bc7ad911f07bb`.

1. Önce güncel dalları, commitleri, Drive yedeklerini ve gerçek QA kayıtlarını oku. V19'dan daha ileri doğrulanmış sürüm varsa onu temel al. Eski HTML'yi güncel kaynak sanma.
2. `AGENTS.md`, `docs/KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md`, `docs/ANA_DUZEN_KONTROL_LISTESI.md`, `docs/KFS_155_222_EKSIK_SISTEMLER_3_211.md`, `docs/KFS_MALZEME_KAYNAK_KULLANIM_YOLU.md`, `docs/YAPIMCI_KAYNAKLARI_GENIS_MMO_DENETIMI_3_201.md`, `docs/YAPIMCI_OYUNCU_ENDGAME_DENETIMI_3_201.md`, `docs/TEMEL_MIMARI_KABUL_KAPILARI_3_202.md` dosyalarını incele. Mevcut M/R/Q/V, T01–T08, P01–P84, KFS-E01–E37 maddelerini koru; yeni listeyi bunlarla eşleştir, tekrar iş oluşturma.
3. Referans dalındaki kullanıcı ekranlarını (001–222; erişilebilen yeni ekranlar dahil), resmi mağaza sürüm notlarını ve gerekli video/rehber kanıtlarını ilgili mekanik bazında incele. Kaynakta kesin görülmeyen seviye, oran, tarif, ödül, süre ve fiyatı Kung Fu Saga gerçeği diye yazma. Kırık Mühür için öneri olan değerleri ayrı işaretle; onay gerektiren denge kararlarını uygulama.
4. Her işi ayrı numaralı, test edilebilir adımlara ayır. Önce yeniden üret → kök neden → alternatifler (gerektiğinde ALT3) → en küçük güvenli değişiklik → TEST → RED TEAM → /GÖRSEL-DENETİM → tam yedek → GitHub commit. X10 ve FACT CHECK uygula.
5. Tamamlanan işlere dokunma; ana dalı, canlı oyunu, Play sürümünü, kayıt anahtarlarını onaysız değiştirme. İşler birbirini bekliyorsa bağımlılıkları sırala. Sadece inceleme/rapor hazırlayıp durma; uygulanabilir ve izinli işlerde gerçek kod, veri ve test üret. Engel varsa kaydet; güvenli bağımsız sonraki işe geç, engelli işi bitmiş sayma. Kullanıcıdan tekrar komut bekleme; ancak ödeme, denge politikası, yayın veya yetki gibi açık onay gerektiren işleri onaysız yapma.
6. Son kullanıcı kararıyla karakter/kadro çizim üretimi durdurulmuştur. Öncelik sistemlerdir; bu karar değişmedikçe yeni karakter sanatına sapma. Yeni sistemlerin gerekli özgün ikon/arayüzleri mevcut stil ile düzenlenebilir. Görsel onay bekleyen modelleri onaylanmış gösterme.
7. V19 ve daha yeni sürümler test adayıdır; test raporunda çalışan mekanik ile canlıya geçmiş özellik farklıdır. Fiziksel Android testini Chromium emülasyonu ile eşitleme.

## P0 — Güvenli temel ve sürüm birleştirme (önce)

- [x] Son Claude dalı ile QA dalındaki XP giriş/orta savaş/sonuç kayıt yamalarını karşılaştır (06.12.2026: [karşılaştırma](P0_QA_DALI_KARSILASTIRMA_05122026.md) — QA köprüleri farklı taban/yalnız `?qa=` modu, doğrudan alınamaz; kanıtlanmış ilkeleri V25'te gerçek oyuna uygulandı); bağımsız testlerden geçen değişiklikleri ortak sürüme kontrollü al. Ayrı QA prototipini doğrudan üretim kabulü sayma.
- [ ] XP Arena/Zindan: sekme kapanması, hak veya bilet kaybı, iki kayıt kopyası, tek ödül, çift istek, kazanç/yenilgi/süre dolumu, seviye atlama, gerçek savaşa geri dönüş. V16 giriş iadesi politikası kullanıcı onayı bekliyor; sınırsız ücretsiz iade açma. — 06.12.2026 V25: aktif savaşta sekme kapanması → aynı gün kaldığın yerden devam (yeni hak yok, tek ödül, yenilgi/süre dolumu anında kalıcı, kurcalanan kayıt reddi); 4 genişlik 17/17, tam regresyon geçti ([rapor](../qa/P0-XP-Mucadele-Devam/RAPOR.md)). Açık: fiziksel Android; V16 iade politikası onayı.
- [ ] Görev başlatma/durdurma/devam, otomatik rota, NPC teslimi, çanta doluyken ödül, kayıt başarısızlığında geri alma, yeni oyun ve sürüm göçü; önceki güvenlik mekanizmaları korunacak. — 06.12.2026 V25 regresyonu (oyun kodu değişmedi): eski Q02/Q03 dört test (dokunmatik durdur/devam + otomatik rota, PvE'den göreve dönüş + NPC teslimi, NPC tesliminde kayıt reddi geri alma, dolu çanta → Ödül postası) geçti; yeni sürüm göçü testi 4×16/16 + RED ([rapor](../qa/P0-Gorev-Kayit-Regresyon/RAPOR.md)). Açık: fiziksel Android; eski HTML hash'ine kilitli iki eski paket (q03_pause_npc, yeni-oyun-atomik-niyet 18 vaka) V25'te çalıştırılamadı, karşılıkları raporda.
- [ ] T01–T08 ortak erişim, geçerli bölge, önkoşul, kaynak/ödül kimliği ve kayıt güvenliği. Eski sürüme dönüşte yanlış kayıt canlandırma engellenecek. Gerçek sunucu yokken iki cihaz senkronu tamamlandı denmeyecek. — 06.12.2026 V25: açılışta kayıt tipi/teslim zinciri doğrulaması 4×14/14 + RED (8 bozuk varyant reddedilir, ham kayıt korunur, yeni macera yedeği silmez; bilinmeyen/prototip bölge kimliği reddi); eski anahtar göçü ve yeni oyunda eski kaydın canlanmaması 4×16/16. Açık: kalıcı içerik/ödül kimlikleri, T03 grafiği, T05 sunucu; iki cihaz senkronu YOK (tamamlandı denmez).
- [ ] Q01–Q04 doğal ana/yan görev, tüm sınıf/cinsiyetler, beceri, ölüm/dirilme, portal, zindan dönüşü. Mevcut geçilmiş testleri tekrar üretimde regresyon olarak çalıştır; yeni açıkları kapat.

## P1 — Günlük oynanış ve ödül döngüsü (Claude'un mevcut sıradaki işi)

- [ ] G04 Ödül Merkezi: günlük giriş, haftalık giriş, seviye, görev, başarı, etkinlik ödülleri; hak edildi/teslim edildi/kaçırıldı ayrımı; tek teslim, dolu çanta, yeniden giriş. Gerçek olmayan ödül gösterme.
- [ ] G01 Etkinlik Takvimi: günlük/haftalık saat çizelgesi, yaklaşan/aktif/biten etkinlik, geri sayım, gerçek erişim, haklar, Türkiye saati ve ileride otoriter sunucu saati. Kaynaklardaki çelişkili gün/saatleri kopyalama.
- [ ] Günlük aktivite puanı, kilometre taşları, haftalık av ve görev ödülleri; mevcut V13 günlük avı koru. Referanstaki 20 turlu görev örneğini kendi ekonomi dengesiyle değerlendir; mekanikleri birebir değer kopyalamadan uygula.
- [ ] Akın bileti / daha önce temizlenmiş uygun içeriklerin hızlı tamamlanması; gerçek giriş hakkı, tek ödül ve bilet kaydı.
- [ ] Kaçırılan kaynak/ödül kurtarma; geçmişte hak edilmeyen ödülü üretme. Gün/hafta yenilemesi ve saat geri alma güvenliği.
- [ ] Farm Kartı, çevrim dışı eğitim süresi, EXP iksiri, üst iksirin önceliği ve alt iksirin süre dondurması. V10 çevrim dışı eğitimini koru; gerçek farm kaynağı, süre tavanı, yeniden giriş ve çift XP önleme. Sunucu zamanı gerektiren nihai kabul ayrı kalır.
- [ ] Başarı, unvan, koleksiyon, ilerleme rehberi ve hak edilen ödüller. Mevcut unvan mekaniklerini önce denetle, yalnız eksik katmanı ekle.

## P2 — Ekipman, demirci ve karakter nitelikleri (KFS-E01–E06)

- [ ] Mevcut 10 yuva / bacaklık, aksesuar, çanta/depo, sınıf/cinsiyet uyumu ve eşya seviyeleri doğrulansın. Açık yuva sayısı son kullanıcı talimatına uygun olsun; toplam kapasiteyle karıştırılmasın. Mevcut eşyalar silinmesin.
- [ ] R1–R10 ekipman kademesi, yıldız, nadirlik, + yükseltme birbirinden bağımsız olsun. Kullanıcı renk kuralı: 1★ beyaz, 2★ turuncu, 3★ kırmızı, 4★ yeşil, 5★ çok renkli. Erkek/kadın ve tüm kademe/eşya türlerinde aynı; mevcut V8 düzeltmesini koru.
- [ ] Normal ekipman/aksesuar/silah için doğru ayrı füzyon tarifleri; yanlış eşya tüketimi, yetersiz malzeme, başarısız kayıt, set ve sahiplik güvenliği. Üç yıldız kırmızıdan ileri kutsal donanıma geçiş ayrı malzeme ve katman olarak P5 ile bağlansın. Bilinmeyen başarı oranını uydurma.
- [ ] Mevcut mücevher sistemini genişlet: yuva açılması, uygunluk, çoklu nitelikler, kademeler ve gerçek edinim. Saldırı/savunma taşı yanlış slota takılmasın; taş sökme, yükseltme, birleştirme ve kayıt testleri.
- [ ] Gerçek set taşları, seçimli set taşı kutusu, set koleksiyonu ve bonus. Mevcut 6'lı set bileşimi için kullanıcı onayı gerekir; Onur Mağazası gibi gerçek kaynak olmadan sahte kutu verme.
- [ ] Üstün nitelikler: mevcut kritik ve zırh kırma korunacak. İsabet/kaçınma, kritik hasarı/direnci, hasar azaltma ve diğer referansla doğrulanan nitelikleri gerçek savaş formüllerine bağla. Önce denge/tavan tasarımı; salt stat yazısı yeterli değil.
- [ ] Kahraman düzeni/itibar/ustalık jetonları, unvan ve ad kartı: gerçek kazanım, etkinleştirme, pasif güç ve koleksiyon. Sınıf terfisi ile karıştırma.

## P3 — Pet, binek, kanat, görünüm (KFS-E07–E10)

- [ ] Mevcut pet/binek görev açılışı, savaş etkisi, seviye ve biniş hızını koru; evrim, aşama/yıldız, ayrı beceri ve yükseltme malzemeleri. Pet hapı, binek hapı, Mürekkep Bambu benzeri doğrulanmış kaynaklara özgün isim ve gerçek edinim.
- [ ] Pet/canavar donanımı: boynuz, diş, göz, pençe ve zırh gibi referans katmanları; yıldızlar, ayrı malzeme, kutu/ganimet, kuşanma, ileri füzyon. İnsan ekipmanına karıştırma.
- [ ] Binek ekipmanı ve kristal taş ilerlemesi; gerçek kaynakları takım turnuvası/etkinlik ile bağla. Binek oturuşu, savaş geçişi, çarpışma ve kayıt regresyonu.
- [ ] Kanat seti/şekli ve temel pasifleri koru; ileri yıldız, evrim, özel şekil ve boss düşüşlü etkinleştirme eşyası, kanat esansı, yüzde bazlı nitelikler. Görünümü gizlemek kazanılmış bonusu hatalı değiştirmesin.
- [ ] Büyü, Kutsal Asker, Savaşçı Özü ve kanat görünüm koleksiyonlarının ayrı sahiplik/etkinleştirme/önkoşul/bonus ilişkileri. Mevcut kostüm koleksiyonu korunacak, yeni karakter çizim üretimine sapılmayacak.

## P4 — Dünya, görev, boss, kule, zindan (KFS-E15–E22)

- [ ] 46. ana görev sonrasını özgün hikâye ve bölgelerle genişlet. 1→500 normal seviye ve 500 sonrası 100 peri seviyesinin gerçek doğal ilerleme zinciri: XP eğrisi, ekipman erişimi, görev, kaynak, boss ve kilitler birbirine bağlansın. Seviye doğrudan ayarlamak doğal ilerleme testi değildir.
- [ ] Uçan Ayakkabı V11'i koru; yan görev hedefi ve gerçek dükkân kaynağı. Ücretsiz normal rota korunmalı.
- [ ] XP Zindanı ve XP Arenası dört zorluk V9/V14, Hazine Mahzeni V12, Zindan Bileti V15: yeniden yapma. Açık denge sorunlarını ölç (özellikle arenanın 1–9 saniyede bitmesi); ayrı zorluk, ilk zafer/tekrar, hak, bilet, önerilen güç ve yenilgi kurallarını dengele. — 06.12.2026 ölçüm (V24, değer değişmedi): arena ekipmanla 0,6–9,9 sn, ekipmansız bile tüm zorluklarda zafer; zindan ekipmansız Kâbus/Cehennem yenilgi. Öneri A/B/C kullanıcı onayı bekliyor ([rapor](../qa/11.1-XP-Denge-Olcumu-V24/RAPOR.md)).
- [ ] Pet gelişim zindanı, ekipman/set zindanı, ileri hikâye zindanları, kaynak zindanı zorlukları, uçurum/katmanlı zorluk ve kesintisiz mücadele: mevcut olanı genişlet, eksik olanı ekle. Her içerik için özgün harita/HUD, gerçek düşman, süre ve ödül.
- [ ] Kişisel boss bileti ve 2 bilet giriş koşulu: mevcut kontrolleri doğrula, günlük kaynağı/ganimeti/hakları birbirinden ayır. Boss merkezi, elit, bireysel, yerel dünya bossları, barış ve ileri katlar; ayrı canlanma, takip, önerilen güç ve gerçek düşüş tablosu. Ortak boss için P7 sunucu gerekir.
- [ ] 500 katlı Mühür Kulesi ve her 5. katta büyük boss kuralı korunacak. 10 boss türü kullanımı, kat portresi, 1→500 doğal denge, ilk zafer, kat kaydı, kader yuvası, 500 sonu Peri açılışı ve Peri 100 tavanı gerçek akışla test edilsin. V7 kontrollü 500. kat testini doğal tam kule testi diye sunma.
- [ ] Kader taşları: mevcut tak/çıkar, yükselt, erit, füzyon korunacak; çok nitelikli kader, özel birleştirme taşı ve gerçek kaynak ekonomisi. Kule kazanımı ve ileri düşüş matrisi.
- [x] Zindanda kopma/ölüm/yeniden doğma/çıkış, önceki dünya görevi, günlük hak, gerçek sonuç ve ödül; tüm içeriklerde P0 güvenlik standartları. — 06.12.2026 V24: 8 yerel içerik × kapanış-vuruş-öncesi/sonrası, ölüm, savaş ortası çıkış, aynı gün ikinci iade; 4 genişlik 35/35, RED 24/35; oyun kodu değişmedi ([rapor](../qa/P4-Zindan-Kesinti-Guvenligi/RAPOR.md)). Çevrim içi kopma (sunucu) P7'de, fiziksel Android BEKLİYOR.

## P5 — İleri karakter gelişimi ve son oyun (KFS-E03,E05,E10–E14)

- [ ] Mevcut dokuz terfi ve pasif yetenek ağacını koru; birinci dönüş/ikinci sınıf ve ileri terfilerde gerçek NPC sınavı, yeni beceri, kademe erişimi ve stat. Sadece seviye artırıp terfi yazısı vermek yeterli değil. İleri yetenek ağacı dengesi ve beceri kaynakları.
- [ ] İlahi Mühür temelini dört parçalı kutsal silah ve ileri kutsal ekipman katmanına bağla; gerçek açılma görevleri, malzeme, sahiplik ve savaş etkisi.
- [ ] Meridyen Yolu mevcut altı düğümü koru; ileri düğümler ve boss kaynakları, gerçek pasif nitelikler. Ruh Donanımı dört temel parça sistemini genişlet.
- [ ] Savaş Ruhları: ayrı seri/tür, boss ganimeti, açılma, geliştirme, set/bonus ve etkili savaş pasifi. Ruh donanımı ile aynı mekanikmiş gibi göstermeden.
- [ ] Gizli silah; ilahi enstrüman; iç zırh; ilahi yaratık; antik hazine; dönüşüm ve özel beceri/set. Her biri için gerçek erişim koşulu, edinim, tüketim, istatistik, savaş etkisi, sahiplik ve kayıt. İsim benzerliğini mekanik kanıtı sayma; mevcut uygulama varsa yalnız eksik kısmını tamamla.
- [ ] İç zırh temel ve aksesuarları, ruh boncuğu, soğuk dövme, ileri füzyon ve özel taşlar; canavar/binek ekipmanından bağımsız katman. İleri taşların gerçek etkinlik/boss kaynaklarını P7 ile bağla.
- [ ] Peri gelişimi: 500 normal seviyeden sonra dönüşüm, 1–100 peri XP, güç ve içerik erişimi; tavan, dönüşümün tek ödülü, kayıt, geri yükleme. Kullanıcının 500+100 kuralını referans oyunun farklı seviyeleriyle karıştırma.

## P6 — Ekonomi, envanter ve mağaza (KFS-E23–E30)

- [ ] Gerçek kaynak matrisi: altın, toz, bağlı altın, normal altın, gümüş, onur, etkinlik puanı ve diğer onaylı malzemeler. Her kaynağın üreticisi, tüketicisi, sınırı, miktarı ve kayıt kimliği. Kaynağı olmayan ürün aktif olmasın.
- [ ] Günlük/haftalık/kalıcı limitli mağazalar, farklı para birimi, miktar seçimi, satın alma/kullanım seviye şartı; gerçek bakiye, dolu çanta, atomik işlem ve geri alma. Özel ödeme/VIP sistemi onaysız açılmaz.
- [ ] Seçmeli ve rastgele sandıkların ayrılması; gerçek içindekiler, parçalar, tarifler ve tekrar açma engeli. Açık ödül tablosu; gerçek para ile rastgele çekim oranı/ödeme politikası onaysız uygulanmaz.
- [ ] Hazine avı, oyun içi kazanılan anahtarlar, puan ve belirli ödül takası; referans kuralları kanıtlı olmalı. Ücretli çekim/harcama ayrı kullanıcı kararı ve mağaza koşullarına bağlı.
- [ ] Ekipman parçalama, malzeme birleştirme, toplu işlem, depo, ödül postası, gerçek geçmiş, güvenli yeniden açılış. Kaynak ve eşya kaybı olmadan ilerleme.
- [ ] Seviye bantları boyunca ekonomiyi simüle et ve doğal oynanışla kalibre et. Gereksiz ödeme duvarı, sonsuz altın/XP, kaynak tıkanması, aşırı hızlı boss öldürme ve güç farkını raporla. Ücretli yükselme noktaları, ürün, fiyat ve VIP kullanıcı onayı olmadan belirlenmesin.

## P7 — Gerçek çevrim içi sistemler (KFS-E18,E21–E22,E31–E35)

Sunucu altyapısı ve yetkiler gerçekten mevcutsa uygula. Mevcut yerel oyun bozulmayacak; ücretli servis satın alınmayacak; sahte çevrim içi özellik yok.

- [ ] Gerçek hesap, giriş, sunucu seçimi, otoriter kayıt, iki cihaz senkronu, oturum doğrulaması, kopma/yeniden bağlanma ve güvenli göç.
- [ ] Dünya/özel sohbet, arkadaş, posta, engelleme/raporlama, gerçek takım/davet/kaptan, sosyal samimiyet ve hediyeler. Kişisel veriler ve işlemler sunucu yetkisiyle korunacak.
- [ ] Lonca: oluşturma/katılma, lider/yetki, katkı, günlük etkinlik, lonca bossu, lonca savaşı ve lider devir kuralları. Gerçek üye yokken sahte üye yazma.
- [ ] Gerçek PvP Arena (XP Arena PvE'den ayrı), eşleşme, onur, sıralama, sonuç, günlük ödül ve anti-hile. Bot varsa açıkça etiketle.
- [ ] İki kişilik ve takım zindanı: gerçek oda, davet, seviye ölçeği, giriş/ödül hakkı ayrımı, kişi bazlı ödül, kopma ve tek teslim.
- [ ] Ortak dünya bossu: otoriter can, hasar/katkı, yenilenme, kişisel ganimet, giriş ve öldürme hakkı ayrımı.
- [ ] Takım turnuvası, çoklu savaş, çapraz sunucu zindan/savaş, kamp etkinliği, lonca düellosu, sezonluk sıralama ve ödül; referansın bilinmeyen saat ve kurallarını uydurma.
- [ ] Pazar/müzayede, gerçek eşya sahipliği, bakiye, satış ve atomik transfer. İleri kaynaklar (Onur Mağazası set taşı, turnuva kristali, canavar/iç zırh malzemesi) bu gerçek içeriklerle bağlanacak.
- [ ] Ad değiştirme, sınıf değiştirme taşı: kimlik ve kayıt korunmalı, terfi ile karıştırılmamalı; ekipman ve yetkiler güvenli dönüştürülmeli. İlişki/evlilik/çocuk içerikleri yalnız kanıt ve açık kapsam onayı varsa uygulanır; ayrıntıları bilinmiyorsa araştırma kuyruğunda kalır.

## P8 — Gerçek mobil kabul, görsel denetim ve teslim

- [ ] Açılış, onarma/yükleme, gerçek kaydın bozulmadan geri yüklenmesi; sürüm göçü ve yedek geri yükleme testi. T01–T08 son kabul.
- [ ] Her değişiklikte 320×568, 360×800, 393×852, 412×915 dikey boyutlarda gerçek ekran ve mümkünse kısa video. Taşma, okunabilirlik, dokunma hedefi, panel ve karakter çakışması. Önce/sonra karşılaştır; Replica Recon/Test/Diff erişilebiliyorsa kullan, yoksa açıkça bildir.
- [ ] Kullanıcının otomatik oynanış ve hızlı çiçek menüsü kararlarını koru. Joystick konusunda eski ve yeni belgelerde çelişki varsa son açık kullanıcı talimatı ve aktif kaynak esas; kendiliğinden yeni kontrol biçimi ekleme.
- [ ] Fiziksel Android (öncelik düşük/orta donanımlı cihazlar): en az 10–15 dk yoğun savaş/boss, FPS, bellek, ısınma, çökme, uygulama kapanışı, yeniden açılış ve kayıt. Kararlı 30 FPS hedef; 60 FPS yalnız cihaz uygunsa. Yapılamıyorsa bekliyor olarak kaydet.
- [ ] Tüm gerçek sistemlerde normal akış, kilit, kaynak yetersizliği, sınır, çift tıklama, kayıt reddi, yenilgi, kopma ve tekrar giriş. Eski çalışan 50/50 VM regresyonu ve ilgili doğal motor testleri korunmalı; test beklentisini hatayı gizlemek için gevşetme.
- [ ] Her başarılı sürümde tam çalışan `index.html`, tek HTML içeren tam ZIP, yama/kaynak, test sonuçları, ekranlar, açık hatalar, SHA-256, CRC ve sonraki adım GitHub'da kaydedilecek. Gerekiyorsa 30 MB altı parçalara böl; tam arşiv de mümkünse korunacak. Drive yedeğini geri okuyup doğrula. Başarısız yüklemeyi başarılı gösterme.
- [ ] Ana dal, canlı oyun ve Play yalnız kullanıcı açık onayından sonra; imza, paket ve yayın kontrolleri ayrı. Test adayını yayınlanmış gösterme.

## Her görev sonundaki zorunlu rapor ve devam

Her iş için: ID | sürüm | mevcut durum/eksik | kaynak kanıtı | değişen dosyalar | önce/sonra | test geçti/toplam | fiziksel Android durumu | SHA-256/ZIP | GitHub commit | açık risk | sonraki iş.
Durumlar: BEKLIYOR / GELISTIRILIYOR / KONTROLLU_TEST_GECTI / FIZIKSEL_ONAY_BEKLIYOR / ENGELLI / TAM_KABUL. Bir panelin görünmesi veya birim test geçmesi bütün sistemi tamamlamaz. Yüzde hesabı yapacaksan toplam kapsam ve kabul ölçütünü göster; tahmini yüzdeyi kesin ilerleme diye sunma.

Önce P0 durumunu doğrula, devam eden G04 Ödül Merkezi ve G01 Etkinlik Takvimi çalışmalarını kaybetmeden tamamla. Sonra bağımlılık sırasıyla diğer eksikleri ele al. Güncel kaynak daha ileri ise tamamlananları yeniden yazma. Bu komut planı mevcut kesin şartnameyi silmez; eksik maddeleri somut uygulama ve test görevlerine dönüştürür. Komut beklemeden yalnız izinli ve güvenli işleri sürdür.

## Kaynak bağlantıları (denetimde kullanılan proje kayıtları)

- https://github.com/marazali02012-wq/Kirik-Muhur/tree/ccr-73eb4179-ft2htl
- https://github.com/marazali02012-wq/Kirik-Muhur/commit/e760379dfbb94a621f82d39b9a993ddec96908b5
- https://github.com/marazali02012-wq/Kirik-Muhur/commit/eba392e8314b1d0785b414365b67dfa2978799ca
- https://github.com/marazali02012-wq/Kirik-Muhur/blob/ccr-73eb4179-ft2htl/docs/ANA_DUZEN_KONTROL_LISTESI.md
- https://github.com/marazali02012-wq/Kirik-Muhur/blob/ccr-73eb4179-ft2htl/docs/KFS_155_222_EKSIK_SISTEMLER_3_211.md
- https://play.google.com/store/apps/details?id=com.rxsjus.an.watt
- https://apps.apple.com/tr/app/kung-fu-saga-martial-path/id1660688865

Not: Bu komut 05.12.2026 tarihli GitHub denetimi ve depoda belgelenmiş Kung Fu Saga referans kayıtları temelinde hazırlanmıştır. Referans oyunun tüm ileri seviyeleri bu çalışmada doğrudan oynanarak doğrulanmamıştır. Yeni kanıtlarla güncellenecek; test adayı durumları kesin canlı oyun kabulü değildir.
