# P0 Q01 — Güvenli görev bekleme ve gelişim avı (YAMA ADAYI)
07.12.2026 | Aşama 1, otomatik görev ve ölüm riski | handoff/claude-v30-20261207

## Kök neden
[Önceki doğal zincir](../P0-Q01-Dogal-Zincir/RAPOR.md): 7 gerçek Chromium koşusu, toplam 10 ölüm, hepsi görev 13 kapısı; 6 Kül Geçidi bekleme, 4 Ruh Ormanı gelişim avı. O6/O7 açıkları. Gerçek V29d HTML kodu GitHub'daki iki ZIP parçasından okundu, yerel Git DNS hatasına rağmen izole JS ortamında DEFLATE açıldı. ZIP 53.199.320 bayt, HTML 71.067.125 bayt; HTML CRC32 f3d3f037 kayıt ile eşleşti. Tam SHA256 bu ortamda hesaplanmadı; yama aracı kaynak SHA256 ve CRC kontrolünü zorunlu tutar.
- km3130Auto kilitli görevde hareketi durduruyor ama güvenli alana dönmüyor.
- enemiesFor düşman seviyesini görev sırasından türetiyor; görev 13'te Gölge Sv13, karakter Sv9–11.
- Seviye şartı dolup güç şartı açık kaldığında eski gelişim avı devam edebiliyor.

## Değişiklik
- gate_patch.json (1ff0e5a): gerçek V29d iki fonksiyon bloğundan birebir ankraj; yama adayı.
- patch_gate.py (19e653a): yalnız kayıtlı V29d HTML SHA256/CRC eşleşirse uygular, kaynağı ve mevcut çıktıyı ezmez.
- Kilitli büyüme görevinde mevcut mapRoute yoluyla Fener Köyü 480,580 güvenli noktası hedeflenir; ışınlama, bedava can/XP/altın yok. Günlük kapı ve aktif mücadele davranışı değiştirilmez.
- Gelişim avında yalnız normal orman yaratıklarının görev kaynaklı ölçekleme katsayısı oyuncu seviyesiyle sınırlanır; normal saha ve hikâye bossu değiştirilmez. Av başlatma/durdurmada var olan yaratıkların canlılık oranı, kimliği, konumu ve cooldown korunur; ölü yaratık yeniden doğmaz. Yeni doğuş ve kazanım oranları gerçek oyun testi gerektirir.
- Seviye yeterli, güç eksikse veya mevcut av bütçe/saat kontrolü engelliyorsa av durur, güvenli rota kurulur.
- Kullanıcının hata düzeltme yetkisi çerçevesinde gelişim avına sınırlı seviye ayarı tasarım kararıdır; genel savaş dengesi ve XP eğrisi değiştirilmez. Ganimet miktarı/kazanım temposu gerçek oyunda ölçülmeden kabul yok.

## Kontrollü test
test_gate.js (19da40c) gerçek ZIP'ten çıkarılmış enemiesFor ve km3130Stop/Start/Auto bloklarını, çevre/yaratık değerleri ve harita işlevleri taklit edilen izole V8 ortamında çalıştırdı. Önce 8/14, sonra 14/14. Altı hata yeniden üretildi (köye dönüş, güç kilidi, bütçe, saat, seviye sınırı, av başlatma). Normal saha, ölü yaratığın korunması, görev açılması, ödül penceresi, günlük kapı, aktif zindan ve gelişim rotası regresyonları geçti. Tam tarayıcı/Node koşusu değildir; rota hedefinin yazılması, rotanın başarılı tamamlanması veya ölüm sayısının sıfır olması anlamına gelmez.

## Kabul engelleri / sonraki iş
- Gerçek V29d HTML'i yerel ortama al, SHA256 doğrula ve ayrı çıktı üret: python qa/P0-Q01-Guvenli-Gelisim/patch_gate.py <V29d/index.html> <aday/index.html>. node qa/P0-Q01-Guvenli-Gelisim/test_gate.js <aday/index.html>.
- V30a ayrı test adayı; bu yama ona hash kontrolü olmadan uygulanmaz. Birleşimden önce iki adayın fonksiyonlarını karşılaştır.
- Tam Chromium doğal zincirini 4 genişlik, 3 sınıf, 2 cinsiyet ile önce/sonra çalıştır; görev 13, yol üstü saldırı/ölüm, rota takılması, av XP/altın hızı, yan görev, manuel durdurma, portallar, ödül ve kayıt/yeniden açma. Gelişim avı dışında statların değişmediğini, hp oranı geçişinin istismar edilmediğini ölç. 21–46 görevleri açık.
- Fiziksel Android ve görsel denetim (Replica) açık. Tam yeni HTML/ZIP üretilmedi veya GitHub'a yüklenmedi. Yalnız hash-korumalı yama ve kontrollü fonksiyon testleri kaydedildi; ana oyun/index/kayıt anahtarı ve V29d/V30a paketleri değişmedi.
- P0 aşaması kapanmadı; sonraki iş bu yamanın gerçek oyun kabulü ve ölüm/dirilme/savaş devamı. Hesap kuyruğunun gerçek Auth/çoklu sekme testleri de açık.
