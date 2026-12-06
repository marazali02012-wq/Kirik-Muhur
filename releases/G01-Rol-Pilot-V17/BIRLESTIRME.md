# G01 V17 TEST paketi — Rol pilotu (Kahraman ekranı ikonları)

Tek `index.html`. Zincir: V16 (`29868a82…`, [paket](../FBX15-P0-XP-Giris-Iadesi-V16/BIRLESTIRME.md)) → [patch_g01_role.py](../../qa/G01-Rol-Pilot/patch_g01_role.py) (D05 WebP SHA-256 `05d82d3e…`). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `d833ce6c`. [Rapor](../../qa/G01-Rol-Pilot/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 70027760 | `f45f98a810e49968011df0c2a0516d96bb3b590075183afafab8c813501653cb` |
| `Kirik_Muhur_G01_V17_TEST.zip` | 52450803 | `f03ea69a2737b5117b4fb4fea337b89ad7688361792717e699d49d2835ebe2a5` |
| `…zip.part00` | 27000000 | `09c2c531555ec485e70d9a206553b7b1cb4d6db4a54a860f054006a02415994b` |
| `…zip.part01` | 25450803 | `b0fc3bcc88ffa6b11b00955db86549656c35c2f0263ce32957347ab63e9c6813` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V17_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V17.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
