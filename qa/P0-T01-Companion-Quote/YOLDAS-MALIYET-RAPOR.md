# Kırık Mühür V30a P0 — Pet/binek gerçek yükseltme maliyeti

Taban `3fe7e1019d0f329433e49e989716ee707389d4eb`, HTML SHA256 `d2eefb5dd5ae207431c59a383767e62cd9954280848d67040039d92d2d434cc7`. Yalnız mevcut oyun kaynakları. Ana dal ve canlı değişmedi.

- **RED 360/412:** Elde uygun evrim özü varken normal pet/binek düğmesi “40 altın · 2 ruh tozu” gösteriyordu; gerçek işlem 40 altın + 1 öz alıyordu. Kök neden: ekran teorik toz maliyetini okurken işlem özü ayrı koşulda seçiyordu.
- **ALT3:** Maliyet gizlemek çözüm değil; ekranda ikinci fiyat hesabı gelecekte ayrışır. `km334Cost` tek kaynak: düğme, yeterlilik kontrolü ve gerçek harcama aynı altın/toz/öz hesabını kullanıyor. 1→2 ve Sv10→11 fiyatları, kapılar, yerel/native kayıt düzeni ve seviye dengesi aynı.
- **GREEN gerçek Chromium, 360/412:** 2 tür × (öz yok, öz var, eşikte eksik öz, yeterli öz), normal ekran ve eski yoldaş paneli. Özü yoksa toz gösterilir ve varsa tür adıyla öz; 10→11'de toz ve üç öz birlikte gösterilir. Yetersiz iki özle düğme hâlâ kapalı. Ayrı 412 gerçek işlem testleri: geçersiz native kayıtta bakiyeler ve seviye sabit, tekrarda doğru ücret ve yeniden açılış; geyik Sv10→11 tam 800 altın, 21 toz, 3 öz alıyor.
- [Gerçek ekran önce/sonra](YOLDAS-MALIYET-ONCE-SONRA.webp), [ham test sonuçları](YOLDAS-MALIYET-SONUC.json), [paket SHA ve CRC](YOLDAS-MALIYET-PAKET.json). Fiziksel cihaz, gerçek sunucu ve tüm P0 kabulü açık.
- Geri dönüş: yoldaş kayıt adayını kullan; tek fiyat göstergesi yamasını uygulama. Sırada üç sekme ve ani kapanış kayıt stresi; sonrasında kalan senkron oyun işlemleri.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1ZKfiG3WJRCJiFb2cbGJ0PV7GZrbVnUhW/view?usp=drivesdk), 53255953 bayt, ZIP SHA256 `199b3615af386fc0a7e2b063e8f61c69eee0d8258be51d6c593c402e58b8a80e` Drive ile eşit; HTML SHA256 `ed2f8667c02eaa7fe00beffac17a9328b143a6ad888004451069f8a14f78a760` ve CRC `df532107` doğrulandı.
