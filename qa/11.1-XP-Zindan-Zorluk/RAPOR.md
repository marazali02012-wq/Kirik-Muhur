# 11.1 XP Zindanı: dört zorluk, ortak günlük hak, zorluk başına tek seferlik ilk zafer (V9)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V8 `5b1eb20e…` → V9 `30ad1b0b…` ([paket](../../releases/11.1-V9-XP-Zorluk/BIRLESTIRME.md)) |
| Karar | Kullanıcı "Devam" dedi: geliştiricinin önerdiği değerlerle uygulandı. Tüm sayılar tek tabloda (`KM3132_DIFF`), ayarlanabilir. |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_xp_difficulty.py): XP zindanı zorluk seçimi, düşman ölçeği, XP çarpanı, ilk zafer ödülü, sonuç ekranı, malzeme tablosu kaynağı, saat biçimi. 31/31 JS sözdizimi temiz. |

## Önerilen değerler
| Zorluk | Açılış | XP | Düşman can | Düşman saldırı | İlk zafer (bir kez) |
|---|---|---|---|---|---|
| Normal | Sv4 (mevcut) | ×1 | ×1 | ×1 | — |
| Zor | Sv30 | ×1,25 | ×1,6 | ×1,35 | 400 altın + 30 ruh tozu |
| Kâbus | Sv80 | ×1,5 | ×2,4 | ×1,75 | 1.500 altın + 90 ruh tozu |
| Cehennem | Sv150 | ×1,8 | ×3,5 | ×2,2 | 4.000 altın + 220 ruh tozu |

Kurallar:
- **Günlük hak ortak:** dört zorluk zindanın mevcut 2/gün hakkını kullanır. Toplam giriş artmaz; XP ekonomisi en fazla ×1,8 büyür.
- Zorluk girişte sabitlenir. Kilitli bir seçim zorlanırsa Normal başlar.
- İlk zafer ödülü kalıcı `bossLife` defterinde (`xpd_first_<n>`) XP ile **aynı kayıtta** işlenir. Kayıt başarısız olursa XP, ödül ve işaret birlikte geri alınır.
- Yeni cüzdan rotası `dungeon-first`. Malzeme tablosunda altın ve toz kaynaklarına "Zindan ilk zaferi" eklendi.

## Kök neden notları
- İlk test koşusunda zorluk satırları bilgi listesinin başına eklendiği için mevcut canlı yenileme (`dd[1]`, `dd[4]` indeksli) yanlış satırları yazdı: "İlk zafer" satırında günlük hak göründü. Satırlar listenin sonuna taşındı. Hata testte yakalandı, yayımlanmadı.
- Sonuç ekranındaki günlük yenileme süresi "600:09" gibi okunuyordu (`km3102Time` saat göstermiyordu). Bir saati aşan süreler artık "10:00:09".

## TEST
[test_xp_difficulty.py](test_xp_difficulty.py), Chrome for Testing 158, dokunmatik 360×800 ve 393×852, sentetik profil Sv35.

| Kontrol | 360 | 393 |
|---|---|---|
| Malzeme tablosu yeni kaynağı gösteriyor | geçti | geçti |
| Gerçek Zindan menüsü → XP Zindanı: 4 zorluk; Sv35'te Normal ve Zor açık, Kâbus "Sv 80", Cehennem "Sv 150" | geçti | geçti |
| Kilitli Kâbus'a dokunma seçimi değiştirmiyor | geçti | geçti |
| Zor seçili: ödül 3.325 XP (= 2.660 × 1,25), ilk zafer satırı, ortak hak notu, taşma yok | geçti | geçti |
| Giriş Zor'da sabit, 1. dalga düşman canı ×1,6 | geçti | geçti |
| RED: zaferde kayıt yazımı reddedildi → XP yok, ödül yok, işaret yok; ilk zafer hâlâ bekliyor | geçti | geçti |
| Zor zaferi (dalgalar gerçek tick ile bitirildi): +3.325 XP, +400 altın, +30 toz tek kez; sonuç ekranı "İlk Zor zaferi" | geçti | geçti |
| İki giriş tek ortak haktan düştü; üçüncü giriş hiçbir zorlukta yok; zorla `km388Start` reddedildi | geçti | geçti |
| Zor artık ilk zafer önermiyor ("XP ×1,25") | geçti | geçti |
| Sayaç "s:dd:ss" biçiminde | geçti | geçti |
| Yeniden açılışta işaret, cüzdan ve XP aynı; kilitli seçim Normal'e düşüyor | geçti | geçti |
| Sayfa hatası | 0 | 0 |
| Toplam | **19/19** | **19/19** |

Regresyon (V9): malzeme tablosu 35/35, pet/binek/kanat 31/31 (360+393), kule ve Peri 19/19, yıldız rengi 32/32, PvE yenilgi/dönüş (xpdungeon 360, xparena 393) geçti, arşiv VM 50/50 ([TAP](legacy-vm-v9.tap)).

Pet/binek/kanat testi bu tur V7'de de 30/31 verdi: sentetik Sv10 sıçramasının seviye ödülü penceresi yeniden açılıştan sonra açılıyordu (zamanlamaya bağlı test düzeneği hatası). Test DEVAM ile kapatacak şekilde düzeltildi; V7 ve V9'da 31/31.

## Denge ölçümü (tam gerçek savaş, kısaltma yok)
[balance_probe.py](balance_probe.py): açılış seviyesinde her yuvada seviyeye uygun Destansı eşya +5, mücevher yok, otomatik savaş. [Sonuç](denge-v9-on.json) (savaş kodu son V9 ile aynı; ölçüm saat biçimi eklenmeden önceki ara yapıda alındı).

| Zorluk / Sv | Sonuç | Süre | Kalan can |
|---|---|---|---|
| Normal / Sv30 | zafer | 6,3 sn | 824/831 |
| Zor / Sv30 | zafer | 6,3 sn | 823/831 |
| Kâbus / Sv80 | zafer | 15,3 sn | 1.801/1.821 |
| Cehennem / Sv150 | zafer | 19,8 sn | 2.097/3.211 |

Tam donanımlı karakter için Zor açılışta neredeyse Normal kadar kolay. Ayar gerekirse yalnız `KM3132_DIFF` değişir.

## /GÖRSEL-DENETİM
[360: seçim, Zor seçili, zafer](gorsel/zorluk-360.jpg) · [393 zafer](gorsel/zor-zafer-393.jpg). Dört düğme tek satırda, seçili düğme altın çerçeveli, kilitliler soluk ve "Sv" yazıyor. Bilgi listesi ve not taşmıyor. Sonuç ekranında zorluk adı ve ilk zafer satırı okunuyor. Mevcut sanat ve renk dili korundu.

## Sınırlar
- XP Arenası, Kişisel boss ve para zindanında zorluk yok. "Kaynak zindanı" ayrı içerik olarak kaldı.
- Yeşim Kolye Parçası → zindan bileti tarifi yok (referans adedi bilinmiyor).
- **Fiziksel Android yapılmadı.**
