# Üç ayrı boss içeriği — bağlayıcı kurallar ve taslak değerler

## 1. Menü ve harita
Ana Boss menüsü → Ekipman Boss Zindanı | Gelişim Boss Zindanı | Kişisel Boss. XP Arenası, XP Zindanı, Mühür Kulesi ve kaynak zindanları mevcut ayrı içerikler olarak kalır. Ekipman ve Gelişim için ayrı bölgeler, ayrı harita/ortam, ayrı ganimet tabloları ve ayrı giriş sayaçları. Kişisel Boss ayrı tek kişilik meydan okuma listesi; aynı seviye filtreleri kullanılabilir. Bölge seviyesi, boss seviyesinden ve R eşya kademesinden bağımsız tanımlanır. Bölgeye erişim seviyesi minimum şarttır; üst seviyeye ulaştığında eski bölgeler silinmez. Üst seviye oyuncunun düşük bölgede sınırsız ödül istismarı önlenir: eski kademedeki ganimet aynen kalır, XP ve altın yeni seviyeye ölçeklenmez; VIP hakları bunu aşmaz.

| Bölge no | Seviye aralığı | Ekipman zindanı ücretsiz giriş eşiği |
|---|---|---|
| 1 | 1–50 | Herkes |
| 2 | 51–150 | VIP4+ |
| 3 | 151–200 | VIP5+ |
| 4 | 201–300 | VIP6+ |
| 5 | 301–400 | VIP7+ |
| 6 | 401–500 | VIP8+ |
| 7 | Peri 1–100 | VIP9+ |

İlk iki aralık kullanıcının 1–50 / 50–150 tarifini çakışmasız uygular (Sv50 birinci bölgede). 3 ve sonraki bölgelerin aralıkları önceki komutun taslağıdır. Her bölge ayrı özgün harita; bossların birbirine yığılmaması, güvenli giriş, boss konumu, canlı/ölü durumu, süre, takip, geri dönüş. Ekipman ve Gelişim haritaları aynı sahnenin yalnız adı değiştirilmiş hali olmaz. Grafik üretiminde mevcut özgün KayKit varlıklarından yararlan; yeni varlığı kullanıcıya gerçek ekranla göster, kopya referans sanatı yok.

## 2. Ekipman Boss Zindanı (B1)
- **Kesin:** Acemi bölgesi ücretsiz; diğerleri normal oyun altınıyla giriş. VIP4 bölge2, VIP5 bölge3, devam eden eşikler yukarıdaki gibi ücretsiz giriş. VIP şartı zindana erişim engeli değildir; VIP0 aynı eşya havuzuna ulaşır. VIP yalnız ücret muafiyeti. Seviye/önkoşul geçerlidir.
- **Kesin:** Günlük giriş veya boss kesme hakkı sınırı YOK. Yeniden doğma süresince ölü boss kesilemez. Boss avı eşya odaklı. Tek girişte farklı bosslar ve yeniden doğan bosslar avlanır. Her öldürmede tekrar altın alınmaz.
- **Önerilen oturum politikası:** Bölgeye başarılı girişte bir defa ücret, açık giriş oturumunda bağlantı koparsa aynı run/admission kimliğiyle geri dönüş ücretsiz. Bilinçli çıkışla oturum kapanır, yeni giriş yeni ücret; bakım/başlatma hatasında atomik iade. Giriş rezervasyonu için kısa zaman aşımı ve aktif oturum için ölçülmüş hareketsizlik politikası belirle. Kullanıcının 'sınırsız' kuralına aykırı zorunlu günlük süre veya kill kotası koyma.
- Ganimet: ekipman ve set parçası ana hedef; küçük temel malzeme ve altın yan ödülü. Kanat, yoldaş gelişimi vb. ikinci sistemin ağırlıklı kaynaklarıdır, başka onaylı mevcut kaynakları silme.

## 3. Gelişim Boss Zindanı (B2)
- **Kesin:** B1'den ayrı zindan. İçindeki bossların yeniden doğma süresi aynı seviyedeki B1 bosslarıyla eşit. Havuzda ekipman DA VAR: yıldızlı ekipman/set ve geliştirme taşı, kanat özü/şekli (uygun boss), pet/binek evrimi, mücevher ve ileri malzeme. Yalnız malzeme veren zindan yapma. Boss bazında farklı havuz; her boss her şeyi vermez.
- **Kesin:** Günlük 2 giriş; VIP4–5 3, VIP6–7 4. VIP8–9 5, VIP10–11 6, VIP12–13 7 kuralın doğal devamı olarak taslak; geçerli VIP maksimumu belirlenmeden üst seviyeler açılmaz. VIP0–3 2 hak. Seviye 4 altı sınırda ek hak yok. Hak tüm B2 bölgelerinde ortak; her bölgeye ayrı 2 hak vererek çoğaltma.
- Giriş hakkı bir boss öldürme hakkı değildir. Başarılı girişte 1 hak; içeride o girişin bossları sürelerine bağlı avlanır. Açık girişte yeniden bağlanınca ikinci hak tüketilmez. Ölüm/kendi isteğiyle çıkış/oturum sonu ile davranış açıkça tanımlanır. B1 ile hak veya sayaç paylaşılmaz.
- **Açık karar:** B2 için ayrı altın maliyeti ve VIP ücret muafiyeti henüz kullanıcı tarafından kesinleştirilmedi. Önceki görüşmede ayrı ücret önerildi, bu zorunlu değil. Ücretli ve ücretsiz varyantı simüle et; test adayında açık config kullan, üretim varsayımı yapma. Günlük 2 hak zaten doğal ekonomik sınırdır. Oturumun süresiz açık tutulması 2 hak dengesini anlamsızlaştırıyorsa 20–40 dk gibi süreli oturum seçeneğini ayrı öneri olarak ölç, onay almadan zorunlu süre ekleme.

## 4. Kişisel Boss (B3)
- **Kesin:** Kendi tek oyunculu instansı, başkası çalamaz/katılamaz; toplam günde 2 hak. Ekipman düşme olasılığı B1 ve B2'den belirgin yüksek. Hak tüm B3 bosslarında ortak. Günlük 00:00 TSİ yenilemesi. VIP ek hakkı kendiliğinden ekleme (referansta V7 +1 var, burada kullanıcı istemedi). Normal karakter seviyesi ve ileride Peri seviyesiyle açılan boss seçimi; görünür önerilen güç, boss modeli, garanti ödül, olası eşya/kanat/malzeme, bilet/hak ve giriş düğmesi.
- Mevcut V24 Mühür Denemesi: 3 hak, 6 günlük bilet, girişte 2 bilet+1 hak, sabit Çırak Miğferi. Bunu mevcut kayıt anahtarları korunarak 2 hak ve seviyeye uygun ganimet tablosuna geçir. 2 biletli koşul mevcut ve referansla uyumlu; kullanıcı kaldırmadığı için koru, ancak yeni 2 hakla bilet üretimini dengele. Eski kazanılmış biletleri silme. Referans 205 altınla eksik kupon karşılama özelliği: bizde ancak oyun altınıyla, ayrı config/karar olarak test et; ücretli premium kaynak yok.
- Zaferde garanti temel ödül + tek sunucu loot çekilişi; başarısızlıkta ödül yok. Yeniden giriş yeni ödül oluşturmaz. Başarısız başlatma/kopma politikası P0 kayıt kurallarını korur; hak ve bilet atomik. Kişisel instans bitince yeniden kullanılmaz, normal respawn sayaçlı B1/B2 ile karıştırma.

## 5. İlk 150 seviyeye kadar boss aileleri
Kullanıcı 8 boss, Sv50 10 dk ve Sv100 30 dk şartı verdi. Diğer seviye/süre/adlar mevcut kadrodan **denge taslağı**. B1 ve B2 aynı 8 boss ailesini seviye bazında kullanabilir (farklı zindan spawn/loot kimlikleri; toplam 8 özgün aile, kopyalanmış 16 yeni model şartı değil). B3'te uygun mevcut ailelerin kişisel varyantı. Geliştirici güncel mevcut model ve kayıtları kontrol etsin.

| ID | Özgün mevcut aday | Lv | Respawn (dk) | Bölge |
|---|---|---:|---:|---:|
| KM-B020 | Diken Kurdu | 20 | 3 | 1 |
| KM-B035 | Orman Gölgesi | 35 | 5 | 1 |
| KM-B050 | Taş Yargıcı | 50 | **10** | 1 |
| KM-B065 | Demir Nöbetçisi | 65 | 15 | 2 |
| KM-B080 | Kristal Bekçisi | 80 | 20 | 2 |
| KM-B100 | Kül Lordu | 100 | **30** | 2 |
| KM-B125 | Mühür Devi | 125 | 45 | 2 |
| KM-B150 | Kadim Kolos | 150 | 60 | 2 |

Sv1–19 normal oyun ve görev; başlangıç bossuna erişim boşluğu yaratıyorsa Sv20 ilk boss önkoşulunu ölç (8 toplamını artırmadan erken boss seviyesini yeniden seçmek adaydır). 150 sonrası özgün boss ve bölgeler; aynı modelin yalnız HP artırılmış kopyası olmasın. Boss yetenek döngüsü, can/hasar, alan saldırısı, hedef, doğal savaş süresi, ölçek, loot, seviye eşikleri ayrı. Taş Yargıcı gibi yeni görsel gerekiyorsa ayrı varlık işine bağla; mevcut model varsa yenisini tekrar çizme. Respawn süreleri B1/B2 için ortak boss kataloğundan alınır; ölüm anından başlar, haritadan çıkıp girmek sayaç sıfırlamaz. Ayrı zindan kimliklerinde ayrı spawn kaydı. Sonradan kart ile yenileme olabilir (mevcut kart mekanizmasını incele), ancak B2 hakkı/B3 hakkı veya giriş maliyetini atlatamaz; bir kart bir belirli ölü spawn, atomik.
