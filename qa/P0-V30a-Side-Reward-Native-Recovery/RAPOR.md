# V30a · Şifalı Yosun yerel kayıt kesintisi ve kurtarma

GitHub Actions **48485095905**, 320×568 ve 412×915 PASS. Exact oyun SHA256 a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350; local Chromium, gerçek görev düğmeleri, tek hedefli yerel hata enjeksiyonu. Canlı/Android/fiziksel cihaz değil.

- Ödül makbuzunu içeren doğal IndexedDB işlemi kesildi; ilk soğuk açılışta yerel DB okuması halen 697 altın, 267 XP, 3/3 aktif ve makbuz 0 idi. Yani tarayıcı kapanmadan diske geçtiği söylenemez.
- Başla tıklanmadan, açılış sırasında gözlenen gerçek DB commit'i 767 altın, 357 XP, tamam ve makbuz 1. Gözlem kaynağın tam hangi yedekten geldiğini kanıtlamaz.
- İki yeni Chromium açılışı sonrası iki genişlikte de 767 altın, 357 XP, tek makbuz ve Fener Yağı bağımsız. Ruh Tozu her iki genişlikte öncesine göre +2; son toplamlar yerel başlangıç farklılığından 24/25. Sıfır JS hatası.
- Artefakt 16372301515 SHA256 b8791000af0f8994aa9308a96781ba44f536f3bf310955e95bdb9745f5471bce; 16373065887 SHA256 c034b41108c5e70a18b41dc5f79ea81f00aad57a6b81ab6832b047c0c9035c59. İkisi CRC/JSON/gerçek kurtarma karesi kontrol edildi. Önceki 48477340417 QA observer hatasıydı; eski kırmızı silinmedi.
- Uygulama kodu değişmedi. Ani işletim sistemi kapatması, fiziksel cihaz veya farklı ödül türlerinin kabulü değil.
