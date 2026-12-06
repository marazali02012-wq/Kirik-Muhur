# 12.1 V10 TEST paketi — Çevrim dışı eğitim

Tek `index.html`. Zincir: V9 (`30ad1b0b…`, [paket](../11.1-V9-XP-Zorluk/BIRLESTIRME.md)) → [patch_offline_training.py](../../qa/12.1-Cevrimdisi-Egitim/patch_offline_training.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `354d2106`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69990954 | `a7bdaafd405f24274bb0ef0976131e11c717b903eff9417e6f41eac1d1bb925d` |
| `Kirik_Muhur_12_1_V10_TEST.zip` | 52432694 | `d9cc3434c4358392b1b04c7c48ad1f356e21ba14d01c0d113fccb25412c014bc` |
| `…zip.part00` | 27000000 | `e5a4ab5f6dcaf9f7888e70b8da218296a915e4c7330740b439e2cfbc85bf0896` |
| `…zip.part01` | 25432694 | `b4955a55deba76ffd39faeebde5bc503f250b0c8aca9bccb86bdf05b62896a9b` |

Tam ZIP bölünmeden de bu klasörde: `Kirik_Muhur_12_1_V10_TEST.zip` (kullanıcı isteği, 05.12.2026; GitHub Releases bu oturumda kapalı). Parçalar eski yöntemle korunuyor.

`cat Kirik_Muhur_12_1_V10_TEST.zip.part00 Kirik_Muhur_12_1_V10_TEST.zip.part01 > Kirik_Muhur_12_1_V10_TEST.zip && unzip -t Kirik_Muhur_12_1_V10_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_12_1_V10_TEST.zip`. Drive yüklemesi yapılmadı (bağlantı salt okunur, 52 MB araçla gönderilemiyor). Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
