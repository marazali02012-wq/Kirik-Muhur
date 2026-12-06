# P0 V29 TEST paketi: tavansız XP + XP Zindanı dengesi

Paket tek bir `index.html` içerir.

- **Zincir:** V27 (`b7334fc1…`, [paket](../P0-V27-Boss-Zindanlari/BIRLESTIRME.md)) üzerine [patch_v29_xp.py](../../qa/V29-XP-Siralama/patch_v29_xp.py) uygulanır.
  - V28 paketi yok; V28 tavanları iptal: [IPTAL.md](../../qa/V28-XP-Ekonomi/IPTAL.md).
- **Doğrulananlar:**
  - ZIP CRC (`unzip -t`) temiz.
  - Parçalar birleşince ZIP ile bayt bayt aynı (`cmp`).
  - Ters yama V27'ye SHA eşit döner.
- **HTML CRC32:** `b5bffa48`. **Rapor:** [RAPOR.md](../../qa/V29-XP-Siralama/RAPOR.md).
- **Sıralama oyunda YOK** (3A–3E kilidi). Yalnız sunucuda: [SIRALAMA.md](../../qa/V29-XP-Siralama/SIRALAMA.md).

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 71051609 | `c950fd3e31f560b01e72c7406fbb6e6919c79214d05fbcf715869264b0863b50` |
| `Kirik_Muhur_P0_V29_TEST.zip` | 53240297 | `fe65a691f6873b9fc226b059f3d2a892cdb1753720d83be87407f60beb183d2f` |
| `…zip.part00` | 27000000 | `e9ad58650b86d6100c17ffefc5eca696b28a0f4eb91c7c1dfe5b4424c6ecfd10` |
| `…zip.part01` | 26240297 | `5d03466e704c2b6de2e97aa8706d7f21a6ed013d05ffb4bd1e8f51674cda9272` |

## Kullanım
- **Parçaları birleştirme:** `cat Kirik_Muhur_P0_V29_TEST.zip.part00 Kirik_Muhur_P0_V29_TEST.zip.part01 > Kirik_Muhur_P0_V29_TEST.zip`. Her parça 30 MB altında.
- **Yeniden üretme:** `python3 qa/V29-XP-Siralama/patch_v29_xp.py <V27 index.html> index.html`. Yama V27 SHA'sını kontrol eder.

## Değişmeyenler ve kayıt uyumu
- Ana dal, ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi.
- Eski kayıtta seviye korunur. XP ve banka bir kez yeni ihtiyaç oranıyla ölçeklenir. Banka seviyeye işlenir, toplam XP korunur.
- Kayıtta `cap106.v = 29` işareti tutulur; ikinci açılışta yeniden ölçekleme olmaz.
- XP Zindanı giriş hakları (2/gün), süre (150 sn) ve zorluk tablosu değişmedi.
- Drive yedeği: bkz. RAPOR "Açık işler".
