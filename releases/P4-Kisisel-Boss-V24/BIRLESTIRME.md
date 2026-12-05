# P4 V24 TEST paketi — Kişisel boss doğrulaması ve boss ekranı düzeltmesi

Tek `index.html`. Zincir: V23 (`82211a0f…`, [paket](../P1-Akin-V23/BIRLESTIRME.md)) → [patch_boss_screen.py](../../qa/P4-Kisisel-Boss-Bileti/patch_boss_screen.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`). HTML CRC32 `e7e1b460`. [Rapor](../../qa/P4-Kisisel-Boss-Bileti/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71019797 | `ab7d0fd7a51dcc31ef523f50b65b612bb000450eb7118e284a6e7f65f0900a9c` |
| `Kirik_Muhur_P4_V24_TEST.zip` | 53183877 | `d7c899298f852de2c849316fb206fc8c2ea85cbfa649ab2d7e1e42fa9a6da108` |
| `…zip.part00` | 27000000 | `6d589af4a980fe9377d3fbef916d8344266cf538d10ba2be773f067289897440` |
| `…zip.part01` | 26183877 | `5f902ec1d3a288df8861766ba633d4b8020450b73d4e898875c53066b54161fc` |

- Parçaları birleştirmek için: `cat …part00 …part01 > …zip`. Parçalar 30 MB'ın altında.
- Drive: `Kirik_Muhur_V24_TEST_parcali` klasöründe 8 parça (7 MB) + `BIRLESTIRME_V24.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi.
