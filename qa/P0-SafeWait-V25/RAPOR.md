# P0-Q01 — Bağımsız V25 güvenli bekleme test adayı (07.12.2026)

Aşama 1 açık. V30a devir dalındaki yeni P0-Q01-Gate-Safe-Wait adayını DEĞİŞTİRMEZ. Bu ayrı aday yalnız V25 hash doğrulanmış tam kaynak üzerinde çalıştırıldı. Ana oyun, kayıt anahtarı, main ve canlı değiştirilmedi. V30a için birleştirme yapılmadı.

## Kök neden / değişiklik
Görev 13 büyüme kilidinde hareket ve savaş duruyor ama karakter düşmanların yanında kalıyor. Seviye yeterli fakat güç eksikken aktif gelişim avı sürüyor. İki gerçek fonksiyon değiştirildi: mevcut mapRoute ile Fener Köyü'ne geri dönüş, seviye şartı karşılanınca gelişim avını durdurma, kapı açılınca yalnız otomatik güvenli bekleme rotasını iptal etme. Manuel kontrol, yan görev, oyuncu rotası ve ödül modalı önceliği korunur. Işınlanma, can yenileme, kayıt şeması veya ödül değişikliği yok. Köye dönüş bir test adayı tasarım kararıdır; yolda düşman saldırısı veya rota bulunamaması halen risk.

## Gerçek ölçüm
Node v22.16.0: iki gerçek HTML fonksiyonu, enjekte edilmiş bağımlılıklar ile 1 eski hata doğrulaması + 13 aday kontrolü = 14/14. Gerçek Node süreç testi, bütün oyun/tarayıcı testi değildir. Chromium file:// ve localhost ERR_BLOCKED_BY_ADMINISTRATOR, doğrudan git DNS Could not resolve host: github.com. Önceki 38 istemci testi tekrar koşulmadı. Görsel, fiziksel Android, doğal görev zinciri açık. V25 giriş SHA kontrolü, iki tekil anchor ve ters yama bayt eşitliği denetlendi.

## Tam kaynak ve yedek
V25 taban ZIP 01fe7dee486fbbf3f6de7ceb0ed3de2340eee38df44a4ebac45c9fc558344689; HTML 9625eaefbc98244b3012359615c233f3f130f2f38299dd142d54422f2d4add32; CRC geçti.
Aday tek index.html ZIP: https://drive.google.com/file/d/1TovZfSuy1n31-TnUYvdJRDrKETW_ZsFo/view
ZIP 53.185.517 bayt SHA256 4f9faaae94df276bb26f7e939744c3684f566836aa2e61d2da91f4a1d482b56a; HTML 71.026.466 bayt SHA256 c6c3f4490305b49ae19007564d31f7d7aa57cc42b2ced108252d78c0aae6b1c1; CRC32 8b403712. Drive geri indirme SHA256 ve ZIP CRC eşleşti. Patch SHA256 3f194993362d0a636208c220847b8fd5cb1944ad8a27d9f9a5ad65c9aeab13a9; test SHA256 8c16d339ca73a39cff8f63ba2a786a64dab94bc5df91448ade0eda12d2582e4e; test sonucu SHA256 b8dcb308459308f385af234eb4ecccefcff2b31606b56db3dcbb42b9222b3cd2.

## Sıradaki
V30a adayının tam kaynak ve SHA doğrulaması, gerçek Node testleri ve tam Chromium/Android doğal görev, rota, ölüm/dirilme, kayıt ve ödül regresyonu. V25 adayı V30a yerine kullanılmamalı. 2. aşamaya geçilmedi.
