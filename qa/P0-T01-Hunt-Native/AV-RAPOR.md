# V30a P0 — Günlük Av Emri teslimi, XP ve kalıcı kayıt

Aktif dal `handoff/claude-v30-20261207`, taban `83bb5c5f79681d37eb7a849d65bd459426c62058` ve tam HTML SHA256 `4f1da4e5d300e8c95a902b2eaa444092410bd30c8b31cb3e2b52dabd1b09f375`.

- **RED 360/412:** Gerçek av emri AL düğmesiyle IndexedDB işlemi reddedildiğinde disk eski ama ekran 120 altın + 2 toz + 182 XP verdi ve emri alındı yaptı. Seviye sınırına yakın senaryoda Sv5 ve dolu can/ruh enerjisi de erken görünüyordu. Kök neden: eşzamanlı yerel yazı native kesinleşme sayılıyordu.
- **ALT3:** Bildirimi geciktirmek makbuz/XP tutarsızlığını çözmez. Tüm kayıt sistemini değiştirmek gereksiz risk. Aynı ödül/XP formülü ayrı oyun kopyasına uygulanır; gerçek native onay sonrası bakiye, teslim, seviye, XP, Peri ve oyuncu istatistikleri tek seferde yansıtılır. XP sınırı bildirimi de onayı bekler; diğer XP yollarının varsayılanı korunur.
- **GREEN 360/412:** Normal XP ve seviye atlama senaryolarında ret eski durum, bekleyen ikinci işlem kapalı, başarı tek teslim, yeniden açılışta kayıt aynı. Saat geri alma ve tekrar alım reddedildi. Can/ruh enerjisi yalnız gerçek seviye atlamasında dolduruldu. Etkinlik toplu ödül 360 regresyonu geçti.
- İlk yeniden açılış karşılaştırması doğal ruh enerjisi yenilenmesini sabit sandığı için yanlış negatif verdi; oyun kodu değiştirilmeden test düzeltildi ve dört nihai koşu geçti. Eski günlük XP bankası tavanına dayalı ek kurulum, güncel kod normal sınırı Sv500'e sabitlediği için uygulanamazdı; Peri yoluna göre ek test yapıldı.
- [Gerçek önce/sonra](AV-ONCE-SONRA.webp), [ham testler](AV-SONUC.json), [paket SHA/CRC](AV-PAKET.json). [Kung Fu Saga resmî mağaza referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) kontrol edildi; görsel tasarım değiştirilmedi. Ayrı Replica, cihaz ve canlı sunucu yok.
- Görsel not: Alınmış emrin küçük ödül satırı seviye atlanınca ileriye dönük XP tahminini (ör. 191) gösteriyor; gerçek ödenen XP 182. Mali etki yok; XP makbuzu olmayan eski kartta tahmini kaldırma ayrı iş. Geri dönüş: önceki etkinlik adayı. Main ve canlı aynı.
- 412 Peri ek testi: Sv500/Peri1 ve 47499 XP ret sonrası aynen kaldı, doğru onay Peri2/4893 XP ve tek makbuz yazdı; üç depolama katmanı eşit.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1qKVoLOd7PYIoDsdkFC-sI4JRpZq2MV2n/view?usp=drivesdk), 53256386 bayt, ZIP SHA256 `91012da16ada4ce96216d73c2cfe2ba8ed74852d1734c9450fa09ec2974534b1` Drive ile eşit; HTML SHA256 `8b401497c71ec9a196c8af9ede80213805058ad0f3478e94e370e146ee59f7bd` ve CRC `2fbeb3c2` doğrulandı.
