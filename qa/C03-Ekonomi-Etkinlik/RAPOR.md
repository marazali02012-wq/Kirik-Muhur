# C03 — Ekonomi ve etkinlik sistemleri · İZOLE TEST GEÇTİ (KABUL BEKLİYOR)

**Durum:** İZOLE TEST GEÇTİ. Ana oyuna alınmadı, yayına hazır değil. Ana `index.html`, `main` ve ChatGPT'nin P0 dalı değişmedi.

**Dal ve taban:**
- Dal: `claude/new-session-asfkbr`.
- Başlangıç commit'i: `b6d00e28`.
- Taban: C02 adayı, HTML `f8842e6e…`.

**Para ve VIP:** Gerçek para, ücretli VIP, VIP satışı, şans kutusu ve ödeme entegrasyonu yok. VIP yalnız sunucuda doğrulanan bir kural olarak modellendi. İstemci `km27Vip()=0` kullanır ve kayda VIP alanı yazılmaz (test E08).

**Değerler:** Bütün oran ve miktarlar **ADAY**'dır (bkz. "Açık parametreler").

## 1. Envanter: var olan ve yeniden yazılmayanlar

| Sistem | V30a'da durumu | C03 ne yaptı |
|---|---|---|
| Günlük aktiflik (KM3131: av 12 / görev 2 / zafer 1, 40/80/100 puan ödülleri) | Çalışıyor | **Dokunulmadı.** E13 tabloyu birebir doğrular. |
| Haftalık giriş 3/5, haftalık 240 puan | Çalışıyor | Dokunulmadı. |
| Günlük av emirleri (KM122, 3 emir) | Çalışıyor | Dokunulmadı. |
| Etkinlik ekranı (km3131): Günlük / Takvim (km205 gerçek takvim) / Ödüller (km204 listesi + "Hepsini al") | Çalışıyor | Korundu. C03 bölümü listelerin **altına eklendi**. |
| "Ödül merkezi / Etkinlik takvimi henüz yok" metinleri | Ölü katman: km3131 ekranı bunları gölgeliyor | Değiştirilmedi. Envanterde ilk sanılan yer tutucular aslında kullanılmıyordu. Kök neden km3124Category zinciri. |
| Dükkan (`shop`) | Menüde var, mekanik bağlı değildi ("Geliştirilecek") | Yeni: yalnız oyun içi altın ve ruh tozuyla, kotalı dükkân. |

## 2. Eklenenler (`km_c03_adapter.js`, `<script id="km-c03">`)

### Günlük 20 Tur (X09 / E08 §4)
- **Erişim:** Sv15'ten itibaren.
- **Liste:** Her gün TSİ 00.00'da (gün + kahraman) tohumuyla kurulur. Aynı gün hep aynı listedir.
- **Tür kuralları:** Aynı tür art arda gelmez ve her türün günlük tavanı vardır:
  - av 7;
  - boss/zindan zaferi 3;
  - eritme 4;
  - yuva yükseltme 4;
  - mücevher 3;
  - yoldaş 3;
  - füzyon 2.
- **Uygunluk:** Yalnız açık sistemler listeye girer. Kapasite yetmezse liste kısalır; sahte tur eklenmez.
- **İlerleme:** Yalnız oyunun gerçek olaylarıyla ilerler:
  - `km3131Count` (av, boss);
  - `km213WalletApply` rotaları (smelt, forge, gem-craft, companion, fusion).
  - Satın alınan ya da elle bildirilen ilerleme yoktur.
- **Değiştirme:** Günde 2 kez yapılabilir. İlerleme başladıysa yapılamaz.
- **Tur ödülü:**
  - altın ⌊u/2⌋, burada u = 50 + ⌊Sv/5⌋;
  - XP 95·Sv·0,06 (kaynak `side`);
  - +5 aktiflik.
- **Seçmeli sandıklar** (5/10/15/20. tur): ❖ 10/15/20/30 ve 1/1/1/2 malzeme.
  - Yalnız **tüketicisi açık** malzeme seçilebilir: taş → yuva yükseltme; kanat özü → kanat; Tilki/Geyik özü → yoldaş.
  - Hiçbiri açık değilse yalnız toz verilir.
- **20 tur aktifliği:** KM3131'den **ayrı sayaçtır** (E08 kararı). Eşikler 25/50/75/100'dür. Altın u·1/2/2/3, toz 5/8/10/15.

### Girişler
- **7 günlük giriş:** Her giriş günü bir adım ilerler. Kaçırılan gün döngüyü sıfırlamaz. 7. adımdan sonra döngü yeniden başlar.
  - Altın: u·1/2/2/3/3/4/6.
  - 4. günde 1, 7. günde 2 seçmeli malzeme.
- **Aylık giriş:** Takvim ayında 3/7/14/21/28 giriş günü eşikleri vardır. Ay değişince sayaç sıfırlanır.

### Kaçırılanı geri kazanma
- **Kapsam:** Son 2 gün içinde eksik kalan turlar. Hiç girilmeyen günler de bu kapsamdadır.
- **Ödül:** Tur ödülünün **%50'si**, yalnız altın ve XP. Sandık ve malzeme geri gelmez.
- **Kısıtlar:**
  - Her gün yalnız bir kez geri kazanılır.
  - Kaydın ilk görüldüğü günden ve 20 turun açıldığı günden öncesi verilmez; geriye dönük hediye yoktur (E12e).

### Dükkan
Fiyatlar u ile ölçeklenir. Kotalar günde 00.00'da, haftada pazartesi yenilenir.

| Ürün | Fiyat | Günlük kota | Haftalık kota |
|---|---|---|---|
| Geliştirme Taşı | 8u altın | 5 | — |
| Geliştirme Taşı (toz takası) | 2u ruh tozu | 3 | — |
| Kanat, Tilki ve Geyik özü | 30u altın | 1 | 5 |
| Uçan Ayakkabı | 1u altın | 3 | — (toplam tavan 99 korunur) |

- Tüketicisi kapalı ürün satılmaz.
- **VIP kotası** yalnız sunucu yetkisiyle uygulanır:
  - taş günlük kotası +0/+1/+2/+3 (VIP 0–2/3–5/6–8/9–10);
  - geri kazanma %50→%75.

### Etkinlik ekranı bölümleri
- **Günlük:** 20 tur kartı.
- **Takvim:** 5 gerçek sıfırlama satırı.
- **Ödüller:** 7 gün, aylık, tur sandığı, aktiflik ve geri kazanma kalemleri ile kendi "Tümünü al" düğmesi. Malzeme seçimi isteyen kalemler hariç.
- KM3131 ödülleri iki kez listelenmez; mevcut "Hepsini al" düğmesinde kalırlar.

### Kayıt ve güvenlik
- Kayıt anahtarı (`SAVE_V32`) **değişmedi**. Kayıt nesnesine ek alan `eco303` yazılır. Bu üç çapalı düzenlemedir: kayıt, yükleme ve yeni oyun.
- Cüzdana tek yeni harcama yolu eklendi: `'shop'`.
- Her ödül/alım: cüzdan planı → uygula → **katı kayıt**. Kayıt yazılamazsa altın, XP, malzeme ve tur geri alınır (E10).
- Katı kayıt başarısız olursa `eco303` son kesin hâle döner. Böylece geri alınan işlem tur ilerlemesi bırakmaz.
- Saat geri alınınca bütün işlemler `clock` ile reddedilir (E12d).
- Kurcalanmış kayıt `kmC03San` ile süzülür (E11b). Süzülenler:
  - ardışık aynı tür;
  - taşan tur ya da ilerleme;
  - erken sandık;
  - gelecek tarih;
  - negatif kota.

## 3. Testler (gerçek Chromium, Playwright)

| Test | Sonuç |
|---|---|
| `test/c03_browser.js` C03 adayı | **25/25** × 320 / 360 / 393 / 412 |
| Aynı test C02 tabanında (RED) | **1/25** (24 KALDI; geçen yalnız E99 "sayfa hatası yok") |
| `test/c03_reload_stres.js` (kayıt + yeniden yükleme, her döngüde E10 gibi yazılamayan kayıt denemesi) | 12/12 döngüde kayıp yok; ayrıca 12 düz + 12 hatalı döngü önceden, toplam **36 döngü 0 kayıp** |
| Regresyon C01 (`c01_browser`) | 22/22 |
| Regresyon C01 savaş (`c01_savas`) | 18/18 + S99 |
| Regresyon C02 (`c02_browser`) | 20/20 |
| Regresyon V27 / V29b (değiştirilmemiş) | 43/44 ve 18/19 (C02 ile aynı bilinen kural farkı) |
| V27 / V29b, C02 beklenti yamasıyla | 44/44 ve 19/19 |

**E03:** 20 turun tamamı oyunun gerçek işlemleriyle bitti. Sv30 ve gün tohumuyla liste şöyleydi:

> fusion, forge, smelt, hunt, forge, hunt, smelt, boss, hunt, gem, hunt, boss, hunt, forge, smelt, forge, smelt, hunt, gem, boss

Her turun yolu:
- `killEnemy` ile 8 av;
- `km332Smelt`;
- `km332Enhance`;
- `km3133Change('craft')`;
- `km3162Fuse`;
- `km388Start` ve otomatik savaş.

Altın her turda cüzdanda birebir doğrulandı.

**Kanıt:** `kanit/log/` (her genişlik, RED, regresyon, stres) ve `kanit/ekran/` (20 ekran görüntüsü).

### Görsel denetim
1. **İlk turda bulundu:** C03 kartları koyu mavi ve gri düğmeliydi. Etkinlik ekranının parşömen kartları arasında devre dışı gibi görünüyordu. Düzeltme: kartlar `km3131card` sınıfını, düğmeler oyunun altın düğme stilini kullanıyor.
2. **İlk turda bulundu:** "Bugün 5/5" kotası kalan miktar olduğu hâlde harcanmış gibi okunuyordu. Düzeltme: "Kalan bugün".
3. **İlk turda bulundu:** Takvimde "Kalan Sürekli" yazıyordu. Düzeltme: "sürekli açık".
4. **Dört genişlikte:** Yatay taşma yok. Görünür bütün düğmeler en az 44 px (E09 a–d).

### Açık test gözlemi: O-C03-T1
- **Gözlem:** Son tam turdan önceki bir koşuda E11, 320 px'te bir kez KALDI. Yeniden yüklemeden sonra tur sayısı 1 yerine 0 okundu. Log: `kanit/log/E11-320-tek-gozlem-24of25.txt`.
- **Sonraki koşular:**
  - aynı test 320 px'te 6 kez daha 25/25 geçti;
  - stres testinde 36 döngüde kayıp olmadı.
- **Tanılama:** Tanılama sonradan eklendi. Açılışın bazen IndexedDB kopyasından yapıldığını gösteriyor (`km328FromIdb=true`), ama o kopyalar da doğruydu.
- **Kök neden doğrulanmadı.** Oyunun mevcut localStorage + IndexedDB açılış seçimi (V3.28) ile ilgili olabilir. Gizlenmedi; açık kalır.
- **Güncelleme (C04 aşaması):** Kök neden yük altında 1/60 yeniden üretildi ve bulundu. Son katı kaydın localStorage yazımı, hemen ardından gelen yeniden yüklemede yeni belgeye ulaşmadı. IndexedDB yansısı da tamamlanmamıştı. Açılış bir önceki kaydı doğru seçti. Bu, temel kayıt katmanının dayanıklılık yarışıdır; C03 mantığı değildir. Kanıt ve öneri: `qa/C04-XP-Farm-Iksir-Zindan/RAPOR.md` §4.

## 4. Ekonomi simülasyonu (`sim/sim_c03.py` → `sim/sonuc_c03.json`, `sim/sonuc_c03.md`)

**Kaynaklar:**
- **ÖLÇÜM:** av hızı ve öldürme başına 8,12 altın / 0,885 toz; V29 eğrisinin P50 Sv-gün tablosu.
- **KOD:** maliyet formülleri (`km334Cost`, `km3134Price`, `km30Gate`, `km218ForgePlan`), B2 malzemesi %35 × 2, VIP B2 hakları.
- **ADAY:** C03 değerleri, simülasyonda adaptörden okunur.
- **TAHMIN:** tur sayısı (hafif profil 12/gün, diğerleri 20), aktif gün, yoldaş açılışı Sv15, 30 günlük ay, akılcı sandık ve dükkân seçimi.

### Kalibrasyon bulgusu
İlk aday değerler doğrusal Sv ölçekliydi (tur Sv·3, aktiflik Sv·30, taş 20·Sv). 90. günde C03 altını taban gelirin **%90'ına** çıkıyordu. Kök neden: ölçülen av altını öldürme başına seviyeden bağımsız (~8), Sv'ye bağlı ödül ise yüksek Sv'de tabanı geçiyor. Değerler u = 50 + ⌊Sv/5⌋ birimine taşındı.

| Profil (90. gün) | Sv | C03 altını / taban | Kanat özü elde/kapı | Tilki | Geyik | Toz fazlası (altın kısıtlı) |
|---|---|---|---|---|---|---|
| Hafif F2P (30 dk, 5 gün/hafta) | 198 | %13,5 | 57/54 | 22/18 | 19/18 | 0,1× (toz açığı) |
| Düzenli F2P (1 sa) | 308 | %9,7 | 151/189 | 52/63 | 50/63 | 2,5× |
| Yoğun F2P (2 sa) | 369 | %5,0 | 231/252 | 73/84 | 71/84 | 3,0× |
| Düzenli VIP6 | 308 | %9,6 | 157/189 | 58/63 | 54/63 | 2,4× |
| Hafif VIP6 | 198 | %13,8 | 60/54 | 32/18 | 23/18 | 0,1× |

7 ve 30. gün satırları ile `DUZENLI_TAS_ALTIN` duyarlılığı `sim/sonuc_c03.md` dosyasında.

### Sonuçlar
1. **Altın dengesi:**
   - C03'ün altını taban gelirin %4–15'i. Hedef %10–15; hafif oyuncu oransal olarak daha çok alır.
   - Tam doldurmanın altın ihtiyacı (iki yoldaş, açık kanatlar ve 10 yuvanın tavana çıkması) gelirin 5–8 katı. Bağlayıcı kaynak altın; C03 enflasyon yaratmıyor.
   - Dükkân harcaması 90 günde taban gelirin %8–12'si.
2. **Kapı özü (nadir kanat ve binek malzemesi):**
   - 30. günde F2P için arz kapı ihtiyacının %100–170'i.
   - 90. günde düzenli oyuncuda %79–83, yoğunda %87–92. Yoldaşlar 90. günde tavanın 1–2 kapı gerisinde kalabilir.
   - Bu bilinçli bir ilerleme baskısı mı, artırılacak bir açık mı? Karar kullanıcıda (O-C03-P3).
3. **Ruh tozu:**
   - Fazla profile bağlı: düzenli ve yoğun oyuncuda altın kısıtlı tüketimin 2,4–8,6 katı (E05 bulgusunu doğruluyor); hafif oyuncuda açık.
   - Toz takası (taş, 2u toz, günde 3) düzenli oyuncuda 90 günde 46 bin toz tüketir. Taş hafif oyuncunun toz açığını kapatır.
4. **F2P ile VIP:**
   - C03'ün kendi VIP etkisi küçük. Akılcı oyuncu altınla taş almaz; geri kazanma yüzdesi yalnız gün kaçıranlarda etkili.
   - Altın farkı <%1, kapı özünde +%4–12 (düzenli).
   - Asıl fark C02'deki B2 hakkından gelir (VIP4–5: 3, VIP6+: 4). Hafif VIP6 oyuncusu 90. günde Tilki özünde %45 önde.
   - VIP6 ile VIP10 arasında fark yok (B2 tavanı 4).
5. **Sandık seçimi:** Simülasyondaki ilk "en büyük açık" seçimi taşı seçtirip kapı özünü aç bırakıyordu (simülasyon hatası, düzeltildi). Oyunda seçim oyuncunun. Arayüz seçenekleri yalnız açık tüketicilerle gösterir.

## 5. Kaynak / tüketici matrisi (C03 sonrası)

| Malzeme | Kaynaklar | Tüketiciler (KOD) |
|---|---|---|
| Geliştirme Taşı | B2 ailesi %35; 20 tur sandığı; 7 gün ve aylık seçim; dükkân (altın 8u / toz 2u) | Yuva yükseltme: her basamakta 1 taş, l+1 tozun yerine (`km218ForgePlan`) |
| Kanat Özü | B2 %35; sandık; giriş seçimleri; dükkân 30u (1/gün, 5/hafta) | Kanat seviyesi: Sv<10 basamağında toz yerine; her 10. seviyede 3·(l/10) zorunlu (`km3134Price`, `km30Gate`) |
| Tilki / Geyik Evrim Özü | B2 %35; sandık; giriş; dükkân | Yoldaş seviyesi: aynı kapı kuralı (`km334Cost`) |
| Mücevher | B2 %35 (mevcut) | Mücevher yuvaları (mevcut). C03 dağıtmaz. |
| Ruh tozu | av, sandık, aktiflik, giriş | Yükseltme, yoldaş, kanat, mücevher işleme; yeni tüketici: taş toz takası |
| Uçan Ayakkabı | mevcut günlük giriş; dükkân 1u | Görev hedefine ışınlanma (mevcut, tavan 99) |

## 6. Açık parametreler ve kararlar (onay bekler)

| No | Konu | Aday |
|---|---|---|
| O-C03-P1 | Altın birimi u ve tüm C03 altın katsayıları | u = 50 + ⌊Sv/5⌋; tur ⌊u/2⌋; aktiflik 1/2/2/3u; 7 gün 1/2/2/3/3/4/6u; aylık 2/4/6/8/12u |
| O-C03-P2 | 20 tur tür tavanları ve hedefleri | av 8 öldürme × en çok 7; diğerleri 1 işlem. E08 taslağında "en çok 4" vardı; Sv15 kapasitesi yetmediği için av 7. |
| O-C03-P3 | Kapı özü arzı: 90. günde %79–92 | Artırılsın mı, ilerleme baskısı olarak mı kalsın? |
| O-C03-P4 | Dükkân fiyat ve kotaları | Tablo §2 |
| O-C03-P5 | Geri kazanma: 2 gün, %50 | VIP tablosu %50–75 (yalnız sunucu) |
| O-C03-P6 | 20 tur erişimi | Sv15 |
| O-C03-E1 | Saatli özel etkinlik / festival tarifi | Tanımlanmadı. Referanstaki "etkinlikte respawn azalması" yok. Şans kutusu ve hazine avı E04 gereği kapsam dışı. |
| O-C03-S1 | Sunucu | C03 yalnız istemci ve yerel kayıt. Sunucu doğrulaması (20 tur makbuzu `km_daily_usage('daily20')`, dükkân kotası, VIP kotası) yazılmadı. Çevrim içi açılmadan önce gerekli. |
| O-C03-T1 | E11 tek gözlem | §3 |
| O-C03-K1 | Kayıt nesnesine `eco303` alanı | Anahtar aynı; ek alan. Ana sürüme alınması onay ister. |

## 7. Değişen dosyalar
- `qa/C03-Ekonomi-Etkinlik/patch_c03.py`: 4 çapa düzenlemesi + modül, ters kontrol.
- `qa/C03-Ekonomi-Etkinlik/km_c03_adapter.js`.
- `qa/C03-Ekonomi-Etkinlik/test/c03_browser.js`, `test/c03_reload_stres.js`.
- `qa/C03-Ekonomi-Etkinlik/sim/sim_c03.py`, `sonuc_c03.json`, `sonuc_c03.md`.
- `qa/C03-Ekonomi-Etkinlik/build_candidate.sh`, `kanit/`.
- `docs/CLAUDE_PARALEL_TAKIP.md`: C03 satırı.

## 8. Hash

Yeniden üretim (`build_candidate.sh`, 9 hash OK):

| Dosya | SHA-256 | CRC32 | Bayt |
|---|---|---|---|
| `c03.html` | `2308856f1ee5740738d617eeb447db63f530d4e2c17730e9a275918299275ed1` | `987f3479` | 71 146 368 |
| `Kirik_Muhur_C03_V30a_Ekonomi_ADAY.zip` (tek `index.html`) | `fc323ca49f46fb0ce7b7aebc3c00b59a81ef88b4af86d7005557be6444550a6e` | `076c832e` | 53 270 821 |
| `km_c03_adapter.js` | `379fa6f22d9e751cde9c0bf7307e3e286ada643106411db314dd6aba9491a6f9` | | |
| `patch_c03.py` | `bf5efbe405c895c10f88e6b1e875f2ad1c69fc2d8b98a4c61562d2bb208275d4` | | |

## 9. Yapılmayanlar
- **Fiziksel Android:** BEKLİYOR.
- **Gerçek sunucu:** Yok (O-C03-S1).
- **Drive yedeği:** Bu oturumdan yüklenmedi. ZIP depodan `build_candidate.sh` ile birebir üretilir.
