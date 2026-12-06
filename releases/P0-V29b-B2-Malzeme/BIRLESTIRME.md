# P0 V29b TEST paketi: V29 + B2 gerçek malzemeleri

Paket tek bir `index.html` içerir.

- **Zincir:** V27 → [patch_v29_xp.py](../../qa/V29-XP-Siralama/patch_v29_xp.py) → V29 (`c950fd3e…`) → [patch_v29b_b2.py](../../qa/V29b-B2-Malzeme/patch_v29b_b2.py).
- **Doğrulananlar:**
  - ZIP CRC (`unzip -t`) temiz.
  - Parçalar birleşince ZIP ile bayt bayt aynı (`cmp`).
  - Ters yama V29'a SHA eşit döner.
- **HTML CRC32:** `eaba44d5`. **Rapor:** [RAPOR.md](../../qa/V29b-B2-Malzeme/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71054225 | `921954bc61fa82c4ef51de188cd03b5e874b2032e1e959719a5e2efcf2d62b2b` |
| `Kirik_Muhur_P0_V29b_TEST.zip` | 53241625 | `acf55bbbf29aee5746c6f82dfc6f482e5fe917816cb0e3a99eef5f99fda43049` |
| `…zip.part00` | 27000000 | `1e4b50a48754d88cb4632eb74ba603650c36854cdd3aba32ce4586330251ee6b` |
| `…zip.part01` | 26241625 | `39a1e137b0a0eac2830e4d9da4ee3fc460b6449f3def6042efdf6934b74afda6` |

- **Birleştirme:** `cat Kirik_Muhur_P0_V29b_TEST.zip.part00 Kirik_Muhur_P0_V29b_TEST.zip.part01 > Kirik_Muhur_P0_V29b_TEST.zip`
- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi. Kayda yalnız isteğe bağlı `mat29` alanı eklendi.
