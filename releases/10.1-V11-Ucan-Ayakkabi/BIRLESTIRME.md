# 10.1 V11 TEST paketi — Uçan Ayakkabı

Tek `index.html`. Zincir: V10 (`a7bdaafd…`, [paket](../12.1-V10-Cevrimdisi/BIRLESTIRME.md)) → [patch_flying_shoes.py](../../qa/10.1-Ucan-Ayakkabi/patch_flying_shoes.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `93b984c7`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69995477 | `cf1ef934e84e1fb5a4a8a864ce830de08b0be27f6fe6661039f6db39df925c81` |
| `Kirik_Muhur_10_1_V11_TEST.zip` | 52435183 | `574f801c89f07957c325df71a0b92ebc7ee384d5381d9d52dfc555e3258625d3` |
| `…zip.part00` | 27000000 | `0ee0b3cd1e3d2e67cca16766366916414e67a2a5f98fc1baf8864f1929f82148` |
| `…zip.part01` | 25435183 | `ec52535832e9fedee0debfef97d0a7fbea72358f6e09f8e3975bfcc9a7afb330` |

Tam ZIP bölünmeden de bu klasörde: `Kirik_Muhur_10_1_V11_TEST.zip` (kullanıcı isteği, 05.12.2026; GitHub Releases bu oturumda kapalı). Parçalar eski yöntemle korunuyor.

`cat Kirik_Muhur_10_1_V11_TEST.zip.part00 Kirik_Muhur_10_1_V11_TEST.zip.part01 > Kirik_Muhur_10_1_V11_TEST.zip && unzip -t Kirik_Muhur_10_1_V11_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_10_1_V11_TEST.zip`. ZIP Drive'a yüklenmedi (52 MB araçla gönderilemiyor); hash notu Drive'a yazıldı. Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
