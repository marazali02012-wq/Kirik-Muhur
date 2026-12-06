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

**TASLAK sayılar** (kullanıcı kuralı olmayan, `config.boss.status = TASLAK`): bölge ücretleri 550/700/800/900/950/950 altın (E04 önerisi, [ekonomi raporu](../BOSS-E04-E06-Ekonomi/RAPOR.md); eski taslak 500/1250/3000/6000/10000/20000), boss canı çarpanı, ganimet oranları, B3 günlük 4 bilet / tavan 6 (oyunun cüzdan doğrulaması `tickets ≤ 6` ile aynı; eski 12 oyunda geçersiz kayıt üretirdi), B2 ücret modu "free". Bunlar E04/E06 simülasyonu ve kullanıcı onayı (ONAY O17–O24) ile kesinleşir. `online_loot_production = false`: savaş doğrulaması tavan tabanlı olduğundan ganimet canlıya açılmaz.

## Testler

`npm test`: **50/50 geçti** (boss 10 + iki cihaz 5, temel ve sistemler 35). Günlük: `npm_test.log`, SHA-256 `6a0a0172de0988ee8411e83819c8eb0bbbe90175eeab95deb18cbb9da2ef06ab`. Özet: `npm_test_ozet.txt`.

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
| `online/supabase/migrations/20261206000004_boss.sql` | `89db9f93161189439089fe0a89ae780e1385a41e5070087f8c1c96352c6eafb4` |
| `online/db/0004_down.sql` | `0979b66d19058bf96625a1ab073fd99bfff8d4059eeb46e2f3e50eba08e02da2` |
| `online/test/boss_two_device.test.js` | `f60a18cece81d97274cece77b15d9ef1f6d0e268890aa29c8ae6ab850eeb607a` |
| `online/test/boss.test.js` | `d427bc42df41ca3544260738bb7da3246112a1b66a31d39c5978bf94655a9006` |

Gizli anahtar yok: günlükte `service_role`, `secret` ya da JWT izi aranmış, bulunmamıştır.

## Açık olanlar

- **Oyun arayüzü (B101, B201, B301 göçü):** Boss menüsü, B1/B2/B3 ekranları ve V24'teki 3 hak → 2 hak göçü oyun HTML'inde yapılmadı. Ana `index.html` onaysız değişmez.
- **S08:** Yeniden bağlanma test edildi; iki cihaz ve oturum devri gerçek cihaz ister (BEKLİYOR).
- **Savaş doğrulaması tavan tabanlı:** gerçek vuruş olayları doğrulanmıyor. Ganimet canlıya açılmadan önce olay tabanlı doğrulama ya da kullanıcı kararı gerekir.
- **E03–E08 ekonomi/XP simülasyonu:** sıradaki iş.
- **Gerçek Supabase (Q03 uzak), fiziksel Android (Q04), Drive yedeği:** erişim yok, BLOKE/BEKLİYOR.
- **Ortak dünya bossu:** pilot kişisel instance kullanır; sahte oyuncu eklenmedi.

## S08: iki cihaz, ağ kopması, oturum devri (`test/boss_two_device.test.js`, 5/5)
Aynı hesabın iki istemcisi ayrı veritabanı bağlantılarından **aynı anda** çağırır (`Promise.allSettled`):
- S08a farklı anahtarla eşzamanlı B1 bölge 2 girişi → ücret bir kez (−550), tek açık giriş (ikinci istek aynı girişe bağlanır).
- S08b aynı savaşın iki cihazdan eşzamanlı bitirilmesi → tek ödül (diğeri `KM_ALREADY`), tek ganimet kaydı, generation 1.
- S08c aynı boss için eşzamanlı iki savaş başlatma → en çok bir zafer ödülü.
- S08d B3 ağ kopması: aynı anahtarla iki cihazdan tekrar → tek giriş, bilet 4→2 bir kez; girişte tek savaş (benzersiz indeks).
- S08e oturum devri: yeni cihaz epoch +1 alır, eski cihazın profil yazımı `KM_SESSION`; boss durumu karaktere bağlı, devralan cihaz açık girişe ücretsiz bağlanır.
Tasarım notu: boss RPC'leri oturum epoch'u istemez; çift ödül/ücret koruması karakter satır kilidi, `generation` ve benzersiz indekslerle sağlanır (testlerle gösterildi). Gerçek iki fiziksel cihaz testi Q04 ile BLOKE.
