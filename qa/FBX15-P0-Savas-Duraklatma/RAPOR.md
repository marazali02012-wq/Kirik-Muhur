# FBX15-P0-Savaş-Duraklatma

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 4 Aralık 2026 · `kirik-muhur/fbx15-p0-savas-duraklatma` |
| Git temeli | `ffb75ad329becc3f35a24747dc47985ea67b5240`, mevcut QA dalı |
| Oyun temeli | FBX15-P0-Sekme. Drive'dan alınan 52.473.600 baytlık ZIP için CRC ve SHA-256 `abeea2d136f4913df90a783f297a22457ebd2a265020b044e339d8667e741cc9`. İç HTML `42e32c9d4c6df006869456e53961c6d932020ba595928d535d77f05afc5b6f76`. |
| Tamamlanan düzeltme | P0 / M04–M10 / Q03. Görev duraklatıldığında bekleyen saldırılar ve yoldaşın otomatik hasarı duruyor. |
| Ana dosyalar | [Tam oyun](../../releases/FBX15-P0-Savas-Duraklatma/index.html), [hash kontrollü kaynak yaması](patch_combat_pause.py), [uçtan uca test](test_combat_pause.cjs), [ana liste](../../docs/ANA_DUZEN_KONTROL_LISTESI.md) |
| Kalıcı paket | [GitHub TEST sürümü, tek ZIP ve iki parça](https://github.com/marazali02012-wq/Kirik-Muhur/releases/tag/fbx15-p0-savas-duraklatma) |

## Kök neden ve ALT3

HUD veya joystick otomatik rotayı, hedefi ve yeni otomatik saldırıları durduruyordu. Önceki kareden bekleyen normal darbe, büyü mermisi ve üç gecikmeli beceri kendi sayaçları üzerinden hasar vermeye devam ediyordu. Yoldaşın saldırı döngüsü görev duraklatmasını okumuyordu. Bir mermi, duraklama sırasında hedefi öldürdü ve görev sayacını ilerletti.

1. Bütün dünya döngüsünü dondurma, joystick hareketi ve düşmanın dünya davranışını da keserdi.
2. Darbe kontrollerine sürekli manuel mod engeli koymak, yeniden başlatmada eski darbelerin geri dönme riski yaratırdı.
3. Duraklamaya girildiği anda bekleyen darbeleri iptal etme ve duraklama boyunca yoldaşın yeni otomatik saldırısını durdurma uygulandı. Daha önce isabet etmiş efektler doğal biçimde sona eriyor. Harcanmış MP ve bekleme süreleri korunuyor. Mevcut `manual156` kayıt alanı kullanılıyor.

## X10, RED TEAM ve TEST

İlk hikâye görevi gerçek karakter oluşturma ekranından açıldı. Durdur ve Devam Et dokunmatik HUD üzerinden kullanıldı. Playwright testinde darbeden hemen önce gerçek oyun simülasyonu kısa süre bekletildi. Büyü mermisinde merminin çıkmış olması beklendi. Üç beceri dalında gerekli seviye ve otomatik beceri sırası kontrollü ayarlandı. Yoldaş senaryosunda yoldaş etkinleştirildi ve bekleyen normal darbe testte izole edildi. Bunun dışındaki ilk görev teslimi doğal oyun süresiyle gerçekleşti.

| Kontrol | Eski sürüm | Yeni sürüm |
|---|---|---|
| 1 · Muhafız normal saldırı | Duraklatılan hedef 78 → 57 | 78 → 78, devamda 57 |
| 2 · Ruh Dokumacısı mermisi | 11 → 0 | 11 → 11, devamda 0 |
| 3 · Yoldaş | 78 → 72 | 78 → 78, devamda 72 |
| 4 · Dönüş becerisi | 78 → 21 | 78 → 78, devamda 57 |
| 5 · Sıçrama becerisi | 78 → 39 | 78 → 78, devamda 57 |
| 6 · Mühür patlaması | 8 → 0 | 8 → 8, devamda 0 |
| 7 · Rota, sayaç, altın ve ödül makbuzu | Hasar yolu açık | Altı koşuda 1,1 sn boyunca duraklama, konum, can, sayaç ve ödül durumu korundu |
| 8 · Kalıcı kayıt ve yeniden açılış | Bu tur yalnız adayda sınandı | localStorage ve IndexedDB eşit. Kapalı otomatik savaş, duraklama, sayaç ve altın geri geldi |
| 9 · İlk görevin teslimi ve eski sekmenin kapanışı | Bu tur yalnız adayda sınandı | Sonraki sekmede Devam Et → doğal ilk NPC teslimi → tek `mission-0` makbuzu. Eski sekme çıkınca iki kayıt kopyası aynı kaldı |
| 10 · Kaynak ve paket | 31 inline JS ayrıştırıldı | 31 inline JS ayrıştırıldı, 437 gömülü Base64 kaynağın SHA-256 listesi eşit. Yama yeniden üretimi bayt eşit, ZIP CRC başarılı |

360×800, 393×852 ve 412×915 dokunmatik Chromium 156.0.8078.79, Playwright Core 1.65.2, Node 24.22.3 ve Acorn 8.19.0 kullanıldı. Altı eski hata koşulu yeniden üretildi, altı yeni koşul ve ek kayıt/teslim denetimi geçti. [Eski ölçümler](once.json), [yeni ölçümler](sonra.json).

Depodaki dokuz arşiv Node/VM dosyası iki HTML ile çalıştırıldı. Her iki koşuda aynı 11/50 başarılı, 39/50 başarısız. Arşiv testleri artık gereken `kmHasOwn` fonksiyonunu VM bağlamına almıyor. Sonuçlar saklandı. [Eski TAP](existing-base.tap), [yeni TAP](existing-candidate.tap).

## FACT CHECK ve /GÖRSEL-DENETİM

Replica Recon kapsamı dikey dünyadaki görev takibi → otomatik av → NPC → ödül. Resmî mağaza ve BlueStacks rehberi yeniden incelendi. Rehber ve oyun karesi otomatik savaşı, görev/ödül alanını ve beceri bekleme göstergelerini destekliyor. Durdur/Devam Et davranışı için Kırık Mühür şartnamesi esas alındı. 005, 006 ve 073–075 için önceki metin denetimi kullanıldı. Orijinal 154 JPEG'in tamamı bu oturumda görüntülenmedi. [Google Play](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt), [BlueStacks rehberi](https://www.bluestacks.com/blog/game-guides/avatars-saga/avs-beginner-guide-en.html), [incelenen savaş karesi](https://cdn-www.bluestacks.com/bs-images/AvatarsSaga_Guide_BeginnersGuide_EN5.jpg), [kullanıcı ekranlarının metin denetimi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/e826d1e223a3d7e11a56c2c3898cf353bf5b3cac/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md).

Gerçek Kırık Mühür karelerinde HUD, görev düğmesinin okunabilirliği, karakter ve hedef ölçeği, hasar/efekt ve katmanlar incelendi. Aynı boyutta eski ve yeni duraklama karelerinde depodaki Replica Diff kullanıldı. Altı eşleşmenin puanı 80,5–96,3. Ölçümler animasyon, hasar ve zamanlamaya bağlı sahne farklarını da içerir. Kamera sol kenarındaki Ruh Ormanı geçit etiketi iki sürümde de kısmen kırpılıyor. Q03 listesine eklendi. Harici referans ekranı mekanik ve düzen karşılaştırması için kullanıldı. Oyuna yeni dış varlık alınmadı. [Replica araç lisansı](../../.agents/skills/REPLICA_LICENSE.txt).

- [Kılıç](gorsel/normal-once-sonra.jpg), [büyü](gorsel/mage-once-sonra.jpg), [yoldaş](gorsel/pet-once-sonra.jpg)
- [Dönüş](gorsel/spin-once-sonra.jpg), [sıçrama](gorsel/jump-once-sonra.jpg), [mühür patlaması](gorsel/nova-once-sonra.jpg)
- [Yeniden açılış ve ilk ödül](gorsel/kayit-ve-teslim.jpg), [otomatik fark çıktıları](gorsel)

## Açık kabul ve sonraki iş

Fiziksel Android, FPS/ısınma, daha ileri görevler ve 3A/P0 genel kabulü açık. 08.1, P1 ve ileri aşamalar kilitli. Sıradaki P0 adımı güncel adayda ölüm → dirilme → aynı aktif görev/rota → tek ödül regresyonu. Arşiv test düzeneğinin güncellenmesi de açık.

Arşivi doğrulamak için boyutlar ve SHA-256 değerleri [paket kaydında](../../releases/FBX15-P0-Savas-Duraklatma/BIRLESTIRME.md). Değişiklik commit'inin SHA'sı ana dal takip satırına bağımsız olarak kaydedilir.
