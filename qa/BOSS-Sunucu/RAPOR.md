# Boss zindanları: sunucu (migration 0004, API v1.3), 06.12.2026

**Durum:** YEREL_TEST_GECTI (yalnız sunucu). Oyun arayüzü, gerçek Supabase test projesi, iki cihaz ve fiziksel Android yok.

Kaynak komut: `docs/KOMUT_BOSS_ZINDANI_06122026/` (S01–S07, S09, S10 ve B1/B2/B3 kuralları).

## Ne yapıldı

Mevcut çevrim içi şema genişletildi; ikinci bir cüzdan, ledger veya makbuz sistemi kurulmadı. Altın, eşya, günlük hak, makbuz, kilit ve hız sınırı için var olan `km_private.add_gold`, `grant_item`, `km_daily_usage`, `km_ledger`, `km_receipt`, `lock_character`, `rate_check` kullanılır.

| Parça | İçerik |
|---|---|
| Katalog (S01) | `km_boss_region` (7 bölge), `km_boss_catalog` (8 boss, Sv20–Sv150, sürüm `boss-v1`), `km_boss_loot` (sürüm `loot-v1`). Sürümler `config.boss` içinde. |
| Doğma (S03) | `km_boss_spawn`: karakter × zindan (B1/B2) × boss; `generation` ve `ready_at` sunucu saatiyle. Sv50 600 sn, Sv100 1800 sn. B1 ve B2 ayrı ad alanı. |
| Giriş (S04) | `km_boss_admission`: tek açık giriş; ücret, hak, bilet ve VIP aynı işlemde. Kopuşta aynı hedefe dönüş ücretsiz, farklı hedef `KM_CONFLICT`. |
| VIP | `km_vip_entitlement`: yalnız `source='test_admin'`, istemci yazamaz. VIP yalnız B1 ücret muafiyeti ve B2 hak sayısını değiştirir. Ödeme ya da satış yok. |
| Savaş (S06) | `km_boss_fight`: sunucu başlangıç zamanı; zafer `boss canı ÷ sınıf/seviye DPS tavanı − 1,5 sn` süresinden önce gelirse `KM_TOO_FAST`, süre aşımında `KM_EXPIRED`. Aynı generation iki kez kazanılamaz (benzersiz indeks). |
| Ganimet (B109, E01) | `km_private.loot_roll`: saf fonksiyon, 8 sunucu zar değeri `km_loot_log` ve makbuzda saklanır; aynı zar aynı sonucu verir. Kademe = boss seviyesine izin verilen en yüksek kademe (Sv150 → 10). Yıldız yalnız 5. nadirlikte ve kademeye yasal yıldızlar arasında. |
| B3 | Günde 2 hak (VIP ek hak yok), giriş 2 bilet. Mevcut bilet sayısı azaltılmaz (`greatest`). Giriş başına tek savaş. Günün ilk zaferi 1 yenileme kartı verir. |
| Kart (S10) | `km_boss_card_use`: yalnız ölü B1/B2 spawn'ı hemen doğurur; kart düşme ve doğma tek işlem. |

**TASLAK sayılar** (kullanıcı kuralı olmayan, `config.boss.status = TASLAK`): bölge ücretleri 500/1250/3000/6000/10000/20000 altın, boss canı çarpanı, ganimet oranları, B3 günlük 4 bilet / tavan 12, B2 ücret modu "free". Bunlar E04/E06 simülasyonu ve kullanıcı onayı (ONAY O17–O24) ile kesinleşir. `online_loot_production = false`: savaş doğrulaması tavan tabanlı olduğundan ganimet canlıya açılmaz.

## Testler

`npm test`: **45/45 geçti** (boss 10, temel ve sistemler 35). Günlük: `npm_test.log`, SHA-256 `adc4165fb2777f8006c7409e9cc41b68174b3d9c218ff8d06c896d8dcf9c2092`. Özet: `npm_test_ozet.txt`.

| Test | Kapsam |
|---|---|
| BZ-S05 | Yeni 8 tabloda RLS; istemci VIP/spawn/giriş/kart yazamaz; özel fonksiyonlar kapalı; anon RPC yok. Temel N05 denetimi artık 21 tabloyu adlarıyla sayar. |
| BZ-B102/B106 | Sv50 bölge 1, Sv51/150 bölge 2, Sv151 bölge 3; acemi ücretsiz; VIP0 öder, VIP4/5 muaf; VIP seviye kapısını aşamaz. |
| BZ-B104/B105/B108 | 600/1800 sn yeniden doğma; tek girişte çok boss; 105 öldürme, günlük sınır yok; yeniden bağlanma ücretsiz, ücret tek kez. |
| BZ-B203/B204 | VIP0–3 2, VIP4–5 3, VIP6–7 4 hak; bölgeler arası ortak havuz; B1/B3 bağımsız; VIP düşüşü negatif hak üretmez. |
| BZ-B202/B205 | B1 ve B2 aynı seviyede aynı süre, ayrı ganimet; B2 malzemesi gerçek envantere yazılır. |
| BZ-B301–B306 | B3 2 hak (VIP7 dahil 3. red), 2 bilet, tek savaş, yenilgide ödül yok, aynı anahtar aynı makbuz, ilk zafer kartı. |
| BZ-S06 | Anında zafer, süre aşımı, aynı generation ikinci zafer ve kartın canlı spawn'a kullanımı reddedilir. |
| BZ-S07 | Ganimet yazımında hata → altın, malzeme, eşya, spawn, makbuz değişmez; sonra normal zafer. |
| BZ-S09 | 23:59 giriş, 00:00 sonrası zafer → tek ödül, giriş kendi gününe bağlı; yeni günde yeni hak. |
| BZ-E01/E02 | 100 000 tohumlu çekiliş; oranlar 4σ içinde; yasak yıldız yok; ekipman şansı B3 > B2 > B1. |

### Mutasyon (RED) kanıtı

Her korumayı tek tek kaldırıp ilgili testi çalıştırdım; sonra dosyayı geri yükledim (`cmp` aynı) ve 10/10 yeniden geçti.

| Kaldırılan koruma | Sonuç |
|---|---|
| B2 hak kontrolü | test kırıldı |
| Çok hızlı zafer kontrolü | test kırıldı |
| B1 bölge ücreti | test kırıldı |
| Yeniden doğma (`ready_at`) kontrolü | test kırıldı |
| Bölge seviye kontrolü | test kırıldı |
| Yasak yıldız süzgeci | test kırıldı |
| B3 bilet düşümü | test kırıldı |
| B3 "giriş başına tek savaş" kontrolü | test **geçti**: koruma 4 katmanlı. Savaş bitince giriş kapanır (finish), `boss_expire` biten B3 girişini kapatır, başlangıçta kontrol vardır ve `km_boss_fight_b3_once` benzersiz indeksi vardır. Kontrol + indeks birlikte kaldırıldığında da giriş kapanması tuttu. Test açığı değil, yedekli koruma. |

### Geri alma

`db/0004_down.sql`: testlerden kalan boss verisiyle dolu veritabanında çalıştırıldı.
- Şema, yalnız 0001–0003 uygulanmış referansla `pg_dump -s` karşılaştırmasında birebir aynı (pg_dump'ın her çalıştırmada rastgele ürettiği `\restrict` satırı dışında). API `1.2`'ye döndü.
- Ardından 0003 → 0002 → 0001 geri alındı (0 nesne kaldı) ve 4 migration yeniden uygulandı (API `1.3`).
- Geri alma boss verisini siler; yalnız test/staging içindir. Canlıda geri dönüş istemci `online` bayrağını kapatmaktır.

## Dosyalar ve SHA-256

| Dosya | SHA-256 |
|---|---|
| `online/supabase/migrations/20261206000004_boss.sql` | `6bc3ffdfaa4f371bb65ac0b51896340a46c99d421978516020c0516eb60177be` |
| `online/db/0004_down.sql` | `0979b66d19058bf96625a1ab073fd99bfff8d4059eeb46e2f3e50eba08e02da2` |
| `online/test/boss.test.js` | `7c908922808fb0b535adff8b91e6168ee5905f7cab39ae12ca9e78152a230de4` |

Gizli anahtar yok: günlükte `service_role`, `secret` ya da JWT izi aranmış, bulunmamıştır.

## Açık olanlar

- **Oyun arayüzü (B101, B201, B301 göçü):** Boss menüsü, B1/B2/B3 ekranları ve V24'teki 3 hak → 2 hak göçü oyun HTML'inde yapılmadı. Ana `index.html` onaysız değişmez.
- **S08:** Yeniden bağlanma test edildi; iki cihaz ve oturum devri gerçek cihaz ister (BEKLİYOR).
- **Savaş doğrulaması tavan tabanlı:** gerçek vuruş olayları doğrulanmıyor. Ganimet canlıya açılmadan önce olay tabanlı doğrulama ya da kullanıcı kararı gerekir.
- **E03–E08 ekonomi/XP simülasyonu:** sıradaki iş.
- **Gerçek Supabase (Q03 uzak), fiziksel Android (Q04), Drive yedeği:** erişim yok, BLOKE/BEKLİYOR.
- **Ortak dünya bossu:** pilot kişisel instance kullanır; sahte oyuncu eklenmedi.
