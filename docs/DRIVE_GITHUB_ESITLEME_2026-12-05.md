# Drive ↔ GitHub eşitleme ve sürüm karşılaştırması — 05.12.2026

Dal `ccr-73eb4179-ft2htl`. İncelenen Drive klasörleri: `Kirik Muhur Yedekleri` (200+ dosya, iki sayfa) ve `Kirik_Muhur_V15_TEST_parcali`. Ana dal, ana `index.html`, kayıt anahtarları, canlı ve Play değişmedi.

## 1. V15 parçaları Drive'dan geri indirildi
8 parça (`.p00`–`.p07`) Drive'dan indirildi ve birleştirildi.

| Kontrol | Sonuç |
|---|---|
| ZIP boyutu | 52.443.114 bayt |
| ZIP SHA-256 | `075abf38…01fff` (yerel paketle aynı) |
| `unzip -t` | Temiz |
| İç `index.html` SHA-256 | `dd4224a4…e2d4` |
| HTML CRC32 | `11fbc185` |
| Parça SHA'ları | `BIRLESTIRME_V15.txt` ile birebir aynı |

## 2. FBX15 XP Yenilgi HUD, V2K ve Kayıt V4 ile karşılaştırma
Drive'daki 52 MB ZIP'ler bağlayıcının 10 MB indirme sınırını aşıyor, bu yüzden indirilemedi. Bunun yerine üç HTML, `kirik-muhur-3-224-superpowers-qa` dalındaki hash kilitli yamalarla ortak kök V2'den yeniden üretildi. Üçünün de SHA'sı kendi raporlarındaki değerle **bayt bayt aynı** çıktı; karşılaştırma gerçek kod üzerinden yapıldı.

| Yapı | Zincir | HTML SHA-256 | CRC32 |
|---|---|---|---|
| Ortak kök V2 | Dirilme-Rotası + `cift-ret` | `880ed0bd…85213` | — |
| Kayıt V4 | V2 → V3 `patch.py` → `patch-v4.py` | `5b9a082d…7728b` | `224feb33` |
| XP Yenilgi HUD (Drive'da en yeni) | V4 → `hud_patch.py` | `dcf04728…f48a6` (aynı HTML'in kopyası `dcf0472…a9dee` olarak raporlu) | `f35100d2` |
| V2K geri dönüş aracı | V2 → `patch-rollback.py` | `d0ffe573…f91d9` | `0b6fdc20` |
| **V15 (bu dal)** | V2 → atomik niyet → HUD → Q03 → V5 … V15 | `dd4224a4…e2d4` | `11fbc185` |

V2K bir oyuncu sürümü değil. Yalnız eski V2'ye geri dönüşte kullanılan ayrı bir QA aracı.

### Kod ve test karşılaştırması

| Konu | HUD `dcf04728` | V15 `dd4224a4` |
|---|---|---|
| Onaylı Yeni Oyun ile eski sekme kapanışı | Var (V3) | Var (kendi atomik niyet yaması) |
| Bozuk veya boş niyet anahtarı | Açılışı durdurur. **"KAYDI TEKRAR KONTROL ET" 3 kez + yeniden yükleme sonrası hâlâ kilitli**: oyuncu kahramana ulaşamaz, çıkış ancak tarayıcı verisini elle temizlemek. [Ekran](../qa/FBX15-P0-Niyet-V15-Kontrol/gorsel/hud-null-niyet-kilit-360.jpg) | Kahraman açılır, ilerleme aynen korunur, bozuk anahtar sonraki kayıtta temizlenir. 5 bozuk değer × 360/393 = **20/20 ×2**. [Test](../qa/FBX15-P0-Niyet-V15-Kontrol/test_intent_v15.py) |
| XP yenilgisinde 0 can HUD'ı | Var | Var. Aynı test V15'te Zindan 360 ve Arena 393: `0/237`, %0 |
| Q03 geçit etiketi kenar kırpması | Yok | Düzeltildi (V5) |
| 08.1 Bacaklık, malzeme tablosu, 08.2 yıldız adları | Yok | Var |
| Kule 500 / Peri, XP Zindanı 4 zorluk, Kaynak zindanı, XP Arena zorluk | Yok | Var |
| Çevrim dışı eğitim, Uçan Ayakkabı, Günlük av, Sınav Mührü | Yok | Var |
| Arşiv VM | 50/50 | 50/50 |
| Yeni sistem regresyonu | Uygulanmaz | 9 test seti + 11.1 bilet 19/19 ×2 |

Kalıcı bozuk niyet durumunda V15 neden daha güvenli? En kötü sonuç, oyuncunun onayladığı bir sıfırlamanın iptal olması; oyuncu Yeni Oyun'u tekrar seçebilir ve ilerleme kaybı yok. HUD/V4'te ise kayıt korunuyor ama erişilemiyor.

**Karar:** En güncel ve en kapsamlı oyun V15. Drive'daki HUD/V2K/V4 yapılarının işlevsel olarak V15'te eksik olan bir düzeltmesi yok. `getKey` farkı bilinçli bir tasarım farkı; yukarıdaki test bunu doğruluyor.

### İki dalda da açık kalan P0 (RED)
**XP giriş rezervasyonu:** `km388Start` günlük hakkı kontrol noktası kaydında düşürür. IndexedDB yazması bitip savaş ekranı açılmadan önceki birkaç milisaniyede sekme kapanırsa o günün bir hakkı kaybolur. İlerleme, eşya ve altın etkilenmez.

Diğer dal bunu yaklaşık 6 saat inceledi:
- V3 iki aşamalı işaret: ikinci kayıt sınırında RED.
- Görünür sahne + native kayıt: commit sonrası RED.
- Kalıcı mücadele günlüğü ve ilk sahne köprüsü: yalnız izole QA, oyuna bağlanmadı.

Hiçbir aday oyuna alınmadı. Kör iade, kaybederken sekmeyi kapatıp hak geri alma açığı yaratır. **Oyun tasarımı kararı gerekiyor** (aşağıda). Kayıtlar bu dala birleştirildi: `qa/FBX15-P0-XP-*`.

## 3. GitHub'a aktarılmamış işler kurtarıldı
**Dallar:**
- `kirik-muhur-3-224-superpowers-qa`: 9 commit (V3/V4/V2K/HUD ve XP giriş RED kayıtları).
- `g01-gorsel-varliklar`: 6 commit (A01/A02 özgün PNG paneller, KayKit 60 ve R1–R10 QA).

İkisi de bu dala birleştirildi; çakışmalarda iki taraf da korundu. Diğer uzak dallar (referans, KayKit arşivi, Forge) daha önce incelenmiş eski kayıtlar.

**Drive 3D kaynakları:** 21 ZIP/GLB indirildi; tamamında `unzip -t` temiz. [Manifest](../assets/3d/drive-kaynak/MANIFEST.md).
- 44 GLB'nin 38'i daha önce GitHub'da yoktu: 21 animasyonlu kadro (14 NPC, 2 devriye, Ruh Tilkisi, Diken Kurdu, Mühür Kolosu, Kül Lordu, Kadim Kolos), Kolos/Tilki V2, Ay Işığı Geyiği V4, 3 çevre, Yeşim Mühür ve 8 yaratık/boss kaynağı.
- Zaten depoda olan 6 GLB Drive ile bayt bayt aynı.
- 21 GLB ZIP SHA'sı 3D Kadro raporundaki `8da5f6a9…` ile aynı.
- V15 bu modellerin çizilmiş atlaslarını zaten içeriyor (adlar oyunda var). Oyun HTML'i değişmedi.

Bilinçli olarak alınmayanlar:
- KayKit orijinal paketleri: üçüncü taraf, Drive'da duruyor.
- Eski 45–56 MB test ZIP'leri: yeni sürümler tarafından kapsandı ve Drive'da duruyor.

## 4. Kung Fu Saga
Play kimliği `com.rxsjus.an.watt`. Bu tur yalnız başlık ve "Dark Wukong" kısa açıklaması okunabildi. Referans yalnız mekanik ve ekran düzeni için kullanıldı; görsel veya ad kopyalanmadı.

## Açık / karar bekleyen
1. **XP giriş hakkı (P0 RED):** sekme kapanırsa kaybolan 1 günlük hak için seçenekler:
   - (a) Kabul et ve belgele.
   - (b) Tek seferlik "bekleyen girişi sürdür": sekme kapatarak tekrar deneme açığı var.
   - (c) Tam mücadele durumu kaydı: büyük iş.
2. Fiziksel Android, 412×915 ölçümü, 30/60 FPS ve ısınma: donanım yok, yapılmadı.
3. Drive'daki 52 MB ZIP'ler bağlayıcı sınırı nedeniyle doğrudan indirilemedi. Hash kilitli yeniden üretim ile doğrulandı.
