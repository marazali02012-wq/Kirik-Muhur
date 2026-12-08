# V30a P0 — Demirci tekli gerçek maliyet göstergesi

Kaynak: `6eb3b1d475b624641769570d08fa33421771048f`, demirci kaydı onarılan aday. Aktif dal `handoff/claude-v30-20261207`.

- **RED 360/412**: Elde taş olduğunda gerçek plan 20 altın + 1 Geliştirme Taşı tutuyor, ancak üst kart 20 altın + 1 ruh tozu gösteriyordu. Kaynak yetersiz olsa da aynı toz yazıyordu. Kök neden: üst kart, gerçek `km218ForgePlan` yerine teorik `km335Cost` okuyordu. Alt çoklu özet zaten gerçek planı kullanıyordu.
- **ALT3**: Taşı kaldırmak oyun dengesini bozar. Taşı ayrı bir yaklaşık koşulla göstermek iki hesabın yeniden ayrışmasına yol açar. Kart ve düğme doğrudan aynı tekli planı okur. Eski ayrıntı bileşenindeki teorik etiket de aynı plana taşındı. Fiyat, tüketim, bonus veya kayıt kodu değişmedi.
- **GREEN 360/412**: Taş varken 20 altın + 1 Geliştirme Taşı, yokken 20 altın + 1 ruh tozu; altın veya malzeme yetersizken düğme kapalı ve kart “Kaynak yetersiz”. 412 Chromium 10’lu gerçek kayıt reddi, tekrar, iki açılış ve tek yan ödül regresyonu geçti.
- [Önce/sonra gerçek oyun](MALIYET-ONCE-SONRA.webp); [ham sonuç](MALIYET-SONUC.json); [paket SHA/CRC](MALIYET-PAKET.json). [Kung Fu Saga resmî referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) yeniden kontrol edildi. Düzen değiştirilmedi, fiyat başka oyundan alınmadı, ayrı Replica veya fiziksel cihaz koşulmadı.
- Geri dönüş: önceki demirci kayıt adayını kullan. Sırada mevcut pet/binek yükseltmesinin kalıcı kayıt testi; P0 henüz kapanmadı, ana dal ve canlı değişmedi.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1IfgR0zE9AyT4Oitbh7Im_jokYUezvE8k/view?usp=drivesdk), 53255495 bayt, ZIP SHA256 `ca623f1ff8da936e77234baf50424232a050e433fb33720e3fee9a3b1a092006` Drive ile eşit; HTML SHA256 `f5d4abbd82c7656c6c4a07ffb4479080286c51691b8b3f3a754d416cdae7de49` ve CRC `abb04154` doğrulandı.
