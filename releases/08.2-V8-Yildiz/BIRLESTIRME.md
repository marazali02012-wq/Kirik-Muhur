# 08.2 V8 TEST paketi — yıldız adı/renk kuralı tutarlılığı

Tek `index.html`. Zincir: V7 (`24c21db2…`, [paket](../08.1-V7-Malzeme/BIRLESTIRME.md)) → [patch_star_names.py](../../qa/08.2-Yildiz-Renk/patch_star_names.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `4a7246cf`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69981931 | `5b1eb20e9f1199a0cff7a04a66cf5bcab859d2cd3b4f2712738fb8d10b8e7f66` |
| `Kirik_Muhur_08_2_V8_TEST.zip` | 52429942 | `71c458b53003910cb5dc1b6f1085f8effb50231696d23a41b299a0ab25078351` |
| `…zip.part00` | 27000000 | `6b1cfcb46ae449bd46f4badcb8312cdfeb9fcaf9045fed5770469431e3556f29` |
| `…zip.part01` | 25429942 | `2af494caa50e1d4deb8c158cfdfce4fdbc3a50a5b1899fc4b1a6a8376fae7155` |

`cat Kirik_Muhur_08_2_V8_TEST.zip.part00 Kirik_Muhur_08_2_V8_TEST.zip.part01 > Kirik_Muhur_08_2_V8_TEST.zip && unzip -t Kirik_Muhur_08_2_V8_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_08_2_V8_TEST.zip`. Drive yüklemesi yapılmadı. Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
