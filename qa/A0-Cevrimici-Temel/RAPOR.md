# A0 — Çevrim içi temel, ilk dikey dilim (06.12.2026)

Komut: `docs/KOMUT_TUM_SISTEMLER_ONLINE_06122026/` (01_CEVRIMICI_ALTYAPI_ONCELIK.md N01–N16).
Dal: `claude/new-session-5q0boy`, taban `ccr-73eb4179-ft2htl` @ `862ff25`.
**Yeni oyun sürümü yok.** `index.html`, V25 ve kayıt anahtarları değişmedi; yeni HTML/ZIP üretilmedi. Bu commit sunucu kodu, istemci adaptörü ve testtir.

## K01 — V25 temel doğrulaması

| Kontrol | Sonuç |
|---|---|
| `Kirik_Muhur_P0_V25_TEST.zip` SHA-256 | `01fe7dee…8344689` ✔ (BIRLESTIRME.md ile aynı) |
| `unzip -t` CRC | Hata yok ✔ |
| `part00+part01` birleştirme `cmp` | Bayt eş ✔ |
| Açılan `index.html` SHA-256 | `9625eaef…4add32` ✔ |
| V25 tarayıcı regresyonları | Bu turda **çalıştırılmadı** (oyun koduna dokunulmadı); açık. |

## Yapılanlar

- `online/db/migrations/0001_foundation.sql`: hesap, karakter, cüzdan, defter (ledger), eşya örneği, makbuz, günlük hak, koşu (run), içerik sürümü/görev/koşu tabloları; PK/FK/unique/check; 11 tabloda RLS; istemciye yalnız kendi satırını okuma; 7 RPC.
- `online/client/km-online.js`: API v1 adaptörü. Varsayılan kapalı; idempotency anahtarı, aynı anahtarla tekrar deneme, sonucu bilinmeyen işlemde ödül dondurma + makbuzla çözme. Oyun kayıt anahtarlarından ayrı `kirikMuhurOnlinePendingV1` anahtarı.
- `online/test/`: geçici yerel PostgreSQL 16 kümesi + Supabase rol/`auth.uid()` emülasyonu; 21 test; yerel ölçüm betiği.

## Test sonucu — ortam: **yerel PostgreSQL 16.15 + Supabase emülasyonu** (gerçek Supabase değil)

`npm test` → **21/21 geçti** ([test-cikti.txt](test-cikti.txt)).

| Test | Kapsam |
|---|---|
| Yetki denetimi | 11 tabloda RLS açık; `authenticated` için INSERT/UPDATE/DELETE yok, `anon` SELECT yok; 15+ definer fonksiyonda `search_path=""`; `km_private` çalıştırılamaz |
| Anon/oturumsuz | `anon` RPC çağıramaz; oturumsuz `KM_AUTH` |
| A/B izolasyonu | B, A'nın karakter/cüzdan/defterini göremez; görev/profil/koşu RPC'leri `KM_FORBIDDEN` |
| Doğrudan yazma | wallet/level/item yazma, özel fonksiyon, test saati → `permission denied`; negatif bakiye `check` ile red |
| Görev teslimi | Sv1→3, XP 215, 100 altın, eşya çantada; aynı anahtar = aynı makbuz; ikinci teslim `KM_ALREADY`; anahtar başka işlemde `KM_IDEM_CONFLICT` |
| Görev kapıları | önceki görev, seviye, yok olan görev |
| Yarış ×2 | 6 eşzamanlı farklı istek → 1 ödül; 6 eşzamanlı aynı anahtar → 1 makbuz, 1 altın satırı |
| Atomiklik | Eşya yazımına enjekte hata → XP/altın/makbuz kalmaz; sonra normal teslim çalışır |
| Günlük sınır/banka | 1. gün Sv20 sınırı, banka = 10 seviye, fazlası `xp_clipped`; +1 gün sınır 30, banka seviyeye döner; doğum günü değişmez; saat geri alınınca seviye düşmez |
| XP Zindanı | Rezervasyon tekrar paketi aynı `run_id`; tek aktif koşu; erken zafer `KM_EARLY`; 99999 öldürme iddiası → 100 (40/dk × 150 sn); tek ödül; yenilgi 0; 3. giriş `KM_NO_ENTRY`; TSİ gün geçişinde hak yenilenir |
| Süre dolumu | Süresi geçen koşu `KM_EXPIRED`, ödülsüz; sonraki rezervasyonda `expired`; B, A'nın koşusunu bitiremez |
| Profil senkronu | Eski revizyon `KM_STALE`; `gold` gibi yetkili alan reddi; 32 KB sınırı |
| Makbuz sorgusu | bilinen/bilinmeyen; B, A'nın makbuzunu göremez |
| Hız sınırı + girdi | `<script>` ad, yuva 4, dolu yuva, kısa anahtar reddi; 60/dk üstü `KM_RATE` |
| Adaptör (6 test) | Kapalı bayrak ağ çağrısı yapmaz ve kuyruk biriktirmez; yanıt kaybı → `KM_UNKNOWN` + ödül donar → makbuzla aynı sonuç, altın 1 kez; istek kaybı → aynı anahtarla yeniden gönderim, 1 makbuz; otomatik tekrar aynı anahtar; kesin red tekrar denenmez; aynı hesap iki "cihaz" eşzamanlı teslim → 1 ödül, eski revizyon reddi |

**RED kanıtı (mutasyon testi):** wallet RLS `using(true)` yapıldı → A/B testi kırıldı; görev tekrar kontrolü kaldırıldı → 2 test kırıldı (unique indeks yine çift ödülü engelledi); erken zafer kontrolü kaldırıldı → zindan testi kırıldı; öldürme sınırı kaldırıldı → zindan testi kırıldı. Geri alınınca 15/15 (o anki DB testi sayısı).

**Bu turda testin bulduğu gerçek hata:** adaptör, bayrak kapalıyken mutasyonu bekleyen kuyruğa yazıp `KM_UNKNOWN` dönüyordu → düzeltildi (kapalıyken `KM_OFFLINE`, kuyruk boş).

## N14 — yerel ölçüm (gerçek servis değil, 4 çekirdek kapsayıcı)

[bench-yerel.jsonl](bench-yerel.jsonl). Her sanal oyuncu 5 RPC (karakter, 2 görev, rezervasyon, bitiş).

| Sanal kullanıcı | RPC | Hata | p50 | p95 | RPC/sn |
|---:|---:|---:|---:|---:|---:|
| 2 | 10 | 0 | 3,9 ms | 8,0 ms | 385 |
| 10 | 50 | 0 | 10,1 ms | 19,1 ms | 735 |
| 50 | 250 | 0 | 41,1 ms | 83,9 ms | 845 |

Oyuncu başına makbuz verisi ~2,1 KB (5 işlem). Ağ gecikmesi, PostgREST, Supabase kotası ve websocket ölçülmedi; bu rakamlardan kapasite garantisi çıkarılmaz.

## Durum (04_TEST_VE_TESLIM_KAPILARI sözlüğü)

| ID | Durum | Not / engel |
|---|---|---|
| N01 | GELISTIRILIYOR | Depoda önceki çevrim içi API yok (Arena Forge sunucusu ayrı proje, dokunulmadı). Supabase proje erişimi/anahtarı **yok** → staging ENGELLI. Offline kayıt anahtarı `kirikMuhurQuestFlowV324Test`. |
| N02 | GELISTIRILIYOR | API v1 + domain tabloları. Ekipman/depo/entitlement/session ayrıntısı ve eski save adaptörü açık. |
| N03 | ENGELLI | Kimlik Supabase Auth'tan (`auth.uid()`); kayıt/giriş/parola kurtarma gerçek proje olmadan test edilemez. |
| N04 | KONTROLLU_TEST_GECTI (yerel) | Gerçek Supabase'e uygulanmadı. |
| N05 | KONTROLLU_TEST_GECTI (yerel) | Supabase Security Advisor çalıştırılmadı. Hız sınırı DB içinde, basit pencere. |
| N06 | GELISTIRILIYOR | TSİ günlük sınır + doğum günü testli; **pazartesi haftalık sınır yok**. |
| N07 | BEKLIYOR | Offline→online aktarım yazılmadı. |
| N08 | KONTROLLU_TEST_GECTI (yerel) | Revizyon + idempotency; gerçek iki cihaz yok. |
| N09 | KONTROLLU_TEST_GECTI (yerel) | İçerik `test-v1` tohumu; gerçek görev tablosu HTML'den dışa aktarılmadı. |
| N10 | GELISTIRILIYOR | Rezervasyon/sonuç/tek ödül var. Checkpoint/devam (V25 modeli), bilet, V16 iade (O3 onayı bekliyor) yok. Öldürme sayısı hâlâ sınırlandırılmış **istemci iddiası** — otoriter savaş simülasyonu değil. |
| N11 | KONTROLLU_TEST_GECTI (yerel) | Ağ kaybı köprüde enjekte edildi; tarayıcı sekme/telefon öldürme testi yok. |
| N12 | BEKLIYOR | Sohbet yok. |
| N13 | GELISTIRILIYOR | Negatif testler yerelde; gerçek ortak test ortamı yok. |
| N14 | GELISTIRILIYOR | Yalnız yerel ölçüm. |
| N15 | GELISTIRILIYOR | Migration, adaptör, sözleşme, örnek env, test kurulumu, tohum, rollback GitHub'da. Gerçek staging ENGELLI. |
| N16 | BEKLIYOR | Oyun HTML'ine bağlanmadı. |
| K01 | KONTROLLU_TEST_GECTI (hash/CRC) | Tarayıcı regresyonları bu turda çalıştırılmadı. |

**A0 kapanmadı.** Kapanış için: gerçek Supabase test projesi (ücretsiz katman, ayrı proje), iki test hesabı, iki istemci ve N16 entegrasyonu gerekir.

## Açık riskler

1. Zindan öldürme sayısı istemci iddiası (üst sınırlı). Tam otorite için sunucu tarafı dalga/HP simülasyonu gerekir.
2. Değerler (Sv20/+10/gün, 10 seviyelik banka, 2 günlük hak, 150 sn, 40 öldürme/dk, 60 çanta) TASLAK/TEST değeridir, onaylı ekonomi değildir.
3. Peri ilerlemesi sunucuda yok; Sv500'de XP `xp_clipped` olarak kaydedilir.
4. Hız sınırı tablosu temizlenmiyor (kullanıcı×işlem başına tek satır; büyümesi sınırlı).
5. `km_private.clock` test saati: üretimde boş olmalı; yalnız veritabanı sahibi yazabilir.

## Onay gerektirenler (yeni)

- **Supabase test projesi:** Ücretsiz katmanda ayrı proje açılması ve bu oturuma yalnız o projeye erişim (publishable anahtar + migration uygulama yetkisi). Başka oyunların projelerine dokunulmaz.
- `CLAUDE.md`'deki "gerçek sunucu yok" kuralı 06.12.2026 komutuyla "ayrı test ortamında çevrim içi altyapı serbest" olarak güncellendi; canlı/ücretli/yayın hâlâ onaylı.

## Sonraki görev

1. N16 hazırlığı: V25 HTML'den görev tablosunu (`mission_id`, ödül, seviye kapısı) çıkaran içerik dışa aktarım betiği → `content_version` = oyun sürümü.
2. N06 haftalık sınır, N07 dry-run aktarım doğrulayıcısı (yalnız okuma).
3. A1: V26 taslağını (`qa/V26-XP-Gunluk-Sinir/patch_v26_xp.py`) V25 üzerinde gerçek akış ve RED testlerinden geçirmek (X01, V26 RED TEAM 1–4).
