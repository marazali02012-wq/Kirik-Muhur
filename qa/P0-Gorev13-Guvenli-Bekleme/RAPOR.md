# P0.3 — Görev 13 güvenli bekleme (V30a test yaması)
07.12.2026 | Aşama 1 açık. [Önceki doğal zincir](../P0-Q01-Dogal-Zincir/RAPOR.md) 7 koşuda 10 ölüm: 6 Kül Geçidi bekleme, 4 Ruh Ormanı avı. Gerçek HTML'de km3130Auto kilitli kapıda hareketi tamamen durduruyor; saldırgan düşmanların yanından ayrılmıyor. Seviye şartı sağlanıp güç şartı eksik kalınca av da devam edebiliyor.

## Kaynak ve test kanıtı
GitHub'daki V30a ZIP part00/01 byte olarak bağlantı üzerinden alındı, birleştirildi ve gerçek DEFLATE açıldı. ZIP 53200065 bayt SHA256 eabc32594f27ea62fc496649d474568c8905393546678d0da6b2d9606d682466; HTML 71068864 bayt SHA256 7815ef66317328ad2419f8733a9d024656a0596effb5a584c7cda938e36f7b7d, CRC32 eddcbb4a. Hepsi BIRLESTIRME.md ile birebir.
Tek ve gerçek km3130Auto fonksiyonuna uygulanan yama, tam HTML baytlarına izole çalışma ortamında uygulanarak aday HTML SHA256 ad2413deb3f256e3ed374327f8254bf2b7f3fab5249bdc97b1f5bf94320b8b43, 71069626 bayt, CRC32 2e56b754 hesaplandı. Yeni tam ZIP bu tur üretilip kalıcı saklanmadı; yalnız aday yama/test kaydı. Python yaması tam kaynak ve aday hash'i doğrular, tek index.html ZIP üretir ve tekrar doğrular. Ana index, yayın, mevcut kayıt, düşman seviyesi, ganimet ve XP formülü değiştirilmedi.
Gerçek eski/yeni fonksiyonlar aynı 17 kontrollü senaryoda enjekte edilmiş hareket/sağlık/kapı durumu ile çalıştırıldı: önce 11/17, sonra 17/17. Tam Chromium doğal zinciri DEĞİL. Güvenli köy rotası gerçek mapRoute ve portal zincirini kullanır, ışınlama yok; düşük can %35 eşik tasarım adayı, mevcut iyileştirme önce denenir. Seviye tamam/güç eksik ve normal av bloke olduğunda eğitim durur, mevcut rota korunur. Günlük kapı davranışı değişmez.

## Açık kalanlar
- Gerçek Chromium ve fiziksel Android ile görev 13 (Sv9–11/güç300), 3 sınıf, 4 genişlik, gerçek portal rotası, av XP ve yan görev, ölüm/dirilme, ödül ve kayıt regresyonu. Önceki 38 istemci testi bu tur yeniden çalıştırılmadı.
- Düşman seviyelerinin görev sırasına göre ölçeklenmesi (Sv13 gölgeler) ayrı kök neden: av hedefi uygunluğu, gerçek hasar ve XP dengesi sonraki tur; bu yamada düşman istatistiği değişmez. Yolda saldırıya uğrama olasılığı sıfır olduğu iddia edilmez.
- Tam ZIP local clone DNS engeli; bağlantı arşiv baytlarını model çalışma ortamında okuyor ancak bu tur kalıcı yeni ZIP üretimi yok. Bu nedenle AGENTS tam sürüm kabulü sağlanmadı; P0.3 test adayı, yayınlanmadı.
- Önceki A0 hesap/sekme/gerçek sunucu açıkları devam ediyor.
