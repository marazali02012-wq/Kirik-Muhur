# 24 dal çapraz denetimi — 07.12.2026
Karşılaştırma tabanı: handoff/claude-v30-20261207 @ 1eff5d5f572a184f84b9aabdb9627f83f7e28f18. Tüm 24 uzak dalın uç commitleri ve karşılaştırma yönleri sorgulandı. 300 dosyaya ulaşan sonuçlar sınırlı; tüm dosyaların içerik denetimi tamamlanmış değildir.
| Dal | Ayrışma (ileri/geri) | Karar |
|---|---:|---|
| main | 8/450 | Listelenen 6 şartname aktif dalda byte düzeyinde aynı metin; üzerine yazma yok |
| ccr-73eb4179-ft2htl | 0/187 | Atası, geri alma yok |
| ccr-8065385b-gkmyx1 | 7/633 | Forge araç arşivi; oyunla toplu birleştirme yok |
| claude/claude-onarim-komutu-3dd6oy | 38/634 | Eski 3.25–3.35 prototipler; seçmeli QA incelemesi |
| claude/new-session-5q0boy | 0/145 | Atası, zaten içeriliyor |
| claude/new-session-asfkbr | 22/94 | C01–C07 izole adaylar, ayrı entegrasyon ve P0 regresyon |
| g01-gorsel-varliklar | 0/454 | Atası |
| handoff/claude-v30-20261207 | 0/0 | Aktif geliştirme; main korunur |
| handoff/v30a-ekonomi-dogrulama | 3/145 | 3 dosya taşındı, iki hesap düzeltmesi; CI açık |
| kaykit-archive | 3/633 | Arşiv README; çalışma kodu değil |
| kirik-muhur/fbx15-p0-savas-duraklatma | 0/276 | Atası |
| kirik-muhur-3-224-superpowers-qa | 19/260 | Eski XP arena doğal süre/sonuç QA; seçmeli regresyon |
| stage3-reward-ui-314 | 34/645 | Eski prototip/rapor, görsel karşılaştırma; HTML üzerine yazma yok |
| referans/kung-fu-saga | 9/596 | 222 ekran metin kayıtları, salt okunur referans |
| referans/kung-fu-saga-01…07 | her biri 2/596 | Parça metin kayıtları, aynı isimli dosyaları toplu merge etme |
| referans/kung-fu-saga-08…10 | her biri 8/596 | İlave parça metin kayıtları, kaynak görseller Library arşivinde |
## Yapılan gerçek aktarım
- Ekonomi: de87ade8f7adadc89cf4f1226b08a86321d0eb72 ile üç dosya aktif dala alındı. Bütçe regresyonu e1e768e30b65958765aada58a2a5d8f79e3c3a78. Tüm 730 günlük simülasyon ve oyun dengeleme kabulü açık.
- Çanta: kayıt regresyonu 47851470601 2/2 başarılı. Görsel 47851470663 0/4 (R1 etiketi), mücevher kontrastı düzeldi. R1 için gerçek km364Grid kaynak etiketi b19f478c908062f1b88259ccac628731ff06d61f ile düzeltildi; yeniden test açık.
- Claude C01/C02: d44d4489f293d613a4a0435fd90c9bf0c14567ca sabit kaynak. ba259d044e51b1f90bf7f1d5693d89d08852779f iş akışı P0 depo SHA doğrular, ayrı aday üretir, çekirdek/parite/orijinal tarayıcı ve P0 kayıt testleri çalıştırır. Bu aday arayüz zincirine entegre değildir. C01 füzyonunda senkron save kullanımı P0 native ACK riski; gerçek kesinti denetimi olmadan kabul yok. C02 eski lobi kartı DOM'una bağlı, yeni lobiye bölge filtresi ve Peri eşikleri uyarlanmalı; geçerli taslaklar ayrı tutulur.
## Sonraki sıra
1. Çanta kontrast görsel kabulü ve entegre kayıt güvenliği.
2. C01/C02 çapraz aday testlerinin hatalarını çöz; C01 native ACK RED/GREEN, ardından lobi ve ekipman UI uyumu. 7 bölge içeriği tekrar sıfırdan yazılmaz. Taslak ekonomi/Peri eşikleri kesinleşmiş sayılmaz.
3. C03/C04 (kayıt yarışı çözümü ve gerçek XP/ekonomi), C05/C05b (evrim ve yoldaş), C06/C07 sunucu adayları; gerçek Supabase A0 ve iki cihaz ayrı kabul.
4. Eski Superpowers QA'daki doğal süre ve savaş sonucu testlerini yeni kayıtta port et; eski prototip HTML'leri değiştirme.
5. Arayüz sistemi sayısı ile oyun genel hazır olma oranı ayrı; izole aday, entegre test, görsel kabul, cihaz ve sunucu kabulü ayrı takip edilir.
