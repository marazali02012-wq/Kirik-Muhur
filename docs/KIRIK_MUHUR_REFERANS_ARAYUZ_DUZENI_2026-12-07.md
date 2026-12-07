# Kırık Mühür — Arayüz düzeni, referans temelli geçiş (07.12.2026)
Durum: kullanıcı karmaşık düzeni sadeleştirmeyi istedi. P0 açık; arayüz işi P0 kayıt yamalarını silmez. Ana dal, Claude dalı, ekonomi ve savaş kuralları korunur.
## Gerçek kaynaklar
- Kullanıcı Library: kunfu referans.zip, 68 JPEG, 72.847.191 bayt; ZIP CRC 68/68. 191–205 (zindan/boss), 208–212 (rol/şekil), 216–222 (turnuva/etkinlik) görsel karşılaştırması yapıldı. GitHub referans dalında 001–222 numaralı yazılı kayıtlar da mevcut. Orijinal görüntüler referans; oyuna veya kamuya açık depoya kopyalanmaz.
- Drive 03_GORSELLER_VE_3D: Kirik_Muhur_G01_Oyun_Ici.jpg ve Kirik_Muhur_Odul_Sirasi_V2_Once_Sonra.jpg görsel olarak incelendi. Mevcut çanta iki yan ekipman sütunu, orta model, alt eşya ızgarası ve alt beş menü içeriyor; dar alt etiketler bölünüyor. Eşya bilgi penceresi birçok katman ve geliştirme/debug bilgisi içeriyor. HUD görev/ödül sırası korunmalı.
## Düzen ilkeleri
- Dikey, otomatik savaş; joystick ekleme. Sol üst oyuncu seviyesi/güç/HP, üst kaynaklar, sağ üst harita; orta oyun alanı boş. Tek görev alanı, daraltılabilir günlük, alt beceri ve mevcut ana menü.
- İç ekran: üst sabit başlık ve kapat; orta kaydırılabilir içerik; seçili öğenin gerçek durumu ve ödülü; birincil işlem; alt kategori sekmeleri. İç içe panel yerine tek geri yolu. 44px dokunma, 320/360/393/412px kontrol.
- Boss tek menüde B1 Ekipman, B2 Gelişim, B3 Kişisel (kesin şartname); seçilen bossun modeli, seviye, süre/hak, ödül, giriş. KFS 199–205 yalnız yerleşim, mevcut boss mekanikleri değiştirilmez veya sahte açılmaz. B1/B2/B3 şartname entegrasyonu ayrı iş.
- Zindan: XP ve kaynak içerikleri ayrı alt sekmeler, zorluk seçimi orta, kalan hak/süre/ganimet ve tek giriş aksiyonu; ayrıntılar isteğe bağlı. Kule ve arena ayrı mevcut giriş. KFS 191–195.
- Karakter ve çanta: orta model, ekipman iki yanda, sekmeli envanter. Depo/posta/demirci ayrı alt sekmeler; eşya bilgisi kısa, ayrıntı isteğe bağlı. Var olan eşya/altın/kapasite/yıldız kuralları korunur. Üretim önizlemesi oyuncu ekranına karışmaz.
- Dost, binek, kanat: model üst/orta, yıldız ve mevcut/sonraki değer, malzeme, yükseltme, koleksiyon. KFS 208–212. Etkinlik: günlük/sınırlı/takvim; tek hak ve gerçek ödül göstergeleri.
## Sıra
1. XP zindan/arena detayındaki uzun tekrarları kaldırmadan isteğe bağlı kurallar alanına taşı; giriş/geri/yarım kalan savaş düğmeleri değişmeden. İlk izole yama.
2. Boss/zindan/arena kategorileri: aynı başlık ve alt sekme düzeni; gerçek veriler, erişim koşulları ve mevcut olaylar korunur.
3. Çanta/posta/depo/demirci; ekipman/karakter; dostlar; etkinlik; HUD. Her ekranı önce görsel ve işlev testinden geçir.
4. P0'daki son depo adayı geçince görünüm yamasını onun üzerine yeniden uygula; test et, tam HTML ZIP yedekle. Arayüz adayını P0 kabulü veya canlı sürüm diye sunma.
## Kabul
Önce/sonra gerçek ekran görüntüsü; taşma/çakışma yok; düğmeler ≥44px; geri/kapat çalışıyor; kilit/hak ve giriş/ödül değişmemiş; kayıt ve savaş regresyonu; fiziksel Android ayrı. Tarayıcı/görsel kabul aşağıdaki tabloda izlenir. Fiziksel Android kabulü, tam P0 ve yayın kabulü açık.

## Güncel kabul tablosu
| Sıra | Sistem | Durum | Kanıt |
|---|---|---|---|
| 1 | XP zindanı ve arena | Tarayıcı + görsel kabul | [47828095878](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47828095878) |
| 2 | Boss lobisi | Tarayıcı + görsel kabul | [47844538047](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47844538047) |
| 3 | Zindan ve kule | Tarayıcı + görsel kabul | [47848724751](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47848724751) |
| 4 | Çanta, depo ve posta | Test açık | [47849957032](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47849957032) |
| 5 | Karakter ve ekipman | Sırada | — |
| 6 | Demirci ve geliştirme | Sırada | — |
| 7 | Pet, binek, kanat | Sırada | — |
| 8 | Lonca ve etkinlik | Sırada | — |
| 9 | Ana ekran ve menüler | Sırada | — |
| 10 | Genel görsel ve regresyon denetimi | Sırada | — |

Not: Arayüz kabulü içerik ve sunucu kabulü değildir. Boss 3–7 bölgeleri, kayıt güvenliği ve fiziksel Android testi açık; on kule portresi görüntülendi ancak sanat kalitesi ayrı madde. Yeni yamalar kabul edilen zincire eklenir. Üretim ZIP'i henüz birleştirilip teslim edilmedi.
