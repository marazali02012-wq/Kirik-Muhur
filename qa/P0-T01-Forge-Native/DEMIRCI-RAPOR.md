# V30a P0 — Demirci yuva yükseltmesi kalıcı kayıt onayı

Aktif dal `handoff/claude-v30-20261207`; denetim temeli `649d614089deb60ccd6216031bdbb547fec1b7da`, önceki eritme HTML SHA256 `ac3d3dc590b75f11c798a6746d6fc06e884881e9fe5c73d1cbe736aef38a6cba`.

- **Kök neden / RED:** Gerçek Demirci 1/10 yükseltme düğmeleri `save(false,null,true)` yerel yazısından hemen sonra başarı gösteriyordu. 360/412 native abort altında disk 5000 altın/100 toz/2 taş/yuva +0 kaldı ama oyun tekli 4980/100/1/+1, çoklu 3900/48/0/+10 gösterip savunmayı artırdı.
- **ALT3:** Başarı mesajını gizlemek durumu düzeltmez; bütün kayıt sistemini yenilemek gereksiz risk. Yuva kademesi, cüzdan, taş, yan hedef sayacı ve stat önceden ayrı kopyada hesaplanır; gerçek IndexedDB onayı sonrası değiştirilir. Eski fiyat, kural, donanım ve yan görev kodu aynen durur.
- **GREEN:** 360/412 × tekli/çoklu: ret hiçbir değeri düşürmedi. Native terminal bildirimi beklerken yeniden işlem reddedildi; kuşanılmamış eşya yükseltilemedi. Başarılı yeniden deneme belirtilen kaynakları bir kez düştü ve doğru statı verdi. Mevcut Ekipman Ustası ödülü +65 altın/+1 toz ilk uygun oyun açılışında tek makbuzla verildi; ikinci açılışta tekrarlanmadı. Eritme önceki regresyonu 360 tekrar başarılı.
- **İlk GREEN test notu:** Yeniden açılınca meşru Ekipman Ustası ödülünün cüzdana ekleneceği gözden kaçtı. İlk yanlış negatif `FORGE-FIXTURE-FIRST.json` kaydında; aynı oyun kodu, düzeltilen test beklentisiyle ret, başarı ve iki tekrar açılış koşuldu.
- [Önce/sonra gerçek oyun](DEMIRCI-ONCE-SONRA.webp), [ham sonuçlar](DEMIRCI-SONUC.json), [paket bilgileri](DEMIRCI-PAKET.json). [Kung Fu Saga resmî mağaza referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) bu tur kontrol edildi, tasarım değişmedi; Replica ve fiziksel Android testi yok.
- Geri dönüş: yamadan önceki eritme adayı. Sırada pet/binek ve mevcut diğer senkron ekonomi yolları, üç sekme/ani kapanma. P0 kapanmaz; ana dal/canlı aynı.
- **Yeni görsel bulgu (değiştirilmedi):** Üstteki tekli maliyet kartı “1 ruh tozu” yazarken elde taş varsa gerçek tekli plan önce 1 Geliştirme Taşı kullanır. Çoklu özet gerçek 52 toz + 2 taşı gösteriyor. Yükseltme kaydı düzeldi; mevcut tekli fiyat etiketi ayrı P0 doğruluk işi olarak işaretlendi.

[Tam tek HTML TEST ZIP](https://drive.google.com/file/d/1Tx2sa0-XuJwXd4PWxqSInxYhZk9Y-3HL/view?usp=drivesdk), 53255427 bayt, ZIP SHA256 `5a0284a3c33667270cda0cb014a8ccab98be725a993f6115afc75c9ccfde6b95` Drive ile eşit; HTML `a735682bb6d73cb1a6d98734fa62bd1f6eec4b8e78a287e329782638feb8fbe9` ve CRC `b1f1ee69` doğrulandı.
