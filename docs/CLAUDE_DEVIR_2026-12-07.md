# Claude devir kaydı — 07.12.2026

## Gerçek dal durumu ve seçim
- Geliştirme temeli: claude/new-session-5q0boy, 68a755ef50af7b79d11f91f47522f8ea24e5ffa0 (V30 ekonomi, V30a yoldaş/kanat adayları). main'e göre 305 ileride/8 geride; compare dosya listesi 300 ile sınırlı.
- Diğer dal: claude/claude-onarim-komutu-3dd6oy, e6c0fd735ec3b6ebfa20ea4757e18c9de6971875 (3.337 regresyon kayıtları). main'e göre 38 ileride/192 geride. Tam kod birleştirilmedi; eski 3D ve binek yamaları kaynak/hash uyumu ve regresyon ile ayrı ele alınacak.
- main'in Claude dalına göre 8 yeni commitinde 6 şartname dosyası var. Altısı da bu devir dalına içerik SHA eşleşmesiyle aktarıldı. Bu seçmeli dosya aktarımıdır, bütün dalların Git merge işlemi değildir. main ve iki Claude dalı değiştirilmedi.
- Yeni dal: handoff/claude-v30-20261207. Bu dalda çalış. Ana index.html, oyun kaydı ve canlı sürüm korunuyor. Yeni oyun HTML/ZIP oluşturulmadı; sadece online adaptörü, test ve belgeler değişti.

## Düzeltilen P0: belirsiz HTTP yanıtında işlem makbuzunun kaybolması
Dosya: online/client/km-online.js, commit f383e763098a9fc280ee93c6d988f67c2ba5dca2.
Eski raw() bütün başarısız HTTP cevaplarını kesin ret sayıyordu; geçici gateway/timeout/kota/oturum yanıtı veya okunamayan/null başarı yanıtı, sunucunun işlem yapıp yapmadığını kanıtlamaz. Bekleyen idempotency kaydı silinebiliyor, oyuncu ödülünü yeniden isteyebiliyordu. Yeni kod geçici/belirsiz yanıtlarda aynı anahtarı saklar, ödülü dondurur, yeniden deneme veya makbuz çözümü yapar. Açık alan kuralı reddi (örn. HTTP 400 KM_LOCKED) halen kesin ret sayılır. İşlem başlar başlamaz ödül dondurulur. Supabase RPC sözleşmesi veya veritabanı değiştirilmedi.

Test: online/test/client-http-receipts.test.js, commit 2cf96671e01e4f12440fc8f7848d558ee09351e4.
Gerçek eski/yeni JS modülleri izole V8 ortamında, enjekte edilen fetch, timer ve node:test/strict assertion eşdeğeri ile aynı 18 test üzerinden yürütüldü. Önce 2/18, sonra 18/18 geçti. HTTP 401,403,408,409,425,429,500,502,503,504; kesin domain reddi; okunamayan ve null başarı; makbuz sorgusu; aynı idempotency anahtarı; kapalı bayrak; beklerken ödül dondurma; oturum yok. Node test runner, gerçek PostgreSQL/Supabase, gerçek ağ ve Android BU TUR çalıştırılmadı. Tam clone DNS hatası: Could not resolve host: github.com. GitHub connector ile yazma doğrulandı. İki eski dalın baş commitinde push Actions sonucu bulunmadı. Replica Recon/Test/Diff ve fiziksel görsel denetim yapılmadı; bu yama HTML/görsel değiştirmiyor. Supabase hata kodu referansı: https://supabase.com/docs/guides/api/rest/postgrest-error-codes ; https://docs.postgrest.org/en/v12/references/errors.html . Changelog .md erişilemedi. KFS resmi mağaza sayfası kontrol edildi: https://play.google.com/store/apps/details?id=com.rxsjus.an.watt .

## Yeni kullanıcı kuralları ve öncelik
1. Önce AGENTS.md, kesin şartname, KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md ve bağlı 5 belgeyi oku. ONAY_BEKLEYENLER.md eski araştırma kaydıdır; yeni kullanıcı kuralıyla çelişen O23/O39/O41-a ve doğrudan 4/5 yıldız önerilerini üretime alma. Eski oyuncunun eşyasını değiştirme.
2. Boss yıldızlı drop yalnız 2★; 5 kırmızı 2★ → kırmızı 3★. 3–5★ doğrudan ödül/garanti yoluyla verilmemeli; eski V30 simülasyonunu yeni kural ile yeniden çalıştır. Rün Taşı/pembe ve Prizma Rünü ileri geçişi aday, tarif ve oranları kesinleşmedi. Kule günlük ekipmanı/garanti, V30 0007 sunucu ve yerel motor birlikte güncellenmeli.
3. V29 tavansız XP ve V30a 100 seviye yoldaş/kanat adaylarını hash doğrulayarak incele; ana oyuna alınmış sayma. Sv200 sonrası ağırlaşma, 500+100, günlük XP tavanı ekleme. B1/B2/B3 hakları ve VIP kullanıcı kararını koru.
4. A0 istemci bağlantısı, gerçek bulut test projesi ve iki cihaz testi hâlâ açık. Yeni 18 testin gerçek Node yürütmesi: cd online && node --test test/client-http-receipts.test.js ; ardından mevcut npm test ve e2e komutlarıyla regresyon. Yeni yama için özellikle hesap değişiminde pending ayrımı, eşzamanlı resolve/flush, bozuk storage, hatalı başarı gövdesi şeması ve gerçek RPC makbuz sözleşmesi RED denetimi yap; bu ek maddeler henüz doğrulanmadı.
5. Lonca ve ortak depo ilk gerçek sosyal dilim; sonra bağış, görev, mağaza, PvE, aynı sunucu ve çapraz sunucu savaşları. Pazar/ileri sistemler ayrı açık listede. Tüketicisi hazır olmayan malzeme dağıtma.
6. Tam HTML/ZIP yedek ve SHA/CRC, 3A–3E kabul kapıları, Android ve görsel denetim zorunlu. Önceki AGENTS yedek kuralları geçerli; hiçbir ana dal/yayın birleşimi test ve kabul olmadan yapılmaz.

Bu kayıt tam oyun devri veya yayın onayı değildir. Bir P0 istemci düzeltmesi ve altı şartname aktarımı doğrulanmıştır; diğer işler AÇIK.
