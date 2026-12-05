# 12.2 V13 TEST paketi — Günlük av emirleri

Tek `index.html`. Zincir: V12 (`5afc79d8…`, [paket](../11.1-V12-Kaynak-Zindani/BIRLESTIRME.md)) → [patch_daily_hunt.py](../../qa/12.2-Gunluk-Av/patch_daily_hunt.py). ZIP CRC (`unzip -t`), parça birleştirme (`cmp`) ve HTML SHA-256 doğrulandı. HTML CRC32 `f8117b08`.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 70007742 | `1ff98dc805d72fb36a0191c5be3ef95293aaa33e482e5ff926e971d897806952` |
| `Kirik_Muhur_12_2_V13_TEST.zip` | 52440358 | `400cde1e330fd417f79d3377decadc2601a0872b401379e1b74cdc5ca2c1452b` |
| `…zip.part00` | 27000000 | `642b4c1b203a4bd071bf08be61a5bbf01817614475f2bb673e8462d636e433f2` |
| `…zip.part01` | 25440358 | `d875911cb6122e74ffda809ce7b06de37165e2de8909bc70cdd37dd26d910bac` |

Tam ZIP bölünmeden bu klasörde. Parçalar eski yöntemle de korunuyor:
`cat Kirik_Muhur_12_2_V13_TEST.zip.part00 Kirik_Muhur_12_2_V13_TEST.zip.part01 > Kirik_Muhur_12_2_V13_TEST.zip && unzip -t Kirik_Muhur_12_2_V13_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_12_2_V13_TEST.zip`.
Drive'da 7 MB'lık parçalar ve birleştirme notu: "Kirik_Muhur_V13_TEST_parcali" klasörü. Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
