# G01 V22 TEST paketi — Etkinlik takvimi

Tek `index.html`. Zincir: V21 (`7d957fab…`, [paket](../G04-Odul-Merkezi-V21/BIRLESTIRME.md)) → [patch_calendar.py](../../qa/G01-Etkinlik-Takvimi/patch_calendar.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `2467cc3d`. [Rapor](../../qa/G01-Etkinlik-Takvimi/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71016420 | `1787949a773e2789654ac13cec35d018d23bad06538590c578c02fa4de290a49` |
| `Kirik_Muhur_G01_V22_TEST.zip` | 53182822 | `a365c2180ce538018c61c0a2504fc8aa257fc7c33665138ca73ec98e35f6b2e7` |
| `…zip.part00` | 27000000 | `1df7a72e00a22d97399c63672202c670004691a354cd3c70a08abc4b3fdff0e6` |
| `…zip.part01` | 26182822 | `0e6400b1ada7320e35bed9d966f7ccb1872fe5b579f78a5aae18404561f06807` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V22_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V22.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
