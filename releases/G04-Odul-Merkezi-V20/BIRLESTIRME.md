# G04 V20 TEST paketi — Ödül merkezi (süresi geçen ödüller, Hepsini al)

Tek `index.html`. Zincir: V19 (`d8dd64e0…`, [paket](../KK01-KayKit-Muhur-Devi-V19/BIRLESTIRME.md)) → [patch_reward_centre.py](../../qa/G04-Odul-Merkezi/patch_reward_centre.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `68c7eaeb`. [Rapor](../../qa/G04-Odul-Merkezi/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71009966 | `83290b9f259583bf4fbdbd86c71d6d57ff0ebb127465c0db118b4123a6b90d82` |
| `Kirik_Muhur_G04_V20_TEST.zip` | 53180896 | `bb504764aebc3a6c0e74eda4c9b67a13ebb80f31d7d4fe613c8cd8cca325ddf5` |
| `…zip.part00` | 27000000 | `e01e92ebb8a1fdd3db50502458148c46488b12c51f8b4afc7c4545554964aca4` |
| `…zip.part01` | 26180896 | `8601241e19737c957016ea8c57757a61c4010b76e448fc6030436268295822a5` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V20_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V20.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
