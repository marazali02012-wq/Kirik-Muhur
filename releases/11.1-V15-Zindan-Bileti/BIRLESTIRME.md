# 11.1 V15 TEST paketi — Zindan bileti (Sınav Mührü)

Tek `index.html`. Zincir: V14 (`493397f2…`, [paket](../11.1-V14-XP-Arena-Zorluk/BIRLESTIRME.md)) → [patch_dungeon_ticket.py](../../qa/11.1-Zindan-Bileti/patch_dungeon_ticket.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `11fbc185`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 70016117 | `dd4224a4027f0faaff8678e2493dbaee1a042922802f9537eb6150a2b386e2d4` |
| `Kirik_Muhur_11_1_V15_TEST.zip` | 52443114 | `075abf38bb6b1f01f4877fdc9a0c8e7ff39106874365f9050e8aae2fb5d01fff` |
| `…zip.part00` | 27000000 | `88be29ce63cb7cea83e4c38db9bab29cce87c2fbec93238db99d1880ad2fd6c6` |
| `…zip.part01` | 25443114 | `daac90089988002aa73f3b68c84239e89bf3a90c808acec3e2dbf0106c824ae6` |

- Tam ZIP bölünmeden bu klasörde duruyor.
- Parçalar eski yöntemle birleştirilebilir: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V15_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V15.txt`.
- Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
