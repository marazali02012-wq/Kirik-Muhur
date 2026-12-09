# V30a P0 · Tam çanta ve ödül postası (güncel birleşik aday)

HTML SHA256 `a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350`. Chromium 360/412, çevrimdışı, gerçek posta arayüzü. 393 eski köprü hash'i [ayrı kanıt](../P0-Q02-Kopru-Posta-Odul/RAPOR.md). Seviye 9 ve teslim etmeye hazır Fener Yağı kontrollü başlangıç, yeni hesap doğal ilerleyişi değildir.

- İki profilde 42/42 çanta doluyken seviye 10 zırhı postaya bir kez gitti. Dolu iken AL kapalı ve doğrudan çağrı da reddedildi. Kapanıp açınca çanta, posta ve ödül durumu aynı.
- Depoya bir eşya taşındı. Gerçek AL dokunmasıyla native IndexedDB işleminde bilinçli tek iptal: işlem false, posta eşyası/çanta/altın, IndexedDB ve yerel önbellek değişmedi.
- İkinci gerçek dokunma ile eşya çantaya bir kez geçti; posta boş, tekrar alma reddedildi. Son açılışta çanta ve ödüller aynı. 2500→2850 toplam altın, seviye 10 makbuzu tek, sayfa hatası yok.
- İlk koşu eski test varsayımını ayırdı: seviye 9 fixture'ı daha önceki seviye 5 makbuzunu içermeyince oyun 150 altınlık eski ödülü de tamamladı; beklenen 2850 yerine 3000 oldu. Fiilen Sv9’a gelmiş oyuncuyu temsil etmek için yalnız fixture'a lv335-5 makbuzu eklendi; oyun ödülü veya beklenti gevşetilmedi.
- [Görseller](POSTA.webp), [sayısal kanıt](SONUC.json). Üstte dolu/AL kapalı, altta başarılı alım sonrası posta boş, iki genişlik. Doğal cihaz, canlı ve ana dal değişmedi. Tekrar: `CHROMIUM=/path/to/chromium python verify-mail.py EXACT.html FRESH_PROFILE OUT 360`; 412 için ayrı profil.
