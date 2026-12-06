# P0 V30a TEST paketi: V29d + pet/binek/kanat uzun gelişim (TASLAK O41)

Paket tek bir `index.html` içerir.

- **Zincir:** … → V29d (`3bdb8a39…`) → [patch_v30a_yoldas.py](../../qa/V30-Yoldas/patch_v30a_yoldas.py) → V30a.
  - Yama deterministiktir: V29d'ye yeniden uygulandığında aynı SHA çıkar.
- **Değişiklik:**
  - Yoldaş ve kanat tavanı 10 → açık tavan clamp(⌊Sv/5⌋, 10, 100).
  - 10, 20, …, 90. seviyelerde evrim kapısı açılır ve 3·evre öz ister (toplam 135).
  - Sv1–9 kuralları V29d ile **aynı** kalır.
  - Sv10 üstünde etki azalarak artar ve ruh tozu tüketimi büyür.
  - Ayrıntı: [EKONOMI_V30.md](../../qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md) §5.
- **Testler (gerçek Chromium, 360 px):**

  | Test | Sonuç |
  |---|---|
  | `yoldas_test.js` | **10/10** |
  | B2 `test_v29b.js` | 19/19 |
  | XP `test_v29.js` | 25/25 |
  | Boss `test_v27.js` | 44/44 |

  - Sayfa hatası 0.
  - Sunucu `npm test` 64/64.
  - Kanıt: `qa/V30-Yoldas/kanit/`.
- **HTML CRC32:** `eddcbb4a`

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71068864 | `7815ef66317328ad2419f8733a9d024656a0596effb5a584c7cda938e36f7b7d` |
| `Kirik_Muhur_P0_V30a_TEST.zip` | 53200065 | `eabc32594f27ea62fc496649d474568c8905393546678d0da6b2d9606d682466` |
| `…zip.part00` | 27000000 | `8a38c101fe4013dd54ba5b406119e986233650011bfbe5eb8e33425610f1d5de` |
| `…zip.part01` | 26200065 | `9eb6821da1392ba8e292c4bdc4d9ae2f0dc357c3e55c698539daf12b8864295d` |

- **Birleştirme:** `cat Kirik_Muhur_P0_V30a_TEST.zip.part00 Kirik_Muhur_P0_V30a_TEST.zip.part01 > Kirik_Muhur_P0_V30a_TEST.zip`
- **Değişmeyenler:** ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm.
  - Kayıt biçimi aynı alanları kullanır.
  - Eski kayıtlarda değer ≤10 olduğu için hepsi geçerli kalır.
  - Geri dönüş: V29d, >10 değerleri 10'a kırpar (veri kaybı yok, seviye kaybı var).
- Drive yedeği: **ENGELLİ** (önceki turlardaki gibi).
- Android fiziksel test: **BEKLİYOR**.
