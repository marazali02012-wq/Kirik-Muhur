# 11.1 Kaynak zindanı: Hazine Mahzeni (V12)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V11 `cf1ef934…` → V12 `5afc79d8…` ([paket](../../releases/11.1-V12-Kaynak-Zindani/BIRLESTIRME.md)) |
| Karar | Kullanıcı "Devam" dedi: önerilen değerler (`KM1101_RES`, `km3107Loot`). |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_resource_vault.py). 33/33 JS sözdizimi temiz. |

## Önceki durum
Zindan › Tek oyuncu listesindeki "Kaynak zindanı" maddesi "Mekanik hazırlanıyor" diyordu ve tıklanınca kapalı bir bilgi kartı açıyordu.

## Uygulama
Çalışan Demir Mahzen yolu üzerine kuruldu: aynı giriş denetimi, günlük hak defteri (`bossLife`), 180 sn süre, saldırı desenleri, zafer anlık görüntüsü ve kayıt. Yeni savaş motoru yazılmadı.

| Değer (önerilen) | |
|---|---|
| Açılış | Sv 25 ve 12. ana görev |
| Günlük hak | 2, Türkiye saatiyle 00.00 yenilenir; hak girişte düşer |
| Bekçi | Arena boss türü, Sv25; can ×5, saldırı ×1,8, savunma ×1,3; desen Kül Yarığı + Mühür Patlaması |
| Zafer | 150 + 8×Sv altın, 12 + ⌊Sv/4⌋ ruh tozu (Sv en çok 500); **eşya yok** |
| Yenilgi, süre dolması, çıkış | ödül yok |

Gerekli küçük genel değişiklikler:
- `km3107Grant` ve `km3107Tiles` artık yuvası olmayan ödülde eşya üretmiyor ve eşya kutusu çizmiyor. Eşyalı bütün içerikler (boss, kule, Demir Mahzen) eskisi gibi; kule ve malzeme regresyonları geçti.
- Ortak kilit etiketi her kilidi "Hikâye görevi gerekli" diye yazıyordu. İlk görsel denetimde Sv20'de (görev 16/12 karşılanmışken) bu yanlış mesaj görüldü. Hazine Mahzeni ekranı artık gerçek eksik şartı gösteriyor: "Gerekli: Sv 25".

## TEST
[test_resource_vault.py](test_resource_vault.py), Chromium, dokunmatik 360×800 ve 393×852, sentetik profil. Gerçek dokunuş: ZİNDAN › Kaynak zindanı › MÜCADELEYE GİR. Zafer gerçek oyun tick'iyle: bekçinin canı 1'de tutuldu, kahramanın kendi vuruşu bitirdi. Yenilgi gerçek ölüm yoluyla: kahraman HP 1, bekçi saldırısı yükseltildi.

| Kontrol | 360 | 393 |
|---|---|---|
| Sv20: kilitli, "Sv 25", düğme kapalı, "Gerekli: Sv 25"; zorla `km388Start` reddi | geçti | geçti |
| Sv40: menü maddesi gerçek, ekran 2/2 hak, 470 altın + 22 toz, eşya kutusu yok, taşma yok | geçti | geçti |
| Giriş: Hazine Bekçisi, hak girişte düştü | geçti | geçti |
| Zafer: tam +470 altın, +22 toz, eşya yok; dünyada kalıcı, 1 zafer, 1 hak kaldı, posta yok | geçti | geçti |
| Yenilgi: altın/toz yok; 0/2, düğme kapalı; zorla 3. giriş reddi | geçti | geçti |
| Yeniden açılış: altın, toz, zafer, haklar aynı | geçti | geçti |
| Sayfa hatası | 0 | 0 |
| Toplam | **13/13** | **13/13** |

Regresyon V12 son yapıda:

| Test | Sonuç |
|---|---|
| Uçan Ayakkabı | 21/21 (360) |
| XP zindanı | 19/19 (360) |
| Kule ve Peri | 19/19 (393) |
| Çevrim dışı eğitim | 20/20 (360) |
| Malzeme | 35/35 (360) |
| Arşiv VM | 50/50 ([TAP](legacy-vm-v12.tap)) |

Etiket düzeltmesinden önceki ara yapıda (aynı savaş ve ödül kodu) ayrıca: yoldaş ve kanat 31/31, ayakkabı/XP zindanı/çevrim dışı/malzeme 393'te geçti.

## Denge ölçümü (yardımsız gerçek savaş)
[balance_probe.py](balance_probe.py) · [sonuç](denge-v12.jsonl)

| Kahraman | Sonuç | Süre | Kayıp can |
|---|---|---|---|
| Sv25, ekipmansız (başlangıç) | zafer | 16,1 sn | 108 / 636 |
| Sv40, ekipmansız | zafer | 11,5 sn | 65 / 921 |
| Sv25, her yuvada oyunun ürettiği Destansı eşya | zafer | 4 sn | 1 |
| Sv100, Destansı | zafer | 1 sn | 1 |

Değerlendirme: giriş seviyesinde kısa ama gerçek bir mücadele. Bekçi sabit Sv25 olduğu için yüksek seviyede çok kolay; ödül seviyeyle artıyor ve günde 2 hakla sınırlı. Gerekirse yalnız `KM1101_RES` (can/saldırı çarpanı) değiştirilir. 1→500 doğal ekonomi eğrisiyle birlikte ayarlanmalı.

## /GÖRSEL-DENETİM
- [Kilitli, açık, zafer, yenilgi (393)](gorsel/ozet-393.jpg); 360 kareleri `gorsel/` içinde.
- Demir Mahzen ekranının parşömen düzeni, portre çerçevesi ve ödül karoları kullanıldı. Yeni sanat yok, referans görseli kopyalanmadı.
- Zafer ekranında yalnız iki ödül karosu var (eşya kutusu yok).

## Sınırlar
- Yeşim Kolye Parçası → bilet tarifi ve XP Arenası zorlukları hâlâ açık.
- Sonuç ekranındaki genel "Boss bileti / Yenileme kartı" satırı ortak boss panelinden geliyor; dokunulmadı.
- **Fiziksel Android yapılmadı.**
