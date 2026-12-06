# FBX15 V16 TEST paketi — XP giriş hakkı iadesi

Tek `index.html`. Zincir: V15 (`dd4224a4…`, [paket](../11.1-V15-Zindan-Bileti/BIRLESTIRME.md)) → [patch_entry_refund.py](../../qa/FBX15-P0-XP-Giris-Iadesi/patch_entry_refund.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `7c43cf6c`. [Rapor](../../qa/FBX15-P0-XP-Giris-Iadesi/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 70019555 | `29868a824f805e1fe961547202be4026fb3d4b3aa5b0f39778d7e5346881c3fe` |
| `Kirik_Muhur_FBX15_V16_TEST.zip` | 52444700 | `5b6dd565939e9aad90b212694d211a35c4df27d54f5fd0f6580726bc3e0b4c4e` |
| `…zip.part00` | 27000000 | `f971b5631270d5fd9681df3f74191db0087bb68c2e63ef781af1a86b08d38e68` |
| `…zip.part01` | 25444700 | `fc3630c32995a10e4d60ee5124203be9a6713d0a13370b886cae21e903e8a42b` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V16_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V16.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
