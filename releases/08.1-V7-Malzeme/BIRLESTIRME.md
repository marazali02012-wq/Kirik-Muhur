# 08.1 V7 TEST paketi — malzeme tablosu doğruluğu

Tek `index.html`. Zincir: V6 (`887ed0ec…`, [paket](../08.1-V6-Nitelik/BIRLESTIRME.md)) → [patch_material_truth.py](../../qa/08.1-Malzeme-Tablosu/patch_material_truth.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `0ecf7a34`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69981930 | `24c21db2d508be520e4e8ab8ed302094f85640cb551b827617d03c345f61f1d6` |
| `Kirik_Muhur_08_1_V7_TEST.zip` | 52429940 | `71f61706e4ad7d78340f455b965a9702ff68431db0317e4486b1232d20369950` |
| `…zip.part00` | 27000000 | `8eae346539610e31f0d082279dca19e632ee96c19d41ea2ec855406b51f857df` |
| `…zip.part01` | 25429940 | `2f54d91119dd7258ede62e172d5499fa1f4fb326a87941400b3a0e445e30e6cb` |

`cat Kirik_Muhur_08_1_V7_TEST.zip.part00 Kirik_Muhur_08_1_V7_TEST.zip.part01 > Kirik_Muhur_08_1_V7_TEST.zip && unzip -t Kirik_Muhur_08_1_V7_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_08_1_V7_TEST.zip`. Drive yüklemesi yapılmadı (oturumda Drive erişimi yok). Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
