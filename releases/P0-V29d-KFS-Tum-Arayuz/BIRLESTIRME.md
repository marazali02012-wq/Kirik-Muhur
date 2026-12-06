# P0 V29d TEST paketi: V29c + KFS arayüz dili, bütün iç menüler (yalnız CSS)

Paket tek bir `index.html` içerir.

- **Zincir:** V27 → V29 → V29b (`921954bc…`) → V29c (`cc71d1ad…`) → [patch_v29d_kfs_tum.py](../../qa/V29-Gorsel-Icerik/patch_v29d_kfs_tum.py) → V29d.
- **Doğrulananlar:**
  - ZIP CRC (`unzip -t`) temiz.
  - Parçalar birleşince ZIP ile bayt bayt aynı (`cmp`).
  - Ters yama V29c'ye SHA eşit döner.
  - Kontrast denetimi 34 ekran × 4 genişlikte 0 sorun.
  - Testler: B2 19/19 ×4, XP 25/25, boss 44/44.
  - Giriş ekranı ve HUD'da 0 piksel fark.
- **HTML CRC32:** `f3d3f037`. **Rapor:** [GORSEL_ICERIK.md](../../qa/V29-Gorsel-Icerik/GORSEL_ICERIK.md) §3b.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71067125 | `3bdb8a39b6bafe36231f6bd209236af60e2a8b2848e53880d6c25d3c75752f1e` |
| `Kirik_Muhur_P0_V29d_TEST.zip` | 53199320 | `9b9b2eb02366d112c849d5f954ea7ac31ce2ccc973341c42e348189d266beb63` |
| `…zip.part00` | 27000000 | `c4b17d2df9ea14962e5612ac8c2c730957ba9477be7f0db0da245d87a91330c1` |
| `…zip.part01` | 26199320 | `6687134c2ef512695b2313e7a103962b8a8177770173393cbfff2449e20e5c5b` |

- **Birleştirme:** `cat Kirik_Muhur_P0_V29d_TEST.zip.part00 Kirik_Muhur_P0_V29d_TEST.zip.part01 > Kirik_Muhur_P0_V29d_TEST.zip`
- Ana dal, ana `index.html`, kayıt anahtarı, kayıt biçimi ve canlı sürüm değişmedi.
- Android fiziksel test: **BEKLİYOR**.
