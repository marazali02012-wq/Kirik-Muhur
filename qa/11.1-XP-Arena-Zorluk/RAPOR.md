# 11.1 XP Arenası zorlukları (V14)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V13 `1ff98dc8…` → V14 `493397f2…` ([paket](../../releases/11.1-V14-XP-Arena-Zorluk/BIRLESTIRME.md)) |
| Karar | "Listeden devam bitir hepsini": önerilen değerler. |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_xp_arena_difficulty.py). 33/33 JS sözdizimi temiz. |

## Uygulama
XP Zindanı'nın dört zorluk tablosu (`KM3132_DIFF`) XP Arenası'na açıldı; iki XP modu tek kuralı kullanıyor.

| Zorluk | Açılış | XP | Rakip can | Saldırı | Arena ilk zafer (tek sefer) |
|---|---|---|---|---|---|
| Normal | Sv4 | ×1 | ×1 | ×1 | — |
| Zor | Sv30 | ×1,25 | ×1,6 | ×1,35 | 200 altın + 15 toz |
| Kâbus | Sv80 | ×1,5 | ×2,4 | ×1,75 | 750 + 45 |
| Cehennem | Sv150 | ×1,8 | ×3,5 | ×2,2 | 2000 + 110 |

- Arena kendi 3 günlük hakkını korur; zorluk hak eklemez.
- Arena seçimi zindan seçiminden ayrı (`km1102Diff` / `km3132Diff`). İlk zafer kaydı ayrı (`xpa_first_n`); arena zindanın ilk zaferini işaretlemez.
- İlk zafer primi zindanınkinin yarısı: arena ödülü (0,45) zindanınkinden (0,8) düşük ve günde 3 hak var.
- Prim, XP ile aynı anlık kayıtta. Kayıt hatasında prim ve işaret geri alınır.
- Kilitli zorluk zorlansa bile Normal başlar. Malzeme tablosu "Arena ilk zaferi" kaynağını gösteriyor.

## TEST
[test_xp_arena_difficulty.py](test_xp_arena_difficulty.py), Chromium, dokunmatik 360×800 ve 393×852, Sv35 sentetik profil. Gerçek dokunuş: ARENA › XP › XP Arena › zorluk › MÜCADELEYE GİR. Zafer gerçek oyun tick'iyle (rakip canı 1'de tutuldu, kahramanın vuruşu bitirdi).

| Kontrol | 360 | 393 |
|---|---|---|
| Malzeme tablosu arena ve zindan ilk zaferini sayıyor | geçti | geçti |
| Ekran dokunuşla açıldı; 4 zorluk, Sv35'te Normal+Zor | geçti | geçti |
| Ortak hak notu; kilitli Kâbus seçilemiyor | geçti | geçti |
| Zor: XP ×1,25, +200 altın · +15 toz satırı; seçim zindandan ayrı; taşma yok | geçti | geçti |
| Giriş Zor'da sabit; rakip can ×1,6, saldırı ×1,35 | geçti | geçti |
| Zaferde kayıt hatası: prim ve işaret yok; ilk zafer hâlâ bekliyor | geçti | geçti |
| Zor zaferi: XP ×1,25, bir kez +200/+15; zindan işareti ve hakları değişmedi | geçti | geçti |
| Sonuç ekranında zorluk ve "İlk Zor zaferi" | geçti | geçti |
| Arena hakları 3 → 1; Zor artık ilk zafer önermiyor | geçti | geçti |
| Zorlanan kilitli seçim Normal başlıyor | geçti | geçti |
| Yeniden açılışta işaret, cüzdan, XP, haklar aynı | geçti | geçti |
| Sayfa hatası | 0 | 0 |
| Toplam | **19/19** | **19/19** |

Regresyon V14 (360): XP zindanı 19/19, günlük av 22/22, çevrim dışı 20/20, ayakkabı 21/21, kaynak zindanı 13/13, kule 19/19, malzeme 35/35, yoldaş 31/31, arşiv VM 50/50 ([TAP](legacy-vm-v14.tap)).

## Denge ölçümü (yardımsız gerçek savaş)
[balance_probe.py](balance_probe.py) · [sonuç](denge-v14.json). Her yuvada seviyeye uygun nadir eşya, demirci +5, mücevher yok.

| Zorluk / Sv | Sonuç | Süre | Kalan can |
|---|---|---|---|
| Zor / Sv30 | zafer | 1,1 sn | 831/831 |
| Kâbus / Sv80 | zafer | 4,7 sn | 1715/1821 |
| Cehennem / Sv150 | zafer | 9,1 sn | 2587/3211 |
| Normal / Sv30 | zafer | 0,6 sn | 831/831 |

Değerlendirme: ekipmanlı kahraman için arena çok kolay. Tek rakip ve 90 sn süre var; zorluk çarpanları XP Zindanı ile aynı. Ekipmansız ölçüm kullanıcı tarafından durduruldu, sonucu yok. Gerekirse arenaya özel can çarpanı tek yerden (`KM3132_DIFF` ya da arena tanımı) ayarlanır; 1→500 ekonomi eğrisiyle birlikte karar verilmeli.

## /GÖRSEL-DENETİM
- [Seçim, Zor, zafer (360)](gorsel/ozet-360.jpg), [393](gorsel/ozet-393.jpg).
- XP Zindanı'nın zorluk düğmeleri ve sonuç ekranı kullanıldı; yeni sanat yok, referans görseli kopyalanmadı.
- Kung Fu Saga Play sayfası bu tur da okunamadı (gezinti iskeleti); yeni kanıt yok.

## Sınırlar
- Yeşim Kolye Parçası → bilet tarifi açık.
- Arena zorluk dengesi kolay (yukarıda).
- **Fiziksel Android yapılmadı.**
