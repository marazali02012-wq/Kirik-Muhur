# P0 V27 TEST paketi: Boss Zindanları (Ekipman / Gelişim / Kişisel)

Paket tek bir `index.html` içerir.

- **Zincir:** V26 (`a01dd0bf…`, [paket](../P0-V26-XP-Gunluk-Sinir/BIRLESTIRME.md)) üzerine [patch_v27_boss.py](../../qa/V27-Boss-Zindanlari/patch_v27_boss.py) uygulanır.
- **Doğrulananlar:** ZIP CRC (`unzip -t`) temiz; parçalar birleşince ZIP ile bayt bayt aynı (`cmp`); ters yama V26'ya SHA eşit döner.
- **HTML CRC32:** `5caed0f1`. **Rapor:** [RAPOR.md](../../qa/V27-Boss-Zindanlari/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71047744 | `d18a0218e0f0bbe3053e5691a2aabc2f2f1f18b35b831d06e4ed399e100c1f2d` |
| `Kirik_Muhur_P0_V27_TEST.zip` | 53192496 | `533e2fda0b02b02ba80cc51f5e04ff10995437e08e7b71c0ab51af8cc1da6ab7` |
| `…zip.part00` | 27000000 | `b3eb1aeb8e6827fa22e47f8a02db4d9a1853afac9211c632c8db859d1a30923b` |
| `…zip.part01` | 26192496 | `d376ceaedf1b1acdfc440a4f8da3f35aed61c495cffaa5baa07f75d48fd1024d` |

## Kullanım
- **Parçaları birleştirme:** `cat Kirik_Muhur_P0_V27_TEST.zip.part00 Kirik_Muhur_P0_V27_TEST.zip.part01 > Kirik_Muhur_P0_V27_TEST.zip` (her parça 30 MB altı).
- **Yeniden üretme:** `python3 qa/V27-Boss-Zindanlari/patch_v27_boss.py <V26 index.html> index.html` (V26 SHA kontrol edilir). Ücret listesi üçüncü argümanla JSON olarak değiştirilebilir.

## Değişmeyenler ve kayıt uyumu
- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi.
- Kayda yalnız isteğe bağlı `bz27` alanı eklendi. Eski kayıtlar açılır; kişisel boss hakkı 3→2, günlük bilet 6→4 (birikmiş bilet en çok 6, silinmez).
- Drive yedeği **yapılmadı** (53 MB paket bağlantı aracına parametre olarak geçirilemiyor); paket GitHub dalında.
