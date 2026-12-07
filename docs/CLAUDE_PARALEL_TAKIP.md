# Claude paralel iş takibi (yalnız `claude/new-session-asfkbr` dalında)
Devir: ChatGPT `handoff/claude-v30-20261207` @ `db98ca69`. P0 ChatGPT'de; Claude P0 dosyalarını değiştirmez. Hiçbir madde "ana oyuna alındı" veya "yayın hazır" değildir.

| İş | Durum | Kanıt / not |
|---|---|---|
| C01 EQ — doğrudan yalnız 2★, 1★ yok (istemci: boss, kule, kule günlük) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | [RAPOR](../qa/C01-Ekipman-Fuzyon/RAPOR.md), taban RED 5, aday 22/22 ×3 genişlik; HTML `e36b9f3a…` |
| C01 EQ — doğrudan yalnız 2★ (sunucu göç adayı) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | yerel PG16 RED 0/8 → GREEN 8/8; 3 eski test için ayrı yama (uygulanmadı) → 102/102 |
| C01 EQ — 2★ arz ekonomisi | İZOLE TEST GEÇTİ | [sim](../qa/C01-Ekipman-Fuzyon/sim/EKONOMI_2YILDIZ.md), yöntem A |
| C01 EQ — Ayrı Yıldız Füzyonu, 5 kırmızı 2★ → kırmızı 3★, makbuz | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | 360/393/412 ekran kanıtı |
| C01 EQ — Renk ekseni (göçsüz) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | O-C01-3 renk adı onayı açık |
| C01 EQ — Rün Taşı / pembe / prizmatik / pet / iç zırh tarif kataloğu | TEST ADAYI (üretime kapalı) | O-C01-5 açık; [araştırma](../qa/C01-Ekipman-Fuzyon/RUN_PRIZMA_ARASTIRMA.md) |
| C01 EQ — Peri100 ekipman devamlılığı (K25–K28) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | B16–B18/B18b; eşikler aday O-C01-P1 |
| C01 EQ — Mücevher/set bonusunun gerçek savaş etkisi | İZOLE TEST GEÇTİ | `c01_savas.js` 18/18 aday, 17/17 taban |
| C02 Boss kataloğu Sv1–500 + Peri (istemci = sunucu boss-v1∪v2) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | [RAPOR](../qa/C02-Boss-Zindan/RAPOR.md); parite 9/9 (taban RED 4); HTML `f8842e6e…` |
| C02 Bölge 1–7, ücret/VIP muafiyeti, B2 hakları, yeniden doğma | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | Chromium 20/20 × 320/360/393/412; taban RED 16 |
| C02 Kişisel Boss Sv20–500 (Peri hariç), bölge filtresi | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | G05/G10; görsel denetim hatası bulundu ve düzeltildi |
| C02 Sv500 ve Peri100 ganimeti (K24, K25–K28) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | O-C02-P1 eşikleri aday; sunucu adayı RED 1/5 → GREEN 5/5, paket 102/102 |
| C02 Yeni boss modelleri / özgün haritalar | AÇIK | mevcut görseller dönüşümlü; varlık işi ayrı |
| C03 Günlük 20 tur, 20 tur aktifliği, seçmeli sandık (yalnız tüketicisi açık malzeme) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | [RAPOR](../qa/C03-Ekonomi-Etkinlik/RAPOR.md); Chromium 25/25 × 320/360/393/412; taban RED 24/25 KALDI; HTML `2308856f…` |
| C03 7 günlük ve aylık giriş, kaçırılan turu geri kazanma (2 gün, %50) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | E12 zaman testleri; değerler ADAY O-C03-P1/P5 |
| C03 Dükkân (oyun içi altın/toz, kota; VIP kotası yalnız sunucu kuralı) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | E07/E08/E09b; ödeme ve VIP satışı yok |
| C03 Etkinlik ekranına ödül ve takvim bölümleri (mevcut KM3131/km204/km205 korunur) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | E09c/E09d, E13; görsel denetim 3 bulgu düzeltildi |
| C03 Ekonomi simülasyonu 7/30/90 gün, F2P–VIP, toz fazlası, kapı özü dengesi | İZOLE TEST GEÇTİ | [sim](../qa/C03-Ekonomi-Etkinlik/sim/sonuc_c03.md); ilk değerler %90 taşıyordu → u birimiyle %4–15 |
| C03 Sunucu doğrulaması (20 tur makbuzu, dükkân/VIP kotası) | AÇIK | O-C03-S1 |
| C03 E11 yeniden yükleme kaybı (O-C03-T1) | KÖK NEDEN BULUNDU · düzeltme KABUL BEKLİYOR | Yük altında 1/60 yeniden üretildi: son katı kaydın localStorage yazımı yeni belgeye ulaşmadı, IndexedDB yansısı da bitmedi → açılış bir önceki kaydı aldı. Temel kayıt katmanı (V3.28) yarışı; C03/C04 mantığı değil. [C04 RAPOR §4](../qa/C04-XP-Farm-Iksir-Zindan/RAPOR.md) |
| C04 Deneyim İksiri ×1,5 / Büyük ×2 (av, XP zindanı, XP arenası), Çiftlik Kartı (ilk 480 dk ×2) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | [RAPOR](../qa/C04-XP-Farm-Iksir-Zindan/RAPOR.md); Chromium 21/21 × 320/360/393/412; taban RED 1/21; HTML `532e129d…` CRC 9a4dee12; ZIP `47199405…` CRC e9020f40 |
| C04 Seviye ödülleri (25'in katları), XP zindanı/arena ustalığı, dükkân bölümü (A1 kotası) | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | F03/F08/F12/F13; gerçek XP arenası ve zindanı koşusu; değerler ADAY O-C04-P1…P6 |
| C04 XP temposu simülasyonu (V29 modeli üstüne) | İZOLE TEST GEÇTİ | [sim](../qa/C04-XP-Farm-Iksir-Zindan/sim/sonuc_c04.md); ilk aday Sv500'ü %32–42 kısaltıyordu → A1 %19–28 |
| C04 Sunucu doğrulaması (iksir/kart envanteri, VIP kart kotası) | AÇIK | yalnız istemci adayı; fiziksel Android BEKLİYOR |
| C05 Pet/binek/kanat evrim becerileri (Evre 2/4/6/8/10, 15 beceri) ve evrim yolu paneli | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | [RAPOR](../qa/C05-Pet-Binek-Kanat-Evrim/RAPOR.md); Chromium 12/12 × 320/360/393/412; taban RED 1/12; gerçek tick/baseStats/deal ölçümü; HTML `fec62af4…` CRC c72ed8ad; ZIP `6b84aad1…` CRC f749ea7e; yeni kayıt alanı yok |
| C05b Pet ekipmanı (5 yuva, ayrı çanta, geliştirme/yıldız/füzyon/ayrıştırma), binek ekipmanı + Ay Kristali, 3 aktif beceri, VIP haftalık Çiftlik Kartı | İZOLE TEST GEÇTİ · KABUL BEKLİYOR | [RAPOR](../qa/C05b-Yoldas-Ekipman-Aktif/RAPOR.md); Chromium 16/16 × 320/360/393/412 (tek tek); taban RED 1/16; sim: tam ekipman güç +%5,6, VIP B `[0,0,0,0,1,1,2,2,3,3,3]` (VIP10 ≤ %4,84 XP); regresyon C01 22, savaş 19, C02 20, C03 25, C04 21, V27 44, V29b 19, yoldaş 10; C05 10/12 (H01/H06 beklenen değişiklik); HTML `b92c66bc…`, ZIP `ed324c8c…` |
| C05b kalanlar: pembe nadirlik/özel füzyon taşı, özgün yoldaş modelleri | AÇIK | Kaynak/etkinlik kararı kullanıcıda |
| C06 Çevrim içi hazırlık: yoldaş ekonomisi sunucu adayı (4 tablo, 7 RPC, boss ödül tetikleyicisi, sunucu VIP haftalık kart) | İZOLE TEST GEÇTİ (yerel PG16) · KABUL BEKLİYOR · A0 ENGELLİ (gerçek Supabase yok) | [RAPOR](../qa/C06-Cevrimici-Hazirlik/RAPOR.md); RED 0/9 → GREEN 9/9 → down 0/9; online paketi 101/102 (N05 tablo sayısı; beklenti yamasıyla 102/102); `online/` değişmedi; O-C06-I1 aktarım politikası onay bekliyor |
| C07 Lonca sunucu adayı: üyelik/roller, ortak depo (24 sa, onay, denetim), kasa, bağış, görev (sunucu olayı), KP mağazası, lonca bossu (zorluk, hasar tavanı, haftalık ödül sınırı) | İZOLE TEST GEÇTİ (yerel PG16) · KABUL BEKLİYOR · A0 ENGELLİ | [RAPOR](../qa/C07-Lonca/RAPOR.md); RED 0/10 → GREEN 10/10 → down 0/10; online paketi + C06 + C07 101/102 (N05 sayısı; beklenti yamasıyla 102/102); C06 9/9; sim kök neden: sabit boss bedeli küçük loncayı kilitliyordu → üye ölçekli; RED TEAM: lonca değiştirerek ikinci ödül kapatıldı; istemci ekranı A0 sonrası (AÇIK) |

Fiziksel Android, bulut Supabase ve iki cihaz testleri: **yok / BEKLİYOR**.
