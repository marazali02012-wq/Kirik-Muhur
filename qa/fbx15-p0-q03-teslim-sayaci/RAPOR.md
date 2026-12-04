# FBX15 / P0–Q03: Yan görev tesliminde hedef ve 3/3 sayacı

Aktif dal: `kirik-muhur-3-224-superpowers-qa`. Baz commit: `f92b6df8208d12b3117cd6343c3423dc7b7371f2`. Bu raporun commit SHA'sı GitHub başlığında. Değişen oyun kaynağı: tek `index.html`, yalnız yan görev rotası bildirimi ve iki HUD metni; yama, test çalıştırıcıları ve gerçek kareler bu dizinde. Ödül/kayıt/varlık düzeni değiştirilmedi.

## Web ve görsel referans

[Oyuncunun Kung Fu Saga bölüm 5 rehberi](https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b), harita üzerinde sayacın ve ayrı NPC işinin görünür olmasını belgeliyor. [Bölüm 5 videosu](https://www.youtube.com/watch?v=QjyLL0WQmAg) açıldı, ilgili 03:20–03:45 konumlarında oynatıcı yükleniyordu; bu bölümden oyun karesi veya izleme kanıtı yok. Önceden denetlenen [bölüm 2](https://www.youtube.com/watch?v=sx9Jm2SDStg) seçili kareleri ve [kullanıcının 006/047–049/073/098 ekranlarının yazılı denetimi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/e826d1e223a3d7e11a56c2c3898cf353bf5b3cac/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md) toplama, NPC'ye yönlendirme ve ödülün ayrı haller olarak anlaşılması için referans. [Resmî mağaza](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) oyun/paket kimliğini doğrular; belirli akışı kanıtlamaz. Oyunun görsel varlıkları ya da metni kopyalanmadı.

## Kök neden, ALT3 ve regresyon

Eski tam oyunda Şifalı Yosun 3/3 olunca toplanan son noktanın ortak harita bildirimi, oyuncu 226 birim uzakta NPC'ye yürümeye başlamışken ekranda “Harita hedefine ulaşıldı” diyordu; HUD teslim için yol gösterse de 3/3 artık görünmüyordu. Sebep, görev içi rotanın manuel harita rotasıyla aynı varış bildirimini kullanması. Seçenekler: tüm varış bildirimini kaldırmak (manuel haritayı bozar), bildirim zamanını kısaltmak (çelişki kalır), veya yalnız takipteki görevin rota kimliğinde genel harita bildirimini susturmak (seçildi). Teslimde ve duraklatılmış teslimde “Teslim: Otacı Lin · 3/3” görünüyor. Manuel harita varış mesajı değişmedi.

- Gerçek çevrimdışı Chromium dokunmatik testleri: 393×852 eski kontrol ve 393×852 / 360×800 yeni oyun. Sentetik profil hazırlığında alan/başlangıç konumu ve Şifalı Yosun 2/3 ayarlandı; sonrasındaki yürüyüş, durdur, bekle, yeniden aç, devam, son yosunu toplama, teslim yolunda tekrar durdur/devam, NPC'ye varış ve ödül gerçek oyunda gerçekleşti. Hareket durdu; 2/3 ve aynı hedef yeniden açılışta korundu; 3/3'te Otacı Lin hedeflendi; +70 altın ve 1 teslim kaydı geldi ve yenilemede tek kaldı. Ödül ekranı +90 XP ve +2 ruh tozu gösterdi.
- İlk eski sürüm doğrulaması, 3/3 olur olmaz bir kare erken okuduğu için bildirimi kaçırdı; bekleyiş gerçek NPC rotasına bağlandı ve hata tekrar üretildi. Yeni sürümde aynı koşulda çelişkili mesaj yok. Ayrı dünya haritası testi Otacı Lin'e manuel varışta normal bildirimi doğruladı.
- [Gerçek önce/sonra/ödül](once-sonra-teslim.jpg): HUD yazısı okunur, toplanma bildirimi duruyor, tek ödül ekranı var. Replica imgdiff/MIT yalnız Kırık Mühür karelerinin HUD bölgesini karşılaştırdı; hareketli zemin ve farklı metin nedeniyle puan bir stil/kalite ölçüsü değildir. Pillow/HPND, Playwright/Apache-2.0, Node sözdizimi testi: 31 JS. Fiziksel Android ölçümü değil.

## Tam yedek ve açık sıra

- [Tek index.html test ZIP](https://drive.google.com/file/d/1GN4xDZLwwad2H_y-4GhrVkR99yKeUZuy/view) 52.427.611 bayt: SHA-256 `124b94cb6e4b6c9f02aa35a0cc9588354faf3e111eb111af8bd37475253eb0b0`. HTML 69.972.885 bayt: `a9613c57a06c85c624c926097a3d291ebd504e808ff280f6a05f2854b90abfe2`.
- [Ayrı sentetik 16 ana/12 yan kontrol kaydı](https://drive.google.com/file/d/1NlahBTVfvFl0LyGMY5DTqnV_14noUV5i/view): SHA-256 `be73a5b37aec2ed29ddbcccbdfb9278a2a983a38beea2189e076cf0766a92533`. Oyuncu kaydı değildir. Doğal profil yeni HTML'de 16/12 olarak yeniden açıldı. Drive geri indirme, CRC ve HTML SHA-256 doğrulandı.
- Sırada, benzer akışın av türü yan görevde doğru canlı hedefe dönmesi ve NPC'ye yalnız bir teslim yapması; fiziksel Android ayrı açık. Q03/P0 genel kabulü açık; ana dal, P1, Kule Kat 4 ve yayın değişmedi.
