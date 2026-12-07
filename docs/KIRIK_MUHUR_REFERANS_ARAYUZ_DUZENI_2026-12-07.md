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
| 4 | Çanta, depo ve posta | Önceki aday: işlev/kontrast 4/4, kayıt 2/2; yeni yerleşim kabulü açık | [47852335800](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47852335800), [47852335809](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47852335809) |
| 5 | Karakter ve ekipman | Sırada | — |
| 6 | Demirci ve geliştirme | Sırada | — |
| 7 | Pet, binek, kanat | Sırada | — |
| 8 | Lonca ve etkinlik | Sırada | — |
| 9 | Ana ekran ve menüler | Sırada | — |
| 10 | Genel görsel ve regresyon denetimi | Sırada | — |

Not: Arayüz kabulü içerik ve sunucu kabulü değildir. Boss 3–7 bölgeleri, kayıt güvenliği ve fiziksel Android testi açık; on kule portresi görüntülendi ancak sanat kalitesi ayrı madde. Yeni yamalar kabul edilen zincire eklenir. Üretim ZIP'i henüz birleştirilip teslim edilmedi.

## 07.12.2026 — Son denetim
- 393px artefakt 16073623721 ZIP SHA256 34cc2789ea1f219f07789916f49a7232b43fcd630cba83559e67cddfadffa8b0; CRC temiz, 7 gerçek ekran incelendi. R1 kontrastı 13.38:1, mücevher 10.24:1; ölçülen en düşük metin 8.57:1. Ancak eşya ayrıntısı işlem düğmelerinin yazısı düşük kontrastlı ve eski test bu düğmeleri ölçmüyordu.
- RED testi 8acbb3d22e0e8ccbc38af48c010e55d52f471870, düğme CSS düzeltmesi b238b427026cb56b65bb06d6bb9a8533b59b6ea5; yeni test ve ekran kanıtı açık. Onaylanmış sistem 3/10; otomatik testten geçen 4/10 (önceki aday). Tam HTML/ZIP yedeği ve fiziksel Android kabulü açık.
- C01/C02 ayrı P0 uyumluluk adayında 360/412px testleri başarılı [47852782619](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47852782619); güncel arayüz zinciriyle entegrasyon ve füzyon native ACK kesinti testi ayrı açık. Ekonomi bütçe RED 2/2, 10.000 altın ve 10.000 toz senaryosu ile 20.200 eşik kontrolü başarılı [47852699559](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47852699559); genel ekonomi denge kabulü değildir.

## Kullanıcı yerleşim itirazı — 07.12.2026
- Son düğme düzeltmesi: [47854702334](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47854702334) 4/4 ve [47854702338](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47854702338) 2/2 başarılı. 393px gerçek ekranında düğme yazıları okunuyor. Bu sonuç yerleşimin kaliteli olduğu anlamına gelmez.
- Gerçek çanta ekranında karakter/kuşanım bloğu yaklaşık 290px yüksekliğinde, görev ve malzemelerde de tekrar ediyor; eşya alanını daraltıyor. Kullanıcı mevcut düzeni kabul etmedi. 5f23ea9e6137d58802678df67fda15677e368086 ile mevcut on yuva ve olaylar korunarak karakter bloğu açılır/kapanır, varsayılan kapalı olacak şekilde yeniden düzenlendi. faba168e476843c294bf343e4ae3f33984fd8126 ile açma/kapama, on yuvaya erişim ve en az 60px ızgara alanı kazanımı kabul testi eklendi. Yeni adayın testleri ve görsel kabulü açık; tam ZIP üretilmedi. Önceki aday silinmedi. Genel arayüz görsel kalitesi yeniden gözden geçirilmeli; işlevsel test tek başına tasarım kabulü değildir.

## 07.12.2026 — Referans güncellemesi: çanta önceliği ve karakter erişimi
- [Kung Fu Saga resmi Google Play kaydı](https://play.google.com/store/apps/details?gl=us&id=com.rxsjus.an.watt) yeniden kontrol edildi (ABD mağaza kaydında 8 Ekim 2026 güncelleme tarihi). Sınıf, lonca ile boss, pet ve binek kapsamı doğrulanıyor. Mağaza tanıtımı ayrıntılı çanta/ekipman ekranını tek başına doğrulamaz; 001–222 yazılı referans kayıtları ve 68 JPEG arşivi asıl ekran referanslarıdır. Bu tur arşivin tamamı yeniden incelenmedi; yeni KFS ekranı elde edildiği iddia edilmez.
- Kırık Mühür aday faba168e476843c294bf343e4ae3f33984fd8126: [gerçek Chromium arayüz testleri 4/4](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47855637591), [native kayıt regresyonu 2/2](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47855637661). 393px kanıt paketi 16074029509; sekiz gerçek ekran incelendi. Açılır karakter bloğunda 10 ekipman yuvası korunuyor; çanta ızgarası kapalı durumda 477.17px, açık durumda 183.08px. Eşya işlem düğmeleri 44px ve 9.02:1 kontrast.
- Görsel kabul kriteri: çanta açılışında eşyalar öncelikli, karakter/kuşanım isteğe bağlı erişilebilir; mevcut 10 yuva, eşya ID'leri, kapasite ve kayıt işlemleri korunur. Alt beş sekmenin yatay konumu ve genişliği değişmemeli (tolerans 2px). Görev ve malzeme sekmeleri de aynı panel sınırında kalmalı. Karakter/ekipman aşamasında ayrı karakter ekranı için mevcut model ve ekipman yuvaları, gerçek güç/nitelik bilgisi ve mevcut işlemler esas; yeni oyun kuralı veya referans oyundan görsel kopyalama yok.
- Tespit: önceki adayda 393px alt menü çantada 389px, postada 359.38px, görevde 331.44px. Regresyon testi 98f96f5512de8c118c3310f7680d442f3232c05d; genişlik düzeltme adayı e988f4fe39da21e76caebd3206743a485c338fbd. Test-only çalışmaları iptal edilmiş, yeni [UI CI 47856716535](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47856716535) ve [kayıt CI 47856716430](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47856716430) sorgu anında sürüyor; GREEN ve yeni görsel kabul henüz doğrulanmadı. Dördüncü sistem açık; 3/10 arayüz kabulü genel oyun yüzdesi değildir. Tam HTML/ZIP, Drive yedeği ve fiziksel Android açık.
