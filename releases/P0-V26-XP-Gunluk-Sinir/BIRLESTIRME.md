# P0 V26 TEST paketi: günlük seviye sınırı, sürekli dalga XP Zindanı, altınla Sınav Mührü

Paket tek bir `index.html` içerir.

- **Zincir:** V25 (`9625eaef…`, [paket](../P0-XP-Mucadele-Devam-V25/BIRLESTIRME.md)) üzerine [patch_v26_xp.py](../../qa/V26-XP-Gunluk-Sinir/patch_v26_xp.py) uygulanır.
- **Doğrulananlar:**
  - ZIP CRC (`unzip -t`) temiz.
  - Parçalar birleştirilince ZIP ile bayt bayt aynı (`cmp`).
  - Ters yama V25'e bayt bayt döner.
- **HTML CRC32:** `ba2c12ab`.
- **Rapor:** [RAPOR.md](../../qa/V26-XP-Gunluk-Sinir/RAPOR.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71032571 | `a01dd0bf3e21ddefda3a79c8811223e983e985fe3c18c7aca9530772799febf5` |
| `Kirik_Muhur_P0_V26_TEST.zip` | 53187965 | `a60e3c424fe6dce93ca40377acd7f51bbbb8f1eb17c9fcfd2f431e6d802c5146` |
| `…zip.part00` | 27000000 | `cdc186db32ca315ebdf681d9d4aefbee73000a166210253fc44c37b22284f76b` |
| `…zip.part01` | 26187965 | `c89afe662756fca2cb4478fa38058f300e3927cfadd2886a10824e4925870a18` |

## Kullanım

- **Parçaları birleştirme:** `cat Kirik_Muhur_P0_V26_TEST.zip.part00 Kirik_Muhur_P0_V26_TEST.zip.part01 > Kirik_Muhur_P0_V26_TEST.zip`. Her parça 30 MB'ın altındadır.
- **Yeniden üretme:** `python3 qa/V26-XP-Gunluk-Sinir/patch_v26_xp.py <V25 index.html> index.html`. Yama, V25'in SHA değerini kontrol eder.

## Değişmeyenler ve kayıt uyumu

- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi.
- Kayda yalnız isteğe bağlı iki alan eklendi:
  - `cap106 {born, bank}`
  - `jade110.buy`: günlük altın alım sayacı. Mevcut gün alanıyla birlikte sıfırlanır.
- Eski kayıtlar açılır. Mevcut seviye her zaman sınırın içinde kalır ve kayıttaki seviye asla düşmez.
- Drive yedeği bu oturumda **yapılmadı**: 53 MB'lık paketin içeriği Drive bağlantı aracına parametre olarak geçirilemiyor. Paket yalnız GitHub dalında duruyor. Kayıt: `docs/ONAY_BEKLEYENLER.md`.
