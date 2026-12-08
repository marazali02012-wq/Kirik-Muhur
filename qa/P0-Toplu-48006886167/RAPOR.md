# V30a / P0 toplu Chromium denetimi
Dal: `handoff/claude-v30-20261207`. Aday kaynak HTML SHA256: `ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f`. [Tam ZIP](https://drive.google.com/file/d/10Ixt-qbM-tuFQTz2mkdnbWAHdcEsWHwh/view), 53.261.258 bayt, ZIP SHA256 `03ed0cb54b527ba5e5d5dde7478c7b76f11995574233e36d609bd0b0c301202b`, CRC32 `5f030f05`. Oyun kaynağı yeniden değiştirilmedi; bu commit yalnızca QA kayıtlarıdır.

- [GitHub Actions](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48006886167) iş akışı SHA `63cb07dceef98e74ee74bdbb830366cca1e4cd6a`: 320/360/393/412 px, 4/4 başarı. Her genişlikte 6 ölüm/dirilme, 16 eski kayıt göçü, 14 bozuk kayıt kontrolü; toplam **144/144 kontrollü**. Ayrıca Node ödül kapısı her işte geçti.
- 320 px kadın İzci, temiz profilden 16/16 doğal ana görev, 13,3 dk, yapay gün atlatma yok. Beş ara, bir final yeniden açılış. Tek Kül Lordu (`ashlord1`), tek görev makbuzu (`mission-15`), 4.365 altın finalde korunuyor. Boss ve son oyun kareleri 320 px artefaktında.
- Fener Yağı 320/412 doğal teslim ve yeniden açma; 320'de ayrıca toplama ortasında durdur/aç/devam.
- Ayrı doğal **Kayıp Sayfalar** (412×915): ilk iki görev doğal; köy → orman → tapınak, Yazman Tara, 2/2 sayfa, +80 altın/+100 XP/+2 ruh tozu, ana görev henüz indeks 2, iki yeniden açılışta 428 altın ve tek makbuz. [Gerçek oyun karesi](kayip-sayfalar.webp) · [JSON](kayip-sayfalar.json) · [Test](test-pages.py).
- İlk Kayıp Sayfalar test adımı mevcut `side324-regions` ödül penceresine çarptı; açık pencere dokunmayı doğru bloke etti. Test, oyuncunun Devam düğmesine basmasını ekleyince ilerledi. Oyun hatası olarak sayılmadı; [ilk sonuç](kayip-sayfalar-ilk.json).
- Görsel: 412px ödül ekranı, 360px dirilme penceresi ve Kayıp Sayfalar ödülü oyun karelerinden kontrol edildi. [Kung Fu Saga resmî referansı](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) ödül zamanlamasını kanıtlamaz; tasarım veya oyun içeriği aktarılmadı.
- Fiziksel Android/FPS ve tüm P0 kabulü açık. Sırada doğal Nöbetçi Çekirdeği (köy → tapınakta iki düşman → köye dönüş). Ana dal ve Play değişmedi.

## SHA256 doğrulanan artefaktlar
- [V30a-P0-batch-320](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48006886167/artifacts/16145226584): `eb55c6ca4004e0d7273be8e732806db736fd670aa55c5fb3f0ff94495d30bb6a`
- [V30a-P0-batch-360](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48006886167/artifacts/16144650375): `38bbebbadfd4493f0d182e8c38947edaa39fc8a8847f02d6bd6fb66f12ba4e9b`
- [V30a-P0-batch-393](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48006886167/artifacts/16144256651): `84a5644c93efe2b4f57f08d30cb6c65f61a216a0b7f07248b49c1591bfffbcdd`
- [V30a-P0-batch-412](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48006886167/artifacts/16144071429): `5f9d06a56ba02d098f1b5b7459d3ded036d02f5ed758bc7ed27f2abdac395162`
