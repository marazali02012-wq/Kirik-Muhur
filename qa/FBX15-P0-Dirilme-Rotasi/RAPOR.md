# FBX15-P0-Dirilme-Rotası

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 4 Aralık 2026 · `kirik-muhur/fbx15-p0-savas-duraklatma` |
| Git temeli | `9e5b74953848e3c54cf08417cf398ebf52f882c8` |
| Oyun temeli | FBX15-P0-Savaş-Duraklatma · HTML `d339edae48d0b78b6859dc2bd75dbff0c175d61031c37306b33cf0cf84bfdd25` |
| Tamamlanan düzeltme | P0 / Q03 / M23. Açık dünyada dirilme sonrası önceki görevin rotası Devam Et komutuna kadar duruyor. |
| Dosyalar | [Tam oyun](../../releases/FBX15-P0-Dirilme-Rotasi/index.html), [hash kontrollü yama](patch_respawn.py), [Chromium testi](test_respawn.cjs), [paket ve hash](../../releases/FBX15-P0-Dirilme-Rotasi/BIRLESTIRME.md) |

## Kök neden ve ALT3

Ölüm açık rota ve savaş bayraklarını temizliyordu, ancak kayıtlı duraklama alanını etkinleştirmiyordu. Dirilme oyun döngüsünü tekrar açınca otomatik takip, hâlâ etkin olan görevden bayrakları yeniden kuruyordu. Oyunun göreve dokunma bildirimi ile gözlenen otomatik yürüyüş çelişiyordu.

Üç seçenek değerlendirildi. Dirilme ekranında gecikme koymak yalnız sorunu erteleyebilirdi. Sadece dirilme düğmesinde işaretlemek sekme kapanışında duraklama durumunu kaybettirebilirdi. Ölümde mevcut kayıtlı duraklatma çağrısını kullanmak, niyeti aynı noktada kayda alıyor. Bu seçenek uygulandı. Ölüm gerçekleştiği karede oyun ilerleme döngüsünün kalan adımları da kesildi. Dirilme konumu, görev ilerlemesi, can/ruh yenilenmesi ve ödül hesabının mevcut kuralları kullanıldı.

## X10, RED TEAM ve TEST

360×800 ve 393×852 dokunmatik Chromium 156.0.8078.79, Playwright Core 1.65.2. İlk görev normal açılıştan 1/3 av ilerlemesine kadar oynandı. Tek bir canlı dünya düşmanı lethal saldırıyı yeniden üretmek için menzile alındı ve hasarı kontrollü artırıldı. Ölüm ekranı, dirilme, yeniden açılış, Devam Et, ormana dönüş, kalan av ve NPC teslimi gerçek oyun düğmeleri ve doğal oyun süresiyle sınandı.

| Kontrol | Sonuç |
|---|---|
| 1 · Ölüm | 2/2 gerçek düşman vuruşu. Can 0 ve ölüm ekranı. |
| 2 · Eski otomatik rota hatası | 2/2 eski adayda dirilmeden sonraki 1,1 sn içinde karakter 480 başlangıç X koordinatından yaklaşık 651–659'a yürüdü. |
| 3 · Dirilme konumu ve can | 2/2 adayda Fener Köyü 480/580, 180/180 can. |
| 4 · Eski savaş ve hareket hedefi | 2/2 adayda seçili hedef, otomatik savaş ve rota kapalı. |
| 5 · Görev ve ilerleme | 2/2 adayda aynı görev, 1/3 ve 51 altın. |
| 6 · Kendiliğinden başlama | 2/2 adayda 1,1 sn sonunda koordinat değişmedi, düğme Devam Et. |
| 7 · Yeniden açılış | 2/2 adayda duraklama, konum ve 1/3 korundu. |
| 8 · Devam Et | 2/2 adayda köyden Ruh Ormanı'na döndü ve gerçek canlı hedefi izledi. |
| 9 · NPC teslimi | 2/2 adayda tek `mission-0` makbuzu, görev 1 ve 133 altın. |
| 10 · Regresyon / dosya | Önceki 6/6 saldırı duraklatma ve ilk kayıt/tek ödül zinciri, 31 inline JS, 437 gömülü kaynak eşitliği, yeniden üretim ve ZIP CRC geçti. |

[Eski ölçümler](once.json), [yeni ölçümler](sonra.json), [savaş regresyonu](savas-regresyonu.json). Önceki [arşiv Node/VM uyumsuzluğu](../FBX15-P0-Savas-Duraklatma/RAPOR.md) açık.

## FACT CHECK ve /GÖRSEL-DENETİM

Kung Fu Saga mağazası, savaş ve otomatik görev rehberi yeniden incelendi. Açık dünyada ölümden sonra belirli bir duraklatma davranışı güvenilir bir referans karesinde teyit edilemedi. Bu davranış için Kırık Mühür'ün oyuncuya kontrol ve görev devamı kararı esas alındı. Yeni referans grafiği kullanılmadı. [Google Play](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt), [BlueStacks rehberi](https://www.bluestacks.com/blog/game-guides/avatars-saga/avs-beginner-guide-en.html).

Gerçek önce/sonra karelerinde ölüm modalı, dirildikten sonra HUD ve görev durumu, portre/can ve tek ödül ekranı incelendi. Replica Diff 360×800 için 48,0 ve 393×852 için 50,1 ölçtü. Eski karakter yürüdüğü ve yeni karakter durduğu için kamera konumları ve görev metinleri farklı. [360×800 önce/sonra](gorsel/360-once-sonra.jpg), [393×852 önce/sonra](gorsel/393-once-sonra.jpg), [360 fark](gorsel/360-fark.json), [393 fark](gorsel/393-fark.json).

## Açık kabul

Fiziksel Android FPS/ısınma ve gerçek yaşam döngüsü açık. Ölüm regresyonu açık dünya ilk göreviyle sınırlı. İleri ana/yan görev ve gerçek Android kabulü bekliyor. XP Arena/Zindan yenilgi kapsamı aşağıda. P0/Q03 genel kabulü açık, 08.1 ve P1/ileri aşamalar kilitli.

## Ek regresyon — XP Zindanı ve XP Arena yenilgisi

360×800 ve 393×852 Chromium'da iki mevcut içerik, kontrollü Sv4 profili ve gerçek menü/giriş düğmeleriyle açıldı. Can 0'a gerçek düşman vuruşu indirdi. İki karşılaşma da YENİLGİ sonucu verdi ve XP/altın ödülü üretmedi. Tek günlük hak düşüldü. Ana dünya konumu, can, duraklama ve üç görev makbuzu dönüşte korundu. Yeni açılışta kayıt koordinatlarının mevcut tam sayı yuvarlama kuralıyla dönüş değeri doğrulandı. İlk test koşusunun ondalık koordinat bekleyen iki başarısız doğrulaması saklandı. Test düzeltmesinin ardından 2/2 geçti. Test edilen HTML ve ZIP, `b1cbdba2ff3690ed4c8d94b52d282ed6258415b7` commit'indeki dosyalardır. Boss çeşitleri ve fiziksel Android bu ek testin dışında kaldı. Yenilgi modalının arkasındaki karartılmış XP HUD son çizilen tam canı gösteriyor. Testte gerçek can 0, sonuç doğru. HUD güncellemesi ayrı görsel açık olarak kaydedildi.

[İlk koşu](pve-ilk-kosu.json), [sonuçlar](pve-sonuc.json), [test](test_instance_loss.cjs), [gerçek oyun ekranları](gorsel/pve-yenilgi-ve-donus.jpg).
