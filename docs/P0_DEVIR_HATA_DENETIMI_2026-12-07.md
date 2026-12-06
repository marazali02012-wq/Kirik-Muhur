# P0 — Kayıt, görev, savaş ve ödül bütünlüğü
07.12.2026. Devir dalı: handoff/claude-v30-20261207. Aşama 1 devam ediyor.
## Uygulanan düzeltme
- online/client/km-online.js: 1bf2877b5a960a76673c9be8357bb00b94414282.
- Bozuk JSON/geçersiz kuyruk biçimi veya yazma hatasında boş kuyrukla devam etme; özgün kaydı koru, işlemi durdur.
- Mutasyon başarı yanıtı nesne ve ok:true olmalı. Makbuz sorgusunda yalnız ok:false/error:KM_UNKNOWN açıkça gelirse yeniden gönder; belirsiz başka yanıtı makbuz yok sayma.
- Aynı adaptörde bekleyen ödül çözülene kadar yeni mutasyon engellenir. Eşzamanlı resolvePending çağrısı birleştirilir, ilk gönderim devam ederken yeniden gönderilmez.
- Aynı savaş izleyicisinde checkpoint ve finish sıralanır, çift finish tek çağrı; geçersiz accepted/kills kabul edilmez. 400 üzeri bekleyen olay sessizce atılmasın: önce flush gerektirir.
- Ödül dondurma durumu depodaki bekleyen kaydı da kontrol eder. Mevcut HTML/yerel kayıt anahtarı, SQL ve oyun dengesi değişmedi.
## Kanıt
Test dosyası online/test/client-p0-integrity.test.js (a5a7e73bfdca14f1c7ae9b969c03ee3b526c0509).
Gerçek önceki/yeni JS adaptörü izole V8 yürütmesinde enjekte edilmiş fetch/timer ile test edildi. node:test ve assertion eşdeğeri kullanıldı, Node test runner değil. Yeni 12 senaryo: önce 1 geçti, 10 başarısız, 1 eski kodda çözümsüz bekleme riski nedeniyle çalıştırılmadı; sonra 12/12. Önceki HTTP testleri 18/18 tekrar geçti. Toplam 30/30 kontrollü istemci testi. SQL kaynaklarında km_receipt_lookup açık KM_UNKNOWN sözleşmesi ve checkpoint accepted/kills alanları okunarak doğrulandı; gerçek DB üzerinde sorgu yürütülmedi.
## Açık P0
- Hesap değişiminde ortak localStorage kuyruğunun kullanıcı kimliğine bağlanması (gerçek Auth kimliği ve migration kararı), sekmeler/cihazlar arası eşzamanlı gönderim, tam yanıt/makbuz kimliği şema doğrulaması. Bu yama yalnız aynı adaptör/izleyici eşzamanlılığını ele alır.
- Finish sonucu belirsizken makbuz çözülüp tekrar finish denenmesi, yeniden oluşturulmuş savaş izleyicisinde sunucu kills başlangıç değeri; gerçek sunucu sözleşmesiyle ek test.
- Node: cd online && node --test test/client-http-receipts.test.js test/client-p0-integrity.test.js ; ardından npm test ve gerçek Supabase e2e.
- Yerel oyun HTML kaynak ve ZIP hash/CRC, P0 doğal görev zinciri (görev 13 tehlikeli bekleme), savaş/dirilme, XP zindanı devam ve tek ödül, çanta/posta, gerçek Android. Bu tur çalıştırılmadı.
- Claude ana dal ve main değiştirilmedi, yeni oyun sürümü/ZIP yok. Tam oyun veya aşama 1 tamamlandı denmez. Görsel değişiklik yok; fiziksel cihaz, Replica ve tam regresyon açık.
