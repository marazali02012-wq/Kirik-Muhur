# P0 Günlük Av Emri kartı
V30a P0 AvKartı TEST · `handoff/claude-v30-20261207` · taban `d284611f4ec5c23725369dd6dc80e38f71e9e44a`.

**Kök neden:** `km122Html` daha önce alınan kart için `km122Reward` çağrısını güncel seviye ile yapıyordu. Sv4'te 182 XP alınan örnekte Sv5'te 191 XP okunuyordu; kalıcı ödül doğruydu.

**Alternatifler:** geçmiş ödülü tahmin etmek yanlış; makbuz şemasını büyütmek eski kayıtları çözmez; yalnız alınmış kartta kesin durum göstermek seçildi. Yama tek fonksiyonla sınırlı. Ödül, kayıt anahtarı ve formül değişmedi. Geri dönüş önceki TEST ZIP veya yamayı uygulamadan taban HTML.

**TEST ve RED TEAM:** Chromium 142 gerçek oyun, 360 px RED (191 XP), 360/412 px GREEN (2/2). Kaydedilen Sv5, 181 kalan XP, 1120 altın, 12 ruh tozu ve makbuz aynı. Alınmamış komşu kartın 191 XP teklifi korunuyor, gerçek yeniden açılış aynı, ikinci alım kilitli. Konsol sayfa hatası yok.

**Görsel:** [Eski / yeni gerçek oyun kartları](AV-KARTI-ONCE-SONRA.webp). Yazı, düğme ve sayaç 360/412 px'de taşmıyor. [Kung Fu Saga resmî mağaza sayfası](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) gündelik gelişim döngüsü için yeniden kontrol edildi; bu kartın ödül makbuzu kamuya açık referansta doğrulanamadı. Otomatik Replica diff koşturulmadı, görüntü elle incelendi.

**Paket:** [Doğrulanmış tek HTML TEST ZIP](https://drive.google.com/file/d/1uyoEs8Dx5T2G6fGVVEamHwfAxE__oBOy/view). ZIP SHA256, boyut, tek index.html, HTML SHA256 ve CRC [paket kaydında](PAKET.json). Drive boyutu ve SHA eşleşti. Canlı, main ve fiziksel Android değiştirilmedi/test edilmedi.
