# 11.1 V9 TEST paketi — XP Zindanı dört zorluk

Tek `index.html`. Zincir: V8 (`5b1eb20e…`, [paket](../08.2-V8-Yildiz/BIRLESTIRME.md)) → [patch_xp_difficulty.py](../../qa/11.1-XP-Zindan-Zorluk/patch_xp_difficulty.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `e23ae2b3`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69985426 | `30ad1b0b678120f139573ec9e7407ddb06aa0f11ab37ad6e48725a9cd806e9fc` |
| `Kirik_Muhur_11_1_V9_TEST.zip` | 52431444 | `5548e64558d50590a6df38f7b1924a73e8d181bde544ca90bfa0cee8928431a5` |
| `…zip.part00` | 27000000 | `aa2fdb380b469c7169f65753fdba7217092330d36d8916ec6b347e00691cafac` |
| `…zip.part01` | 25431444 | `74a12fff1cd840dfc074606e51b11112ab4d633c520e0510b575897ef5e52498` |

`cat Kirik_Muhur_11_1_V9_TEST.zip.part00 Kirik_Muhur_11_1_V9_TEST.zip.part01 > Kirik_Muhur_11_1_V9_TEST.zip && unzip -t Kirik_Muhur_11_1_V9_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_11_1_V9_TEST.zip`. Drive yüklemesi yapılmadı. Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
