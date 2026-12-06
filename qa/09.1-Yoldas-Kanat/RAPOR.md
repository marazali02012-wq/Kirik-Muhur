# 09.1 Pet, binek, kanat: ekranda yazan değer = oyunda uygulanan değer (V7, kod değişikliği yok)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Sürüm | V7 `24c21db2…` ([paket](../../releases/08.1-V7-Malzeme/BIRLESTIRME.md)) |
| Kapsam | KFS-E07/E08/E09: açılış durumu, yükseltme, seviye sınırı, gerçek savaş/seyahat etkisi, kanat aç/kuşan/yükselt/şekil, kalıcılık |

Görev ile açılış ve ilk kazanım (4. görev tilki, 8. görev binek) önceki turlarda ayrıca test edildi ([Q01](../FBX15-Q01-Yolculuga-Hazirlik/), [ödül sırası](../FBX15-P0-Odul-Sirasi/), [Q02](../FBX15-P0-Q02-Binek-Odul-Sirasi/)); tekrar edilmedi.

## FACT CHECK ve risk
Gelişim > Pet/Binek ekranı (`km3129Comp`) "Mevcut → sonraki" değerlerini kendi kopya formülüyle hesaplıyor; oyun ise `baseStats`/`km337CompStats`/`km334*` kullanıyor. İki kopya zamanla ayrışabilir. Bu tur ayrışma yok: test ekranda yazan sonraki değeri gerçek düğmeye bastıktan sonraki ölçümle karşılaştırıyor ve formüller değişirse kırılıyor.

## TEST
[test_companion_wing.py](test_companion_wing.py). Chrome for Testing 158, dokunmatik 360×800 ve 393×852, sentetik profil (16 görev, Sv4'e ve kanat için Sv10'a çekildi; oyuncu kaydı değil).

| Kontrol | 360 | 393 |
|---|---|---|
| Pet Sv1→4, gerçek SEVİYE YÜKSELT düğmesi: kalıcı saldırı farkı ekrandaki gibi; ekrandaki vuruş = `km334PetDmg` | geçti | geçti |
| Binek Sv1→4: kalıcı can, kalıcı savunma farkı ve biniş hızı ekrandaki gibi | geçti | geçti |
| Karakter seviyesi sınırı: Sv4'te düğme kapalı, "Karakter seviyesi yetersiz" | geçti | geçti |
| Pet gerçek oyun döngüsünde vuruyor (4,5 sn, 2 vuruş, 34 hasar = 2 × 17) | geçti | geçti |
| Binerken hız = yürüyüş × `km334MountMul` (156 → 255,8) | geçti | geçti |
| Kanat aç/kuşan/2 yükselt → Sv3; bonus +6 SAL/+3 SAV/+24 CAN (2n/n/8n); Sv3'te "Taçlı" şekil kaydı | geçti | geçti |
| Yeniden açılışta pet/binek seviyesi, kanat ve statlar aynı | geçti | geçti |
| Yatay taşma · sayfa hatası | 0 · 0 | 0 · 0 |
| Toplam | **31/31** | **31/31** |

## /GÖRSEL-DENETİM
[393 özet](gorsel/pet-binek-kanat-393.jpg) · [pet 360](gorsel/pet-360.jpg) · [kanat 360](gorsel/kanat-360.jpg). Model önizlemesi, yıldız sırası, gerçek etki tablosu, kilitli yetenekler ve düğme durumları okunur; taşma yok. Kilitli kanat kartındaki soluk "+0" kutuları kasıtlı kilit görünümü. Görsel değişiklik yapılmadı.

## Açık kalanlar (sahte sistem eklenmedi)
- **Pet/binek evrimi, pet/binek hapları, Mürekkep Bambu, kutsama/kanat esansları** oyunda yok. "İleri gelişim" listesinde plan olarak, işlem düğmesi olmadan duruyor. Referans açıklama kanıtı, gerçek kaynak ve denge kararı gelmeden eklenmedi.
- İleri canavar ekipmanı 13.3'e, Kristal Taş 14.2'ye, boss kanat şekilleri 11.2'ye bağlı.
- **Fiziksel Android, gerçek WebView/APK yapılmadı.**

## Tekrar
`CHROME=/yol/chrome python3 test_companion_wing.py index.html seed.json 393 cikti/` (ve 360).

## Test kararsızlığının kök nedeni (05.12.2026, V18 üzerinde)
- **Belirti:** V16 ve V17 gerilemesinde son kontrol olan "no horizontal overflow" bazen `None` döndü (30/31). Yeniden çalıştırınca geçti.
- **Kanıt:** başarısız koşunun kaydında kontrol anında `km325RewardOpen: true`. Geçen koşularda `false`.
- **Oyun davranışı doğru:**
  - Ödül penceresi açıkken `km3124Category` bilerek `false` döner (`km196`/`km197` koruması, ödül sırası).
  - Doğrudan deneyle doğrulandı: ödül açıkken Gelişim > Pet ekranı açılmıyor.
- **KÖK NEDEN (testte):**
  - Yeniden yüklemeden sonra sentetik seviye sıçraması **iki** seviye ödülü üretiyor. Zaman kaydı: ilk okumada `açık=1, kuyruk=1`.
  - Birincisi DEVAM ile kapanınca ikincisi bir oyun tikinden sonra açılıyor.
  - Eski döngü yalnız 300 ms sonra "pencere açık mı" diye bakıyordu, kuyruğa bakmıyordu. Yük altında ikinci pencere geç açılınca döngü çıkıyor, menü kontrolü engellenmiş menüye çarpıyordu.
- **Düzeltme:** test her ödülü kapatıyor ve devam etmek için kuyruğun boş, pencerenin kapalı olduğu 1,5 sn sessizlik bekliyor. Bu bekleme ayrı bir kontrol olarak eklendi; taşma kontrolü gevşetilmedi. Oyun kodu değişmedi. Bekleme zaman kaydı `rewardSettle` olarak sonuçta tutuluyor.
- **Sonuç:** V18 üzerinde yeni testin 7 koşusu 360'ta ve 1 koşusu 393'te geçti, hepsi 32/32.
  - Tipik zaman kaydı (ms, açık, kuyruk): `(0,1,1) (432,1,0) (849,0,0) …`
  - Eski test aynı oturumda 3/3 geçti; hata yük altında ortaya çıkıyor, her koşuda değil.
