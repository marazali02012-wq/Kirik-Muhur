# Kırık Mühür: A0 çevrim içi temel (API v1.3)

**Durum:** GELISTIRILIYOR. Yerel testler geçti; gerçek bir Supabase test projesi yok.

- Birim ve DB testleri: 50/50, yerel PostgreSQL 16 üzerinde (boss: 10 test + 5 iki cihaz/eşzamanlılık testi + 8 mutasyon RED kanıtı).
- Uçtan uca testler: 7/7, **gerçek yerel Supabase yığını** üzerinde (GoTrue, PostgREST, Kong) ve HTTP ile.
- Bulut test projesi, iki fiziksel cihaz ve oyun HTML'ine bağlantı henüz yok; bu yüzden A0 kapanmadı.

Ayrıntı: [qa/A0-Cevrimici-Temel/RAPOR.md](../qa/A0-Cevrimici-Temel/RAPOR.md).

Bu klasör oyunu değiştirmez. `index.html` ve kayıt anahtarları dokunulmadan kalır. İstemci adaptörü varsayılan olarak **kapalıdır**.

## Mimari

- **Yetki:**
  - İstemci hiçbir tabloya yazamaz; yalnız kendi satırlarını okur (RLS).
  - Bütün mutasyonlar `SECURITY DEFINER` + `search_path=''` RPC'lerinden geçer. Her RPC sahipliği `auth.uid()` ile denetler, karakter satırını kilitler ve idempotency makbuzu yazar.
- **Ödül otoritesi:** Ödül, sunucunun içerik tablosundan okunur; istemci ödül miktarı ya da öldürme sayısı göndermez.
- **Savaş doğrulaması:** İstemci yalnız öldürme olaylarını `{w: dalga, i: düşman, t: ms}` olarak gönderir. Sunucu her olayı şu ölçütlerle denetler:
  - sıra, tekrar ve var olan düşman;
  - sunucu saatine göre geçen süre (+`tol_ms`);
  - en kısa öldürme süresi `can / hasar_tavanı`;
  - en kısa dalga süresi.

  Düşman canı oyundaki formülle sunucuda hesaplanır: `(55+19w+13·Sv)·can_çarpanı`. Hasar tavanı sınıf saldırısı, Sv ve Peri değerlerinden çıkar. İlk geçersiz olayda doğrulama durur ve sayım kabul edilen olaylarla sınırlı kalır.
- **XP:**
  - Seviye başına `95×Sv` XP gerekir.
  - Öldürme başına XP oyundaki V26 formülüyle aynıdır: `floor(L·95·0.8·zorluk/9)`. Sunucu çarpmayı bölmeden önce yapar.
  - Günlük seviye sınırı: 1. gün Sv20, sonra her gün +10. XP bankası 10 seviyedir.
  - Sv500'den sonra dönüşüm ile Peri XP'si başlar: `47500+(l−1)·950`, tavan 100.
- **Saat:** TSİ gün numarası `floor((epoch+3h)/86400)`. Haftalık hak her pazartesi TSİ 00.00'da yenilenir.
- **İki cihaz:** Tek yazıcı oturum kullanılır (`km_session_open` → epoch). Eski epoch ya da eski revizyonla yapılan yazım reddedilir.
- **Kayıt aktarımı:** Önce yalnız okuyan bir önizleme yapılır, sonra tek seferlik aktarım. Doğrulanamayan altın kırpılır; görevler ödülsüz "tamamlandı" sayılır.

**TASLAK değerler** (onay bekliyor: `docs/ONAY_BEKLEYENLER.md`): `combat_ceiling` (`gear_mult` 3, `min_wave_ms` 1500, vb.) ve `import` politikası.

## API v1.3 (Supabase RPC: `POST /rest/v1/rpc/<ad>`)

| RPC | Not |
|---|---|
| `km_server_time()` | `{now, day, week, api}` döner. |
| `km_create_character(p_slot, p_name, p_class guardian/scout/weaver, p_gender m/f, p_idem)` | Her yuvada bir karakter. Doğum günü sunucu saatinden alınır ve değişmez. |
| `km_claim_mission(p_character, p_mission, p_idem)` | Önceki görev ve seviye kapısı denetlenir. XP, altın ve eşya tek makbuzda verilir. |
| `km_run_reserve(p_character, p_code, p_difficulty, p_idem)` | Günlük ve haftalık hak düşer; `run_id`, `seed` ve kurallar döner. Sv500'de dönüşüm yoksa XP içeriği kapalıdır. |
| `km_run_reserve_ticket(...)` | Sınav Mührü ile giriş. Yalnız ücretsiz haklar bitince kullanılabilir; günde en çok 2. |
| `km_run_checkpoint(p_run, p_events)` | Ara kayıt; öldürme olayları doğrulanır. |
| `km_run_state(p_run)` | Devam için sunucudaki durum: dalga, sayılan öldürme. |
| `km_run_finish(p_run, p_outcome, p_events, p_idem)` | Zindanda zafer yalnız süre dolunca verilir. Arenada zafer için rakibin doğrulanmış ölümü gerekir. Yenilgi ya da çıkış 0 verir. |
| `km_seal_buy(p_character, p_idem)` | Altınla mühür alımı: günde 2; fiyat Sv×40, sonra Sv×80. |
| `km_peri_ascend(p_character, p_idem)` | Sv500'de bir kez yapılır. |
| `km_import_preview(p_save)` / `km_import_commit(p_slot, p_save, p_idem)` | Yerel kaydın aktarımı. |
| `km_session_open(p_device)` | Yeni tek yazıcı epoch'u. |
| `km_save_profile(p_character, p_expected_revision, p_profile, p_session_epoch)` | Yalnız yetkisiz profil alanları yazılır. Eski revizyonda `KM_STALE`, eski oturumda `KM_SESSION` döner. |
| `km_receipt_lookup(p_idem)` | Sonucu bilinmeyen işlemin makbuzunu döner. |
| `km_boss_admit(p_character, p_dungeon b1/b2/b3, p_target, p_idem)` | v1.3. B1/B2'de hedef bölge no, B3'te boss kimliği. B1: günlük sınır yok; 1. bölge ücretsiz, diğerleri giriş başına bir kez oyun altını (VIP4 2. bölgeyi, VIP5 3. bölgeyi… ücretsiz yapar). B2: günlük hak VIP0–3 2, VIP4–5 3, VIP6–7 4, tüm bölgelerde ortak. B3: günde 2 hak + 2 bilet. Kopuşta aynı giriş ücretsiz geri döner. |
| `km_boss_fight_start(p_admission, p_boss_id)` | Boss doğmuş olmalı (sunucu saati, `ready_at`). |
| `km_boss_fight_finish(p_fight, p_outcome, p_idem)` | Zafer, boss canı ÷ sınıf/seviye DPS tavanından kısa sürede gelirse `KM_TOO_FAST`. Ganimet sunucu RNG'si ile tek makbuzda; zar değerleri `km_loot_log`'da. Boss yeniden doğma sayacı başlar (Sv50 600 sn, Sv100 1800 sn). |
| `km_boss_leave(p_admission)` / `km_boss_card_use(p_character, p_dungeon, p_boss_id, p_idem)` | Girişi kapatır / yenileme kartıyla B1/B2 bossunu hemen doğurur (tek kullanım, atomik). |

**İdempotency anahtarı (`p_idem`):** 8–80 karakter, `[A-Za-z0-9_.:-]`.
- Aynı anahtar ve aynı argümanla gelen istek aynı makbuzu döner.
- Aynı anahtar farklı argümanla gelirse `KM_IDEM_CONFLICT` döner.

**Hata kodları:** `KM_AUTH, KM_FORBIDDEN, KM_INPUT, KM_LOCKED, KM_ALREADY, KM_CONFLICT, KM_CONTENT, KM_NO_ENTRY, KM_EARLY, KM_EXPIRED, KM_NOT_WON, KM_RATE, KM_IDEM_CONFLICT, KM_STALE, KM_SESSION, KM_LIMIT, KM_GOLD, KM_NO_TICKET, KM_FREE_LEFT, KM_TOO_FAST, KM_NOT_READY`.

İstemci tarafında ayrıca iki kod var: `KM_UNKNOWN` (sonuç bilinmiyor) ve `KM_OFFLINE` (adaptör kapalı).

## Çalıştırma

```bash
cd online
npm ci
npm test              # geçici yerel PG16 (port 54329) + migration + seed, 50 test
npx supabase start    # Docker gerekir; gerçek yerel Supabase yığını (API 54321)
npx supabase db reset # migration + seed.sql
npm run test:e2e      # yalnız publishable anahtar ile HTTP testleri, 7 test
npx supabase db lint && npx supabase db advisors
node test/bench-local.js
```

- Migration'lar `supabase/migrations/` altındadır. Bir test projesine yalnız bunlar uygulanır.
- `supabase/seed.sql` ve `db/local/*` yalnız testte kullanılır; canlıya uygulanmaz.
- `test-v1` içerik satırları gerçek oyun içeriği değildir.

## İçerik dışa aktarımı (N16 hazırlığı)

`node tools/export-missions.js <index.html> <content_version> [--json]`

- Oyundaki hikâye görev tablosunu okur: `KM323_STORY` ve sonraki `push` eklemeleri. Seviye kapısını `KM3130_GATES[görevSırası]` tablosundan alır.
- Çıktı, sunucu içerik tablosuna (`km_content_mission`) yazılacak SQL'dir.
- HTML değişmez. Dizi metni global'siz bir `vm` bağlamında değerlendirilir.
- V26 çıktısı: [content/v26-a01dd0bf.missions.sql](content/v26-a01dd0bf.missions.sql).
  - 46 görev, 14 seviye kapısı.
  - Tarayıcıda oyunun çalışma anındaki tabloyla 46/46 eşit.
- Şemada henüz olmayan iki alan SQL yorumunda kalır: ruh tozu (`material`) ve güç kapısı (`power`).
- Bu dosya bir içerik sürümü oluşturur ama **etkinleştirmez** (`active` kalmaz). Etkinleştirmek bir yayın kararıdır.

## Geri dönüş

- **İstemci:** `KMOnline.create({ enabled:false })` varsayılandır. Bu durumda hiçbir ağ çağrısı yapılmaz ve yerel oyun aynen çalışır.
- **Test veritabanı:** sırasıyla `db/0004_down.sql`, `db/0003_down.sql`, `db/0002_down.sql`, `db/0001_foundation.down.sql` (zincir 06.12.2026'da dolu veritabanında denendi; 0004 geri alınınca şema 0003 ile birebir aynı). Hepsi oyuncu verisini siler; canlıda çalıştırılmaz.


## İstemci v1.3 — hesap ve proje kapsamı (07.12.2026)
Çevrim içi adaptör etkinleştirilirken `accountId` doğrulanmış Supabase Auth kullanıcı UUID'si ve `url` proje adresi sağlanır. `getAccessToken` aynı hesabın güncel JWT'sini döndürmelidir. Örnek: KMOnline.create({enabled:true, accountId:session.user.id, url:projectUrl, publishableKey, getAccessToken:async()=> (await supabase.auth.getSession()).data.session?.access_token}). Hesap/çıkış değişiminde eski adaptörün UI bağını kes ve yeni oturum için yeni adaptör oluştur. Yerel JWT sub karşılaştırması yalnız yanlış hesapta işlem gönderimini önler; sunucunun imza/kimlik/RLS doğrulamasının yerini almaz.
Bekleyen işlemler eski anahtardan türetilmiş, URL ve UUID kapsamlı ayrı anahtarda saklanır. Eski sahipsiz ve boş olmayan kuyruk otomatik aktarılmaz, silinmez: KM_LEGACY_PENDING; sahip ve makbuz doğrulanarak ayrı kurtarma gerekir. Boş eski kuyruk engel değildir. Bu değişiklik gerçek Auth ve HTML bağlantısında henüz sınanmadı. Aynı hesapta iki sekmenin eşzamanlı storage yazımları ayrı açık iş.
