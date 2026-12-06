# V29c/V29d — Kung Fu Saga görsel dili: bölge yönü, boss menüsü ve bütün iç menüler (06.12.2026)

**Kullanıcı isteği:**
- "Görselleri referans al depodaki biraz ona göre düzenle içeriği."
- Düzeltme: "Bunlar değil kungfu saka olaması lazım bak dosyalara."
- İkinci düzeltme: "Diğer dallara da bak, Drive'a da bak, bu kadar az değil, görselleri referans al hepsini." → V29d.

### Tarama sonucu (06.12.2026)

**Depo:** 22 uzak dalın hepsi ve tüm git geçmişi tarandı.
- **Gerçek KFS görseli: 47 JPEG**, yalnız `claude/claude-onarim-komutu-3dd6oy` dalında (`f7f6033`, `referans/kullanici_gonderileri/1–4_tur`).
- **Bu 47 ekranın tümü incelendi.** İlk turda bunların yalnız 23'üne bakılmıştı.

**222 ekranın yazılı kayıtları:** `referans/kung-fu-saga` ve `referans/kung-fu-saga-01…10` dallarında.
- Okunan dosyalar: `150_EKRAN_TAM_INCELEME`, `151_154`, `155`, `156`, `157_154`, `158_68`, `EKRAN_INCELEMESI`, `PARCA_*`.
- Okunan analizler: `docs/KIRIK_MUHUR_KULLANICI_EKRAN_REFERANSI_ANALIZ(_2).md`.
- Bu dallarda JPEG yok. README'ye göre 10 ZIP (177 MB + 72 MB) "yerel çalışma alanında hazır" kalmış; GitHub'a hiç yüklenmemiş.

**Drive:** görsel, ZIP ve "Kung Fu Saga / KFS / kunfu / referans" aramaları yapıldı.
- KFS ekran arşivi Drive'da **yok**. Bulunanlar Kırık Mühür ve Arena Forge test paketleri ile kendi önizlemelerimiz.
- `TRIPO_*.md` ve `TRIPO_ONAYLI_TARZ_REFERANSI_KOLAJ` (05.12) da okundu. Bunlar Tripo'ya gidecek karakter çizimi kuralları: tek karakter, T-poz, efektsiz, şeffaf PNG. Arayüz referansı değil; karakter/boss modeli üretilirken uygulanacak.

**Üçüncü tarama ("daha fazla görsel olmalıydı", 06.12.2026):**
- Drive: `mimeType contains 'image/'` ile bütün görseller listelendi (~60 dosya). Hepsi Kırık Mühür/Arena/Forge önizlemesi veya karşılaştırması; KFS ekranı yok.
- Drive `sharedWithMe = true` (görsel, ZIP, klasör): boş. Ad araması (`Screenshot`, `IMG_`, `kung`, `KFS`, `saga`, `referans`): yalnız `Arena_Forge_M01_Yeni_Referans.png`.
- Depo: bütün uzak dallardaki 617 görsel/ZIP yolu listelendi. KFS görseli yine yalnız `referans/kullanici_gonderileri/` altındaki 47 dosya. `referanslar/*.webp` (4) KFS değil.
- Kirik-Muhur GitHub sürümleri ve PR ekleri: KFS yok.
- Diğer 4 depo (Forge-2.5D, Arena-Forge-Pro, arena-forge-online-server, Arena-Forge-Pro2), bütün dallar: KFS yok. Yalnız kendi ekran görüntüleri ve Forge `studio/r70-reference`.

**Eksik (ENGELLİ):** 222 ekranın 175'inin orijinal görüntüsü hiçbir erişilebilir yerde yok. Bu ekranlar yalnız yazılı kayıtlarıyla kullanıldı. Kullanıcı ZIP'leri yüklerse görsel olarak da işlenecek.

## Kaynak

**Referans:** kullanıcının gönderdiği 47 Kung Fu Saga ekranı.
- Konum: `claude/claude-onarim-komutu-3dd6oy` dalı, commit `f7f6033`, klasör `referans/kullanici_gonderileri/`.
- Bu dala kopyalanmadı.
- Dosyanın kendi kuralı: "Oyun HTML'ine konmaz. Hiçbir görsel, isim veya metin oyuna kopyalanmaz."

**Bırakılan ilk deneme:** `referanslar/` altındaki 4 görsel (kafe, market, cephe, yıkık sokak) ile ilk bir deneme yapılmıştı. Kullanıcı bunu reddetti; eskizleri ve paleti silindi, commit edilmedi.

**Oyuna giren şey:** Referanstan yalnız kural alındı (kamera açısı, ışık, sahne tipi, panel düzeni, renk ilişkileri).
- Hiçbir piksel, karakter, ad, yazı, simge ya da kompozisyon oyuna girmedi.
- Tüm eskizler `eskiz_kfs_uret.py` ile prosedürel çizildi.
- Paletler `palet_kfs.json` dosyasında. Her sahne tipi için seçilen ekranların orta bölgesinden 10 renk ölçüldü, HUD dışarıda bırakıldı.

## 1. Referanstan çıkarılan kurallar

| Konu | KFS'de görülen | Kırık Mühür kuralı |
|---|---|---|
| Kamera | Yüksek açı (~45°), 3/4 üstten bakış. Ekranın çoğu zemin, gökyüzü yok. | Dikey ekranda zemin ağırlıklı kadraj. Ufuk çizgili yan görünüm kullanılmaz. |
| Görünüm | Boyalı, yumuşak 3B. Sert kontur yok; yumuşak temas gölgesi ve üstten sıcak ışık var. | Yumuşak gölge ve 3 tonlu yüzey (koyu/orta/ışık). Işık sol üstten, sıcak. |
| Karakter | Büyük baş, küçük gövde (chibi). Ayak altında ışık halkası. | Merkezde oyuncu ve ayak halkası. Halka rengi bölge vurgusundan gelir. |
| Sahne tipleri | Orman alanı, beyaz taş avlu ve mavi-gri kiremit, sıcak dairesel zindan arenası, lotus su. | 7 bölge bu 4 tipe ve onların türevlerine bağlandı (tablo 2). |
| Arayüz paneli | Açık parşömen zemin, köşelerde soluk mürekkep-bulut, koyu ahşap başlık bandı. | Boss menüsü V29c'de bu düzene geçti (bölüm 3). |
| Düğme | Turuncu-kırmızı, yuvarlak/hap biçimli eylem düğmesi. Pasif düğme gri. | `--km-ui-action` ile hap düğme; pasif düğme gri parşömen. |
| Seçim / nadirlik | Seçili sekme altın, kart kenarı altın. Nadirlikte yeşil/mavi/mor/kırmızı. | Seçili sekme `--km-ui-selected`. Nadirlik renkleri ölçüldü (aşağıda), henüz bağlanmadı. |

**Ölçülen vurgu renkleri** (doygun pikseller, 4 arayüz ekranı):
- Turuncu-kırmızı `#be633c`, altın `#d6a24e`, kırmızı `#c4383d`.
- Nadirlik yeşili `#43bd73`, mavisi `#2d5f96`, moru `#6948ba`.

## 2. Bölge görsel yönü

Eskizler `eskiz_kfs/`. Tümü `tum_bolgeler.png`; her biri 360×640.

| Bölge | KFS sahne tipi | Palet (palet_kfs.json) | Işık / vurgu | Kart şeridi (V29c) |
|---|---|---|---|---|
| 1 Acemi Ovası | orman alanı | `#303f28` `#ae8e58` `#757a4e` | sıcak ışık huzmeleri; toprak yol | `#5f7a3a` |
| 2 Demir Sınır | beyaz taş avlu + mavi-gri kiremit | `#c9d1ac` `#eff2c1` `#4f6070` | gündüz, yumuşak gölge; meydan halkası | `#4f6070` |
| 3 Kül Yaylası | orman tipinin sıcak/ölü türevi | `#5d4736` `#35261b` + kor `#e0782e` | kor çatlakları alttan ışık verir | `#c2602a` |
| 4 Kristal Derin | lotus su paletinin soğuk ucu | `#1b2a36` `#49616f` `#9bcce6` | soğuk parıltı, kristal ışık lekeleri | `#4f8db0` |
| 5 Sis Kalesi | avlu + yoğun sis katmanı | avlu paleti + sis `#c3cbc8` | düşük kontrast, uzak bina siluetleri | `#8a9aa0` |
| 6 Son Mühür | sıcak dairesel zindan arenası | `#190f0a` `#692d1e` `#b78954` `#e0c788` | 4 meşale; zeminde özgün kırık yedigen mühür | `#692d1e` |
| 7 Peri Diyarı | lotus su + basamak taşları | `#9bcce6` `#cdc3ba` + lotus `#f2a6c4` | açık gök yansıması; vurgu `#3fb0b6` | `#3fb0b6` |

### Boss aileleri için görsel yön (19 eksik aile, TASLAK)

Adlar ve modeller hâlâ yok; O29 onayı bekleniyor. Ailelerin görünümü bölge sahnesinden gelir:
- **Bölge 3:** kor çatlaklı kabuk ve turuncu alttan ışık.
- **Bölge 4:** kristal çıkıntılar ve soğuk iç ışık.
- **Bölge 5:** sis içinde yarı saydam, kiremit-zırh.
- **Bölge 6:** arena halkasında, mühür parçası taşıyan.
- **Bölge 7:** su/lotus, pembe-camgöbeği vurgu.

## 3. Oyuna uygulanan: V29c boss menüsü (yalnız CSS)

**Yama:** `patch_v29c_kfs_ui.py`. Taban V29b `921954bc…`, sonuç V29c `cc71d1ad…`.
- Yalnız `</head>` öncesine bir `<style id="km29cKfsUi">` bloğu ekler.
- JS, kayıt anahtarı ve kayıt biçimi değişmez.
- Ters yama V29b'ye SHA eşit döner; `cmp` ile doğrulandı.

**Kapsam:** yalnız sekmeli boss menüsü (`#modalBody.km3106body:has(.km27tabs)`). Zafer ekranı ve öteki menüler değişmez.
- Parşömen zemin, köşe mürekkep lekeleri ve çift çerçeve.
- Ahşap başlık bandı; yuvarlak turuncu kapat/geri düğmeleri.
- Parşömen sekmeler; seçili sekme altın.
- Altın kenarlı açık kartlar; GİR/SAVAŞ için turuncu hap düğme, pasif düğme gri.
- Her bölge kartında bölgenin renk şeridi ve zemin tonu (tablo 2).
- Renkler oyunun var olan `--km-ui-*` değişkenleri. Bölge tonları palet_kfs.json'dan.

### Test (gerçek Chromium)

**`test_v29b.js` V29c üzerinde: 19/19 geçti**, 320/360/393/412 genişliklerinin her birinde; sayfa hatası 0. Sonuçlar `kanit/sonuc-*.json`.

**Görsel denetim** (`kanit/`): 412 ve 320 Gelişim, 360 Ekipman ve Kişisel sekmeleri. Önce hâli: `once-v29b-b2-menu-412.jpg`. Bulunan ve düzeltilen iki hata:
1. **Zemin koyu kaldı.** Çerçeve kuralı `#modal:not()×3 #modalBody` özgüllükte (2,3,0) idi ve parşömeni eziyordu. Bu yüzden koyu zeminde koyu yazı kalmıştı. Zemin kuralı `#app #modal.km3106open …` (3,3,0) yapıldı. `kanit_probe29c.js` hesaplanan stili okuyarak doğruladı.
2. **"Henüz ganimet yok."** satırı açık zeminde soluktu. Sınıfsız paragraflara mürekkep rengi verildi.

**Bilinen durum (değiştirilmedi):** Kişisel sekmede seviyesi yetmeyen ama erişimi açık görünen kartın düğmesi `.lock` gri filtresi yüzünden koyu turuncu görünüyor. Düğmenin açık/kapalı mantığı V27'den gelir ve bu yamada dokunulmadı.

**Android:** fiziksel cihaz yok, **BEKLİYOR**.

## 3b. V29d: bütün iç menüler (yalnız CSS)

**Ekran tipleri (47 ekran + 222 yazılı kayıt) ve oyundaki karşılıkları:**

| KFS ekran tipi | Görülen düzen | Kırık Mühür ekranları (V29d) |
|---|---|---|
| Parşömen iç panel | açık parşömen, koyu ahşap başlık bandı, sağ üstte kırmızı kapat | bütün `km231inventory` menüleri ve Demirci |
| Ay penceresi vitrini | daire içinde açık merkez + kaide; model ortada | Kahraman, Çanta, Kostüm ve Kanat vitrini |
| Liste kartı | açık kart, ince altın kenar; sağda turuncu eylem | Boss, Zindan, Görev, Etkinlik, Açılış yolu, Gelişim hedefleri |
| Halka yuvalı yükseltme (Arıt/Kader/Elmas) | merkez eşya çevresinde yuvalar | Demirci halkası, Kader; renkler parşömene uyarlandı |
| Izgara (çanta/depo) | açık gri-bej karo yuvalar | Çanta ve Depo ızgarası, kilitli yuva çizgili |
| Alt sekme şeridi | koyu bant, yuvarlak düğmeler, seçili turuncu | Çanta/Depo/Posta/Demirci/İlahi şeridi |
| Seviye/ödül satırları (Refah/Takvim) | satır kartı + sağda Al düğmesi | Etkinlik Ödüller ve Takvim |
| Savaş HUD'ı | koyu yarı saydam | **değişmedi** (KFS'de de koyu) |
| "Aldın" ödül gösterisi | koyu zemin, altın başlık | **değişmedi** (zaten koyu-altın) |

**Yöntem:**
1. Önce her ekrandaki koyu kutular otomatik listelendi (`araclar/koyu_kutu_bul.js`).
2. Tema yazıldı.
3. `araclar/kontrast_denetimi.js` her görünür metnin rengini ve gerçek zeminini ölçtü (WCAG: normal yazı 4.5, büyük yazı 3).
4. Düşük kalan her öğe düzeltilip ölçüm yeniden yapıldı.

**Sonuç:**

| Ölçüm | V29c (önce) | V29d |
|---|---:|---:|
| 12 ana ekran, 360 genişlik, düşük kontrast | 21 | **0** |
| 22 alt sekme, 360 genişlik | 22 | **0** |
| 34 ekran × 320/360/393/412 | — | **0** (sayfa hatası 0) |

V29d, V29b'den kalan okunmaz yazıları da düzeltti:
- Beceri açıklama kartında açık zemin üzerinde açık yazı (1.07).
- V29c'deki kilitli düğme yazısı (2.29).

**Değişmeyen ekranlar:** Giriş ekranı ve dünya HUD'ında V29c'ye göre **0 piksel fark** var (`araclar/hud_piksel.js`; tuval maskeli, menü kapalı).

**İşlev testleri (V29d):**
- B2 `test_v29b.js` 19/19, ×4 genişlik.
- XP `test_v29.js` 25/25 (360).
- Boss `test_v27.js` 44/44 (360).

**Kanıtlar:** `kanit/v29d/`.
- Kontrast JSON'ları (ana/alt × 4 genişlik; önce V29c).
- Ekran paftaları: `ana-ekranlar-360.jpg`, `alt-ekranlar-360.jpg`, `once-v29c-ana-*.jpg`.
- Test sonuçları.

**Yama:** `patch_v29d_kfs_tum.py`. Taban V29c `cc71d1ad…`, sonuç V29d `3bdb8a39…`.
- Ters yama V29c'ye SHA eşit döner.
- Paket: `releases/P0-V29d-KFS-Tum-Arayuz/`.

**Sınırlar:**
- Simge kutuları (beceri, kader taşı, demirci düğümü) koyu kaldı, yazıları açık. KFS'de de renkli yuvarlak simgeler var.
- Harita resmi ve 3B modeller değişmedi.
- Android fiziksel cihaz: **BEKLİYOR**.

## 4. Kopyalanmayanlar

Referanstaki şunlar hiçbir dosyaya girmedi:
- Karakterler, binekler, ikonlar ve logolar.
- Arayüz yazıları ve oyun adları ("Aldın", "Arıt", "Dost" gibi ekran metinleri), sunucu/oyuncu adları.
- Kılıç/karakter illüstrasyonları ve bulut-süs motiflerinin kendisi.

Panel köşelerindeki leke yalnız iki yumuşak radyal renk geçişidir; motif çizilmedi.

## 5. Sonraki (onay gerektirmeyen, sırada)

- ~~Aynı parşömen dilini öteki menülere yaymak~~ → V29d'de yapıldı.
- 222 ekranın kayıp görüntüleri gelirse aynı denetim araçlarıyla ikinci tur.
- Nadirlik renklerini eşya kartı çerçevesine bağlamak.
- Bölge sahnelerinin oyun içi çizimi: harita kamerası değişikliği büyük iş. 3B harita kabulü (DENETIM 3B) ve O29 ile birlikte ele alınmalı.
