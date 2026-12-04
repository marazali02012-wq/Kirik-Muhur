# FBX15 / P0–Q03: Av bölgesinde eski doğma noktası yerine canlı hedef

Aktif dal: `kirik-muhur-3-224-superpowers-qa`. Baz commit: `f846b6bc29fb05f5f07222e2a998970a4c7e4a75`. Bu raporun commit SHA'sı GitHub başlığında. Değişen oyun dosyası `index.html`: `mapTravelTick` içindeki yan-av rota devri. Ekte hash kilitli kaynak yaması, çalıştırıcılar ve gerçek kareler var. Yapay veya çizilmiş kanıt yok.

## Referans, kök neden ve seçim

[Resmî Kung Fu Saga mağazası](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt), [oyuncunun bölüm 5 saha kaydı açıklaması](https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b) ve [073 ekranının kullanıcı referans denetimi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/e826d1e223a3d7e11a56c2c3898cf353bf5b3cac/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md) aktif av hedefinin sayaçla birlikte açık olmasına referans. [Oynanış videosu](https://www.youtube.com/watch?v=QtlxKV1JyAc) bu tur tarayıcıda oynatılmadı; kare doğrulaması iddia edilmez. Varlık kopyalanmadı.

Eski oyunda Diken Sürüsü 2/3 iken yakındaki yaşayan kurt haritada x490'da görünüyordu. DEVAM ET'in kullandığı sabit spawn rotası x1040'a ayarlanıyor, olası dövüşü rota bitene kadar bekletiyordu. Seçenekler: etiketi uzak spawn'a yöneltmek (sorunu gizler); her karede manuel rota nesnesini güncellemek (iki yürüyüş sistemi yarışır); aktif avın hedef bölgesine ulaşıldığında sabit rotayı mevcut canlı-hedef savaşına devretmek (seçildi). Bölge dışı rota korunur; teslim, toplama ve manuel harita rotalarının koşulları değişmedi.

## TEST ve /GÖRSEL-DENETİM

- Gerçek Chromium (çevrimdışı, dokunmatik): eski 393×852, yeni 393×852 ve 360×800. Kontrollü 2/3 profilde ölü Diken Kurdu, yakında yanlış tür ve yaşayan doğru tür konumlandırıldı. Kullanılan yalnız gerçek HUD dokunuşu, savaş vuruşu ve yürüme; başarı hâli elle yazılmadı. Eski rota x1040 ve hedef kilidi yok; yeni otomatik kilit canlı `thorn2`, sabit rota yok. Duraklama pozisyonu ve 2/3 sayacı sabit; devam, doğru vuruş → 3/3 → Gözcü Nera, +110 teslim altını ve tek makbuz; yenilemede aynı makbuz ve toplam altın.
- İlk yeni testte otomatik alan saldırısı yanlış türü yan hasarla öldürdüğü için tek hedef dışı canın değişmeme varsayımı geçmedi. Tek hedef deneyinde otomatik alansal beceriler ve pet kapatıldı; yanlış türün canı değişmedi. Alan saldırısına veya pet koduna dokunulmadı. İlk eski testin Playwright çağrı hatası giderildi; eski oyun hatası ve gerçek HUD DURDUR etiketi yeniden doğrulandı.
- Ayrı köy→orman regresyonu: 1/3 av rotası normal geçidi yürüdü, ormana girişte rota canlı `km366thorn4` hedefine devredildi, sayaç 1/3 kaldı. Doğal/sentetik 16 ana, 12 yan profil yeni HTML'de açıldı ve 31 JS sözdizimi geçti.
- [Gerçek önce/sonra/ödül kareleri](once-sonra-av.jpg); sağda oyuncunun 110 altın, 140 XP, 3 ruh tozu ödül ekranı. Replica imgdiff/MIT sadece aynı oyunun hedef çubuğu bölgesini karşılaştırır; farklı oyun görsel kalitesinin ölçüsü değildir. Araçlar: Chromium, Playwright/Apache-2.0, Node, Python, Pillow/HPND. Fiziksel Android testi değil.

## Tam yedek ve sıradaki adım

- [Tek index.html test ZIP'i](https://drive.google.com/file/d/1nPDE8XRBuWSufsUA1UpjHtZzEL56D6Pq/view) 52.427.722 bayt. ZIP SHA-256 `d90dd6d422fb53349bb04c6137fef9c124d330e2218325bd2ff2bbb02d830ba6`. HTML SHA-256 `36da3e8bff08d877dbe65d6ee380d459ee9a5f9de7ba02152494752b432888d7`. Drive geri indirme ve CRC doğrulandı.
- [Ayrı 16 ana/12 yan sentetik test kaydı](https://drive.google.com/file/d/139hjGeMVkvniYpK7o3PcSkiu9P4RG7HD/view). SHA-256 `d8de7b5679b011f09651147869be50a350fb6de836ff4f3197342a10cc274c16`. Oyuncu kaydı değil.
- Sırada duraklatılmış av ortasında uygulama kapanışı ve yeniden açılış: ilerleme, seçimin korunması ve otomatik savaşın kendi kendine başlamaması. Fiziksel Android ayrı açık. Genel Q03/P0 kabulü işaretlenmedi; ana dal, P1/Kule Kat 4 ve yayın değişmedi.

Toplama regresyonu (393×852): ilk koşu dom panelini oyun state değişiminden bir kare önce okudu, 2/3 metni geçici olarak kaldı; çalıştırıcı gerçek 3/3 HUD metnini bekleyecek şekilde düzenlendi. Aynı oyunda tekrar: durdur/sürdür, Otacı Lin'e dönüş, tek +70 altın, yeniden açılış geçti. Oyun dosyasına bu regresyon için yeni değişiklik yapılmadı.
