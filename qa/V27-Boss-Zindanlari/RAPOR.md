# V27: Boss Zindanları — Ekipman (B1), Gelişim (B2), Kişisel (B3) (06.12.2026)

**Durum: TEST ADAYI.** Ana `index.html`, kayıt anahtarı (`kirikMuhurQuestFlowV324Test`), ana dal ve canlı sürüm değişmedi.
Paket: [releases/P0-V27-Boss-Zindanlari](../../releases/P0-V27-Boss-Zindanlari/BIRLESTIRME.md). Fiziksel Android: **BEKLİYOR**.

- **Kaynak:** boss komutu `docs/KOMUT_BOSS_ZINDANI_06122026/` (01 kesin şartname). Referans oyundan yalnız sistem mantığı; adlar (Diken Kurdu, Taş Yargıcı, Kül Lordu …), metin ve görseller oyunun kendisine ait. Bosslar mevcut savaş motoru ve mevcut boss modelleriyle (arena `boss`, kül geçidi `ashlord`) oynar; yeni görsel varlık yok.
- **Taban:** V26 `a01dd0bf…`. **Yama:** [patch_v27_boss.py](patch_v27_boss.py) (27 düzenleme, her çapa tek), geri alınabilir: `--revert` V26 ile SHA eşit.
- **V27 HTML:** `d18a0218e0f0bbe3053e5691a2aabc2f2f1f18b35b831d06e4ed399e100c1f2d` (71047744 bayt, CRC32 `5caed0f1`).
- **Kurallar sunucu 0004 ile aynı** (`online/supabase/migrations/20261206000004_boss.sql`); çevrim dışı yerel mod **VIP0**: VIP yalnız sunucuda doğrulanır, istemci VIP yazamaz (`km27Vip()` sabit 0). Ödeme yok.

## Kurallar (oyunda)

| İçerik | Kural |
|---|---|
| Menü | Zindan merkezi → **BOSS ZİNDANLARI** → EKİPMAN / GELİŞİM / KİŞİSEL sekmeleri (≥44 px). |
| B1 Ekipman | 7 bölge (Sv 1–50, 51–150, 151–200, 201–300, 301–400, 401–500, Peri). 1. bölge ücretsiz; diğerleri bölgeye girişte bir kez normal altın **0/550/700/800/900/950/950** (E04 önerisi, TASLAK). Günlük sınır yok; açık girişte bölgenin bütün bossları; aynı bölgeye dönüş ücretsiz; 30 dk hareketsizlik ya da bilinçli çıkış → yeni giriş yeni ücret; başka bölge açıkken çakışma reddi. |
| B2 Gelişim | Ayrı zindan, aynı 8 aile ve aynı yeniden doğma, **ayrı sayaç**. Günlük giriş hakkı VIP0–3 2 (yerelde 2), tüm bölgelerde ortak, B1 ile paylaşılmaz; altın alınmaz. Ek gelişim malzemesi (ruh tozu: yükseltme/evrim/beceri gerçek kullanımı). |
| B3 Kişisel | Mühür Denemesi + 8 kişisel boss **tek ortak hak havuzu** (`bossLife.seal_trial`): günde **2** hak (eski 3), giriş 2 bilet + 1 hak, günlük bilet **4** (eski 6); kazanılmış bilet silinmez (en çok 6 = mevcut cüzdan doğrulaması). VIP ek hakkı yok. İlk zafer kartı mevcut kuralla. |
| Yeniden doğma | Boss başına: Sv20 3 dk, Sv35 5, **Sv50 10 dk**, Sv65 15, Sv80 20, **Sv100 30 dk**, Sv125 45, Sv150 60 (Sv50/Sv100 kesin, diğerleri TASLAK). Yenileme kartı ölü B1/B2 bossunu hemen hazırlar. |
| Ganimet | Sunucu loot-v1 ile aynı tablo: ekipman şansı B1 %30 / B2 %40 / B3 %70; nadirlik ve **yasal** yıldız ağırlıkları (kademe izin vermiyorsa yıldız yok); garanti altın Sv×1.0 / 0.5 / 2.0, toz 1/2/3 + Sv/50 başına; B2 ek malzeme %35. Kademe = boss seviyesine izin verilen en yüksek (`km3163Tier`). Yerel RNG `crypto.getRandomValues`. Son 30 ganimet günlüğü (metin kaçışlı). |
| Bölge 3–7 | Boss ailesi yok (içerik açığı, E04 bulgu 7): kart "YAKINDA", ücret alınmaz. |
| Kayıt | İsteğe bağlı yeni alan `bz27 {b1, b2, b2d, log}`; kurcalanmış değerler `km27San` ile temizlenir. Eski kayıt açılır. |

## Testler

| Test | Sonuç |
|---|---|
| [test_v27.js](test_v27.js) (Node Playwright, gerçek dokunma; sentetik kısım: boss canı 1'e indirilir, son vuruşu oyunun otomatik savaşı yapar) | 320 / 360 / 393 / 412 px: her genişlikte **42/42** ([kanit/](kanit/)) |
| RED: aynı test V26 üzerinde | 1.1'de kırılır (BOSS ZİNDANLARI kartı yok), sonra durur |
| V26 regresyonu ([test_v26.js](../V26-XP-Gunluk-Sinir/test_v26.js), 360 px, V27 HTML) | **34/34** (seviye sınırı, banka, XP Zindanı dalgaları, Sınav Mührü değişmedi) |
| V24 kişisel boss testi ([test_personal_boss.py](../P4-Kisisel-Boss-Bileti/test_personal_boss.py), 360 px) | V26'da 15/15. V27'de **beklenen kural farkıyla** kırılır: "3/3 hak, 6/6 bilet" yerine 2/2 hak (eski kayıttaki 6 bilet korunur), girişten sonra `{t:4,l:1}` (test `l:2` bekler), üçüncü girişte hak kalmadığı için düğme kapalı. Yeni kural V27 testinde 4.1–4.7 ile doğrulanıyor. |
| Sunucu (`online`, `npm test`) | 45/45 (B3 bilet tavanı 6, B1 ücretleri E04) |

Kapsam (42 kontrol): menü/sekme/bölge kilidi ve ücret metni, 44 px ve yatay taşma; B1 ücret, ücretsiz dönüş, çakışma, başka bölge bossu kapalı, Sv65 zafer ganimeti (altın/toz/eşya envantere), 900 sn yeniden doğma, bekleme sırasında başlatma reddi, KART, yeniden açılışta kalıcılık, 30 dk hareketsizlik, bilinçli çıkış, yetersiz altın; B2 2 hak/3. red, B1'den ayrı sayaç, Sv50 600 sn, ertesi gün; B3 yeni oyuncu 4 bilet/2 hak, eski ekranın yeni metni, ortak havuz (kişisel boss + Mühür Denemesi), hak bitince red, ertesi gün, eski 6 biletin korunması; kurcalanmış `bz27`, HTML enjeksiyonu, 20 000 çekilişte %30/%40/%70 (±2), yasak yıldız yok; sayfa hatası yok.

## Testlerin bulduğu gerçek hatalar (düzeltildi)

1. **Yeniden doğma hiç işlemiyordu.** İlk boss kimlikleri `bz1_KM-B065` biçimindeydi; oyunun `km3101San` doğrulaması yalnız `[a-z0-9_]` kabul ettiği için zafer kaydı atılıyor, bekleme 0 kalıyordu (test 2.9: `cooldown 0`, 2.10: aynı boss hemen yeniden başladı). Kimlikler `bz1_b065` yapıldı.
2. **Yeni oyuncuya 6 bilet.** Cüzdan yokken oluşturma yolu sabit `6` kullanıyordu (test 4.1: `tickets 6`). `KM3103_DAILY_TICKETS − 2·kullanılan` yapıldı.
3. **Eski kişisel boss ekranı "Günlük 3 hak" ve "x/6 bilet" yazıyordu** (V24 testi yakaladı). Metinler 2 hak / "günlük 4, en çok 6" yapıldı; yeni kontrol 4.1b.
4. **Ganimet günlüğünde HTML kaçışı yoktu.** Kayıttan gelen ad `innerHTML`'e gidiyordu; `km364Escape` eklendi (test 5.2).
5. **Sunucu–oyun bilet tavanı çelişkisi.** Sunucu taslağı 12 bilet biriktirebiliyordu; oyunun cüzdan doğrulaması `≤6` olduğundan böyle bir kayıt oyunda geçersiz sayılırdı. Sunucu 6'ya çekildi.

## Bilinen sınırlar / açık maddeler
- Çevrim içi (sunucu) B1/B2/B3 bağlantısı yok: istemci adaptörü henüz boss RPC'lerini çağırmıyor; yerel mod VIP0. Bulut Supabase test projesi BLOKE (bkz. `docs/ONAY_BEKLEYENLER.md`).
- Bölge 3–7 boss içeriği, B2 ücret kararı, VIP8+ ve TASLAK süre/oran/ücretler kullanıcı onayı ister.
- Fiziksel Android BEKLİYOR. Drive yedeği bu oturumda yapılmadı (53 MB paket bağlantı aracına parametre olarak geçirilemiyor).
