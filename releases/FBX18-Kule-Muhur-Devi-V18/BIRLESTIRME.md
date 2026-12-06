# FBX18 V18 TEST paketi — Kule Mühür Devi 3D atlası

Tek `index.html`. Zincir: V17 (`f45f98a8…`, [paket](../G01-Rol-Pilot-V17/BIRLESTIRME.md)) → [patch_muhur_devi.py](../../qa/FBX18-Kule-Muhur-Devi/patch_muhur_devi.py). Yamanın girdisi `muhurdevi.py` ile üretilen kare klasörüdür. Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `31212ff2`. [Rapor](../../qa/FBX18-Kule-Muhur-Devi/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71265525 | `2b259175d786bfd874f0426fd19ebebc90ce6963bbad2bb96aec0db169987de1` |
| `Kirik_Muhur_FBX18_V18_TEST.zip` | 53382687 | `15ea3637522520a771d53b0e0927d92ae37687374a293415adade3a296b756f5` |
| `…zip.part00` | 27000000 | `14e9981709a70c6af71d41c640aaa60555c3563bb689393b4b41b3f8c4d6ded5` |
| `…zip.part01` | 26382687 | `8826a9a963ceeec7be647d16bce53b2ee4376d2c07049c430b8a2be28133c1ae` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V18_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V18.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi. Sanat onayı bekliyor.
