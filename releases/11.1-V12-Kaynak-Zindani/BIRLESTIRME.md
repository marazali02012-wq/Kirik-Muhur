# 11.1 V12 TEST paketi — Kaynak zindanı (Hazine Mahzeni)

Tek `index.html`. Zincir: V11 (`cf1ef934…`, [paket](../10.1-V11-Ucan-Ayakkabi/BIRLESTIRME.md)) → [patch_resource_vault.py](../../qa/11.1-Kaynak-Zindani/patch_resource_vault.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `b1b808cd`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69999510 | `5afc79d8bc315a9412a0f595bc745958628a15bfa8c59b16ad705cba42873b7c` |
| `Kirik_Muhur_11_1_V12_TEST.zip` | 52437035 | `1c90f86301cbb586d39851eff2ae9af65eea58e513f16576ec44ce86f0658c4a` |
| `…zip.part00` | 27000000 | `237493be14071fcfbea0d002179ee240e706cc1d60cca4b520d7bb1d2bdf3c6d` |
| `…zip.part01` | 25437035 | `de5f936bc6df5f943e6a9fb840431dfcfb173225f89cc4356a2ba9b2cec1aaa3` |

Tam ZIP bölünmeden de bu klasörde: `Kirik_Muhur_11_1_V12_TEST.zip` (kullanıcı isteği, 05.12.2026; GitHub Releases bu oturumda kapalı). Parçalar eski yöntemle korunuyor.

`cat Kirik_Muhur_11_1_V12_TEST.zip.part00 Kirik_Muhur_11_1_V12_TEST.zip.part01 > Kirik_Muhur_11_1_V12_TEST.zip && unzip -t Kirik_Muhur_11_1_V12_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_11_1_V12_TEST.zip`. ZIP Drive'a yüklenmedi: bağlayıcı her çağrıda en çok yaklaşık 7,5 MB taşıyor. Hash notu Drive'a yazıldı. Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
