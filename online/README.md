# Kırık Mühür — A0 çevrim içi temel (API v1)

Durum: **GELISTIRILIYOR / yerel KONTROLLU_TEST_GECTI**. Gerçek Supabase test projesi, iki fiziksel cihaz ve oyun HTML'ine bağlantı yok; bu yüzden A0 kapanmadı. Ayrıntı: [qa/A0-Cevrimici-Temel/RAPOR.md](../qa/A0-Cevrimici-Temel/RAPOR.md).

Bu klasör oyunu değiştirmez. `index.html`, V25 ve kayıt anahtarları dokunulmadan kalır; istemci adaptörü varsayılan olarak **kapalı**.

## Mimari

- **Veritabanı:** Supabase PostgreSQL hedeflenir (`auth.uid()`, `anon`/`authenticated` rolleri). Yerelde Supabase davranışını taklit eden küçük bir saplama ile gerçek PostgreSQL 16 üzerinde test edilir.
- **Yetki:** İstemci hiçbir tabloya yazamaz. Yalnız kendi satırlarını okuyabilir (RLS). Bütün mutasyonlar `SECURITY DEFINER` + `search_path=''` RPC'lerinden geçer; her biri sahipliği `auth.uid()` ile denetler, karakter satırını kilitler, idempotency makbuzu yazar.
- **Ödül otoritesi:** Görev/koşu ödülü sunucunun içerik tablosundan okunur; istemci ödül miktarı göndermez. Altın `check (gold >= 0)`, tek seferlik görev `unique(character_id, once_key)` ile veritabanı düzeyinde de korunur.
- **Saat:** TSİ gün numarası istemcideki `km3101Day` ile aynı formül (`floor((epoch+3h)/86400)`), sunucu saatinden.
- **XP modeli:** Seviye için `95×Sv` XP (oyundaki formül). Günlük seviye sınırı ve 10 seviyelik XP bankası **V26 TASLAK değerleridir** (`km_private.config.level_cap`), onaylı değer değildir.

## API v1 (Supabase RPC: `POST /rest/v1/rpc/<ad>`)

| RPC | Girdi | Not |
|---|---|---|
| `km_server_time` | — | `{now, day, api}` |
| `km_create_character` | `p_slot 1–3, p_name, p_class (savasci/okcu/buyucu), p_gender (erkek/kadin), p_idem` | Yuva başına bir karakter; doğum günü sunucu saatinden, değişmez |
| `km_claim_mission` | `p_character, p_mission, p_idem` | Önceki görev + seviye kapısı; XP/altın/eşya tek makbuz; çanta doluysa eşya `mail` |
| `km_run_reserve` | `p_character, p_code, p_difficulty, p_idem` | Günlük hak düşer, `run_id` + `seed`; aynı anda tek aktif koşu |
| `km_run_finish` | `p_run, p_outcome (victory/defeat/abandoned), p_kills, p_idem` | Zafer yalnız süre dolunca; öldürme `kill_cap_per_min` ile sınırlı; yenilgi/çıkış 0 ödül |
| `km_save_profile` | `p_character, p_expected_revision, p_profile` | Yalnız yetkisiz profil (ayar/görünüm); eski revizyon `KM_STALE` |
| `km_receipt_lookup` | `p_idem` | Sonucu bilinmeyen işlem için makbuz (`KM_UNKNOWN` = sunucuya ulaşmadı) |

`p_idem`: 8–80 karakter `[A-Za-z0-9_.:-]`. Aynı anahtar + aynı argüman = aynı makbuz (`replayed: true`); aynı anahtar + farklı argüman = `KM_IDEM_CONFLICT`.

Hata kodları mesajın başında: `KM_AUTH, KM_FORBIDDEN, KM_INPUT, KM_LOCKED, KM_ALREADY, KM_CONFLICT, KM_NO_ENTRY, KM_EARLY, KM_EXPIRED, KM_RATE, KM_IDEM_CONFLICT, KM_STALE, KM_UNKNOWN, KM_OFFLINE`.

## Çalıştırma

```bash
cd online
npm ci
npm test                       # geçici yerel Postgres kurar, migration + test tohumu, 21 test
node test/bench-local.js       # N14 yerel ölçüm (önce npm test ya da test/local-db.sh reset)
test/local-db.sh stop
```

Supabase test projesine uygulama (yetki verildiğinde): yalnız `db/migrations/0001_foundation.sql`. `db/local/*` dosyaları yalnız yerel emülasyon/test tohumudur; canlıya uygulanmaz. Test içerik satırları (`test-v1`) gerçek oyun içeriği değildir.

## Geri dönüş

- İstemci: `KMOnline.create({ enabled:false })` (varsayılan) → hiçbir ağ çağrısı yok, yerel oyun aynen.
- Test/staging veritabanı: `db/migrations/0001_foundation.down.sql` (oyuncu verisini siler; canlıda çalıştırılmaz).
