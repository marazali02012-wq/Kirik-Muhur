# HER AŞAMADA TEST VE TESLİM — ZORUNLU

## T01–T08 ve Q/M/R/V kabulü

Mevcut kimlikleri ve testleri silme. Her görev: güncel kaynak → referans kanıtı → hatayı yeniden üret → kök neden → ALT3 (gerekiyorsa) → en küçük güvenli kod → RED TEAM/TEST → görsel denetim → yedek → commit. X10 ve FACT CHECK. Başarısız testi gizlemek için beklenti gevşetme. Eski hash'e kilitli testler için yeni tabana uyarlama ve önce/sonra kanıtı; çalıştırılmayan test açık kalır.

- [ ] K01: Mevcut V25 tam HTML/ZIP hash ve CRC, patch geri dönüşü, tüm mevcut regresyonlar. Yeni versiyonun değişen ve değişmeyen dosyalarını kontrol et.
- [ ] K02: Her mekanik normal/kilitli/üst sınır/eksik kaynak/hatalı kimlik/çift istek/kayıt reddi/rollback/yeniden giriş testleri. Gerçek sistemin kendi fonksiyonları ve UI tıklamaları; sentetik durumlar ayrı etiketlenir.
- [ ] K03: Görev zinciri, makbuz ve XP, tüm üç sınıf ve iki cinsiyet; 1→46→yeni görevler; ekipman, pet, binek, kanat, görev ve boss etkileri birlikte regresyon. Ölüp yeniden doğma, portal, otomatik dur/devam. Gerçek oynanış ve simülasyon ayrımı.
- [ ] K04: LocalStorage/IndexedDB iki kopya, kopma, tab kill, oyun kapanışı, eski sürüm ve bozuk kayıt, iki sekme ve tek yazıcı, kayıt göçü. Online hesapta server revision, atomik makbuz, yetki ve ağ testleri; gerçek iki istemci/same account testleri. Şema göçü ve geri dönüşte ilerleme silinmez.
- [ ] K05: Mobil 320×568, 360×800, 393×852, 412×915 gerçek render, menü/karakter çakışması, taşma, okunabilirlik, dokunma hedefleri (en az 44 CSS px hedef), HUD ve çiçek menüsü, dikey ekran. Replica Recon/Test/Diff ile kanıt varsa kullan; referans ekran yoksa kendi önce/sonra karşılaştır, otomatik diff yaptığını uydurma.
- [ ] K06: Görsel kalite: bulanık karakter, orantısız NPC/boss/pet, binek oturuşu, saldırı/ölüm animasyonu, harita dekor ve kontrast, ekipman erkek/kadın, özgün ikonlar. Kadro çizimi durdurma talimatı korunur; yeni varlık üretimi için onay bekler, mevcut gerekli görsel düzeltme ve performans işleri devam eder.
- [ ] K07: Fiziksel Android 10–15 dakika yoğun oynanış, kararlı 30 FPS hedefi (60 FPS uygun cihazda), kare süreleri, bellek, ısınma, dokunma, kapanış, ağ kesilmesi, yeniden giriş ve kayıt. Emülasyon fiziksel cihaz sayılmaz. Cihaz erişimi yoksa FIZIKSEL_ONAY_BEKLIYOR; engeli raporla.
- [ ] K08: Bütün içeriklerin doğal XP/altın/drop dengesi; 500+100, 500 kat, günlük/haftalık reset, ödül ve para defteri, online/offline ayrımı. Test hızlandırma sonuçlarını gerçek oyun süresi olarak sunma. Gerçek dünya saati ve motor zamanı ayrı ölç.
- [ ] K09: Güvenlik; RLS/IDOR/role, istemci hile değerleri, double spend, token, session, replay, input validation, server time, rate limit, kötü amaçlı sohbet ve gizli anahtar sızıntısı. Ücretli veya canlı sistemlerde yetkisiz değişiklik ve test yok. Üretim servisine yük testi yok; test ortamı sınırları içinde.
- [ ] K10: Her başarılı oyun sürümünde tam çalışan `index.html` (mevcut yapı gereği), tek HTML içeren tam ZIP, yama, migration/server kodu ayrı paket, QA kanıtı, açık risk, SHA-256 ve ZIP CRC. Tam ZIP 30 MB üstüyse 30 MB altı parçalar ve birleştirme talimatı; her parçanın hash'i, birleştirilmiş ZIP hash'i, açılan HTML hash'i. GitHub ve Drive yedeğini mümkünse geri indirip doğrula. Yeni ZIP oluşmadıysa açıkça bildir; doküman/test commit'ini yeni oyun sürümü sayma.
- [ ] K11: GitHub her değişiklik, commit kimliği, test çıktısı ve sonraki görev. Ana dal/canlı/Play korunur; fiziksel ve güvenlik kabulü, kullanıcı onayı ve rollback olmadan yayın yok. Test adayı oyun hazır demek değildir.

## Durum sözlüğü ve rapor

Her satır: ID, bağlı eski ID, referans, önkoşul, öncesi, değişen dosyalar, test geçti/toplam, hangi ortam, Android, hash, commit, engel, sonraki görev. BEKLIYOR / GELISTIRILIYOR / KONTROLLU_TEST_GECTI / FIZIKSEL_ONAY_BEKLIYOR / ENGELLI / TAM_KABUL. Mevcut kontrollü testleri koru, tam kabul olmayanı bitmiş gösterme. Önerilen değerleri onaylanmış değerlerden ayır. Yüzde raporu toplam kabul maddeleri ve ağırlıkla hesaplanacak; Replica parity, tek oyunculu hazırlık, online altyapı ve genel MMORPG kabulü ayrı. Tahmini önceki yüzdeleri ölçülmüş veri diye gösterme.
