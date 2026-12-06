# P0.2 — Hesap değişimi ve bekleyen kayıt güvenliği
07.12.2026 | handoff/claude-v30-20261207 | Aşama 1 açık.

## Kök neden ve değişiklik
Eski adaptör kirikMuhurOnlinePendingV1 anahtarını tüm hesap ve projelerde ortak kullanıyordu. Makbuz sorgusu yeni hesabın tokeniyle yapılabiliyor ve makbuz bulunmayınca eski işlem tekrar gönderilebiliyordu. Karakter oluşturma gibi işlemler özellikle hesap sahibiyle bağlı.
- İstemci v1.3 (010b9fe578b634bc831aa30dfbbd6ee05933ef36): accountId UUID ve proje URL zorunlu; ayrı storage anahtarı. Token sub istek öncesinde ve başarılı cevap dönüşünde kapsamla karşılaştırılır; token imzasını ve yetkileri sunucu doğrular. Kimlik değişirse bekleyen kayıt korunur. Hesap değişiminde eski UI adaptörünü ayırmak entegrasyonun sorumluluğu.
- Eski sahipsiz kuyruk otomatik yeni hesaba atanmaz, silinmez; KM_LEGACY_PENDING ile kilitlenir. Bu korumacı tasarım kararıdır; ayrı sahip doğrulamalı kurtarma prosedürü henüz yok. Boş eski kuyruk engel değil.
- Üç eski test fixture'ı yeni sözleşmeye uyarlandı; gerçek DB testinin kendisi bu tur koşulmadı.
## Testler
online/test/client-account-scope.test.js (68aeaba8c9151d7852a98df878f98989caf695f6): 8 senaryo eski kodda 0/8, yeni 8/8. A/B hesabı, farklı proje, yanlış token, istek sırasında hesap değişimi, lookup/replay arası değişim, sahipsiz eski kuyruk, eksik kimlik, bozuk token.
Önceki 18 HTTP + 12 bütünlük = 30/30 tekrar geçti. Toplam 38/38. Gerçek JS modülü izole V8 ortamında enjekte edilen fetch/timer ve node:test/strict assert eşdeğerleri ile çalıştırıldı; gerçek Node runner, veritabanı, Auth, tarayıcı ve Android testi değil.
## Açık işler
- Aynı hesapta birden fazla sekme/cihaz; eşzamanlı storage güncellemesi, eski kuyruğun sahip doğrulamalı kurtarılması, gerçek Auth/HTML entegrasyonu ve JWT değişimi. Sunucu RLS ve oturum doğrulaması ayrı.
- Savaş finish makbuzu/reload ve yeni tracker başlangıcı; gerçek RPC sözleşmesiyle test.
- Doğal görev zinciri, görev 13 bekleme, ölüm/dirilme, XP zindanı, çanta/posta ve tek ödül; tam HTML/ZIP erişimi ve fiziksel Android gerekli.
- Sonraki işlem: görev 13 güvenli bekleme ve otomatik görev akışı denetimi; önceki açık güvenlik maddeleri kapanmış sayılmaz.
Ana oyun, yerel oyun kayıt anahtarı, SQL, main ve orijinal Claude dalı değiştirilmedi; yeni HTML/ZIP yok. Tam aşama 1 tamamlanmadı.
