# A0: Çevrim içi temel, API v1.2 (06.12.2026)

- **Komut:** `docs/KOMUT_TUM_SISTEMLER_ONLINE_06122026/`, N01–N16, X01–X18, K01–K11.
- **Dal:** `claude/new-session-5q0boy`.
- **Oyun dosyası:** bu klasör oyunu değiştirmez; ana `index.html` ve kayıt anahtarları aynı kaldı. Oyun tarafındaki V26 test adayı ayrı raporda: [qa/V26-XP-Gunluk-Sinir](../V26-XP-Gunluk-Sinir/RAPOR.md).
- **Önceki sürüm:** v1 raporu git geçmişinde (`f6b9661`).

## Ortamlar ve sonuçlar

| Ortam | Ne | Sonuç | Kanıt |
|---|---|---|---|
| Yerel PostgreSQL 16 + auth saplaması | `npm test`: DB, adaptör ve içerik dışa aktarım testleri | **35/35** | [test-cikti-v1.2.txt](test-cikti-v1.2.txt) |
| **Gerçek yerel Supabase yığını**: Docker, CLI 3.5.0, postgres 17, GoTrue, PostgREST, Kong | `npm run test:e2e`: yalnız publishable anahtar, gerçek HTTP | **7/7** | [e2e-supabase-yerel.txt](e2e-supabase-yerel.txt), [imajlar](supabase-yerel-imajlar.txt) |
| Aynı yığın | `supabase db lint`, `supabase db advisors` | Hata yok, uyarı yok | [supabase-lint-advisors.txt](supabase-lint-advisors.txt) |
| Yerel PG16 | Geri alma zinciri: `0003_down` → `0002_down` → `0001_down`, ardından yeniden kurulum | Sonuç aşağıda | Bu rapor |
| Supabase bulut test projesi | Yok | **ENGELLI** | Aşağıda |

**Geri alma zinciri:**
- `0003_down` → API 1.1.
- `0002_down` → API 1.
- `0001_down` → 0 tablo, 0 `km_` fonksiyonu, `km_private` şeması yok.
- Yalnız `0001_down` doğrudan v1.2'den çalıştırıldığında da her şey silinir.
- Ardından tüm migration'lar ve seed yeniden kuruluyor (API 1.2).
- **Bu turda bulunan eski hata:** `0002_down`, `km_server_time`'ı silinmiş `km_private.week`'e bağlı bırakıyordu; `0001_down` ise 0002 sonrası `km_character` tipine bağlı fonksiyonlar yüzünden düşüyordu. İkisi de düzeltildi, `db/0003_down.sql` eklendi.

## Sunucu savaş doğrulaması (oyuncunun öldürme sayısına güvenilmez)

İstemci yalnız `{w, i, t}` olaylarını gönderir; sayımı sunucu yapar. Sunucu şunları denetler:

- **Sıra ve tekillik:** her olay sırayla gelmeli; aynı düşman iki kez sayılmaz.
- **Dalga ve düşman:** olay var olan bir dalgaya ve düşmana ait olmalı. Düşman sayısı `min(4, w+1)`.
- **Zaman:**
  - Olay zamanı sunucu saatine göre geçen süreyi aşamaz (`tol_ms` 1500).
  - Bir düşman en erken `can / hasar_tavanı` sürede ölebilir.
  - Bir dalga en erken `min_wave_ms` sürede biter (`intra_tol_ms` 100).
- **Değerler:**
  - Düşman canı: `round((55+19w+13·Sv)·can_çarpanı)`.
  - Hasar tavanı: `sınıf_saldırısı(Sv, Peri) × gear_mult × dmg_per_s_mult × crit`.
- **Geçersiz olay:** ilk geçersiz olayda doğrulama durur, anomali kaydedilir ve sayım kabul edilen olaylarla sınırlı kalır.
- **Zafer koşulları:**
  - Zindan: zafer yalnız süre dolunca.
  - Arena: zafer yalnız rakibin `(1,0)` doğrulanmış ölümüyle.
- **XP:** `öldürme × floor(L·95·0.8·zorluk/9)`. Formül 1–500 × 4 zorluk için oyundaki V26 formülüyle birebir karşılaştırıldı.

| Saldırı denemesi | Sonuç |
|---|---|
| 99999 öldürme iddiası | Yalnız doğrulanabilen kadar sayıldı. |
| Olay göndermeyen oyuncu | 0 XP aldı. |
| Çok hızlı öldürme, tekrar olay, dalga atlama, gelecekteki zaman, olmayan düşman | Reddedildi. |
| Sv1 kahraman | 150 sn'de seviyesine göre üst sınırdan fazla dalga temizleyemiyor. |
| Ara kayıt yanıtı kayboldu | Olay iki kez sayılmadı; devam sunucu durumundan sürdü (adaptör testi). |

**TASLAK değerler:** `gear_mult 3`, `min_wave_ms 1500` ve diğer hasar tavanı değerleri gerçek ekipman verisiyle ölçülmeden kalibre edilmedi (X18). Onay listesinde.

## Görev durumu (04_TEST_VE_TESLIM_KAPILARI sözlüğü)

| ID | Durum | Not / engel |
|---|---|---|
| N01 | GELISTIRILIYOR | Ayrı yerel Supabase projesi `kirik-muhur` kuruldu. Bulut projesi ENGELLI. Arena Forge ve Forge Studio veritabanlarına dokunulmadı. |
| N02 | KONTROLLU_TEST_GECTI (yerel) | API v1.2: 15 RPC. Sözleşme: [online/README.md](../../online/README.md). |
| N03 | KONTROLLU_TEST_GECTI (yerel Supabase) | GoTrue ile kayıt, giriş, yenileme ve çıkış gerçek HTTP'de test edildi; kurcalanmış JWT reddedildi. Parola kurtarma e-postası test edilmedi. |
| N04 | KONTROLLU_TEST_GECTI (yerel Supabase) | Migration'lar gerçek Supabase Postgres 17'de çalıştı. Lint ve advisors temiz. |
| N05 | KONTROLLU_TEST_GECTI (yerel Supabase) | RLS REST üzerinden de doğrulandı; anon RPC çağrısı reddedildi. |
| N06 | KONTROLLU_TEST_GECTI (yerel) | Günlük sınır, TSİ gün dönümü ve pazartesi TSİ 00.00 haftalık sıfırlama. Gün geçişi haftalık hakkı açmaz. |
| N07 | KONTROLLU_TEST_GECTI (yerel Supabase) | Kayıt aktarımı: dry-run önizleme hiçbir şeyi değiştirmez; aktarım tek seferlik. Doğrulanamayan altın kırpılır, görevler ödülsüz sayılır. **Politika TASLAK.** |
| N08 | KONTROLLU_TEST_GECTI (yerel) | İki cihaz: tek yazıcı oturum epoch'u, eski revizyon reddi, yetkili alan reddi. Gerçek iki fiziksel cihaz yok. |
| N09 | KONTROLLU_TEST_GECTI (yerel Supabase) | Gerçek görev tablosu V26 HTML'den dışa aktarıldı: 46 görev, 14 seviye kapısı; çalışma anındaki tabloyla 46/46 eşit ([n16-icerik-esitlik.txt](n16-icerik-esitlik.txt)). Testler hâlâ `test-v1` tohumunu kullanıyor. |
| N10 | KONTROLLU_TEST_GECTI (yerel Supabase) | Olay tabanlı savaş doğrulaması, ara kayıt, devam ve tek ödül. Değerler TASLAK. |
| N11 | KONTROLLU_TEST_GECTI (yerel) | Yanıt ve istek kaybı adaptörde enjekte edildi. Telefonda uygulamayı öldürme testi yok. |
| N12 | BEKLIYOR | Sohbet yok. |
| N13 | KONTROLLU_TEST_GECTI (yerel Supabase) | Aynı hesap iki "cihaz"dan eşzamanlı istek gönderdi: tek ödül. Gerçek ortak test ortamı yok. |
| N14 | GELISTIRILIYOR | Yalnız v1 için yerel ölçüm yapıldı ([bench-yerel.jsonl](bench-yerel.jsonl)). |
| N15 | GELISTIRILIYOR | Migration, seed, geri alma, test ve sözleşme GitHub'da. Bulut staging ENGELLI. |
| N16 | GELISTIRILIYOR | İçerik sözleşmesi hazır: `online/tools/export-missions.js` → `content_version = v26-a01dd0bf`. Üretilen SQL iki kez uygulanabiliyor ve `km_claim_mission` bu içerikle test edildi. Oyun HTML'ine adaptör bağlantısı yok; adaptör varsayılan olarak kapalı. Ruh tozu ve güç kapısı şemada yok. |
| X05 / X06 | KONTROLLU_TEST_GECTI (yerel) | Sunucu XP Zindanı ve XP Arenası kuralları. |
| X07 | KONTROLLU_TEST_GECTI (yerel Supabase) | Sınav Mührü: günde 2 altın alımı ve biletle giriş. |
| Peri | KONTROLLU_TEST_GECTI (yerel) | Sv500 dönüşümü bir kez; Peri ihtiyacı `47500+(l−1)·950`, tavan 100. Dönüşüm yapılmamış Sv500'de XP içeriği kapalı (oyundaki `km3165CanXP`). |

**A0 kapanmadı.** Kapanış için gerekenler:
- Supabase bulut test projesi (ücretsiz, ayrı proje),
- iki gerçek test hesabı ve iki cihaz,
- N16 oyun entegrasyonu.

## Engeller

1. **Supabase bulut projesi:** Bu oturumda Supabase hesabı ya da erişim anahtarı yok. Ücretli hizmet açılmadı.
   - Geliştirme, komut gereği yerel Supabase altyapısıyla sürdürüldü.
   - Açılması için kullanıcının ücretsiz katmanda ayrı bir "kirik-muhur-test" projesi açması ve bu ortama yalnız o projenin erişim anahtarını vermesi gerekir. Anahtar ortam ayarlarına girer, depoya girmez.
2. **GitHub, Supabase ve Context7 MCP:** Kimlik doğrulama gerekiyor; uç noktalar belirteçsiz 401 dönüyor. Ayrıntı: `docs/ARAC_DURUMU_06122026.md`.
3. **Fiziksel Android:** BEKLİYOR.

## Açık riskler

1. Hasar tavanı değerleri TASLAK. Çok yüksek seçilirse hileyi kaçırır, çok düşük seçilirse güçlü oyuncuyu haksız reddeder. Gerçek ekipman tablosuyla kalibrasyon gerekir.
2. Doğrulama zaman ve can sınırına dayanıyor; tam deterministik savaş simülasyonu değil. Sınırın altında kalan küçük hız hileleri yakalanmaz.
3. `km_private.rate` tablosu temizlenmiyor; büyümesi kullanıcı × işlem sayısıyla sınırlı.
4. `km_private.clock` test saatidir; üretimde boş kalmalı.
