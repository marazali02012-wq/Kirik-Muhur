# G04 V21 TEST paketi — Ödül merkezi tamamlama (Uçan Ayakkabı tavanı, seviye ödülleri, posta)

Tek `index.html`. Zincir: V20 (`83290b9f…`, [paket](../G04-Odul-Merkezi-V20/BIRLESTIRME.md)) → [patch_reward_centre_v21.py](../../qa/G04-Odul-Merkezi/patch_reward_centre_v21.py). Doğrulananlar: ZIP CRC (`unzip -t`), parça birleştirme (`cmp`), HTML SHA-256. HTML CRC32 `ff37535e`. [Rapor](../../qa/G04-Odul-Merkezi/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71011780 | `7d957fab4461e4994f97b41cc879e60a528e23afb22d65ad093bc8868a1d5386` |
| `Kirik_Muhur_G04_V21_TEST.zip` | 53181095 | `e4aaff78d534d15eae147adf1b986bb1b3828647d3b54ef1ea3b9958a0729b3f` |
| `…zip.part00` | 27000000 | `d7332d595c8fe68d3940742a655b619baaf7d078765662d8b36f0c899293511d` |
| `…zip.part01` | 26181095 | `744ae9832f701e86a9a96f9e10076bc99739d27b90b1af5790e3e730164b54c3` |

- Tam ZIP bölünmeden bu klasörde duruyor. Parçalar 30 MB'ın altında.
- Parçaları birleştirmek için: `cat …part00 …part01 > …zip` (Windows'ta `copy /b`).
- Drive: `Kirik_Muhur_V21_TEST_parcali` klasöründe 8 parça (7 MB, `.p00`–`.p07`) + `BIRLESTIRME_V21.txt`.
- Ana dal, ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi.
