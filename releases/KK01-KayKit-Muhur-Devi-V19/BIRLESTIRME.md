# KK01 V19 TEST paketi — Mühür Devi KayKit tarzında

Tek `index.html`. Zincir: V18 (`2b259175…`, [paket](../FBX18-Kule-Muhur-Devi-V18/BIRLESTIRME.md)) → [patch_kaykit_devi.py](../../qa/KK01-KayKit-Muhur-Devi/patch_kaykit_devi.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `0eb2713f`. [Rapor](../../qa/KK01-KayKit-Muhur-Devi/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71004939 | `d8dd64e0924def597ad5f1c1b4a67b1c4ecf23e6608b0bcb66face4fcc3742a2` |
| `Kirik_Muhur_KK01_V19_TEST.zip` | 53179210 | `fdab1425135efe664df9b86be00e7944076143f8c9a1ebea914bc7ad911f07bb` |
| `…zip.part00` | 27000000 | `3110cd933249f1e2c166ec1febec10ded3e6ca4257a668df218f7e560ebbf882` |
| `…zip.part01` | 26179210 | `2bf5f3c2ba6e00bc6bb4a9c11b5500a05f560f4e6acfb9d64da906b7158b8637` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V19_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V19.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
