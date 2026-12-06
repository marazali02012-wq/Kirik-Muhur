# P0 V29c TEST paketi: V29b + KFS arayüz dili (boss menüsü, yalnız CSS)

Paket tek bir `index.html` içerir.

- **Zincir:**
  - V27 → [patch_v29_xp.py](../../qa/V29-XP-Siralama/patch_v29_xp.py) → V29.
  - V29 → [patch_v29b_b2.py](../../qa/V29b-B2-Malzeme/patch_v29b_b2.py) → V29b (`921954bc…`).
  - V29b → [patch_v29c_kfs_ui.py](../../qa/V29-Gorsel-Icerik/patch_v29c_kfs_ui.py) → V29c.
- **Doğrulananlar:**
  - ZIP CRC (`unzip -t`) temiz.
  - Parçalar birleşince ZIP ile bayt bayt aynı (`cmp`).
  - Ters yama V29b'ye SHA eşit döner.
  - `test_v29b.js` 19/19 ×4 genişlik.
- **HTML CRC32:** `54c8b160`. **Rapor:** [GORSEL_ICERIK.md](../../qa/V29-Gorsel-Icerik/GORSEL_ICERIK.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71058220 | `cc71d1ad43854a425a664ac0d5d1c422a2baed1fc2b734cd08430ceffb74532f` |
| `Kirik_Muhur_P0_V29c_TEST.zip` | 53198163 | `d6a1ad0b078458b95c171aeb13aa0f3ec1c89b0c92f8614426917da02c09220b` |
| `…zip.part00` | 27000000 | `5ddc2bfe232c4e12df48d4919ce351e4abe9eaa778acdd81dae5afa8bddb0557` |
| `…zip.part01` | 26198163 | `30c80b2adda818ef48d8092b0611a65ace2ab612edeed1b331ede51203260caa` |

- **Birleştirme:** `cat Kirik_Muhur_P0_V29c_TEST.zip.part00 Kirik_Muhur_P0_V29c_TEST.zip.part01 > Kirik_Muhur_P0_V29c_TEST.zip`
- Ana dal, ana `index.html`, kayıt anahtarı, kayıt biçimi ve canlı sürüm değişmedi.
- Android fiziksel test: **BEKLİYOR**.
