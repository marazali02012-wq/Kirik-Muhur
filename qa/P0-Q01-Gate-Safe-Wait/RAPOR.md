# P0-Q01 — Görev kilidinde güvenli bekleme (V30a yama adayı)
07.12.2026 | 1. aşama devam ediyor | TAM OYUN KABULÜ AÇIK.

## Kaynak kurtarma ve gerçek hata
GitHub V30a iki ZIP parçası bağlayıcı ile base64 alındı, bellekte birleştirildi ve DEFLATE açıldı. ZIP 53.200.065 bayt, HTML 71.068.864 bayt, CRC32 eddcbb4a (BIRLESTIRME.md ile eşleşti). Bu tur SHA256 tekrar hesaplanmadı; patch_gate_wait.py kayda geçmiş tam SHA256'ı zorunlu tutar. Kaynak yerel Chromium'a taşınamadı. Yerel git ls-remote: Could not resolve host github.com. Library /Kirik Muhur/Yedekler boş. Ana index eski 3.10, kullanılmadı.
- V25 doğal görev raporunda görev indeksi 13 kapısında 7 koşuda 10 ölüm (6 Kül Geçidi, 4 Ruh Ormanı), seviye şartı Sv11 ve güç 300.
- Kurtarılan V30a gerçek km3130Auto fonksiyonunda kilit halinde hareket/savaş duruyor ama güvenli bölgeye dönüş yok. Seviye tamamlanıp güç eksik olduğunda km3130Train true kalıyor, seviye şartı artık eksik olmadığı halde ormanda av sürüyor.
- enemiesFor() görev indeksine göre düşman seviyesini ölçekliyor. Orman avı Sv9–11 için Sv13+ olabiliyor; bu yama düşman seviyelerini veya XP miktarlarını değiştirmez. Gelişim avında %35 kritik can eşiği taslak güvenlik kararı; var olan %65 şifa kuralı önce çalışır. Mevcut geçit ağı üzerinden Bilge Işın'a dönüş; ışınlanma, bağışıklık ve ücretsiz ödül yok.

## Aday yama ve kontrollü kanıt
patch_gate_wait.py (ad677e975bf2ad580aabc09f47ebff50b81f9007) — yalnız tam V30a HTML SHA256 7815ef66317328ad2419f8733a9d024656a0596effb5a584c7cda938e36f7b7d ile çalışır, eşleşme ve ters yama kontrolü zorunlu.
gate_wait.test.js (b6875376790eaf87ef518c2df9430b8489f93489).
CRC ile eşleşen gerçek HTML'den okunmuş km3130Auto metni ve değiştirilmiş fonksiyon, izole V8 + enjekte edilmiş bağımlılıklar ile 15 senaryoda çalıştırıldı. Eski 8/15, yeni 15/15. Eski fonksiyonda 7 başarısız: Kül Geçidi bekleme, yalnız güç şartı, av bütçesi, düşük can, manuel duraklama/yan görev/instance korumaları (son üçü fonksiyon düzeyi ek koruma; gerçek oyun çağrı zinciri bunları zaten engelleyebilir). Node test runner ve gerçek Chromium bu tur çalışmadı. Önceki 38 istemci testi bu tur tekrar koşulmadı; toplam ile birleştirip tam oyun kabulü sayma.
- Aday kod GitHub'a yazıldı; tam HTML'e uygulanıp yeni tam ZIP olarak kaydedilmedi. Canlı, main ve önceki paketler değişmedi.
- KFS resmi mağaza kontrolü: https://play.google.com/store/apps/details?id=com.rxsjus.an.watt . Bu P0 iç hata için yeni görsel alınmadı; Replica ve gerçek Android denetimi açık.

## Sonraki zorunlu adım (aynı aşama)
1. V30a iki parçayı gerçek çalışma ortamına getir; iki parça/ZIP SHA256, ZIP CRC, iç HTML SHA256 doğrula. Patch scriptini uygula, before/after JS çıkar; KM_GATE_JS=... node --test gate_wait.test.js. Eski 7 RED ve yeni 15/15 tekrar ölç.
2. Gerçek Chromium'da görev 13 kilitli Kül Geçidi → harita geçitlerinden Fener Köyü, NPC'ye varış, takılma/çarpışma/ölüm; modal açıkken ve can az iken davranış. Yeni rota başka görevi bastırmamalı. 320/360/393/412, üç sınıf, iki cinsiyet; mevcut natural_chain.py üzerinden 0–46 görev, her üç görevde reload, tek makbuz. Düşmanlar dönüş yolunda öldürebilir; henüz engellendiği kanıtlanmadı.
3. Eğer rota güvenli ulaşımı sağlamazsa mevcut hareket ve hasar akışını incele; ücretsiz bağışıklık/XP verme yok. Gelişim avının seviye uyumu ayrı test, düşük can döngüsü oyuncuyu kilitlememeli. Doğal farm ve güç dengesi, XP günlük tavanı eklenmeden.
4. Tam HTML/tek index ZIP yedeği, SHA256/CRC ve gerçek QA kanıtı kayıt altına alınmadan yeni oyun sürümü kabul edilmez. Önce bu iş, ardından ölüm/dirilme ve savaş devamı, zindan hakları, çanta/posta. Fiziksel Android ve gerçek sunucu halen açık.

## 07.12.2026 — GitHub Actions ile DNS bağımsız gerçek Node doğrulaması
- [Run 47713054297](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47713054297), commit 27d1d874bf6ab8ae397084e1514142684b516303: gerçek Node 38/38 istemci + 15/15 güvenli bekleme testi. V30a parça SHA256, birleşik ZIP SHA256 ve CRC, giriş HTML SHA256, yama ve aday ZIP CRC geçti.
- Aday HTML 71.069.897 bayt, SHA256 8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9. İlk koşu ZIP SHA256 db2550f86b58afabdb0f6ab44dfcd30888545d1eccd41d41f7417c5fcf3abcba (ZIP zaman damgasına göre değişebilir). İlk koşuda artifact yükleme yok; kalıcı yedek kabul edilmez.
- Yeni CI: tam ZIP ve hash/CRC manifesti artifact olarak yüklenir; gerçek Node RED, iki genişlikte gerçek Chromium kontrollü görevi 13, ardından taze profille doğal zincir 14'e kadar. Artifact saklama 30 gündür; Drive veya başka kalıcı yedek geri-okuma doğrulaması ayrıca gerekir. Yeni koşu sonucu henüz açık. Android / tüm görevler / gerçek sunucu ve görsel denetim açık. Ana dal/yayın değiştirilmedi.
