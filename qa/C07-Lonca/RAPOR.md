# C07 — Lonca: ortak depo, lonca kasası, bağış, görev, mağaza ve lonca bossu (sunucu adayı, İZOLE ADAY)

**Durum:** İZOLE TEST GEÇTİ (yerel PostgreSQL 16 emülasyonu) · KABUL BEKLİYOR.
- **A0 kabulü:** ENGELLİ. Gerçek Supabase test projesi yok; bulut bağlantısı uydurulmadı.
- **Yayın:** Yok. Canlı veri, ücretli servis, gerçek para, VIP satışı yok. Ana dala birleştirme yok.
- **İstemci (oyun HTML):** Bu adımda lonca ekranı eklenmedi. Lonca çok oyunculu bir sistemdir; çevrim dışı tek oyunculu kayıtta "lonca" göstermek sahte çevrim içi sistem olurdu. İstemci ekranı A0 (gerçek hesap/oturum) açıldıktan sonra bu RPC'lere bağlanmalıdır (AÇIK).
- **Kayıt kaybı hatası (O-C03-T1):** Müdahale edilmedi.
- **Referans:** Kung Fu Saga yalnız sistem akışı için; adlar ve sayılar özgün TASLAK.

## Kapsam ve sınırlar

- **Dal:** `claude/new-session-asfkbr`. `online/` **değişmedi**.
- **Taban:** `online/` 0001–0008 + C06 adayı (`comp_quota`, `km_consumable`, `km_comp_state` kullanılır). Önerilen sıra: 0009 = C06, 0010 = C07.
- **Şartname:** `docs/LONCA_SISTEMI_VE_DEPO_2026-12-07.md` L01–L16, `docs/LONCA_ILERI_SAVAS_VE_IC_ZIRH_2026-12-07.md` (A0 sırası: L01–L10 → bağış/görev/mağaza → PvE).

## 1. Migration adayı `server/c07_lonca.sql`

**Yapılandırma** `km_private.config['guild']` (hepsi TASLAK, sunucuda değiştirilebilir):

| Alan | Değer |
|---|---|
| Kurma | Sv50, 5.000 altın (atomik; ad çatışmasında ücret geri) |
| Kapasite | üye 20 + 2/seviye, depo 40 + 5/seviye, lonca Sv1–10, seviye XP = 1000 × seviye |
| Roller | lider (her yetki + devir), yardımcı (personel, finans, depo, savaş), subay (depo, savaş), üye |
| Depo çekimi | yeni üye 24 sa bekler; günde 3 istek; onaylayan ≠ isteyen |
| Bağış | günde 1; kademe 2u/10u/30u altın → lonca XP 10/40/100, kişisel katkı (KP) 10/40/100 |
| Görev | boss 10 zafer, zindan 20 zafer, bağış 5 kez → 200/200/100 XP ve 1 boss puanı; üyeye 5 KP (günde en çok 10) |
| Lonca bossu | 3 boss puanı + kasa 30u × üye (en az 5) × birim(ort. Sv); can 200.000 × üye × zorluk; 30 dk; zorluk 1..lonca Sv; haftada 2 |
| Boss ödülü | katkı ≥ %1 olan herkese eşit: 20u altın + 50 KP (+10/zorluk); depoya 2 Yükseltme Taşı + 1 Kanat Özü |
| Mağaza (KP) | 15 dk XP iksiri 30 KP (1/5), Ay Kristali 20 KP (2/10), Yaban Özü ×5 15 KP (2/10), Yükseltme Taşı 40 KP (1/3) |

u = altın birimi = 50 + ⌊Sv/5⌋ (C03 ile aynı).

**Tablolar** (10; hepsinde RLS; istemciye INSERT/UPDATE/DELETE yok):

| Tablo | İçerik |
|---|---|
| `km_guild` | ad (etkin loncalarda büyük/küçük harf duyarsız tekil), amblem, açık/kapalı, min Sv, seviye, XP, **kasa**, boss puanı, durum |
| `km_guild_member` | karakter başına tek lonca; lonca başına tek lider |
| `km_guild_application` | başvuru (bekleyen tek başvuru) |
| `km_guild_contrib` | kişisel katkı puanı; loncadan ayrılınca **silinmez** |
| `km_guild_depot` | eşya **aynı kimlik** (eski `km_item.id`), kod ve özniteliklerle |
| `km_guild_withdraw` | çekim isteği (eşya başına tek bekleyen) |
| `km_guild_ledger` | denetim kaydı: kim, ne, önce/sonra, makbuz |
| `km_guild_task` | gün × görev ilerlemesi |
| `km_guild_boss`, `km_guild_boss_hit` | çağrı (zorluk, dondurulmuş üye sayısı), vuruş/katkı/ödül |

**Görünürlük:**
- Lonca listesi herkese açık; ancak **kasa, XP ve boss puanı sütunları** üye olmayanlara kapalıdır (sütun düzeyinde yetki).
- Üye, depo, kayıt, görev ve boss satırları yalnız o loncanın üyelerine görünür (`km_guild_mine()`).

**RPC** (`public.km_guild_*`, 18 işlem + `km_guild_mine` RLS yardımcısı; işlemlerin hepsi makbuz + idempotency + hız sınırı + karakter kilidi):
- **Üyelik:** create, apply (açık loncada doğrudan katılım), decide, leave, kick (yalnız alt rütbe), set_role, transfer, dissolve (tek üye, boş depo ve kasa).
- **Depo:** deposit (yalnız çanta; bağlı, görev, bilet ve kuşanılı eşya reddedilir), withdraw_request, withdraw_decide, withdraw_cancel.
- **Ekonomi:** donate, shop_buy, info.
- **Boss:** boss_summon (zorluk), boss_hit, boss_claim.

**Tetikleyiciler (görevler yalnız sunucu olayından):**
- `km_loot_log` eklenmesi → boss görevi.
- `km_run` active → victory → zindan görevi.
- İstemci görev ilerlemesi yazamaz.

**Kasa kuralı:** Kasadan kişiye altın aktaran yol **yoktur**. Kasa yalnız lonca bossu çağrısında harcanır (C7-01 bunu katalogdan doğrular).

## 2. Testler `server/c07_server.test.js` (gerçek hesaplar, sunucu saati)

| Test | Kapsam |
|---|---|
| C7-01 | Güvenlik: 10 tabloda RLS; istemci lonca/üye/depo/KP yazamaz; üye olmayan kasa sütununu, depoyu, kaydı ve üyeleri göremez; anon RPC çağıramaz; `km_private` istemciye kapalı; kasadan kişiye ödeme fonksiyonu yok |
| C7-02 | Kurma: Sv50, 5.000 altın, ad tekilliği (büyük/küçük harf), geçersiz ad, tek lonca, yetersiz altında kısmi kayıt yok |
| C7-03 | Üyelik: başvuru, yetkisiz karar, kabul, son anda kapasite (KM_FULL), açık lonca, min Sv |
| C7-04 | Roller: atama sınırları, rütbe; **rolü düşürülen eski oturum yetkisini hemen kaybeder**; devirde kasa korunur; lider ayrılamaz; fesih koşulları; ad yeniden kullanılabilir |
| C7-05 | Depo: kimlik ve öznitelik korunur; bağlı/görev/kuşanılı eşya reddi; 24 sa bekleme; yetki; kendi isteğini onaylayamama; günlük 3 istek; dolu çantada eşya depoda kalır; ayrılan üyenin isteği iptal; depo kapasitesi; denetim kaydı |
| C7-06 | Yarış: iki üye aynı eşyayı aynı anda ister → 1 istek; iki yetkili aynı anda onaylar → 1 taşıma; eşya sayısı 1 kalır |
| C7-07 | Bağış: idempotent tekrar; altın = u × birim(Sv); günde 1; lonca seviye atlama, kapasite artışı; KP ayrılınca korunur |
| C7-08 | Görev: gerçek B1 boss zaferi → boss görevi, XP + boss puanı bir kez; bağış görevi; loncasız oyuncunun zaferi hata üretmez |
| C7-09 | Lonca bossu: yetki, zorluk sınırı, bedel/can ölçeği, tek aktif; istemci hasarı (1e12) sunucu tavanına kırpılır; zafer → depoya ortak ganimet; eşik altı ödül yok; çift ödül yok; süre dolunca ödül yok; haftalık 2; **lonca değiştirerek ek ödül yok** |
| C7-10 | Mağaza: KP ile; yetersiz KP'de kota harcanmaz; kota; ürünler gerçek envantere; üye olmayan alamaz |

**Sonuçlar** (`kanit/log/`):

| Koşu | Sonuç |
|---|---|
| RED (0001–0008 + C06, C07 yok) | 0/10 |
| GREEN (+ C07) | **10/10** |
| Aynı (kirli) veritabanında ikinci koşu, online paketi ve C06 testlerinden sonra | 10/10 |
| Online paketi + C06 + C07 | 101/102 — tek kırmızı N05 tablo sayısı (26 sabit; C06 +4, C07 +10) |
| Beklenti yaması (`server/online_test_beklenti_c07.patch`, `online/`'a **uygulanmadı**) geçici kopyada | **102/102** |
| C06 testleri C07 uygulanmışken | 9/9 |
| Geri alma (`c07_lonca.down.sql`) | C07 testleri tekrar 0/10; C06 tabloları yerinde (4) |

Tek komut: `bash server/run_server_tests.sh` (RED → GREEN → regresyon → down).

## 3. Simülasyon `sim/sim_c07.py` → `sim/sonuc_c07.json`, `sim/sim_c07_cikti.txt`

Değerler SQL yapılandırmasından okunur. Varsayımlar (TAHMİN):
- üyelerin %70'i her gün bağış yapar; kademe karışımı %60/%30/%10;
- üye başına günde 3 boss zaferi;
- bossa katılım %60;
- gerçekçi DPS = (18 + 3(Sv−1)) × 1,5 / 0,76 sn.

**KÖK NEDEN (sim ile bulundu ve düzeltildi):**
- İlk sürümde lonca bossu **sabit 50.000 altın** ve **4e6 × lonca Sv can** idi.
- Sim, 5 ve 10 kişilik loncaların (Sv100–300) haftalık kasa girişinin (12.348–38.808) bu bedele hiç yetmediğini gösterdi. Bu loncalar **hiç boss çağıramıyordu** (`ilk_surum_cagrilabilir` = 0).
- **Düzeltme:** bedel ve can üye sayısıyla ölçeklendi (en az 5 üye sayılır); zorluk seçimi eklendi.
- **Sonuç:** 5–30 kişilik tüm loncalar haftada en az 1 boss çağırıp öldürebiliyor.

**Ölçütler** (hepsi geçti; sim çıkış kodu 0):

| Ölçüt | Sonuç |
|---|---|
| 20 üye, Sv150, zorluk 1: haftada ≥ 1 boss | 1 boss, 6,1 dk |
| 5 ve 10 üye (Sv100/150/300), zorluk 1: ≥ 1 boss | hepsi 1 |
| Lonca üyeye net altın **kaynağı değil** | her satırda −23…−35 u/hafta (bağış > boss ödülü) |
| Mağaza KP enflasyonu yok | haftalık tam mağaza 620 KP, kazanç 207–261 KP (%33–42) |
| Ay Kristali hızlanması sınırlı | C05b binek +20×4: 8,5 → 6,0 hafta (%30 kısalma; sınır %40) |

**Lonca seviye süresi** (Sv1 → Sv10):

| Üye sayısı | Gün |
|---|---|
| 5 | 152 |
| 10 | 65 |
| 20 | 51 |
| 30 | 42 |

Yüksek lonca seviyesinde düşük Sv'li üyeler en yüksek zorluğu 30 dk'da bitiremez (ör. Sv100, zorluk 5: 44,7 dk). Bu nedenle zorluk seçimi var; ödül zorlukla yalnız KP olarak artar.

## 4. RED TEAM

| Saldırı | Sonuç |
|---|---|
| İstemci kasa/KP/rol/depo yazar | `permission denied` (C7-01) |
| Üye olmayan kasayı okur | Sütun yetkisi yok (C7-01) |
| Lonca değiştirerek aynı hafta ikinci kez boss ödülü | **İlk sürümde açıktı.** Düzeltildi: karakter başına haftalık ödül sınırı. RED kanıtı `kanit/log/redteam_lonca_degistirme_RED.log`: kural çıkarılınca C7-09 "Missing expected rejection" verir |
| Yeni üye depoyu boşaltıp ayrılır | 24 sa bekleme + yetkili onayı + kendi isteğini onaylayamaz; ayrılınca istek iptal (C7-04/05) |
| Rolü düşürülen yetkili eski oturumla onay verir | Her çağrıda rol yeniden okunur → KM_ROLE (C7-04) |
| Çift onay / çift istek yarışı | Satır kilidi + tekil indeks → tek sonuç (C7-06) |
| Sahte hasar 1e12 | `dps_ceiling` × geçen süre (≤ 30 sn) ile kırpılır (C7-09) |
| Lider kasayı kendine aktarır | Böyle bir yol yok; fesih için kasa boş olmalı (C7-01/04) |
| Tekrar paketi (aynı idempotency anahtarı) | Aynı yanıt, ikinci bağış yok (C7-07) |

## 5. AÇIK / KABUL BEKLİYOR

- **O-C07-A0:** Gerçek Supabase'de çok kullanıcılı yük, iki cihaz, kopma/yeniden bağlanma testleri. ENGELLİ (A0).
- **O-C07-UI:** Lonca istemci ekranı; A0 sonrası gerçek RPC'ye bağlanmalı.
- **O-C07-SEFER:** LW01 lonca seferi ve LW02 Beş Mühür → C09 ile birlikte tasarlanacak.
- **O-C07-DEGER:** Tüm sayılar TASLAK. Ödül ve bedeller gerçek oyuncu verisiyle yeniden ölçülmeli.
- **O-C07-SOHBET:** Lonca sohbeti ve moderasyon yok (L16); kişisel veri politikası kararı gerekir.

## 6. Dosyalar ve SHA-256

| Dosya | SHA-256 |
|---|---|
| `server/c07_lonca.sql` | `d38362185ccce843bf8f357a25e8013d146b6a57785db538bffc9f179efe040e` |
| `server/c07_lonca.down.sql` | `6deade2ce64e35f62d63be591ae2dee1a6fba1dc2990447c068035ce046205e7` |
| `server/c07_server.test.js` | `0860ada6680bc558823d5c1f3556791586b3561446095f5e7c25ae99f0d0005f` |
| `sim/sim_c07.py` | `377c90293bcd15dd7e7a58ca31dc75a529b6f4d52bdf28e427dc56e2af9ccd28` |

Bu aday yalnız sunucu SQL'idir. Oyun HTML'i değişmediği için yeni HTML/ZIP üretilmedi; son istemci adayı C05b (`b92c66bc…`) olarak kalır.
