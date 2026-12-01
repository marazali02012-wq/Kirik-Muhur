# 3.231-P0.7 — Kapsamlı denetim turu 1 ve 3.237 ekipman karşılaştırma kurtarması
01.12.2026. Temel: kullanıcı ZIP parçalarından birleştirilen 3.231-P0.6. Parça birleşimi ZIP SHA256 c0ebd8297f07a2901328622d9139ebb25dbc985e200bb92c957497cebb5dc12f (BIRLESTIRME.txt değeriyle aynı), ZIP testi hatasız, tek index.html 72739302 bayt SHA256 3fa9ec11617c0eab5d03631a207e3325ef82db7715eb5752d7b9111bd7fda84d (P0.6 raporuyla aynı). Ana dal 4206974 (P0.6 raporu); geliştirme dalı kirik-muhur-3-224-superpowers-qa 37a1bf8. Ana dal değiştirilmedi.

## Yeni sürüm
P0.7 HTML: 72740291 bayt, SHA256 0863bd0997db706c6cf5386a7d26d5510174dd0c908b7365a95490c863bb6540. ZIP (tek index.html, deflate): 54374256 bayt, SHA256 e1227c375d0979f9078b1d969f7413f2007ee2c66055e490abaed8dec8629d5f, CRC 821ea90b; unzip -t hatasız, çıkarılan baytlar index.html ile birebir. İki parça releases/3.231-P0.7/ altında; birleşik SHA256 aynı. 217 gömülü base64 görsel P0.6 ile birebir aynı. P0.6 kullanıcı parçaları da releases/3.231-P0.6/ altında saklandı (AGENTS.md'de "tam kaynak GitHub'da yok" notu bununla kapanır). Drive yedeği bu oturumda alınamadı; yüklenmiş sayılmaz.

## Değişiklik (qa/3.231-P0.7/patch_p07.py, temel hash doğrulamalı)
1. 3.237 kurtarması: ekipman karşılaştırması gerçek savaş kurallarını (kritik tavanı, zırh kırma, mücevher/set, can) kullanır. Kuşanma kapısı çift sahiplik (çantada iki kez, depoda veya postada aynı kimlik) durumunu reddeder.
2. 3.236'dan yalnız iki malzeme kaynağı metni: altın "Av", ruh tozu "Dünya ganimeti" kaynağını gösterir.
Oyun mekaniği, ekonomi, kayıt şeması ve görseller değişmedi.

## Hatalar
- **P2 (yeniden üretildi, düzeltildi):** P0.6'da aynı silah kimliği çantada iki kez, depoda veya postada varken kuşanma `true` döndü; eşya yuvaya girdi ama savaş kuralı (km209GemGear) bonusunu saymadığı için saldırı 22→18 düştü, sağlam silah kaybedildi. P0.7'de üç durumda da `false`, silah ve saldırı 22 korunur. Betik: tests/playwright/repro237.js.
- **P2 (düzeltildi):** karşılaştırma ham kritik farkını gösteriyordu; savaş formülündeki tavan ve zırh kırma yoktu (3.237 raporundaki ölçüm: fark -4 görünür, gerçek 0). Şimdi savaş hesabından gelir. Saldırı/Savunma/Can/Kritik/Zırh kırma satırları dört genişlikte görüntüde incelendi.
- **P2 (düzeltildi):** malzeme kaynak açıklamaları gerçek av ve dünya ganimetini içermiyordu (gem236 testi 2/3 → 3/3).
- **Test altyapısı (ürün hatası değil):** loot226 (3 test), loot228 (5 test) eski test düzeneklerinde sonradan eklenen km238FusionSeq ve km213Amount yardımcıları yüklenmediği için hem P0.6 hem P0.7 üzerinde başarısız; ürün kodunda hata kanıtı yok. Sonradan düzeltildi: test düzeneklerine km238FusionSeq eklendi ve km213Amount kesit başlangıcı güncellendi; P0.7 HTML üzerinde loot226 4/4, loot228 5/5 (Node toplamı tüm repo testleri geçer).
- P0 ve P1 sınıfında bu turda yeniden üretilebilen hata bulunmadı. Aşağıdaki kapsam dışı alanlar için "hata yok" denmez.

## Testler (gerçek Chromium, kayıtsız ve kalıcı bağlam)
- Repo Node testleri P0.6 → P0.7: combat237 0/6 → 6/6, gem236 2/3 → 3/3; eligibility233 8/8, forge234 8/8, gem235 5/5, fusion238 8/8, reward224 3/3 değişmedi. loot226 1/4 ve loot228 0/5 her iki sürümde aynı (yukarıda).
- Giriş ve karakter oluşturma, 4 genişlik: 320, 360, 393, 412 hatasız açılış, yatay taşma yok, JS hatası yok.
- Menü taraması: Çanta, Karakter, Beceri, Görev, Harita, Çiçek ve alt düğmeler (85 tıklama): ölü düğme (hiçbir durum/DOM değişmeyen) yok, JS hatası 0. Boss/Zindan/Arena/Etkinlik düğmeleri tarama anında görünür değildi, test edilmedi. Yatay taşma 4 boyutta yok; küçük hedef (<32 px) Harita'da 4, diğer ekranlarda 1.
- Ödül güvenliği: questAward tekrar çağrısı ikinci kez ödemez; negatif, NaN, Infinity, string, kesirli ve aşırı büyük altın/XP/malzeme reddedildi (11 geçersiz girdi, 1 geçerli çağrı bir kez ödedi).
- Kayıt: gerçek kalıcı Chromium bağlamında oyun, save(true), yeniden yükleme, "Maceraya devam et": seviye 3, XP 90, altın 348, 3 ödül kaydı, envanter 4 aynı; görev aşaması hazır→av (devam). Çift ödül yok.
- Ölüm: gerçek ölümcül düşman vuruşuyla ölüm paneli, yeniden doğma düğmesine çift dokunma; köyde tam can, altın/XP değişmedi, otomatik görev devam etti (3 tur denendi; 2'sinde gerçek ölüm oluştu, birinde hedef düşman ölü olduğundan ölüm oluşmadı).
- Performans (masaüstü Chromium, fiziksel cihaz değil): 60 sn gerçek zamanlı oyun, kare süresi ortanca 16.7 ms, JS yığını 48–51 MB sabit, DOM 354–380, parçacık ve ganimet listesi sınırlı. Fiziksel Android FPS/ısı/pil kanıtı yok.
- Envanter değişmezi: 12×600 tick simülasyonunda çift eşya kimliği ve NaN yok. Hikâye görevi seviye kilitli (Sv 3/4) olduğunda otomatik oyun ilerlemez; bu tasarım kapısıdır, yan görev seçilmelidir.

## 3.232–3.243 kurtarma durumu
P0.6 temelinde zaten var (davranış ve testle doğrulandı): 3.233 uygunluk, 3.234 yükseltme uygunluğu, 3.235 mücevher tarifi, 3.236 çıkarma kimliği, 3.238 füzyon kimliği, 3.239/3.240 ganimet-ödül kimliği. Bu turda alınan: 3.237 (+3.236 metin). Kurtarılmadı: 3.232 Demirci görsel düzeni (yama depoda yok), 3.241 mücevher ikonları (yama yok), 3.242 Rol G01 pilotu (yama yok), 3.243 (3.242 HTML'i gerektirir). Bunların yalnız raporları var; G01 görsel işi 3.242 kaynağı olmadan ilerletilmedi.

## Kung Fu Saga referansı (bu tur)
Resmî App Store TR sayfası incelendi (https://apps.apple.com/tr/app/avatars-saga/id1660688865): beş meslek, lonca ve boss, binek/pet, sürüm notlarında dönüşüm, kap (vessel) ve yetenek sistemleri, 9. sınıf değişimi, mücevher sınırının 12'ye çıkması, pet donanımı sökme, Bagua birleştirme, Warlord's Tomb/Dominus Palace/Demonic Abyss/Invasion of Netherrealm modları. Play Store sayfası bu oturumda açılamadı (izin listesi). Depoda zaten izlenenler: vessel, talent, bagua, dominus, warlord, incessant, evil sovereign. Listede izlenmeyenler (araştırma kuyruğuna): Invasion of Netherrealm, Nine-tailed Fox sınıfı, mücevher sınırı 12, pet donanımı sökme. Uygulanmadı. 222 referans ekranı ve web rehberleri bu tur yeniden açılmadı; görsel referans karşılaştırması yapılmadı. Hiçbir görsel kopyalanmadı.

## Kullanılan ve kullanılmayan yöntemler
Gerçekten çalıştırılan: Playwright (Chromium), Node test koşucusu, elle kök neden ve yeniden üretim betikleri, dört boyutta ekran görüntüsü ve gözle inceleme, yama temel-hash doğrulaması. Çalıştırılmayan: Replica Recon/Architect/Design/Test/Diff, Superpowers ve /GÖRSEL-DENETİM adlı araçlar bu oturumda mevcut değil; bunların yerine yukarıdaki elle eşdeğerleri yapıldı ve otomatik benzerlik diff'i çalıştırılmadı. X10/RED TEAM/FACT CHECK ayrı bir araç olarak değil, yeniden üretim betikleri ve sayısal doğrulama olarak uygulandı.

## Açık
Kapsanmayan alanlar: Pet/binek/kanat/peri, Boss/arena/zindan/kule gerçek akışı, günlük kule ödülü doğal zaferi, gerçek ganimet ve seviye ödülü uçtan uca, posta toplu alma, etkinlikler, demirci/füzyon UI akışı, fiziksel Android, 320×568'de çanta ızgarası kaydırma. 08.1 açık; 09'a geçilmedi. Sonraki adım: 08.1 doğal uçtan uca akışları (ganimet→çanta→demirci→kuşan) ve test düzeneklerinin güncellenmesi.
