# Kırık Mühür — uzak, ana ve yerel dal denetimi | 08.12.2026

**Karar:** `handoff/claude-v30-20261207` test adayı korunur; toplu merge, main değişikliği veya yayın yapılmaz. Denetim anındaki taban `07b1a08774ae3cb0e20213bc969714dc9f43348c`. `main` `42102c871149124acb028d84b23a27f7d3e22f05`.

- GitHub API'nin iki sayfası + bağımsız `git ls-remote --heads`: **24 dal, 24 farklı baş ve ağaç**. Dosya gövdeleri topluca indirilmeden alınan geçici Git klonunda 865 erişilebilir commit; tüm 24 baş/ağaç/izlenen dosya sayısı API ile eşleşti. [24 satır ve ayrışma](UZAK-DALLAR.tsv), [yeniden üretme betiği](branch_inventory.py). Dosya ağaçları, baş commitler, ortak atalar ve dal özel değişiklikleri karşılaştırıldı. 24 dalın hepsi oynanmadı.
- **Ana dal yeni oyun paketi değil.** Kök `index.html` 24 dalda aynı Git blob'u `b25c6795ff1cf6a30ccc975c8d9eb7db2027811f`; çıkartılan gerçek dosyanın başlığı 3.10 Görev Sayacı ve SHA256 `cbaf75bc5986e7237aa3d20b71768e45fc4434a7ad8f043b981464d7a61f90c3`. Main'in çalışma dalında commit olarak bulunmayan 8 değişikliği 6 belgeden ibaret; 4 belge birebir, 2 belgenin tüm main içeriği korunmuş ve aktif dalda ilave set taşı, demirci ve renk kararları var. Main'de aktarılmayı bekleyen oyun kodu bulunmadı.
- **Yerel kopyalar:** Bağlı çalışma alanında bağımsız orijinal Kırık Mühür Git checkout'u bulunmadı; Arena ve Forge Git kopyaları başka projeler. Karşılaştırma için oluşturulan geçici salt inceleme klonu uzak 24 dala eşit. Önceki yerel QA HTML'leri ayrı denemelerdir. EN GÜNCEL test HTML'si uzak ekipman arşivinin iki parçasından ve dört P0 yamasından tekrar üretildi. Başlangıç ZIP SHA256 `2e954fcee25bfcd6697874bbdb71f95b0105d06ff5df7482f4f08ac7cded238d`, CRC temiz. Çıkış SHA256 `ac3d3dc590b75f11c798a6746d6fc06e884881e9fe5c73d1cbe736aef38a6cba`; aktif dalın eritme raporu ile birebir. [Tam TEST ZIP](https://drive.google.com/file/d/1Q8a90fvs0YbhwUwMWIXVFZ0JWINEk_Z-/view). Bu cihazda bulunmayan olası diğer kopyalar hakkında iddia yok.

## Dalların yararlılığı ve karar
| Dal/Grup | Bulgu | Karar |
|---|---|---|
| Aktif devir | Mühür alma/üretme, görünüm, eritme ve iki sekme adımları zincirde | P0 tabanı; fiziksel Android ve canlı ayrı |
| 5q0boy + ekonomi QA | 5q0boy aktif dalın atası. Ekonomi QA dalında 3 özel commit, iki simülasyon bütçe hatası; paylaşılan altın ve ruh tozu sınırı tekrar doğrulandı | İzole hesap kanıtı, oyun ekonomisine otomatik birleşmez |
| asfkbr | 14 özel geliştirme/entegrasyon kaydı (22 yalnız bu tarafta sayısı 8 main belgesini de içerir), C01–C07; devralmadan eski bir taban, yerel PG16 ve ayrı adaylar | P0 sonrası tek tek; canlı lonca/backend kabulü değil |
| 3-224-superpowers-qa | 19 özel XP Zindanı/Arena QA commiti; doğal süre/yenilgi/zafer kanıtı ayrı adayda, yerel görünürlük kabulü açık | Gerekli test/kanıt tutulur; birleşik adaya doğrulanmadan taşınmaz |
| fbx15-p0-savas-duraklatma, g01, ccr-73eb | Aktif dalın ataları; geçmiş regresyon, yıldız rengi varlıkları ve referans matrisi | Aynı başlara geri dönme |
| 11 KFS referans dalı ve KayKit | KFS özgün kaynak kayıtları/ekran ve metin incelemesi; KayKit 95 FBX envanter/yedek kaydı | Referans/varlık arşivi; oyun dalı değil |
| Eski 3.14 ödül ve 3.37 onarım dalları | 34 ve 38 özel geçmiş commit; eski test/arayüz kopyaları. Yeni kabul değil | Tarihçe ve karşılaştırma; yeni test adayının yerine koyma |
| ccr-8065385b | Yalnız `forge/` altına değişen 7 Forge prototip commiti | Kırık Mühür'e kesinlikle taşınmaz |

Ekonomi testi `python test_budget_v30.py`: 2 eski hata yeniden üretildi, 10.000 cüzdan, 10.000 toz, 20.200 eşik kontrolü; [terminal çıktısı](EKONOMI-TEST.txt). Bu, oyun ekonomisi veya gerçek sunucu kabulü değildir. Resmî [Kung Fu Saga](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) referans olarak; oyuna görsel kopya yok. En yakın uygulama işi demirci yuva yükseltmesi: mevcut tek/çoklu UI ve kalıcı kayıt ret testi. Yeni uygulama değişikliği bu denetimde yapılmadı.
