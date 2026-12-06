# P0 V27 TEST paketi: Boss Zindanları (Ekipman / Gelişim / Kişisel)

Paket tek bir `index.html` içerir.

- **Zincir:** V26 (`a01dd0bf…`, [paket](../P0-V26-XP-Gunluk-Sinir/BIRLESTIRME.md)) üzerine [patch_v27_boss.py](../../qa/V27-Boss-Zindanlari/patch_v27_boss.py) uygulanır.
- **Doğrulananlar:** ZIP CRC (`unzip -t`) temiz; parçalar birleşince ZIP ile bayt bayt aynı (`cmp`); ters yama V26'ya SHA eşit döner.
- **HTML CRC32:** `4656a936`. **Rapor:** [RAPOR.md](../../qa/V27-Boss-Zindanlari/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71047775 | `b7334fc14b631169209ba58073f4856a8c9837ba638be634384e160fba914741` |
| `Kirik_Muhur_P0_V27_TEST.zip` | 53192518 | `6d5e26941668bbe7c066609cc68240f22c8acf3d17bd039f4a33c4315b3df1b1` |
| `…zip.part00` | 27000000 | `7a9d47e8edf19bdc9c39522e28d83cc94ea0e53de928042f61aceab1ae1cc0f1` |
| `…zip.part01` | 26192518 | `483d138bdfda7aa85111435e238f159da4de644421e7ec65a7b93acbe45d5bfd` |

## Kullanım
- **Parçaları birleştirme:** `cat Kirik_Muhur_P0_V27_TEST.zip.part00 Kirik_Muhur_P0_V27_TEST.zip.part01 > Kirik_Muhur_P0_V27_TEST.zip` (her parça 30 MB altı).
- **Yeniden üretme:** `python3 qa/V27-Boss-Zindanlari/patch_v27_boss.py <V26 index.html> index.html` (V26 SHA kontrol edilir). Ücret listesi üçüncü argümanla JSON olarak değiştirilebilir.

## Değişmeyenler ve kayıt uyumu
- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi.
- Kayda yalnız isteğe bağlı `bz27` alanı eklendi. Eski kayıtlar açılır; kişisel boss hakkı 3→2, günlük bilet 6→4 (birikmiş bilet en çok 6, silinmez).
- Drive yedeği **yapılmadı** (53 MB paket bağlantı aracına parametre olarak geçirilemiyor); paket GitHub dalında.
