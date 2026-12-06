# -*- coding: utf-8 -*-
"""222 Kung Fu Saga referans ekranı → Kırık Mühür sistem eşlemesi (tek kaynak veri).

Her sistem için:
  durum   : TAM | KISMİ | EKSİK | YOK | SUNUCU | KAPSAM_DISI
  bayrak  : ek etiketler: ILERI (ileri seviyede yetersiz), EKONOMI (hatalı/ölçeksiz ekonomi)
  var     : V29d kodunda BULUNMASI gereken işaretler (FACT CHECK, olumlu kanıt)
  yok     : V29d kodunda BULUNMAMASI gereken işaretler (RED TEAM, "yok" iddiasının kanıtı)
  giris   : oyunun kendi km3124Entries()/km3126Status() listesinde beklenen durum öneki
Referans değerleri (fiyat, oran, seviye) kopyalanmaz; yalnız sistem mantığı.
"""

S = []
def sistem(**k):
    k.setdefault('bayrak', []); k.setdefault('var', []); k.setdefault('yok', []); k.setdefault('giris', {})
    k.setdefault('e', ''); S.append(k)

# ---------- A. Giriş, hesap, HUD, hikâye ----------
sistem(id='S01', ad='Duyuru, sunucu seçimi, yükleme/onarım', refs=[1,2,3,155], e='KFS-E36, EK06',
  durum='SUNUCU', kod='Yerel: km3114 giriş ekranı, tek kayıt; km3177 güvenli kopya/kurtarma. Sunucu: online/ km_session_open, km_create_character (A0).',
  var=['km3114Start', 'km3177Block', 'SAVE_V32'], giris={'account': 'Sunucu gerekli'},
  eksik='Oyun içinde sunucu listesi, durum (iyi/meşgul/bakım), duyuru penceresi ve "onar" yok. Sunucu tarafı oturum/karakter var ama istemci bağlı değil.',
  cozum='A0 istemci bağlantısı: giriş ekranına yalnız gerçek sunucudan gelen bölge listesi ve duyuru. Onar = sürüm/kayıt bütünlüğü kontrolü (km3177), ilerleme silmez. Sunucu yoksa liste gösterilmez.',
  kabul='Sunucu kapalı → liste yok, yerel oyun açılır. Sunucu açık → liste ve duyuru sunucudan; onar sonrası kayıt SHA aynı.', asama='A0')
sistem(id='S02', ad='Karakter seçimi ve yuvaları', refs=[45], e='',
  durum='KISMİ', kod='3 sınıf (guardian/scout/weaver), cinsiyet ve saç seçimi; tek kayıt yuvası (SAVE_V32).',
  var=['KM331_NAMES', 'KM3135_NAMES', 'SAVE_V32'],
  eksik='Birden çok karakter yuvası yok (bilinçli: kayıt mimarisi değişmeden sahte yuva eklenmez).',
  cozum='Çoklu yuva yalnız sunucu hesabıyla (km_character tablosu); yerelde tek yuva kalır.',
  kabul='Sunucuda 2 karakter → giriş ekranında 2 yuva, birinin kaydı diğerini etkilemez; yerel kayıt anahtarı değişmez.', asama='A0')
sistem(id='S03', ad='Hikâye kartı, bölüm geçişi, bölge sineması', refs=[4,27,71,142], e='',
  durum='TAM', kod='KM201_CHAPTERS (bölüm kartları), KM3147_CHAPTERS, ana hikâye 46 görev.',
  var=['KM201_CHAPTERS', 'KM3147_CHAPTERS'],
  eksik='—', cozum='—', kabul='Mevcut Q01 doğal zincir testleri (qa/P0-Q01-Dogal-Zincir).', asama='—')
sistem(id='S04', ad='Dış HUD ve sistem açılış ikonları', refs=[5,46,67,114,134], e='',
  durum='TAM', kod='HUD: harita/çanta/karakter/beceri/görev, boss/zindan/arena/etkinlik, çiçek menü (yükselt/sadık/gelişim). Açılış koşulları km203Rule ile gerçek.',
  var=['km3106BossBtn', 'km3124EventBtn', 'flowerMenu', 'km203Rule'],
  eksik='—', cozum='—', kabul='qa/V29-Gorsel-Icerik HUD piksel farkı 0 (V29d).', asama='—')
sistem(id='S05', ad='NPC konuşması, ödül bildirimi, otomatik devam', refs=[6,7,49,61,62], e='',
  durum='TAM', kod='km325 ödül kuyruğu (km325RewardOk), NPC teslim; çift ödül engeli.',
  var=['km325RewardOk', 'km325RewardOpen'],
  eksik='—', cozum='—', kabul='qa/FBX15-P0-Odul-Sirasi, Q02 ödül sırası testleri.', asama='—')
sistem(id='S06', ad='Ana/yan görev, toplama, gelişim yolu hedefleri', refs=[26,47,73,74,88,90,91], e='',
  durum='KISMİ', bayrak=['ILERI'], kod='46 ana görev, 12 yan görev (KM324_SIDE_TASKS), gelişim hedefleri KM3142_GOALS (2→4 ekipman +10; ref 074/091 mantığı).',
  var=['KM324_SIDE_TASKS', 'KM3142_GOALS', 'KM323_STORY'],
  eksik='Ana hikâye 46. görevde (≈Sv50) biter; Sv50–500 arasında ana görev yok. Görev #14 (bölge zincirleri) açık.',
  cozum='Bölge 2–7 için özgün görev zincirleri (BOSS-E08 planı), her zincir kendi bölge bossuna ve kilit açılışına bağlı; görev XP\'si KM29 eğrisinin %25–35\'i.',
  kabul='Sv50→500 her 25 seviyede en az 1 ana görev; zincir sonu ödülü tek; kayıt yeniden açılınca sayaç aynı.', asama='A4')

# ---------- B. Çanta, eşya, karakter ----------
sistem(id='S07', ad='Çanta, depo, eritme, düzenle', refs=[8,9,70,132], e='',
  durum='TAM', kod='Çanta 84 / depo 72 (KM200_RULES kademeli açılış), tür sekmeleri, Erit (km199SmeltPlan), Düzenle.',
  var=['KM200_RULES', 'KM364_DEPOT_CAP', 'km199SmeltPlan'],
  eksik='Dekor/set taşı sekmesi yok (veri yok).', cozum='S12/S25 verisi gelince sekme eklenir.', kabul='qa/3.231 çanta testleri.', asama='—')
sistem(id='S08', ad='Posta', refs=[10], e='',
  durum='KISMİ', kod='Yerel "Ödül postası": dolu çantada kazanılan ekipman saklanır. Sunucu postası yok.',
  var=['Ödül postası'], giris={'mail': 'Sunucu gerekli'},
  eksik='Sistem mesajı, ekli ödül, saklama süresi (sunucu).', cozum='A6: km_mail tablosu, tek teslim makbuzu (km_receipt).',
  kabul='Aynı posta ödülü iki cihazdan alınamaz; süre dolunca ödül kaybolmaz, arşive düşer.', asama='A6')
sistem(id='S09', ad='Eşya kartı, karşılaştırma, rastgele üstün nitelik', refs=[12,200], e='KFS-E04,E06',
  durum='KISMİ', kod='Eşya kartı/karşılaştırma (km215Stats); kritik ve zırh kırma gerçek formülde.',
  var=['km215Stats', 'km215Damage'], yok=['Üstün özellik'],
  eksik='Eşya başına rastgele üstün nitelik (ör. %saldırı, düşme şansı) yok.',
  cozum='Yalnız savaş motorunun desteklediği iki nitelikle (kritik, zırh kırma) 0–3 rastgele satır; ganimet anında sunucu/yerel tohumla sabitlenir.',
  kabul='Aynı eşya kaydedilip açılınca nitelikler aynı; karşılaştırma farkı gerçek hasarla eşleşir (km215Damage).', asama='A2')
sistem(id='S10', ad='Rol ekranı, temel/üstün özellikler', refs=[13,152,208], e='KFS-E04',
  durum='KISMİ', kod='Kahraman defteri: saldırı/savunma/can/mana/hız + kritik/zırh kırma.',
  var=['km3143Rank', 'km3143Costume', 'km3143Wing'],
  eksik='İsabet, kaçma, kritik direnci, hasar azaltma yok (savaş motorunda karşılığı yok; eklenmemesi doğru).',
  cozum='Yeni nitelik ancak savaş formülüne eklenince gösterilir; önce hasar azaltma (savunmadan ayrı) tasarımı.',
  kabul='Gösterilen her nitelik km215Damage çıktısını değiştirir; 0 değerli nitelik gösterilmez.', asama='A2')
sistem(id='S11', ad='İtibar/ustalık ilerlemesi (Wuxun) ve kahraman jetonu', refs=[14,176], e='KFS-E05',
  durum='KISMİ', kod='Terfiler: 9 kademe Sv15→500 + ana görev şartı (KM3135_RANKS), stat ödülü.',
  var=['KM3135_RANKS'],
  eksik='Terfi malzemesi ve güç eşiği yok; itibar ayrı ilerleme değil.',
  cozum='Terfiye özgün "Mühür Nişanı" malzemesi (boss B1/B2 ganimeti) ve güç eşiği; malzeme yoksa terfi kilitli.',
  kabul='Malzeme 0 → terfi düğmesi kapalı, sebep yazılı; terfi sonrası nişan doğru adet düşer.', asama='A5')
sistem(id='S12', ad='Dekor koleksiyonu (kıyafet, silah görünümü, formasyon, çerçeve, balon, pelerin)', refs=[15,16,17,18,19,20,25], e='',
  durum='KISMİ', bayrak=['ILERI'], kod='Kostüm: 2 pelerin, yalnız görünüm (KM3134_C). Diğer 5 kategori yok; koleksiyon bonusu yok.',
  var=['KM3134_C'], yok=['Formasyon', 'Çerçeve', 'Balon'], giris={'costumes': 'Mekanik hazırlanıyor'},
  eksik='Koleksiyon bonusu, kategori sekmeleri, elde etme kaynağı.',
  cozum='4 kategori (pelerin, silah görünümü, çerçeve, aura halkası); her öğe küçük kalıcı bonus; kaynak boss/kule/başarı. Görünüm statı değiştirmez, koleksiyon bonusu ayrı.',
  kabul='Öğe aç → bonus bir kez eklenir; gizle görünümü kaldırır ama bonusu kaldırmaz; kayıt göçü eski 2 pelerini korur.', asama='A3')
sistem(id='S13', ad='Unvanlar', refs=[21], e='',
  durum='YOK', kod='Yalnız plan girişi (KM3123_PLANNED "title").', giris={'title': 'Mekanik hazırlanıyor'},
  eksik='Unvan verisi, kazanım kaynağı, bonus.', cozum='Başarı sistemine (S48) bağlı unvanlar; tek aktif unvan, bonus sabit.',
  kabul='Başarı tamamla → unvan açılır, kuşan → bonus 1 kez; değiştir → eski bonus düşer.', asama='A5')

# ---------- C. Yoldaşlar ----------
sistem(id='S14', ad='Pet (yoldaş): seviye, yıldız, beceri, şekil, evrim/ekipman', refs=[22,23,24,106,173], e='KFS-E07',
  durum='KISMİ', bayrak=['ILERI'], kod='Ruh Tilkisi (KM337, 4. görev), Sv1–10 (KM334_CMAX=10), 3 beceri Sv3/6/9; maliyet km334Cost 40×Sv altın.',
  var=['KM337', 'KM334_CMAX', 'km334Cost', 'km334PetDmg'], giris={'petevo': 'Mekanik hazırlanıyor'},
  eksik='Seviye tavanı 10, karakter 500. Evrim, pet ekipmanı, şekil yok. İkinci pet yok.',
  cozum='Pet tavanı aşama×yıldız (10 aşama × 10 yıldız) — KM29_MAT "Tilki Evrim Özü" (B2 düşüşü zaten var) aşama geçişini besler.',
  kabul='Sv10 → evrim düğmesi; Evrim Özü yeterli → aşama +1, beceri gücü artar; özü yetersiz → hiçbir şey düşmez.', asama='A3')
sistem(id='S15', ad='Binek: kazanım, sürüş, seviye, ekipman, evrim', refs=[48,50,51,52,105,188], e='KFS-E08',
  durum='KISMİ', bayrak=['ILERI'], kod='Ay Işığı Geyiği (8. görev), sürüş hız çarpanı (km334MountMul), Sv1–10.',
  var=['km334MountMul', 'KM3169_RIDE_ART'], giris={'mountevo': 'Mekanik hazırlanıyor'},
  eksik='Tavan 10; binek ekipmanı ve evrim yok. "Geyik Evrim Özü" (B2 düşüşü) yalnız binek seviye yükseltmesinde ruh tozunun yerine 1 adet harcanır (km334CanUp/km334PetUp); binek Sv10 olunca malzemenin kullanım yeri biter → İLERİ+EKONOMİ.',
  cozum='Binek evrimi: Geyik Evrim Özü tüketen aşama sistemi (S14 ile aynı motor); 10. seviye sonrası özün yeni tüketicisi.',
  kabul='Binek Sv10 iken mount_evo > 0 → evrim aşaması mümkün ve mat29.mount_evo doğru azalır; Sv<10 iken mevcut toz ikamesi değişmez.', asama='A3')
sistem(id='S16', ad='Kanat: kazanım, yükseltme, gizle, şekil, beceri, boss şekilleri', refs=[72,78,151,196,197,198,209], e='KFS-E09',
  durum='KISMİ', bayrak=['ILERI'], kod='3 kanat (KM3134_W) Sv5/10/18 + 10. görev, tavan 10 (KM3134_MAX), gizle, şekil (km3157 yalnız görünüm). Kanat Özü B2 düşüşü.',
  var=['KM3134_W', 'KM3134_MAX', 'KM207_WING_MISSION'],
  eksik='Tavan 10; kanat becerisi yok; boss düşüşlü kanat şekli koleksiyonu yok; Kanat Özü tüketicisi yalnız yükseltme mi doğrulanmalı.',
  cozum='Kanat aşaması (her 10 seviye bir aşama, aşama Kanat Özü ister) + boss B1 bölge 4–7 nadir kanat şekli (0/1 etkinleştirme, kalıcı bonus).',
  kabul='Şekil eşyası 0/1 → etkinleştir → bonus 1 kez; aynı şekil ikinci kez düşerse yığılmaz, Kanat Özü\'ne dönüşür.', asama='A3')
sistem(id='S17', ad='Şekil koleksiyonları (büyü, kadim asker, savaşçı özü)', refs=[210,211,212], e='KFS-E10',
  durum='YOK', kod='Plan girişi "Savaş ruhları" (warspirit).', giris={'warspirit': 'Mekanik hazırlanıyor'},
  eksik='Koleksiyon, aktivasyon eşyası, döngü/kademe.', cozum='S16 şekil motorunu 3 yeni katalogla genişlet; her öğe boss/kule kaynaklı.',
  kabul='Her katalogda öğe aç → bonus; dönüş kilidi (S18) açılmadan ileri kademe kapalı.', asama='A5')
sistem(id='S18', ad='Birinci dönüş / sınıf ilerlemesi ve sınıf değiştirme', refs=[172,207], e='KFS-E11,E12',
  durum='KISMİ', kod='Terfiler stat verir (KM3135_RANKS); sınıf adı kademeyle değişir (KM3135_NAMES 3 kademe). Sınıf değiştirme yok.',
  var=['KM3135_NAMES', 'KM3135_RANKS'], giris={'class2': 'Mekanik hazırlanıyor', 'transform': 'Mekanik hazırlanıyor'},
  eksik='Dönüşte yeni beceri/avatar/ekipman kademesi açılımı yok; sınıf değiştirme (atomik, ekipman dönüşümü) yok.',
  cozum='Dönüş = terfi 3 (Sv60) ve 6 (Sv200): yeni beceri + görünüm; sınıf değiştirme yalnız sunucu onaylı atomik işlem (A6).',
  kabul='Dönüş sonrası yeni beceri listede; sınıf değişiminde kuşanılmış ekipman dönüşür, çanta değişmez, işlem yarıda kalırsa geri alınır.', asama='A5')

# ---------- D. Beceri ve karakter gelişimi ----------
sistem(id='S19', ad='Aktif beceriler, otomatik sıra, yetenek ağacı', refs=[11], e='',
  durum='KISMİ', bayrak=['ILERI'], kod='4 beceri (KM333_DEFS), seviye tavanı 10 (KM333_MAX), otomatik sıra 3 yuva; yetenek ağacı puanı Sv/5, en çok 45 (km3135Earn).',
  var=['KM333_DEFS', 'KM333_MAX', 'KM3135_TAL', 'km3135QuickTal'], giris={'talent': 'Mekanik hazırlanıyor'},
  eksik='Beceri tavanı 10 ve yetenek puanı 45 → Sv225 sonrası yeni puan yok; Sv8 sonrası yeni aktif beceri yok.',
  cozum='Beceri tavanını terfi kademesine bağla (kademe×10); dönüşlerde 2 yeni beceri; yetenek puanı tavanı 100 (Sv500).',
  kabul='Sv225→230: yeni puan gelir; beceri tavanı terfi sonrası artar; mevcut kayıttaki beceri seviyeleri korunur.', asama='A5')
sistem(id='S20', ad='Pasif beceri kitapları (kule/seviye şartlı)', refs=[77], e='', bayrak=['ILERI'],
  durum='KISMİ', kod='KM194_BOOKS 12 kitap, Sv50+ ve kule katı şartı.', var=['KM194_BOOKS'],
  eksik='—', cozum='—', kabul='Mevcut pasif testleri.', asama='—')
sistem(id='S21', ad='Disiplin hedefleri (savunma eşiği) ve meydan okuma kitabı', refs=[31,75,76], e='',
  durum='TAM', kod='KM3166_TRIALS 8 disiplin, Sv20→500, savunma 35→1000.', var=['KM3166_TRIALS'],
  eksik='—', cozum='—', kabul='Mevcut disiplin testleri.', asama='—')

# ---------- E. Ekipman gelişimi ----------
sistem(id='S22', ad='Demirci / güçlendirme (yuva bazlı)', refs=[30,74], e='',
  durum='TAM', bayrak=['EKONOMI'], kod='km335Cost: 20×(Sv+1)×kademe altın, 1+Sv toz; tavan min(100, 5×kademe) (km3163Cap); yuvaya işlenir.',
  var=['km335Cost', 'km3163Cap'],
  eksik='EKONOMİ: Sv500 (kademe 24) 10 yuva +100 = 24,24 milyon altın; günlük sabit altın kaynakları ≈9 bin (ekonomi_500.json).',
  cozum='Maliyet eğrisini kademe yerine yuva seviyesine bağla veya yüksek kademe için ayrı taş (Geliştirme Taşı — B2 zaten düşürüyor) iste; altın kısmını tavanla.',
  kabul='ekonomi_500.py: Sv500 tam güçlendirme / günlük kaynak ≤ 365 gün; düşük seviye maliyetleri değişmez.', asama='A2')
sistem(id='S23', ad='Mücevher (elmas) işleme', refs=[60,107,133,183], e='KFS-E02',
  durum='KISMİ', kod='3 tür (KM3133_TYPES), 12 seviye (KM3133_MAX), Sv4; yuva başına 1 mücevher.',
  var=['KM3133_TYPES', 'KM3133_MAX'],
  eksik='Yuva başına çok mücevher, kademe şartlı ek yuva yok (VIP yuvası kopyalanmaz).',
  cozum='Ekipman kademesi 5/10/15 ile 2./3./4. mücevher yuvası; aynı tür aynı yuvada bir kez.',
  kabul='Kademe 4 eşyada 2. yuva kilitli, kademe 5\'te açık; eşya değişince mücevher çantaya döner.', asama='A2')
sistem(id='S24', ad='Ekipman füzyonu, yıldız/renk, özel geçiş taşları', refs=[135,136,137,138,174,175,186], e='KFS-E03',
  durum='KISMİ', kod='km3162Recipe; KM3164_STARS 1–5★ (Altın, Kızıl, Pembe, Prizmatik); tarif 3/5 girdi, başarı %100 (deterministik).',
  var=['km3162Recipe', 'KM3164_STARS'],
  eksik='Özel taşla sınıf geçişi (ör. 3★ kızıl → kutsal) ve parça→eşya füzyonu (5 parça) yok.',
  cozum='"Parça füzyonu" (aynı yuva 5 parça → eşya) B1 bölge 5–7 ganimetiyle; olasılık yok, sabit tarif.',
  kabul='5 parça → 1 eşya; 4 parça → düğme kapalı; işlem atomik.', asama='A2')
sistem(id='S25', ad='Setler ve set taşı', refs=[165], e='KFS-E06',
  durum='KISMİ', kod='Demirci › Setler sekmesi (mevcut set bonusu).', var=['⛨ Setler'],
  eksik='Seçmeli set taşı kutusu yok.', cozum='Seçmeli kutu: açmadan önce yuva seçimi; kaynak onur/başarı (S48).',
  kabul='Kutu aç → seçilen yuvaya taş; iptal → kutu kaybolmaz.', asama='A5')
sistem(id='S26', ad='Kader taşları: yuva, yükselt, erit, füzyon, çıkar', refs=[63,64,65,92,93,94,95,190], e='KFS-E14',
  durum='KISMİ', kod='KM3146_STONES 6 taş (biri çift nitelikli), 3 yuva (kule 1/3/5 kat), km3146Price, km3158 erit/üret defteri.',
  var=['KM3146_STONES', 'km3146Slots', 'km3158Ledger'],
  eksik='Yuva sayısı 3 (kule 500 kata kadar artmıyor) → İLERİ; çok nitelikli füzyon tarifi yok.',
  cozum='Yuva: kat 5/50/100/200/300/400/500 ile 3→8; iki taş + özel taş → çift nitelik füzyonu.',
  kabul='Kat 50 zaferi → 4. yuva; füzyon girdileri düşer, çıktı tek.', asama='A5', bayrak=['ILERI'])

# ---------- F. Kule, boss, zindan ----------
sistem(id='S27', ad='Mühür Kulesi (500 kat), ilk zafer, kader açılımı', refs=[55,56,57,58,59,68], e='',
  durum='TAM', kod='KM3105_TOWER 500 kat, her 5. kat büyük boss, ödül km3107Loot (kat formülü).',
  var=['KM3105_TOWER', 'km3105Next'],
  eksik='Kule sıralaması (S59).', cozum='—', kabul='qa/11-Kule-500-Peri.', asama='—')
sistem(id='S28', ad='İlahi silah, gizli silah, enstrüman, kadim silah koleksiyonu', refs=[79,87,109,119], e='EK05',
  durum='KISMİ', kod='İlahi Mühür (28. görev). Gizli silah, enstrüman ve 4 parçalı koleksiyon yok.',
  var=['İlahi Mühür'], giris={'hiddenweapon': 'Mekanik hazırlanıyor', 'instrument': 'Mekanik hazırlanıyor'},
  eksik='4 parçalı ana-görev koleksiyonu (ref 087/119) ve gizli silah.',
  cozum='Kadim silah koleksiyonu: 4 parça, her biri bölge zinciri sonu (S06) ödülü; set bonusu.',
  kabul='3/4 parça → kısmi bonus yok, 4/4 → bonus; parça ikinci kez verilmez.', asama='A5')
sistem(id='S29', ad='Meridyen (boss kaynaklı nitelik düğümleri)', refs=[], e='WEB-157',
  durum='KISMİ', bayrak=['ILERI'], kod='KM3149_NODES 6 düğüm, kaynak elit+dünya boss zaferi.', var=['KM3149_NODES'],
  eksik='6 düğüm Sv500 için kısa.', cozum='Düğüm halkaları (her halka 6 düğüm, Sv100 başına 1 halka).',
  kabul='Halka 2 Sv100 öncesi kilitli.', asama='A5')
sistem(id='S30', ad='Ruh donanımı', refs=[], e='WEB-156/161',
  durum='KISMİ', kod='KM3151_ITEMS 4 parça, 34. görev.', var=['KM3151_ITEMS'], giris={'spirit': 'Kilitli'},
  eksik='4 parça, tavan KM3151_CAP=5.', cozum='Bölge bossu başına parça seti.', kabul='—', asama='A5', bayrak=['ILERI'])
sistem(id='S31', ad='İç zırh katmanı (ayrı ekipman, sandık, soğuk dövme)', refs=[166,167,168,169,170,187], e='KFS-E13',
  durum='YOK', kod='Yalnız KM3166_PLAN satırı "İç zırh Sv75+".', var=['KM3166_PLAN'], yok=['innerArmor', 'İç zırh yuvası'],
  eksik='Tüm katman.', cozum='Sv75+: 6 iç zırh yuvası, kaynak Demir Mahzen (B1 gearvault) ganimeti; soğuk dövme yalnız iç zırh malzemesi tüketir.',
  kabul='İç zırh malzemesi normal ekipmana harcanamaz; katman kaydı eski kayıtta boş başlar.', asama='A5')
sistem(id='S32', ad='Canavar (pet) ekipmanı ve yüksek kutu', refs=[185,189], e='KFS-E07, EK02',
  durum='YOK', kod='Yok (petevo plan).', giris={'beast': 'Mekanik hazırlanıyor'},
  eksik='Pet ekipmanı 5 yuva, parçalama.', cozum='S14 evrimiyle birlikte; pet ekipmanı insan ekipmanından ayrı envanter.',
  kabul='Pet eşyası insan yuvasına takılamaz.', asama='A5')
sistem(id='S33', ad='Dönüşüm ve dönüşüm setleri', refs=[], e='WEB-163, EK04',
  durum='YOK', kod='Plan girişi transform.', giris={'transform': 'Mekanik hazırlanıyor'},
  eksik='Tümü.', cozum='Sv300+ (KM3166_PLAN satırı) — S18 dönüşünden sonra.', kabul='—', asama='A5')
sistem(id='S34', ad='Peri (500 sonrası 100 seviye)', refs=[], e='001',
  durum='KISMİ', bayrak=['ILERI'], kod='KM3165 Peri 1–100, km3165Need; sunucu km_peri_ascend.', var=['km3165Need', 'km3165San'],
  eksik='Peri donanımı/bossları/teknikleri yalnız plan (KM3166_PLAN perigear/periboss/periskill/perifinal).',
  cozum='Bölge 7 (Peri Diyarı, KM27_REG) boss ailesi + peri donanım kademesi.', kabul='Peri 1 öncesi bölge 7 kilitli (km27RegLocked).', asama='A5')
sistem(id='S35', ad='Hikâye zindanı (dalga + boss, süreli)', refs=[29,101], e='',
  durum='EKSİK', kod='Ayrı hikâye zindanı yok; hikâye bossları açık dünyada (KM326_CREATURES story:true).',
  var=['KM326_CREATURES'], giris={'storydungeon': 'Mekanik hazırlanıyor'},
  eksik='Süreli dalga zindanı ve çıkış/ödül ekranı.', cozum='Mevcut km388 zindan motoru ile bölge zinciri sonu "hikâye mahzeni" (tek giriş, ilk zafer ödülü).',
  kabul='Görev zafer olmadan tamamlanmaz; çıkışta görev sayacı korunur.', asama='A4')
sistem(id='S36', ad='XP zindanı (deneme alanı), bilet, ilham', refs=[122,123,124,125,129,130,160], e='KFS-E16,E17',
  durum='KISMİ', kod='KM3132_XPD, 4 zorluk (KM3132_DIFF), günde 2 hak, Sınav Mührü (KM1103: 10 kırık → bilet).',
  var=['KM3132_XPD', 'KM3132_DIFF', 'KM1103'], yok=['İlham'],
  eksik='Savaş içi ilham (altınla hasar artışı) yok.', cozum='İlham: yalnız altınla, koşu başına en çok 10 kez, +%10 hasar; sunucu doğrulamalı (km_run).',
  kabul='İlham 11. kez reddedilir; altın yetersizse düşmez; yenilgide iade yok, kayıtta tek.', asama='A4')
sistem(id='S37', ad='Kaynak zindanları ve zorluk kademeleri', refs=[191,192], e='KFS-E16',
  durum='KISMİ', kod='Hazine Mahzeni (KM1101_RES, Sv25, 2/gün, altın 150+8×Sv), Demir Mahzen (KM3167_GEAR).',
  var=['KM1101_RES', 'KM3167_GEAR'],
  eksik='Kaynak zindanlarında zorluk seçimi yok (yalnız XP içeriğinde var; zorluk XP çarpanı ×1–1,8 ve yalnız bir kerelik ilk zafer altın/toz verir, tekrar ödülü değişmez); pet malzemesi zindanı yok; Demir Mahzen kademesi Sv100\'de sabitleniyor (km3107Loot) → İLERİ.',
  cozum='KM3132_DIFF zorluklarını kaynak zindanlarına da uygula; Demir Mahzen kademe sınırını kaldır.',
  kabul='Sv300 oyuncu Demir Mahzen\'den kademe>9 eşya alır; zorluk Sv şartı uygulanır.', asama='A4', bayrak=['ILERI'])
sistem(id='S38', ad='Takım zindanları (2 kişilik, ortalama seviye)', refs=[100,193,194,195], e='KFS-E21,E22',
  durum='SUNUCU', kod='İstemci "Sunucu gerekli".', giris={'coopdungeon': 'Sunucu gerekli', 'team': 'Sunucu gerekli'},
  eksik='Oda, davet, giriş/ödül hakkı ayrımı.', cozum='A6: km_run genişletmesi (çok oyunculu oda).',
  kabul='Giriş hakkı ve ödül hakkı ayrı sayaç; kopan oyuncu ödülü bir kez alır.', asama='A6')
sistem(id='S39', ad='Dünya/elit boss katmanları, yeniden doğma, ganimet günlüğü', refs=[82,143,144,145,146,147,148,149,150,199,201,202,206], e='KFS-E18,E20',
  durum='KISMİ', kod='Yerel: Kül Lordu (elit), Kadim Kolos (dünya, 1800 sn doğma); V27 B1/B2 bölge 1–7 aileleri (KM27_DEFS), ganimet günlüğü 30 kayıt (km27Log). Sunucu: km_boss_* tabloları.',
  var=['KM27_DEFS', 'km27Log', 'KM3104_WORLD', 'KM3102_ELITE'], giris={'worldboss': 'Sunucu gerekli'},
  eksik='Bölge 3–7 için 19 boss ailesi eksik (qa/V29-Denetimler); ortak dünya bossu istemciye bağlı değil.',
  cozum='BOSS-E08 planındaki 19 aile; ortak boss A6.', kabul='Her bölgede ≥3 aile; hak bitince hasar 0 (sunucu testi boss.test.js).', asama='A4')
sistem(id='S40', ad='Kişisel boss ve bilet', refs=[157,203,204,205], e='KFS-E19', bayrak=['ILERI'],
  durum='KISMİ', kod='B3 (KM27_DEFS z=3), KM3103_DAILY_TICKETS, 2 bilet giriş (qa/P4).', var=['KM3103_DAILY_TICKETS'],
  eksik='—', cozum='—', kabul='qa/P4-Kisisel-Boss-Bileti, V27.', asama='—')
sistem(id='S41', ad='Arena (rakip listesi, günlük hak, sıra ödülü)', refs=[116,117,139,140,141,216], e='KFS-E31',
  durum='EKSİK', kod='XP Arena PvE (KM3132_XPA, günde 3). Solo Arena plan; PvP sunucu.',
  var=['KM3132_XPA'], giris={'soloarena': 'Mekanik hazırlanıyor', 'arena': 'Sunucu gerekli'},
  eksik='Rakip kartı, sıra değişimi, günlük ödül kapanışı.', cozum='Solo Arena: bot rakipler AÇIKÇA etiketli, yerel sıra; gerçek PvP A6.',
  kabul='Bot rakip "Eğitim rakibi" etiketli; hak 10→9 bir kez düşer.', asama='A6')
sistem(id='S42', ad='Takım turnuvası, kamp savaşı, çapraz sunucu, diriltme hapı', refs=[153,171,178,217,218,219], e='KFS-E32',
  durum='SUNUCU', kod='Yok.', giris={'crosswar': 'Sunucu gerekli', 'crossdungeon': 'Sunucu gerekli'},
  eksik='Tümü.', cozum='A6 sonrası; kaynak gün çelişkisi (217 vs 218) kopyalanmaz.', kabul='—', asama='A6')

# ---------- G. Günlük, ödül, ekonomi ----------
sistem(id='S43', ad='Günlük görevler, aktiflik puanı, günlük ödül görevi', refs=[96,97,98,220,221,222], e='KFS-E28',
  durum='KISMİ', bayrak=['EKONOMI'], kod='KM3131_TASKS 3 görev/100 puan, haftalık 700; günlük av emirleri KM122 (3 emir).',
  var=['KM3131_TASKS', 'KM3131_REWARDS', 'KM122'],
  eksik='Ödül altını sabit (30–100) → Sv100+ için anlamsız; 20 turluk günlük görev yok (#14); etkinlik türü 3.',
  cozum='Günlük ödüller km29Scale ile seviyeye ölçeklensin; aktiflik kaynakları XP/kaynak zindanı, boss, kule eklensin.',
  kabul='ekonomi_500.json: günlük ödül/Sv seviye maliyeti oranı Sv1 ve Sv500\'de aynı bantta.', asama='A1')
sistem(id='S44', ad='Akın (temizlenmiş içerik hızlı tamamlama)', refs=[99,163], e='KFS-E28',
  durum='KISMİ', kod='KM206 sweep: Hazine/Demir Mahzen, yalnız ilk zafer sonrası.', var=['km206Sweep'],
  eksik='XP zindanı ve kişisel boss için akın yok.', cozum='Akın ödülü = son zaferin %80\'i; hak düşer.', kabul='qa/P1-Akin-Hizli-Tamamlama.', asama='A1')
sistem(id='S45', ad='Etkinlik takvimi (saat×gün)', refs=[127,220,221,222], e='KFS-E29',
  durum='KISMİ', kod='G01 takvim: haftalık giriş takvimi + Türkiye saati (km205Clock).', var=['km205Clock'],
  eksik='Saatli etkinlik yok (çevrim içi etkinlikler sunucu).', cozum='Yerel saatli etkinlik (ör. 2 saatlik Hazine saati) sunucu saatiyle.', kabul='qa/G01-Etkinlik-Takvimi.', asama='A1')
sistem(id='S46', ad='Giriş ödülleri: 7 gün, aylık, toplam giriş', refs=[32,42,66], e='',
  durum='KISMİ', kod='Günlük giriş ödülü + haftalık 3/5 giriş (KM3131_REWARDS).', var=['KM3131_REWARDS'], yok=['Aylık giriş'],
  eksik='Yeni oyuncu 7 günü ve ay içi 2/7/14/21/28 eşikleri yok.', cozum='Aylık giriş defteri (gün sayısı, eşik ödülleri, kaçırılan gün geri alınmaz).',
  kabul='Saat geri alınınca gün sayısı artmaz (km3131Blocked).', asama='A1')
sistem(id='S47', ad='Seviye ödülleri', refs=[43,44,80], e='',
  durum='KISMİ', bayrak=['ILERI', 'EKONOMI'], kod='KM335_LVREW yalnız Sv5/10/15.', var=['KM335_LVREW'],
  eksik='Sv15–500 arası seviye ödülü yok.', cozum='Her 25 seviyede ödül (kademe ekipmanı + malzeme), Peri her 10 seviye.',
  kabul='Sv25 ödülü tek; eski kayıtta geçilmiş seviyeler ödül merkezinde "hazır".', asama='A1')
sistem(id='S48', ad='Başarılar (kategori puanı, eşik ödülü)', refs=[40,41,120], e='',
  durum='YOK', kod='Yalnız plan (KM3166_PLAN achievements).', yok=['Başarı puanı'],
  eksik='Tümü.', cozum='Kategoriler: gelişim, yoldaş, günlük, mücadele; puan gerçek kayıtlardan (bossLife, tower, forge).', kabul='Puan kayıt değerlerinden yeniden hesaplanınca aynı.', asama='A5')
sistem(id='S49', ad='Ödül merkezi', refs=[], e='G04', durum='TAM', kod='event131 hazır/alındı/süresi geçti, Hepsini al.', var=['KM3131_REWARDS'],
  eksik='—', cozum='—', kabul='qa/G04-Odul-Merkezi.', asama='—')
sistem(id='S50', ad='Mağazalar (günlük sınırlı, altın, onur, etkinlik, haftalık)', refs=[33,34,35,36,37,38,118], e='KFS-E26',
  durum='YOK', kod='"Dükkan" plan girişi; mağaza yok.', giris={'shop': 'Mekanik hazırlanıyor'}, yok=['Satın Al'],
  eksik='Katalog, günlük/haftalık/kalıcı kota, ayrı para birimi.', cozum='Ücretsiz para birimleriyle (altın, ruh tozu, sonra onur) mağaza; ürünler yalnız mevcut gerçek eşyalar; ödeme yok (T06).',
  kabul='Kota dolunca satın alma reddi; çanta doluysa altın düşmez; aynı istek iki kez işlenmez.', asama='A2')
sistem(id='S51', ad='Para birimleri ve ayrı defterler', refs=[177], e='KFS-E25',
  durum='KISMİ', kod='Altın, ruh tozu, Sınav Mührü, Uçan Ayakkabı, B2 malzemeleri (KM29_MAT).', var=['KM29_MAT', 'km213WalletPlan'], yok=['Onur jetonu', 'bağlı altın'],
  eksik='Onur/etkinlik puanı yok (mağaza ve arena gelince).', cozum='S50/S41 ile birlikte.', kabul='Her para birimi ayrı defter satırı.', asama='A2')
sistem(id='S52', ad='Sandıklar / kutular (seçmeli, rastgele)', refs=[184], e='KFS-E27',
  durum='YOK', kod='Yok.', yok=['Sandığı aç'],
  eksik='Tümü.', cozum='Önce seçmeli kutu (olasılıksız); rastgele kutu oran tablosu görünür olmadan eklenmez.', kabul='Açılış tek teslim.', asama='A2')
sistem(id='S53', ad='EXP iksiri ve dünya seviyesi bonusu', refs=[126,156,158], e='KFS-E24',
  durum='YOK', kod='Yok.', yok=['İksir', 'iksiri'],
  eksik='Süreli XP çarpanı, en yüksek çarpan önceliği, düşük iksirin dondurulması.', cozum='İksir eşyası (×1,5 / ×2, 1 saat), sadece en yüksek etkin, diğeri donar; çevrim dışı eğitimde geçerli; kaynak günlük/etkinlik. Dünya seviyesi bonusu yalnız sunucu (A6).',
  kabul='İki iksir: yüksek olan işler, düşüğün süresi azalmaz; saat ileri alınınca süre ekstra azalmaz.', asama='A1')
sistem(id='S54', ad='Çevrim dışı eğitim', refs=[156], e='KFS-E23',
  durum='TAM', kod='KM121: Sv10, en çok 1200 dk (20 saat), 5 dk eşiği, XP km121Rate.', var=['KM121', 'km121Rate', 'km121Claim'],
  eksik='Süre kartı yok (ekonomi kararı).', cozum='—', kabul='qa/12.1-Cevrimdisi-Egitim.', asama='—')
sistem(id='S55', ad='Uçan ayakkabı (görev hedefine ışınlanma)', refs=[161], e='KFS-E15',
  durum='TAM', kod='KM1010, en çok 99.', var=['KM1010', 'km1010Why'], eksik='—', cozum='—', kabul='qa/10.1-Ucan-Ayakkabi.', asama='—')
sistem(id='S56', ad='Kaynak kurtarma (kaçırılan günlük)', refs=[128], e='KFS-E28',
  durum='YOK', kod='Yok ("kurtar" yalnız kayıt kurtarma bağlamında).', yok=['Kaynak Kurtar'],
  eksik='Dünkü kullanılmayan hak defteri.', cozum='Gün kapanışında kullanılmayan hak km3131 defterine yazılır; altınla %50 kurtarma, yalnız dün.',
  kabul='Gerçek defter yoksa kurtarma 0.', asama='A1')
sistem(id='S57', ad='Hazine avı, anahtar, puan takası', refs=[121,179,184,213,214,215], e='KFS-E30',
  durum='YOK', kod='Yok.', yok=['Hazine Avı'],
  eksik='Tümü.', cozum='Onaysız şans/ödeme yok: yalnız oyun içi anahtar + sabit puan takası (oran yok). Karar O-listesine.', kabul='—', asama='KARAR')
sistem(id='S58', ad='Sınırlı/festival etkinlikleri, üretim (takas tarifi)', refs=[81,85,86], e='EK01',
  durum='YOK', kod='Yok.', yok=['Festival', 'Sınırlı Etkinlik'], eksik='Dönemsel etkinlik motoru.', cozum='Haftalık dönem + puan eşiği (km3131 motoru).', kabul='—', asama='A5')
sistem(id='S59', ad='Sıralamalar', refs=[69,102,103,104,107,108,113], e='',
  durum='SUNUCU', kod='Sunucu: seviye sıralaması ve sezon ödülü (km_rank_level, km_rank_claim_reward). İstemci "Sunucu gerekli".',
  giris={'rank': 'Sunucu gerekli'},
  eksik='İstemci bağlantısı; güç/kule/pet/binek kategorileri.', cozum='A6: aynı km_rank motoruna kule katı ve güç kategorisi.',
  kabul='Sunucu ranking.test.js; sahte oyuncu yok.', asama='A6')
sistem(id='S60', ad='Lonca', refs=[89,181], e='KFS-E34', durum='SUNUCU', kod='Yok.', giris={'guild': 'Sunucu gerekli'},
  eksik='Tümü.', cozum='A6.', kabul='—', asama='A6')
sistem(id='S61', ad='Sosyal: arkadaş, hediye/çiçek, cazibe, ilişki, casus', refs=[54,110,111,112,159,162,164,180], e='KFS-E33',
  durum='SUNUCU', kod='Yok.', giris={'friends': 'Sunucu gerekli'},
  eksik='Tümü; evlilik/çocuk kapsamı onay ister.', cozum='A6, kapsam kararı O-listesine.', kabul='—', asama='KARAR')
sistem(id='S62', ad='Takım kurma', refs=[100], e='', durum='SUNUCU', kod='Yok.', giris={'team': 'Sunucu gerekli'}, eksik='—', cozum='A6.', kabul='—', asama='A6')
sistem(id='S63', ad='Sohbet', refs=[115], e='', durum='SUNUCU', kod='Yok.', giris={'chat': 'Sunucu gerekli'}, eksik='—', cozum='A6 (denetim/engelleme ile).', kabul='—', asama='A6')
sistem(id='S64', ad='Ayarlar (ses, görüntü, dil, çevrim dışı tercih)', refs=[154], e='',
  durum='KISMİ', kod='Portre → ayarlar: grafik ayarları; "Ses motoru ve diğer diller henüz hazır değil".', var=['Ayarları aç', 'DİL VE SES'],
  eksik='Ses motoru yok.', cozum='Ses gelince gerçek aç/kapat; işlevsiz düğme eklenmez.', kabul='—', asama='A7')
sistem(id='S65', ad='Ad değiştirme', refs=[182], e='KFS-E35', durum='YOK', kod='Yok.', yok=['Ad Değiştir'],
  eksik='—', cozum='Sunucu benzersizlik kontrolü ile (A6); karakter kimliği değişmez.', kabul='—', asama='A6')
sistem(id='S66', ad='Ücretli paketler, yükleme hedefleri, VIP satışı', refs=[28,39,83,84,131], e='T06',
  durum='KAPSAM_DISI', kod='Bilinçli olarak yok; VIP yalnız sunucuda kural (km27Vip()=0 yerelde).', var=['km27Vip'],
  eksik='—', cozum='Uygulanmaz.', kabul='İstemci VIP yazamaz (V27 testi).', asama='—')
sistem(id='S67', ad='Dünya haritası, rota, bölge 5–7 içeriği', refs=[26,53], e='',
  durum='KISMİ', bayrak=['ILERI'], kod='7 bölge haritası, hedefe yürü; bölge 5–7 kilitli; açık dünyada 4 sıradan yaratık türü (KM326_CREATURES).',
  var=['KM317_WORLDS', 'KM326_CREATURES'],
  eksik='Sv50 sonrası açık dünya bölgesi ve yaratık çeşidi yok.', cozum='Bölge 5–7 açık dünya (KM27_REG aralıkları) + bölge başına 2 yaratık türü.',
  kabul='Bölge 5 Sv301+ açılır; yaratık XP\'si km29Scale.', asama='A4')
