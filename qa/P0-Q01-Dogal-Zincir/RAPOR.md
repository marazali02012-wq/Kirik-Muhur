# P0 Q01 — Doğal ana görev zinciri (V25, taze profil, yalnız gerçek düğmeler)

| ID | sürüm | durum | test | Android | oyun kodu |
|---|---|---|---|---|---|
| P0-Q01-DOGAL | V25 (`9625eaef…`) | Görev 0–20 Chromium'da GEÇTİ: 7/7 koşu, 4 genişlik, 3 sınıf, 2 cinsiyet | `natural_chain.py` | BEKLİYOR (fiziksel cihaz yok) | **değişmedi** |

## Yöntem (`natural_chain.py`)

**Başlangıç:** Boş tarayıcı profili. Karakter seçimi ve açılış gerçek düğmelerle yapılır. Sınıf ve cinsiyet, karakter oluşturmanın gerçek seçim düğmeleriyle seçilir (`data-pick`, `data-g`). Koşu sonunda `state.classId` ve `state.gender` doğrulanır. Oyuna hiçbir değer yazılmaz.

**Basılan düğmeler** (durum 3 sn değişmemişse; oyun kendi kendine ilerliyorsa beklenir):
- **Görev:** GÖREVE BAŞLA / DEVAM ET / GELİŞİM ŞARTLARI (`#trackBtn`).
- **Seviye kapısı:** Gelişim panelindeki GELİŞİM AVI BAŞLAT.
- **Güç kapısı** (düğme "SEVİYE ŞARTI TAMAM" yazıyorsa): Gelişim → Ekipman → her yuvada gerçek **Yükselt** (`#km364UpOne`), güç yetene ya da altın bitene kadar.
- **XP içeriği** (normal av hakkı bitince, "NORMAL AV KAPALI"): XP Zindanı / XP Arenası. Sıra şöyle:
  1. MÜCADELEYE GİR;
  2. otomatik savaş;
  3. ÇIKIŞ;
  4. KAPAT.
- **Ölüm:** YENİLDİN penceresinde "Fener Köyü'nde yeniden doğ".
- **Gün sonu:** Hiç hak kalmayınca gün kaydedilir. Test saati +1 gün ilerletilir (yalnız `Date.now` kayması; oyuna değer yazılmaz) ve sayfa yeniden açılır.

**Doğrulamalar:**
- Her görev tesliminde makbuz tam 1, sıra +1.
- Her 3 görevde bir sayfa kapatılıp açılır ve iki karşılaştırma yapılır:
  1. **Disk:** Açılan durum, kapanışta diske yazılan kayıtla aynı olmalı. Kayıt, oyun kodu çalışmadan önce yakalanır. Görev, makbuz ve seviye birebir eşleşmeli. Altın yalnız açıldıktan sonraki av düşüşü kadar artabilir (≤60; en küçük görev ödülü 78).
  2. **Kapanış öncesi:** Hiçbir şey eksilmemeli.
- 5 dakika ilerleme yoksa: FAIL ve ekran görüntüsü.

## Sonuç (7 koşu, 4 güne kadar izin; [sonuc/](sonuc/))

| Genişlik | Sınıf / cinsiyet | Sonuç | Son görev / Sv | Gün sonları (görev) | Ölüm | Güç kapısı (görev 13; Yükselt sayısı) | XP koşusu | IDB'den yükleme (görev) | Süre |
|---|---|---|---|---|---|---|---|---|---|
| 320 | Muhafız / E | GEÇTİ | 21 / 16 | 10, 20 | 1 | 267→302 (14) | 10 zafer | 3, 6 | 14,3 dk |
| 360 | Muhafız / E | GEÇTİ | 21 / 16 | 10, 20 | 2 | 281→303 (8) | 10 | 12 | 14,3 dk |
| 393 | Muhafız / E | GEÇTİ | 21 / 16 | 10, 20 | 1 | 296→300 (1) | 10 | — | 14,3 dk |
| 412 | Muhafız / E | GEÇTİ | 21 / 16 | 10, 20 | 2 | 280→302 (8) | 10 | 3, 6 | 14,3 dk |
| 360 | **Kül İzci / K** | GEÇTİ | 21 / 16 | 10, 20 | 1 | 266→300 (13) | 10 | 6, 9 | 11,7 dk |
| 412 | **Ruh Dokumacısı / E** | GEÇTİ | 21 / 16 | 10, 20 | 1 | 274→300 (7) | 10 | 6, 9 | 12,3 dk |
| 393 | **Muhafız / K** | GEÇTİ | 21 / 16 | 10, 20 | 2 | 259→285 (10)* | 10 | 9, 15, 18 | 13,9 dk |

\* Altın yetmedi, güç 285'te kaldı. Kapı, XP içeriğiyle kazanılan seviye gücüyle açıldı.

**Ortak özellikler:**
- Görev 0–20 her görevde tek makbuz aldı.
- Sv 5/10/15 seviye ödülleri tek kez geldi.
- Sayfa hatası yok.
- Her yeniden açılışta kayıp ya da çift ödeme yok.

**Kapılar (`KM3130_GATES`):**

| Görev | Şart | Nasıl aşıldı |
|---|---|---|
| 3 | Sv 4 | Gelişim avı ile |
| 7 | Sv 7 | Normal av XP hakkı bitince 2× XP Zindanı + 1× Arena |
| 10 | Sv 9 + Güç 220 | 2× Arena ile; 1. gün burada bitti |
| 13 | Sv 11 + Güç 300 | Gelişim avı + XP Zindanı ile seviye; güç gerçek Yükselt ile |
| 16 | Sv 14 | XP Zindanı + 3× Arena |
| 20 | Sv 16 | 2. gün görev 20'de (Sv 15) bitti; 3. gün tamamlandı |

## Bulgular

1. **"Ölü takılı kalma" bir test yapayıydı, oyun hatası değil.** İlk sürüm YENİLDİN penceresini `closeModal()` ile kapatıyordu. Gerçek oyuncu yolları ayrıca denendi ([olum_penceresi.py](olum_penceresi.py), 4×6/6); hiçbiri pencereyi kapatmıyor:
   - arka plana dokunma;
   - Escape;
   - tarayıcı geri;
   - 13 HUD düğmesi;
   - sayfayı kapatıp açma.

   Kapatıp açınca kahraman köyde ve canlı başlıyor.
2. **IndexedDB kopyası kaybı önledi (3.28 tasarımı çalışıyor).** Yoğun paralel yükte Chromium'un `file://` localStorage'ı son yazıları birkaç kez kaybetti:
   - 7 koşunun 6'sında 1–3 kez;
   - 320/412'de görev 3: localStorage boş;
   - 360'ta görev 12: localStorage görev 9'daki gibi eski (1459 altın), açılan durum 1823 altın.

   Oyun her seferinde `savedAt` değeri daha yeni olan IndexedDB kopyasını seçti ve ilerleme eksiksiz geldi. Fiziksel Android'de bu yol ayrıca doğrulanmalı.
3. **Ölüm noktası (onay bekliyor, [O6/O7](../../docs/ONAY_BEKLEYENLER.md)):** Görev 13 kilitliyken (Sv 9/11) kahraman Kül Geçidi'nde Sv 15 düşmanların yanında bekliyor ve ölüyor; bu 7 koşunun 6'sında oldu. Ardından Gelişim avı onu Ruh Ormanı'na (Sv 13 Gölge) gönderiyor; burada 7 koşuda toplam 4 ölüm var. Tüm ölümler görev 13 kapısında. İlerleme kaybı yok, yalnız zaman ve dirilme maliyeti. Bu bir denge kararı; değerler onaysız değiştirilmedi.
4. **Test aracı düzeltmeleri (kök neden: ölçüm, oyun değil):**
   - Yeniden açılış karşılaştırması artık kapanış anındaki disk kaydına göre yapılıyor. Önceki karşılaştırma, oyunun 1,5 sn'lik bekleme içinde kazandığı +9 av altınını yanlışlıkla "fark" sayıyordu.
   - Güç kapısı için gerçek Yükselt adımı eklendi.

## Açık
- Kül İzci kadın ve Ruh Dokumacısı erkek denendi. Kalan sınıf×cinsiyet eşleşmeleri (İzci erkek, Dokumacı kadın) koşulmadı.
- Yan görevler, portal ve zindan dönüşü (Q02–Q04): önceki testler ve [P0 satır 27 regresyonu](../P0-Gorev-Kayit-Regresyon/RAPOR.md).
- Görev 21–46: bu koşu 20'de durdu (4 günlük sınır içinde); sonraki koşuda uzatılacak.
- Fiziksel Android: BEKLİYOR.

## Test aracı geçmişi (kök neden kaydı)
`sonuc/ilk-kosular-test-araci-hatasi/` altındaki ilk koşular test aracının kendi hatalarından FAIL verdi. Hiçbiri oyunda kayıp göstermiyor:
- **ilk:** Kapanış öncesi okuma ile kapanış arasında +9 av altını fark sayıldı.
- **v2 / v3:**
  - localStorage boş ya da eski bulunduğunda IndexedDB yüklemesi fark sayıldı.
  - Açılıştan sonraki av altını (+9) fark sayıldı.
- **Sınıf:** İlk sınıf koşusu görünüm döndürme okunu (`#km3116Right`) sınıf seçimi sanıyordu. Durduruldu ve gerçek `data-pick` düğmesiyle yeniden koşuldu.

## Yedek
QA paketi (Q01 + satır 27/28 testleri, raporlar): Drive `Kirik_Muhur_V25_P0_QA_Q01_T01_06122026.tar.gz`, id `1PXVHAs8LDDrazkxoTSl2tNjpnVElBDlT`, 885.115 bayt (boyut doğrulandı), SHA-256 `174f1f2bbec82476087f6fa72e8a2cf9faf5bb139cdaaa64d5e6fb8adc4b5079`. Oyun HTMLi