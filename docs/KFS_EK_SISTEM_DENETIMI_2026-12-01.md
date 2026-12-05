# Kung Fu Saga — ek sistem denetimi (01.12.2026)
Kırık Mühür. Kullanıcı talimatı: görsel çizim geçici olarak durur; önce sistem hataları, ardından referansta olup bizde bulunmayan gerçek mekanikler. Ana index ve kayıtlar değişmez. Bu belge uygulama/test sonucu değil, araştırma ve açık kabul kaydıdır.
## P0 — bildirilen regresyon (ilk iş)
Otomatik görev istenildiğinde durmuyor. Mevcut ana liste 04/M02/R01 ve 05/M04–05 altında durdurma zaten şarttır; yeni özellik değil hata. Görev takip kontrolü ile duraklat/devam; otomatik rota, görev kaynaklı otomatik savaş ve gecikmeli devam tetikleri durmalı; görev kimliği, hedef ve sayaç korunmalı; yalnız açık kullanıcı başlatmasıyla devam. NPC'ye gidiş, savaş, toplama, dönüş, teslim, ekran geçişi, ölüm/yeniden doğuş, kayıt ve hızlı tekrar dokunuşlarda test. İşlenmiş ödül geri alınmaz, çift ödül verilmez. Mevcut manuel/otomatik savaş ayrımı ve fiziksel Android testi korunur. 3.243 tam HTML erişimi sağlanmadan eski index üzerinde onarım yapılmaz.
## Kaynaklar
- https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865 (resmi sürüm geçmişi: 2023–2026; 1.9.7011, 6 Kasım)
- https://play.google.com/store/apps/details?id=com.rxsjus.an.watt (resmi açıklama)
- https://www.wattgaming.com/ (yayıncı, sunucu listesi; tam mekanik kılavuzu değil)
- https://gameupdatenotifier.com/g/kung-fu-saga (ikincil arşiv, sezon/sandık açıklaması)
- Ana liste, KFS_155_222_EKSIK_SISTEMLER_3_211.md ve referans dalındaki 157_154_EKRAN_METIN_DENETIMI.md, 155_ileri_seviye_web_referanslari.md yeniden okundu/karşılaştırıldı. 222 ekranın özgün dosyaları bu tur açılmadı; yazılı kayıtlar kullanıldı.
## İlave açık alt kabuller (mevcut sistemler altında; ayrı yeni motor değil)
| ID | Kanıtlı referans işlevi | Mevcut sıraya bağ | Kabul ve sınırlama |
|---|---|---|---|
| EK01 | 10.000 hazine sandığı etkinliği (2023-10-16 resmi not, ikincil sezon açıklaması) | 12 / E27,E29 | Mevcut genel sandık kataloğundan ayrı süreli etkinlik, kazanım/giriş hakkı, tek ödül kaydı. 10.000 miktarı ve ödül oranları doğrudan alınmaz; gerçek kurallar araştırılır. |
| EK02 | Pet ekipmanı parçalama (2024-02-23 resmi not; WEB-161) | 09 / E07 | Pet eşyası tür/yuva/sahiplik kontrolü, malzeme geri kazanımı ve başarısız kayıt rollback; insan ekipmanıyla karışmaz. WEB-161'de bilinen fakat E07 için ayrı kabul olarak görünmeyen ayrıntı; oran bilinmiyor. |
| EK03 | Mevsim/iklim çeşitliliği (resmi mağaza açıklaması) | 10 / dünya; G03 daha sonra | Sistemsel hava/mevsim değişiminin kapsamı araştırılır; görsel tema kanıtı, dinamik döngü veya savaş etkisi kanıtı değildir. Mobil performans korunur. Şimdilik araştırma, grafik önceliği yok. |
| EK04 | Dönüşüm özel hareketleri ve dönüşüm setleri (2024-06-04/27) | 13 / mevcut dönüşüm | Ayrı beceri ve set etkisi, gerçek kaynak/aktivasyon, kayıt, çıkış ve stat geri dönüşü. WEB-163 zaten mevcut, tekrar sistem açılmaz; açık alt kabul korunur. |
| EK05 | İlahi yaratık beceri gösterimi ve çift kılıç ruhu (1.9.7011) | 13 / K21, ilahi yaratık | Gerçek beceri etkisi ve gösterim tutarlılığı; çift kılıç ruhu özgün katalog varyantı, yeni sınıf zorunlu değil. WEB-164 mevcut; ayrı kaynak/maliyet kanıtı yok. |
| EK06 | Sunucu bazlı bölge listesi ve yeni sunucu duyuruları (yayıncı) | 14 / gerçek sunucu | Açılış zamanı, bölge, gerçek sunucu erişimi; sahte sunucu seçimi yok. Önceki sunucu gereksinimini ayrıntılandırır. |
## Sıra
P0 onarımı → açık 08.1 ekipman/güvenlik → 09 pet/binek → 10 dünya → 11 boss/zindan/kule → 12 günlük/ekonomi → 13 ileri gelişim → 14 gerçek çevrimiçi → 15 QA. G01 çizim beklemede. 500+100 seviye ve 500 kule katı korunur. Var olan 37 E maddesi tekrar eklenmez; EK maddeleri mevcut başlıkların alt kontrolü. Tam 3.243 HTML bulunamadığından bu maddelerin güncel kodda yokluğu kesinleştirilmemiştir; uygulama öncesi kontrol zorunlu. Bu commit yalnız belge, oyun kodu ve test sonucu yok.
