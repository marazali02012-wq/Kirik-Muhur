# P1 V23 TEST paketi — Akın (temizlenmiş mahzenlerde hızlı tamamlama)

Tek `index.html`. Zincir: V22 (`1787949a…`, [paket](../G01-Etkinlik-Takvimi-V22/BIRLESTIRME.md)) → [patch_sweep.py](../../qa/P1-Akin-Hizli-Tamamlama/patch_sweep.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `256226e7`. [Rapor](../../qa/P1-Akin-Hizli-Tamamlama/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71019703 | `82211a0f051f236066f05224f45d7117b920993cd0d59fbc2e35ae6164059268` |
| `Kirik_Muhur_P1_V23_TEST.zip` | 53184262 | `6523442603a422d6939f7189fcf6c7592fa864d86c712233a76cf7ee40c59506` |
| `…zip.part00` | 27000000 | `d1acf67e3108bdcd41fd3968f953c61d6ed6b743a102010fa037db9b235fac51` |
| `…zip.part01` | 26184262 | `400b273615f6a199ae48d3d6aa51b397feb615ae9410c52d5bf28d3a09cd649c` |

- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`). Parçalar 30 MB'ın altında.
- Drive: `Kirik_Muhur_V23_TEST_parcali` klasöründe 8 parça (7 MB) + `BIRLESTIRME_V23.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
