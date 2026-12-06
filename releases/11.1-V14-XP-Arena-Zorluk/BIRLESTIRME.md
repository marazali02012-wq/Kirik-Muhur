# 11.1 V14 TEST paketi — XP Arenası zorlukları

Tek `index.html`. Zincir: V13 (`1ff98dc8…`, [paket](../12.2-V13-Gunluk-Av/BIRLESTIRME.md)) → [patch_xp_arena_difficulty.py](../../qa/11.1-XP-Arena-Zorluk/patch_xp_arena_difficulty.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `54071c91`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 70008348 | `493397f22c58dda0d6c6cabe9a4d461f23ccec2b5bd3a0a52c761bc37eb85fd7` |
| `Kirik_Muhur_11_1_V14_TEST.zip` | 52440591 | `6fe7bfa034aa88a8aba3d233c5b9810046b422ea8da0a355616260fb4bf2f3df` |
| `…zip.part00` | 27000000 | `45808b4b812cd03e0c7d1fb7ea9c60c55baa6b46c6e62b1db5e921d64c3e188a` |
| `…zip.part01` | 25440591 | `98745ca5f32ccaf99c09ff85a93c4633620b458a170f4068286e7789e7343ee6` |

Tam ZIP bölünmeden bu klasörde; parçalar eski yöntemle de korunuyor (`cat …part00 …part01 > …zip`, Windows `copy /b`). Drive: `Kirik_Muhur_V14_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V14.txt`. Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
