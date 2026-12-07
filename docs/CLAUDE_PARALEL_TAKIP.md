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
| C03 E11 yeniden yükleme tek gözlem (320 px) | AÇIK | O-C03-T1; 36 stres döngüsü 0 kayıp, kök neden doğrulanmadı |
| C04 XP, çevrim dışı çiftlik, iksir, zindan gelişimi | AÇIK | sırada |
| C05 Pet, binek, kanat, evrim, beceriler | AÇIK | sırada |

Fiziksel Android, bulut Supabase ve iki cihaz testleri: **yok / BEKLİYOR**.
