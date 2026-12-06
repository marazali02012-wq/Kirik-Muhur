# Kırık Mühür — Güncel çalışma listesi

**Tek güncel iş sırası.** Kullanıcının kesin şartnamesi ve daha yeni açık talimatları üstündür. Tarihsel adaylar üretim kabulü değildir.  
Aktif dal: `handoff/claude-v30-20261207`. Son QA geliştirme commit: [9b43b10](https://github.com/marazali02012-wq/Kirik-Muhur/commit/9b43b10eecf23d15293e507656b80f6714062776). Bu dosyanın kendi commit'i oyun sürümünü değiştirmez.

| Sıra | Sistem | Durum |
|---|---|---|
| 1 | Otomatik görev, görev 13, ölüm/dirilme, savaş, çanta/posta, ödül ve kayıt | **DEVAM — kabul açık** |
| 2 | Yalnız 2★ boss drop, 5 kırmızı 2★ → kırmızı 3★, Rün Taşı/pembe, prizmatik füzyon | BEKLİYOR |
| 3 | 8 boss sistemi, seviye 500 ve Peri100 boyunca ganimet/hak/süre | BEKLİYOR |
| 4 | Altın, mağaza, VIP, malzeme ve ekonomi | BEKLİYOR |
| 5 | Seviye 200 sonrası ağır XP, offline farm, iksirler ve zindanlar | BEKLİYOR |
| 6 | Pet, binek, kanat, evrim, beceri, ekipman, şekil | BEKLİYOR |
| 7 | Gerçek sunucu, hesap, veritabanı, güvenlik, iki cihaz | BEKLİYOR |
| 8 | Lonca, ortak depo, kasa, bağış, görev, mağaza, lonca bossu | BEKLİYOR |
| 9 | Pazar, ticaret, iç zırh/silah, kutsal silah, meridyen, kader, sınıf dönüşümü | BEKLİYOR |
| 10 | Savaş Vadisi, kuşatma, lonca ve sunucular arası savaş | BEKLİYOR |

## Şu an yapılacak tek iş
1. [Run 47713389883](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47713389883) gerçek Node 38+15 geçti; RED 7 hata yeniden doğrulandı. Ancak Chromium görev 13 testi başarısız; doğal zincir çalışmadı. İlk Chromium kanıtında 360/412 px aday köye canlı girdi (160/180 HP); 4 koşunun da yanlış başarısızlık nedeni Sv9 test kurulumundan gelen gerçek lv335-5 makbuzu ve +150 altın. 9b43b10 ile test düzeltilip dört genişliğe (320/360/393/412) çıkarıldı: yalnız gerçek +150 altın ve tek seviye makbuzuna izin, görev 13 makbuzları değişmez, Bilge Işın'a 48 birimden yakın varış ve rota tamamlanmış olmalı. [Yeni koşu 47715138898](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47715138898) başlatıldı; 38+15 Node ve RED kontrolü tekrar geçti, gerçek Chromium görev 13 regresyon adımı 320/360/393/412 px önce/sonra sekiz senaryoda başarıyla tamamlandı. Doğal zincir koşusu sürüyor. Oyun HTML'i değişmedi. Yeni koşu başarısızsa gerçek hatayı ayır, düzelt, yeniden test et.
2. Görev 13 güvenli rota ve doğal görev zinciri koşusu sürerken bağımsız ölüm/dirilme, kayıt göçü ve bozuk kayıt (T01) regresyonu dört genişlik için ayrı CI matrisinde başlatıldı: [005a3b1](https://github.com/marazali02012-wq/Kirik-Muhur/commit/005a3b164b923c24369c5e669e15a14d10a2cb48), [Run 47715364554](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47715364554). Her raporun JSON passed/checks/errors alanları zorunlu, eksik rapor başarısız sayılır. 320/360/393/412 px her biri ölüm 6/6, göç 16/16, bozuk kayıt 14/14; toplam 144/144, dört iş tamamı başarılı. Savaş devamı, dokunmatik durdurma, dolu çanta/posta ve atomik yan görev ödülü için [5e470f6](https://github.com/marazali02012-wq/Kirik-Muhur/commit/5e470f6d9925dc0eb09a83290ad1551ae54b2165) ayrı gerçek Chromium koşusu [47715544516](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47715544516) başlatıldı. Dokunmatik duraklatma geçti. Eski Sv9 850 XP fikstürü V29 eğrisi nedeniyle Sv10 ödülünü tetiklemiyordu; gerçek eşik km29Need(9)-5 kullanıldı, özgün ödül ve atomiklik iddiaları korundu. [69cc35d](https://github.com/marazali02012-wq/Kirik-Muhur/commit/69cc35dfef338829a4aa536bc36d1749dd6adb7c), [Run 47715776612](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47715776612): dolu çanta/posta, atomik yan görev, dokunmatik başarılı. PvE zafer testi başarısız (zindan kayıp). [d68c735](https://github.com/marazali02012-wq/Kirik-Muhur/commit/d68c73514ce63bace6a066975e460723dbcd3ee9) ile gerçek savaş sonucu ne olursa olsun görev dönüşü ve hak/XP korunumu için ayrı test modu eklendi; özgün zafer beklentisi varsayılan modda duruyor. [Run 47715967710](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47715967710) dört iş de başarılı: PvE dönüşünde görev ve hak korundu, yan görev ilerleyip tek makbuz verdi. Zindan zaferi ve denge doğrulaması açık, fiziksel Android ve gerçek sunucu kabulü açık.
3. XP savaşı sırasında uygulama kapanırsa devam, iki kapanışta tek hak/ödül, bırakma, ölüm, ertesi gün, bozuk savaş kaydı ve devam düğmesi için mevcut V25 regresyonu **değiştirilmeden** V30a üzerinde gerçek Chromium 360/393 px çalıştırılıyor: [5012c32](https://github.com/marazali02012-wq/Kirik-Muhur/commit/5012c32a8637e2a9015a9c297bceaaab0c64a499), [Run 47716103032](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47716103032). 360/393 her biri 15/17; iki zafer kontrolü başarısız. V30a süreli dalga ve öldürme başına XP modeline göre test fikstürü [328b7c7](https://github.com/marazali02012-wq/Kirik-Muhur/commit/328b7c726855b720f38cee4b3faf40f5ab1c613f) güncellendi; süre sonu kontrollü, tam doğal savaş değil. [47716515556](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47716515556) açık. Oyun HTML'i değişmedi.
4. Gelişim kilidi açılınca artık gereksiz güvenli dönüş rotasının iptali: [28f3663](https://github.com/marazali02012-wq/Kirik-Muhur/commit/28f3663579a458078e071e9ac84bfeb3f9b1d3e1) izole Node 8/9 RED, 9/9 GREEN. [72167c2](https://github.com/marazali02012-wq/Kirik-Muhur/commit/72167c24e4f39e35be0daea306675e3b86e694ac) gerçek Chromium 360/412 px karşılaştırma CI [47716723410](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47716723410) başlatıldı. Yeni aday mevcut ZIP'e henüz alınmadı.
5. Aşama 1 kabul edilmeden aşama 2'ye geçme.

## Güncel adayın tam dosyası
- [V30a P0 test ZIP](https://drive.google.com/file/d/1_s665PM9LBbDfRrA47w-pyrKxU3th5sP/view) — 53.200.496 bayt; test adayı, yayınlama.
- ZIP SHA256 (Drive metadata): `3559df038c2299921a5a67ee146a7fdf324c143f891cf3e8f20bd351c32757af`.
- HTML SHA256: `8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9`.
- [Güncel QA raporu](qa/P0-Q01-Gate-Safe-Wait/RAPOR.md), [CI](.github/workflows/p0-verified-runner.yml), [V30a tabanı](releases/P0-V30a-Yoldas-Gelisim/).
- Drive [yedek merkezi](https://drive.google.com/drive/folders/1tYV2wItCHv-DYjShOZLXot0vpQMklmvc). V25 gibi eski adaylar güncel V30a yerine kullanılmaz.

Her yeni gerçek geliştirmede bu dosyada yalnız aktif durum, kanıt, yeni commit ve sıradaki iş güncellenir. Tüm ayrıntılı şartnameler [README](README.md) üzerinden bulunur. Ücretli servis ve canlı yayın yok.
