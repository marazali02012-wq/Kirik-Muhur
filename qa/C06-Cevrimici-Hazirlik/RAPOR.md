# C06 — Gerçek çevrim içi sisteme hazırlık: yoldaş ekonomisi sunucu adayı (İZOLE ADAY)

**Durum:** İZOLE TEST GEÇTİ (yerel PostgreSQL 16 emülasyonu) · KABUL BEKLİYOR.
- **A0 kabulü:** ENGELLİ. Gerçek Supabase test projesine erişim yok (bu oturumda proje, anahtar ya da yetki bulunmuyor). Bulut bağlantısı uydurulmadı.
- **Yayın:** Yok. Canlıya dağıtım ve canlı veri yok.

## Kapsam ve sınırlar

- **Dal:** `claude/new-session-asfkbr`.
- **`online/` değişmedi** (`git status online/` boş). Aday SQL `qa/C06-Cevrimici-Hazirlik/server/` altındadır. ChatGPT'nin A0 migration sırasına (0001–0008) **0009 adayı** olarak önerilir.
- **Yapılmayanlar:**
  - sahte çevrim içi istemci, sahte oyuncu, sahte bağlantı ya da sunucu yanıtı taklidi;
  - ücretli servis;
  - gerçek para ya da VIP satışı;
  - ana dala birleştirme.
- **Kayıt kaybı hatası (O-C03-T1):** Müdahale edilmedi.
- **Referans:** Kung Fu Saga yalnız sistem mantığı için kullanıldı.

## 1. Neden bu kapsam (envanter)

Kapsam, `online/supabase/migrations` 0001–0008 okunarak belirlendi.

**Sunucuda zaten olanlar:** hesap, karakter, cüzdan, makbuz/idempotency, defter, çanta, görev, koşu, haftalık kullanım, oturum, boss (B1/B2/B3, VIP hak/ücret), sıralama, parça/garanti.

**İstemcide olup sunucuda karşılığı olmayanlar** (C03–C05b):
- yoldaş ekipmanı;
- binek kristali;
- kotalı dükkân;
- C04 iksir ve Çiftlik Kartı;
- VIP haftalık kart kuralı.

İstemci bu değerleri `localStorage` alanlarında (`eco303`, `xp404`, `cmp505`) tutar. Bu alanlar çevrim içi modda **güvenilemez**. C06 bu boşluğun yetkili sunucu karşılığını kurar. Önce yoldaş ve dükkân ele alındı, çünkü C05b'nin VIP kuralı ancak sunucuda gerçek anlam taşır.

## 2. Migration adayı `c06_yoldas_ekonomi.sql`

**Yeni tablolar** (hepsinde RLS + yalnız kendi satırını okuma; istemciye INSERT/UPDATE/DELETE yetkisi yok):

| Tablo | İçerik ve kısıtlar |
|---|---|
| `km_comp_item` | Pet eşyası örneği: yuva, nadirlik 0–3, yıldız 0–3, seviye 0–10, takılı mı. Kısmi tekil indeks: yuva başına tek takılı eşya. |
| `km_comp_state` | Yaban Özü (0–99 999), Ay Kristali (0–9 999), 4 binek yuvası (0–20). CHECK kısıtlarıyla. |
| `km_consumable` | `p15` / `p20` / `farm` adedi (0–99) |
| `km_comp_ledger` | Kaynak hareketleri. `km_ledger`'ın `kind` kısıtına dokunmamak için ayrı tablo; aynı makbuz FK'si. |

**Yapılandırma:** `km_private.config['companion']`. Değerler istemci KMC05B ve KMC04 ile birebirdir; C6-S01 sözleşme testi farkı yakalar.

**RPC'ler** (SECURITY DEFINER, `search_path=''`, `rate_check`, `lock_character`, `replay` → makbuz, tek transaction):

| RPC | Kural |
|---|---|
| `km_comp_shop_buy(char, item, idem)` | `box` / `cry` / `p15` / `farm`. TSİ günlük ve pazartesi haftalık kota sunucu saatiyle (`km_daily_usage`, `km_weekly_usage`, kod `shop:<id>`). Fiyat u·birim(Sv), sunucu altınından düşer. **VIP yalnız `km_private.vip_of(uid)`** (en çok 10 tablosu): Çiftlik Kartı günlük `vip_farm_day`, haftalık `vip_farm_week`. |
| `km_comp_equip` / `km_comp_unequip` | Sahiplik ve yuva kilidi (karakter Sv; aşağıdaki sınıra bkz.). |
| `km_comp_enhance` | (1+sv)·birim altın + (1+⌊sv/4⌋) öz. En çok +10. |
| `km_comp_fuse` | Yıldız füzyonu (3 → +1★, en yüksek seviye korunur). 3★ üçlü → üst nadirlik. Takılı eşya tüketilmez. |
| `km_comp_dismantle` | Taban[r]·(1+★)+⌊sv/2⌋ öz. Takılı eşya reddedilir. |
| `km_mount_gear_up(char, slot, idem)` | (1+⌊sv/5⌋) kristal + (1+⌊sv/2⌋)·birim altın, +20'ye kadar. |

**Boss ödülü:** `km_loot_log` AFTER INSERT tetikleyicisi.
- `km_boss_fight_finish` (0004) **değişmedi**.
- `km_loot_log` yalnız gerçek, makbuzlu zaferde yazılır. %25 eşya ve %40 kristal sunucu zarıyla verilir. Çanta doluysa eşya öze çevrilir.
- Ödül aynı makbuz kimliğiyle `km_comp_ledger`'da görünür. Makbuz sonucu 0004'te en son yeniden yazıldığından ödül oraya eklenmez.

**Geri alma:** `c06_yoldas_ekonomi.down.sql` yalnız C06 nesnelerini kaldırır. Defter geçmişi silinmez.

## 3. Test (yerel PostgreSQL 16, `server/run_server_tests.sh`)

Kanıt: `kanit/log/server_red_green_regresyon.log`.

**Aşamalar:**

| Aşama | Sonuç |
|---|---|
| RED (0001–0008, aday yok) | 0/9 |
| GREEN (aday) | **9/9** |
| Down sonrası | 0/9; 0001–0008 tabloları yerinde |
| Mevcut `online/test` paketi aday ile | 101/102 |

**Testlerin kapsamı:**

| Test | Kapsam |
|---|---|
| C6-S01 | Sözleşme: sunucu yapılandırması = istemci adaptörleri (dosyadan okunur, elle kopya yok) |
| C6-S02 | Güvenlik: RLS; istemci tablo yazamaz; istemci VIP yazamaz; `km_private` çağrılamaz; anon RPC yok; B kullanıcısı A'nın eşyasını göremez ve değiştiremez (kendi karakteri üzerinden de); tüm definer fonksiyonlarda sabit `search_path` |
| C6-S03 | Kotalar (günlük/haftalık); fiyat; yetersiz altında kısmi sonuç yok (kota, eşya, altın aynen); yoldaş kilidi |
| C6-S04 | VIP haftalık kart. 7 gün sunucu saatiyle: VIP0 2, VIP4 3, VIP7 4, VIP10 5, VIP15 5 (tablo üst sınırı). VIP10'da günler 2, 2, 1. |
| C6-S05 | Aynı anahtar → aynı makbuz, çift ücret yok. Başka argümanla aynı anahtar → çatışma. Geçersiz anahtar reddedilir. |
| C6-S06 | Tak/çıkar, geliştirme, iki füzyon türü, ayrıştırma, yuva kilidi, defter/makbuz sayıları |
| C6-S07 | Binek ekipmanı: maliyet, kilit, geçersiz yuva, kristal yetersiz, en üst seviye |
| C6-S08 | **Gerçek boss akışı** (giriş → savaş → sunucu saati → `km_boss_fight_finish`): ödül aynı makbuzla yazılır; ikinci bitiş ödül vermez; çanta dolu → öz; şans 0 → hiçbir şey |
| C6-S09 | Yarış: aynı karaktere eşzamanlı 6 istek → tam 1 başarı, tek ücret. Eşzamanlı aynı anahtar → tek makbuz. |

**N05 farkı:** `online/test/foundation.test.js` tablo sayısını bilinçli olarak 26'ya sabitler ("yeni tablo eklenince bu liste bilinçli güncellenir"). Aday 4 tablo eklediği için sayı 30 olur. Diğer N05 denetimleri adayla geçer: RLS, yazma yetkisi yok, `search_path`, `km_private` yürütme kapalı.
- Önerilen beklenti yaması: `server/online_test_beklenti_c06.patch` (`online/`'a **uygulanmadı**).
- Geçici kopyada uygulanınca: **102/102** (`kanit/log/regresyon_beklenti_yamali.log`).

## 4. API sözleşmesi ve istemci eşlemesi (N02 / N07 / N16 için öneri)

| İstemci alanı | Sunucu karşılığı | Çevrim içi modda istemci davranışı |
|---|---|---|
| `cmp505.inv`, `cmp505.eq` | `km_comp_item` | Yalnız okunur (RLS). Değişiklik yalnız RPC ile. |
| `cmp505.ess`, `cry`, `mt` | `km_comp_state` | Aynı |
| `cmp505.buy`, `xp404.buy` | `km_daily_usage` / `km_weekly_usage` (`shop:*`) | Kota istemcide hesaplanmaz. RPC hatası (`KM_QUOTA`) gösterilir. |
| `xp404.inv` | `km_consumable` | Aynı. İksir ve kart **kullanımı** sunucuda henüz yok (AÇIK). |
| `km27Vip()` | `km_vip_entitlement` → `vip_of` | İstemci VIP okumaz ya da yazmaz. Sunucu yanıtındaki `vip` yalnız gösterim içindir. |
| Boss yoldaş ödülü | `km_comp_ledger` (`receipt_id` = boss makbuzu) | Boss bitiş makbuzundan sonra defter okunur. |

**Hata kodları:** `KM_QUOTA`, `KM_LOCKED`, `KM_FUNDS`, `KM_NEED`, `KM_MAX`, `KM_EQUIPPED`, `KM_ALREADY`, `KM_FULL`, `KM_FORBIDDEN`, `KM_INPUT`, `KM_IDEM_CONFLICT`, `KM_RATE`.
- İstemcideki `KMC05B_WHY` / `KMC04_WHY` iletileriyle aynı anlamlara eşlenir: `quota`, `locked`, `funds`/`ess`/`cry`, `need`, `max`, `equipped`, `same`, `full`, `input`.
- Ağ belirsizse aynı `idem` anahtarıyla yeniden denenir (N11). Sonuç `km_receipt_lookup` ile sorgulanır.

**İlk aktarım politikası önerisi (N07):**
- Çevrim dışı `cmp505` / `xp404` / `eco303` değerleri istemcide değiştirilebilir. Bu yüzden **otomatik güvenilir kabul edilmez**.
- Öneri: yoldaş eşyaları, öz/kristal, iksir/kart ve kota sayaçları çevrim içi karaktere **aktarılmaz**; çevrim içi karakter sıfırdan başlar.
- Kullanıcıya dry-run'da "aktarılmayacak" listesi gösterilir. Eski kayıt **silinmez**.
- Karar kullanıcıda (O-C06-I1).

## 5. RED TEAM

| Saldırı | Sonuç |
|---|---|
| İstemciden VIP yazma | Reddedilir (C6-S02) |
| Doğrudan eşya, durum ya da sarf ekleme | Reddedilir (C6-S02) |
| Başkasının eşyasını kendi karakterine takma veya ayrıştırma | Reddedilir (`KM_FORBIDDEN`) |
| Aynı isteği tekrar ederek çift satın alma | Engellenir: makbuz + satır kilidi (C6-S05/S09) |
| Saat geri alma | Sunucu saati kullanılır; istemci saati kararlara girmez |
| Negatif bakiye | `km_wallet` CHECK kısıtı; tüm transaction geri alınır (C6-S03) |
| Boss ödülünü iki kez alma | `km_boss_fight_finish` ikinci kez çalışmaz; tetikleyici yalnız gerçek `km_loot_log` satırında (C6-S08) |
| Hız sınırı | Var olan `km_private.rate_check` her RPC'de kullanılır |

## 6. Açık / bilinen sınırlar

- **O-C06-L1 — yuva kilidi:** Pet/binek seviyesi henüz sunucuda değil. Yuva kilidi karakter seviyesiyle uygulanır (yoldaş Sv × 5; istemcideki `km30Cap` ile aynı üst sınır). Yoldaş seviyesi sunucuya taşınınca kilit ona bağlanmalı.
- **O-C06-L2 — sunucuda henüz yok:**
  - iksir ve Çiftlik Kartı kullanımı ile çevrim dışı XP;
  - C03 sandık/aylık giriş;
  - aktif beceri bekleme süreleri (oturumluk; savaş otoritesi gelince sunucu saatine taşınmalı).
- **O-C06-L3 — A0 kabulü:** Gerçek Supabase test projesi, iki gerçek hesap ve iki istemci gerekir. **ENGELLİ.** Yalnız yerel emülasyon bu kabulü geçmez (komut N16).
- **O-C06-I1:** İlk aktarım politikası kullanıcı onayı bekliyor.
- Tüm sayılar ADAY ve C05b ile aynıdır.

## 7. Dosyalar (SHA256)

| Dosya | SHA256 |
|---|---|
| `server/c06_yoldas_ekonomi.sql` | `16822adc5b16c35fe15b918e3bfa02697aa4cf5819e8d08dda267cf39f62dc5e` |
| `server/c06_yoldas_ekonomi.down.sql` | `739fdd41d74938ead4afc07b8c551e5c9f536a8f6eb62a4e87c0e9ae27a69234` |
| `server/c06_server.test.js` | `18b7af0d19025a1fc3f48780ad4d1ca576bc900a816aaa65c1ee4b0eb564b806` |

- `server/run_server_tests.sh`: RED → GREEN → regresyon → geri alma.
- `server/online_test_beklenti_c06.patch`: N05 tablo sayısı önerisi.

**Oyun HTML'i:** C06 oyun HTML'ini değiştirmez. Çalışan istemci adayı C05b'dir (HTML `b92c66bc…`); yeni ZIP yoktur.
