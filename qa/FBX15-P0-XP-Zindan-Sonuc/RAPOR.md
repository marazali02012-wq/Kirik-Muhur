# FBX15 · P0 XP Zindanı sonucu (yalnız QA)
 
Kaynak: `kirik-muhur-3-224-superpowers-qa`, ebeveyn `c9e0ddeea5fe6e2c014fd5317d38edadb37e57e1`. Yalnız `?qa=xp-dungeon-wave-fixture` sentetik erkek Muhafız, Sv4 / 17 XP. Normal dağıtılan HTML SHA-256 `dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee` değişmedi; Android ve canlı yok.
 
**Ne değişti?** Kare 378, Dalga 3 / 134,88 sn / dört canlı ile başlayan nokta, gerçek otomatik normal saldırılarla devam ediyor. Motorun `won` çağrısı dört ölü düşmanla geliyor. Görülen olay dışında sonuç yazılmaz; ana ödül formülü `floor(4×95×0,8)=304` çalışır. XP 17→321, Sv4 (380 eşik), HP/MP ve diğer dünya değerleri korunur. Zindan galibiyeti +1 ve kullanılan günlük hak 1/2 aynı kalır. Aktif satır, yeniden oynatılamayan sonuç makbuzuna çevrilir.
 
**Kök neden / RED:** Dalga 3 deneyi, üretim kayıt yoluna düşmemek için gerçek terminal çağrısını durduruyordu; dolayısıyla kazanan koşu +0 XP ile kapanıyordu. Doğrudan normal ödül işlevi (iki ayrı yazım), önce XP sonra makbuz (yarım kayıt), ya da tek strict IndexedDB işlemi değerlendirildi. Sonuncusu seçildi: dünya ve makbuz birlikte yazılır; yazma işlemi içindeki son okuma eski dünyanın, aktif satırın, yerel aynanın ve reset niyetinin eşliğini denetler. Sekme kaybettiğinde veya native iptalde ikinci ödül yok. V1 RED: sonuç görünse de savaş için kullanılan `inert` koruması menü dönüşüne dokunmayı engelledi. V2 korumayı yalnız aktif QA savaşı sırasında uyguladı; ancak bazı gerçek RNG tohumları kazanmayı 714. karede üretti ve 720 sabiti sonucu reddetti. V3 sabit zafer karesini kaldırdı: gerçek terminal nedeni, kalan süre–kare ilişkisi ve dört düşmanın tamamlanması doğrulanır.
 
**Denetim:** [Önce/sonra gerçek Chromium ekranı](SONUC.jpg). Sağda sonuç paneli ve hak 1/2, solda gerçek Dalga 3 kontrol noktası. [Kung Fu Saga resmî Android referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) tematik referanstır, işlem güvenliği buradan çıkarılmadı. Varlık kopyalanmadı. Görsel denetim gerçek iki kareye bakılarak yapıldı; Replica otomatik diff çalıştırılmadı.
 
**Tam kaynak/arayüz:** `python patch-terminal.py wave3.html v3.html` (önceki Dalga 3 tam QA SHA-256 `59206fe764e60c678eabb049185edf87b01ca8e20d67f4a0c450ad0734405d0d`). Yeni QA HTML `14cefa266a5f826bc45959cc2b9e725bba424281e6955c5c806be5475786e335`. Tek `index.html` ZIP `Kirik_Muhur_FBX15_P0_XP_Zindan_Sonuc_V3_YALNIZ_QA.zip`: 52.483.211 bayt, CRC temiz, SHA-256 `1108cfccc0a3e12fbab409e124172d47dc3a7d92fe51ebeebf7e0f9cc909a1a3`. Tam ZIP Kırık Mühür özel Drive yedeğinde, Drive boyut/SHA ve yalnız sahip doğrulandı. Kullanıcı sürümü değildir.
 
**Açık:** Doğal zamanlı kayıt, zindan yenilgi ve süre dolumu, başka sınıflar/beceriler, oyuncu şemasına entegrasyon ve fiziksel Android. Bu QA bir Linux Chromium kanıtıdır, yayın değildir.

### Yeniden üretim
Geçici, boş tarayıcı profili ve kapalı dış ağla çalıştır. Gerçek oyuncu profilini kullanma. Bu tek denemelik QA yuvası zafer sonrası bilinçli olarak yeniden kullanılamaz. `v3.html`, `test-terminal.py` ve `test-stock.py` aynı dizinde; `KM_SEED_DIR` bu klasördeki sentetik `seed.json` ve `seed_init.py` konumunu, `CHROME` yerel Chromium ikilisini gösterir. Playwright Python gerekir. Arayüz tıklamasıyla hazırlanan sahneyi test sürücüsü 40 ms motor adımlarıyla yürütür, gerçek zamanlı oyuncu devamı değildir.

### Yerel Chromium sonuçları
`test-terminal.py`: 360 normal bitiş ve dokunarak menüye dönüş; 393 strict commit sonrası arayüz gelmeden gerçek kapanış; 360/393 gerçek IDB abort ve bir önceki Dalga 3 byte eşliği; 360/393 iki sekme yarışı, yanlış kazanan makbuzunun reddi ve kalıcı +304 tek. Altı koşuda da yeniden giriş ödülü ikinci kez yazmadı, +305 olarak değiştirilmiş makbuz kabul edilmedi ve dünya alanlarından sadece XP/galibiyet/son kayıt/bitme bayrağı değişti. [6/6 JSON](SONUCLAR.json). Bu altı koşu 720. karede sonlandı; 714. kare V2 sırasında gözlenmiş karşı örnektir, V3 matrisinin sonucu değildir.

393 px sorgusuz regresyon: Normal içerik menüsünden gerçek savaş normal +304 verdi, orijinal “Tekrar Dene” yerinde kaldı, QA makbuzu ve JS hatası yok. [Stok regresyonu](STOK.json).
