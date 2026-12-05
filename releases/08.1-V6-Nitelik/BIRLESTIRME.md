# 08.1 V6 TEST paketi — üstün nitelik gösterimi

Tek `index.html`. Zincir: V5 (`82b30d82…`, [paket](../FBX15-P0-Q03-Gecit-PvE-HUD/BIRLESTIRME.md)) → [patch_tr_percent.py](../../qa/08.1-E04-Ust-Nitelik/patch_tr_percent.py). ZIP CRC, parça birleştirme ve HTML SHA-256 doğrulandı.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69981704 | `887ed0ecac9042441f78040f17e00ddd2a6042fdf18ebe53165fea04e2c57cac` |
| `Kirik_Muhur_08_1_V6_TEST.zip` | 52430311 | `5c962df60e268b6435e184c98647b6c95ae36540b8b2ec05129d6649239ae926` |
| `…zip.part00` | 27000000 | `eab793122a12b0710de1040e5ed037e63feff044427f1d7e30d29d00f105bc94` |
| `…zip.part01` | 25430311 | `a715905404534fffcae72857e58e3d369a78f183adc0727f2469bf2e6b212b2b` |

`cat Kirik_Muhur_08_1_V6_TEST.zip.part00 Kirik_Muhur_08_1_V6_TEST.zip.part01 > Kirik_Muhur_08_1_V6_TEST.zip && unzip -t Kirik_Muhur_08_1_V6_TEST.zip` · Windows: `copy /b …part00+…part01 Kirik_Muhur_08_1_V6_TEST.zip`. Drive yüklemesi yapılmadı.
