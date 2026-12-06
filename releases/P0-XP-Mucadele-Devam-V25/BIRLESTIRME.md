# P0 V25 TEST paketi — XP Arenası / XP Zindanı: kaldığın yerden devam

Tek `index.html`. Zincir: V24 (`ab7d0fd7…`, [paket](../P4-Kisisel-Boss-V24/BIRLESTIRME.md)) → [patch_resume.py](../../qa/P0-XP-Mucadele-Devam/patch_resume.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), ters yama V24'e bayt eş. HTML CRC32 `8bf9a801`. [Rapor](../../qa/P0-XP-Mucadele-Devam/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71025941 | `9625eaefbc98244b3012359615c233f3f130f2f38299dd142d54422f2d4add32` |
| `Kirik_Muhur_P0_V25_TEST.zip` | 53185214 | `01fe7dee486fbbf3f6de7ceb0ed3de2340eee38df44a4ebac45c9fc558344689` |
| `…zip.part00` | 27000000 | `ef81cd676abb279021a7f8bf0f430e527498b0d8d159802dfaed75bfca5706c2` |
| `…zip.part01` | 26185214 | `f43905412af90a847299ce5f6737e2ca91e0f5ab1d833fe25d37ea15ddb1fa3e` |

- Parçaları birleştirmek için: `cat …part00 …part01 > …zip`. Parçalar 30 MB'ın altında.
- Drive: `Kirik_Muhur_V25_TEST_parcali` klasöründe 7 MB parçalar + `BIRLESTIRME_V25.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi. Kayda yalnız yeni isteğe bağlı alan `resume1105` eklendi (eski kayıtlar olduğu gibi açılır).
