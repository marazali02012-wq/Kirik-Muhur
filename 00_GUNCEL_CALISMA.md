# Kırık Mühür — Güncel çalışma listesi

**Tek güncel iş sırası.** Kullanıcının kesin şartnamesi ve daha yeni açık talimatları üstündür. Tarihsel adaylar üretim kabulü değildir.  
Aktif dal: `handoff/claude-v30-20261207`. Son doğrulanan geliştirme commit: [01da999](https://github.com/marazali02012-wq/Kirik-Muhur/commit/01da9992471000ca5fae40e6e8ae935c9244931b). Bu dosyanın kendi commit'i oyun sürümünü değiştirmez.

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
1. [Run 47713389883](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47713389883) gerçek Node 38+15 geçti; RED 7 hata yeniden doğrulandı. Ancak Chromium görev 13 testi başarısız; doğal zincir çalışmadı. Testin seviye ödülü/makbuz başlangıç koşullarını düzelt ve tekrar çalıştır; oyun kodu yalnız gerçek hata bulunursa değişir.
2. Görev 13 güvenli rota, doğal görev zinciri, ölüm/dirilme, savaş devamı ve kayıt/ödül regresyonu. Fiziksel Android ve gerçek sunucu kabulü açık.
3. Aşama 1 kabul edilmeden aşama 2'ye geçme.

## Güncel adayın tam dosyası
- [V30a P0 test ZIP](https://drive.google.com/file/d/1_s665PM9LBbDfRrA47w-pyrKxU3th5sP/view) — 53.200.496 bayt; test adayı, yayınlama.
- ZIP SHA256 (Drive metadata): `3559df038c2299921a5a67ee146a7fdf324c143f891cf3e8f20bd351c32757af`.
- HTML SHA256: `8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9`.
- [Güncel QA raporu](qa/P0-Q01-Gate-Safe-Wait/RAPOR.md), [CI](.github/workflows/p0-verified-runner.yml), [V30a tabanı](releases/P0-V30a-Yoldas-Gelisim/).
- Drive [yedek merkezi](https://drive.google.com/drive/folders/1tYV2wItCHv-DYjShOZLXot0vpQMklmvc). V25 gibi eski adaylar güncel V30a yerine kullanılmaz.

Her yeni gerçek geliştirmede bu dosyada yalnız aktif durum, kanıt, yeni commit ve sıradaki iş güncellenir. Tüm ayrıntılı şartnameler [README](README.md) üzerinden bulunur. Ücretli servis ve canlı yayın yok.
