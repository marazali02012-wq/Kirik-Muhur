# V30a · Günlük Kule ödülü / native kayıt

Kaynak HTML SHA-256 `a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350`; QA dalı tabanı `1c0b493061a9dcf973ab269f5cc8da491228f938`. Eski 20d27be7 kanıtını bu sürüme taşımadım. Mevcut qa/P0-T01-Tower-Daily/tower_probe.py değiştirilmeden exact V30a üzerinde yeniden çalıştı (SHA-256 `c305190662cf0bdf47607ba72c79d8556863a35f41d98f866815a3a7518662cb`).

- Chromium 360×792 ve 412×906, 2/2 exit 0, 0 tarayıcı hatası. 15 kat kazanmış kontrollü profil; kule katları doğal oynanmadı. Kule paneli test tarafından açıldı, ödül gerçek UI dokunuşuyla alındı.
- İlk alımda her profilde ilgili IndexedDB yazımı bir kez iptal edildi; disk, yerel yedek ve RAM aynı kaldı, ödül alınabilir ve ekipman kaydı yoktu.
- Normal ikinci dokunuş: iki Kader Özü + tek Turuncu 2★ K5 bacaklık. 360 boş çanta: `g1` yalnız çantada bir tane. 412 dolu çanta: `g58` yalnız ödül postasında bir tane. Tek gün kaydı; aynı gün ve geçmiş gün tekrar çağrısı reddedildi.
- İçerik menüsünden dönüldü ve aynı tarayıcı profili içinde yeni sayfa açıldı: ödül düğmesi kapalı, iki öz ve aynı ödül öğesi birer adet kaldı. Açılışta farklı, önceden bekleyen başlangıç eşyaları da verildi; günlük kule ödülü bunlarla karıştırılmadı. Bu tarayıcı sürecini tamamen kapatma, fiziksel cihaz, yeni gün veya canlı testi değildir.
- Altı ekran gözle denetlendi, özel yerel kanıt ZIP 1.016.583 bayt, CRC temiz, SHA-256 `f93bc9ce984f6497818c6d34bded41f129364e4e15931de80d1bb222b9abcf83`. Drive doğrulanmadı.

Yalnız QA kaydı; oyun kodu, ana dal, canlı ve Play değişmedi.
