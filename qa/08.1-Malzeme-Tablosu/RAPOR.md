# 08.1 Malzeme tablosu: her kaynak ve kullanım gerçek kodla doğrulandı (V7)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V6 `887ed0ec…` → V7 `24c21db2…` ([paket](../../releases/08.1-V7-Malzeme/BIRLESTIRME.md)) |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_material_truth.py): `km213Resource` içinde altın ve ruh tozu satırlarının kaynak/kullanım metni. Oyun mantığı değişmedi. 31/31 JS sözdizimi temiz. |

## FACT CHECK ve kök neden
Çanta → Malzeme sekmesi her kaynağın kimliğini, miktarını, türünü, kaynağını ve kullanımını gösteriyor (`km212MaterialRows`/`km212MaterialUI`). Miktarlar gerçek kayıttan okunuyor. Metinler ise sabit yazılmıştı ve sistemler eklendikçe güncellenmemişti:

| Kaynak | V6 metni | Koddaki gerçek | Sonuç |
|---|---|---|---|
| Altın kaynağı | Görev · Av · Eşya eritme | + boss/kule zaferi (`km3107Grant`), etkinlik (`km3131Claim`), gelişim ödülü (`km3142Claim`) | **Eksikti, düzeltildi** |
| Ruh tozu kaynağı | Görev · Dünya ganimeti · Eşya eritme | + aynı üç kaynak | **Eksikti, düzeltildi** |
| Altın/toz kullanımı | Demirci, mücevher, füzyon, pet, binek, kader (altında "gelişim") | + beceri (`km333Up`), kostüm/kanat (`km3134Change`), İlahi Mühür (`km3148Upgrade`), Ruh Donanımı (`km3151Change`) | **Eksikti, düzeltildi** |
| Kişisel boss bileti | Günde 6, girişte 2 | `KM3103_DAILY_TICKETS=6`, `KM3103_COST=2`; elit girişte bilet düşmüyor | Doğru |
| Yenileme kartı | Kişisel boss günlük ilk ödülü; elit bekleme sıfırlar | `km3103Gift` günde 1 kart; `km3103Reset` Kül Lordu süresini sıfırlar | Doğru |
| Kül/Kolos Kaderi | Kül Lordu / dünya bossu galibiyeti, ilk kule katı; eritme 1 öz; Çifte Yankı'da 1 | `km3158Resources`, `km3158Craft` | Doğru |
| Kader özü | Günlük kule ödülü + eritme; Çifte Yankı'da 2; 5. kat | `km3159Claim`, `km3158Craft('fuse')` | Doğru |
| Mücevher (KFS-E02) | Sv1 üretim 60 altın + 6 toz; üst seviye 3 × bir alt seviye | `km235GemRecipe`; mücevherin başka üreticisi yok | Doğru |

## TEST, X10 ve RED TEAM
[test_material_ledger.py](test_material_ledger.py) gerçek oyunu açar (sentetik profil, Sv40'a ve açık sistemlere çekilir; oyuncu kaydı değil) ve her iddiayı oyunun kendi üretici/tüketici fonksiyonuyla çalıştırıp cüzdan farkını ölçer. Av için orman düşmanları `enemiesFor('forest')` ile yüklenir ve `killEnemy` çağrılır; ödül penceresi gerçek DEVAM düğmesiyle kapatılır.

| Kontrol | V6 | V7 |
|---|---|---|
| 7 kaynak (av +6 altın/0 toz, ganimet +1 toz, eritme, görev, boss zaferi +50/+3, etkinlik +30/+3, gelişim +90/+8) | geçti | geçti |
| 10 kullanım (demirci, mücevher, füzyon, beceri, pet, binek, kostüm, kader, İlahi Mühür, Ruh Donanımı); her biri altın **ve** toz düşüyor | geçti | geçti |
| Kader: eritme 1 taş → 1 öz, günlük kule özü, Çifte Yankı 1+1 taş + 2 öz → taş Sv1 | geçti | geçti |
| Bilet 6/2, elit biletsiz; kart günde tek | geçti | geçti |
| Tablo metni gerçek kaynak/kullanımları içeriyor | **8 RED** | geçti |
| Yatay taşma (360, 393) · sayfa hatası | 0 · 0 | 0 · 0 |
| Toplam | **27/35** (×2 genişlik) | **35/35** (×2 genişlik) |
| Arşiv VM regresyonu | — | 50/50 ([TAP](legacy-vm-v7.tap)) |

Ölçümler: `sonuc-v6-360.json`, `sonuc-v6-393.json`, `sonuc-v7-360.json`, `sonuc-v7-393.json`.

## ALT3
1. Metni silip yalnız miktar göstermek: oyuncunun kaynağı nereden bulacağı bilgisini kaldırır. Reddedildi.
2. Metni koddan otomatik üretmek (rota tablosundan): rota adları oyuncu dili değil, yeni bir eşleme katmanı gerekir. Bu tur için fazla risk.
3. **Uygulanan:** metni gerçek sistem adlarıyla tamamlamak ve her iddiayı tarayıcı testine bağlamak. Gelecekte yeni bir sistem eklenip metin güncellenmezse test kırılmaz; bu sınır aşağıda yazılı.

## /GÖRSEL-DENETİM
360×800'de önce/sonra: [malzeme-once-sonra](gorsel/mat-once-sonra-360.jpg). Altın ve ruh tozu kartları bir-iki satır uzadı, metin kart içinde kırılıyor, taşma yok. Renk, ikon, düzen ve diğer kartlar aynı. 393: [malzeme-v7-393](gorsel/malzeme-v7-393.jpg). Replica Diff aracı bu ortamda yok; karşılaştırma görsel inceleme ile yapıldı.

## Sınırlar
- Test, iddia edilen kaynak/kullanımların **varlığını** doğrular; metinde olmayan yeni bir kaynağı kendiliğinden bulmaz.
- Boss zaferi ödülü `km3107Grant` ile kule 1. katı tanımı üzerinden verildi; tam savaş akışı bu testte koşulmadı (önceki turların savaş testleri kapsıyor).
- Kung Fu Saga [Play sayfası](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) bu tur referans yön için yeniden ele alındı; malzeme adları ve değerleri referanstan kopyalanmadı.
- **Fiziksel Android, gerçek WebView/APK, ana dal, Play ve canlı yayın yapılmadı.**

## Tekrar
`python3 patch_material_truth.py v6.html v7.html` · `CHROME=/yol/chrome python3 test_material_ledger.py v7.html seed.json 360 cikti/` (ve 393).
