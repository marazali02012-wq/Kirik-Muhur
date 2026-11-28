# 29.11.2026 — Replica yöntemleriyle genişletilmiş 3.224 QA
Temel: 3.224 test HTML SHA256 df9636b689333633cd4ef12d502d45a10bae1e1d571d80d420b2a3109fd87ed8. Aynı oyun kodu, yeni QA kapsamı; yeni oyun sürümü yok.
## Recon / Test
S01 giriş → karakter oluşturma → S02 dünya → S03 seviye ödülü / S04 görev ödülü → S02 dünya.
Kontrol edilen durumlar: kayıtsız inceleme, dört mobil viewport, seviye 10 kontrollü ödül üretimi, aynı ödül işlemini ikinci kez çağırma, NPC konuşması ve bölge açılması içeren kontrollü görev ödülü, gerçek DEVAM tıklaması. 17/17 eski Node testi tekrar başarılı. 8/8 ödül ekranı görünür, yatay taşma yok; 8/8 gerçek düğme tıklaması dünyaya döndürdü, sayfa hatası yok. Tekrar çağrıda altın, toz, gearSeq ve ödül kimlikleri değişmedi.
## Ölçümler
| Ekran | Seviye düğmesi alt y | Görev düğmesi alt y |
|---|---:|---:|
|320x568|423|535|
|360x800|540|651|
|393x852|567|692|
|412x915|599|725|
Önceki 3.224 görsel testi 4 genişlikte sabit 800 yükseklik ve tek ödül türü kullanıyordu. Yeni test iki tür x dört gerçek oran: sekiz ekran. Kayda göre bu testte yeni açılış ve kapanış kapsamı var. Kod iyileşmesi veya hız artışı ölçülmedi.
## Görsel inceleme / açıklar
Sekiz gerçek Chromium görüntüsü ve kısa ekran dünya görüntüsü incelendi. 320x568 dünyada görev/eğitim paneli görsel olarak büyük; kullanıcının küçük/ferah HUD şartına göre ayrı referans incelemesi gerekli. Yeni işlev hatası doğrulanmadı; sıradaki açık madde atlanmadı. KFS ile eş durum/eş çözünürlük görsel parity puanı üretilmedi.
## Araç sınırları
Replica Recon/Test çalışma yöntemi ve resmi Game Playtest yönergesi kullanıldı. Repo içindeki orijinal Replica imgdiff/parity dosyaları yerel ortamda çalıştırılamadı: GitHub raw DNS/erişim hatası. Görsel denetim Playwright screenshot ile yapıldı. Tarayıcı testi kontrollü set_content + zorlanmış kayıtsız mod; normal kayıt, doğal seviye yükselişi, gerçek Android ve tüm oyun kabulü değildir. Uygulama kodu, main ve diğer projeler değiştirilmedi.
Tekrarlama: bu dizindeki replica_playtest.py dosyasını doğrulanmış 3.224 test kaynak klasörü ile çalıştır. Scriptte çıktı klasörü parametreli ve kapanışta toplu assert eklenmiştir; bu taşınabilir kopya ayrıca çalıştırılmadı. Yerelde aynı senaryoların orijinal scripti başarılı çalıştı.
