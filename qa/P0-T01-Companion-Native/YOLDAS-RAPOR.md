# V30a P0 — Ruh Tilkisi ve Ay Işığı Geyiği yükseltme kaydı

Taban `b73aabc9b57a5074220b0773bb04de42b250bbe9`, önceki tek HTML SHA `f5d4abbd82c7656c6c4a07ffb4479080286c51691b8b3f3a754d416cdae7de49`. Gerçek pet/binek düğmeleri; özel test verisi.

- **RED 360/412:** IndexedDB reddedilince disk Sv1 ve 1500 altın kalırken oyun Sv2/1460 gösterip başarı ilan ediyordu. Tilki özü veya 2 ruh tozu ve stat da erkenden değişiyordu. Kök neden: `save()` sonucu yerel yazıya dayanıyordu, kalıcı işlem onayını beklemiyordu.
- **ALT3:** Sadece bildirimi bekletmek kaynak/istatistik sorununu çözmez. Genel kayıt sistemi değişimi geniş regresyon açar. Oyun onaylı planıyla geçici durumda hesap yapar; native commit sonrası seviye, cüzdan, öz ve istatistiği bir kez yansıtır. Beklerken ikinci yükseltme ve çağırma/biniş değişikliği engellenir. Fiyat, seviye kapısı, formül ve sunum değişmedi.
- **GREEN 360/412:** İki türde ret, beklerken tekrar, onay ve yeniden açılış; ham kayıt/önbellek/bellek eşit. Tilki bir özü, geyik 2 tozu doğru tüketiyor. 412 Sv10→11 Geyik: 2 özle düğme kapalı; 3 özle 800 altın + 21 toz + tam 3 öz kesiliyor. Önceki demirci maliyet regresyonu 360 geçti.
- İlk başlatmalarda önce kayıtlı Chromium yolu yoktu, sistem kısayolunun ikilisi de yoktu. Resmî Chrome for Testing Headless Shell 142.0.7444.59 ile testler baştan çalıştırıldı. Bu test fiziksel Android değildir.
- [Önce/sonra oyun ekranı](YOLDAS-ONCE-SONRA.webp); [ham sonuçlar](YOLDAS-SONUC.json); [paket SHA/CRC](YOLDAS-PAKET.json). Kung Fu Saga [resmî mağaza referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) kontrol edildi; görsel tasarım değiştirilmedi. Ayrı Replica yok.
- **Görsel kontrolde açık:** Elde Tilki Evrim Özü olduğunda pet düğmesinin küçük maliyet yazısı hâlâ teorik 2 toz gösterirken gerçek işlem 1 öz kullanıyor. Fiyatı değil yazıyı ve benzer binek durumu doğrulanacak. Görsel/işlev kabulü tamamen kapatılmadı.
- Geri dönüş: önceki doğrulanmış demirci maliyet adayını kullan, yoldaş yamasını uygulama. Main ve canlı değişmedi.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1AxZdm9bUqWPKPrY7M1jWouHJHE0n4SLL/view?usp=drivesdk), 53255918 bayt, ZIP SHA256 `b55dc463f5321549728cd4d7a36a1c3c207d8f42c52aee5d45621f3f7c74ed4e` Drive ile eşit; HTML SHA256 `d2eefb5dd5ae207431c59a383767e62cd9954280848d67040039d92d2d434cc7` ve CRC `e65042e6` doğrulandı.
