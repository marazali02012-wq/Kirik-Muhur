# C04 — XP, çevrim dışı eğitim, iksirler ve zindan gelişimi (İZOLE ADAY)

**Durum:** İZOLE TEST GEÇTİ · KABUL BEKLİYOR. Ana oyuna alınmadı, yayın hazır değil.

- **Taban:** C03 adayı. HTML SHA256 `2308856f…275ed1`; depo HEAD `e0b7cec`. Dal: `claude/new-session-asfkbr`.
- **Dokunulmayanlar:**
  - ana `index.html`, main, ChatGPT'nin P0 dalı ve `online/`;
  - kayıt anahtarı `SAVE_V32` (aynı kalır);
  - XP motoru: `km3132Award`, `km121Claim`, `km3132Settle`, `km1106` bankası ve V29 eğrisi. Bunlar yeniden yazılmadı, yalnız sarıldı.
- **Referans:** Kung Fu Saga yalnız sistem mantığı için kullanıldı. Adlar (Deneyim İksiri, Büyük Deneyim İksiri, Çiftlik Kartı, Deneyim Gelişimi) ve görünüm özgündür.
- **Oranlar:** Kesin şartnamede iksir ve çiftlik değeri yok. Tüm oranlar **ADAY**.
- **Para:** Gerçek para, şans kutusu ve VIP satışı yok.

## 1. Envanter (yamadan önce, kod okuması)

| Sistem | Durum (C03 tabanı) |
|---|---|
| XP kaynakları | `km3132Award` kaynakları: main, side, hunt, xparena, xpdungeon, offline. Sv≥500'de Peri'ye (`km3165Award`) gider. Günlük tavan yok (V29). Yalnız XP bankası var: en çok 10 seviye ileri birikim. |
| Çevrim dışı eğitim | `KM121`: Sv10'da açılır, en çok 1200 dk, 5 dk boşluk. Oran ⌊Sv·95/800⌋/dk. Toplama katı kayıtla yapılır. |
| XP Zindanı ve XP Arenası | `KM3132_DIFF`: Normal/Zor/Kâbus/Cehennem, Sv 4/30/80/150, XP ×1/1,25/1,5/1,8. İlk zafer ödülü bir kez. Günlük hak: 2 zindan, 3 arena. |
| İksir ve Çiftlik Kartı | **Yok.** `iksir`/`farm` araması 0 sonuç verdi. |
| Zindan ilerleme göstergesi | Yalnız zorluk düğmesi ve ilk zafer metni var. Zafer sayısı ve ustalık yok. |

## 2. Eklenenler (`km_c04_adapter.js`, kayıt alanı `xp404`)

| Özellik | Kural (ADAY) | Motor bağlantısı |
|---|---|---|
| **Deneyim İksiri** | XP ×1,5, 30 dk | `km3132Award` sarıcısı |
| **Büyük Deneyim İksiri** | XP ×2, 30 dk | aynı |
| İksir kapsamı | Yalnız **av, XP zindanı ve XP arenası**. Ana görev, yan görev, C03 turları (`side`) ve çevrim dışı eğitim etkilenmez. Zindan/arena ödülü zafer anında iksir etkinse çarpılır. | `potSrc` |
| İksir süresi | Gerçek saatle işler. Aynı tür en çok 240 dk'ya uzar. Başka tür etkinken kullanılamaz (`active`). | `kmC04Use` |
| **Çiftlik Kartı** | Çevrim dışı eğitimi toplarken seçilir. Birikmiş sürenin ilk **480 dk**'sı ×2 olur. Kart yalnız XP gerçekten yazılırsa düşer. | `km121Claim` sarıcısı + `offline` ödülü |
| Seviye ödülleri | 25'in katları, 20 taş. Her 100'de Büyük İksir + Kart; her 50'de İksir + Kart; diğerlerinde İksir ×2. Toplam 25 İksir, 5 Büyük İksir, 10 Kart. | `kmC04Milestone` |
| XP zindanı/arena ustalığı | Her zorlukta 3/10/25 zafer → İksir ×1 / İksir ×2 / Büyük ×1. Yalnız kazanılan koşu sayılır. Kayıt yazılamazsa sayaç da geri döner. | `km3132Settle` sarıcısı |
| Dükkân (C03 dükkânına bölüm) | **Kalibre A1:** İksir 4u altın, 1/gün; Kart 12u, 1/gün ve 2/hafta (u = 50+⌊Sv/5⌋). Büyük İksir satılmaz. Harcama yolu `shop`. | `kmC03ShopUI` sarıcısı |
| VIP | VIP≥4 ise Kart günlük kotası +1. VIP yalnız sunucu yetkisinden okunur (`km27Vip`); yerel mod VIP 0. | — |
| Arayüz | Etkinlik › Günlük'te "Deneyim Gelişimi" kartı ve ekranı. Çevrim dışı eğitimde Kart seçimi. XP zindanı ve arena ekranında 4 zorluk satırı: ustalık, ilk zafer, kilit. | `km3124Category`, `km121UI`, `km3132Detail` sarıcıları |

**Güvenlik:**
- Her işlem şu sırayla yürür: hazır mı → saat → kural → altın → değişiklik → **katı kayıt**. Kayıt olmazsa altın, kota, envanter ve iksir süresi geri alınır.
- Saat geri alınırsa iksir çarpanı durur ve işlemler `clock` döner. Kontrol için motorun `km3132Blocked` denetimi ve C04'ün son görülen anı (`xp404.last`) birlikte kullanılır.
- Süzgeç (`kmC04San`): bilinmeyen alanı atar; sayıları sınırlar; geçersiz ya da tekrar eden kilometre taşı ve ustalık kimliklerini atar.
- 240 dk'yı aşan iksir süresi (kurcalanmış kayıt) geçersiz sayılır.
- Yeni oyunda `xp404` sıfırlanır.

**Yama (`patch_c04.py`):**
- 3 tek-çapa düzenleme: kayıt, yükleme, yeni oyun.
- `<script id="km-c04">` C03 betiğinden sonra eklenir.
- Ters kontrol: blok ve düzenlemeler geri alınınca taban birebir geri gelir.

## 3. Testler (gerçek Chromium, Playwright)

`test/c04_browser.js`:
- Seed `qa/09.1-Yoldas-Kanat/seed.json`.
- XP gerçek yollarla ölçülür: `killEnemy`, `km121Claim` (ve arayüz tıklaması), gerçek XP arenası ve XP zindanı koşusu (`km388Start` → `km3132Settle`).
- Envanter ve süre fikstürleri testte açıkça "fikstür" diye işaretlidir.

| Koşu | Sonuç | Log |
|---|---|---|
| GREEN 320 / 360 / 393 / 412 | **21/21 × 4** | `kanit/log/c04-W.txt`, `sonuc-W.json` |
| RED (aynı beklentiler, C03 tabanı, 360) | **1/21** (yalnız F99 "sayfa hatası yok") | `kanit/log/RED-c03-taban-360.txt` |

Öne çıkan ölçümler (360):
- **F05 gerçek av:** iksirsiz 15 XP; Deneyim İksiri ⌊1,5·15⌋ = 22; Büyük ⌊2·15⌋ = 30; iksir kalkınca yine 15.
- **F06:** iksir etkinken main ve side ×1 (500), hunt ×2 (1000).
- **F10:** Kart ile 600 dk → 3 × (600+480) = 3240 XP. 300 dk → 3 × 600. Kart seçilmez ya da yoksa ×1. Kayıt yazılamazsa XP 0; kart (2) ve süre (600 dk) korunur.
- **F11 arayüz:** KULLAN işaretlenip EĞİTİMİ TOPLA'ya basınca 120 dk ×2 = 720 XP, kart 0.
- **F12 gerçek XP arenası zaferi:** ödül = ⌊1282×2⌋ = 2564; ustalık +1.
- **F12b gerçek XP zindanı:** 7 öldürme, ödül ⌊252×2⌋ = 504; ustalık +1.
- **F14:** yeniden yüklemede `xp404` birebir korunur.
- **F16 RED TEAM:** 10 yıllık iksir süresi geçersiz sayılır.
- **F17:** `applyClass` `xp404` alanını sıfırlar.

**Regresyon** (son yapı c04.html `532e129d…`, 360 px):

| Paket | Sonuç |
|---|---|
| C01 tarayıcı | 22/22 |
| C01 savaş | 18/18 + S99 |
| C02 | 20/20 |
| V27 (C02 beklenti yamasıyla) | 44/44 |
| V29b (aynı yamayla) | 19/19 |
| C03 | **24/25** ilk koşuda (E11). Tekrarda **25/25**. Kök neden §4'te. |

## 4. KÖK NEDEN: O-C03-T1 (E11 yeniden yükleme sonrası tur 0) — bulundu, C03/C04 hatası değil

**Yeniden üretim:**
- Araç: `test/kayit_yarisi_stres.js`. Kayıt → anında yeniden yükleme döngüsü çalıştırılır. Sayfa betiklerinden önce localStorage ve IndexedDB kopyasının `savedAt` ve tur değeri okunur.
- 4 kopya, 360 px, 15'er döngü, iki test paketi yükü altında. Kayıp: **1/60** (`kanit/log/kok-neden-stres-r4-kayip.json`).

| An | localStorage | IndexedDB |
|---|---|---|
| Katı kayıt sonrası (eski sayfa, kendi okuması) | savedAt …352390, tur **12** | — |
| Yeni sayfa açılırken (oyun betiklerinden önce) | savedAt …350315, tur 11 (**daha eski**) | savedAt …352067, tur 11 |
| Açılış seçimi | IndexedDB "daha yeni" sayıldı (`km328FromIdb=true`) → tur 11 | |

**Sonuç:**
- Son katı kaydın localStorage yazımı, hemen ardından gelen yeniden yüklemede yeni belgeye ulaşmadı. Eski sayfa kendi önbelleğinden okuduğu için `localOK` doğru görünüyordu.
- Aynı kaydın IndexedDB yansısı da (`km328Mirror` / devirdeki `kmWriteSnapshot`, 1800 ms zaman aşımı) yük altında tamamlanmadı.
- Açılış, eldeki en yeni kopyayı (bir önceki kaydı) doğru biçimde seçti. Yani kayıp, temel kayıt katmanının **dayanıklılık yarışıdır** (V3.28 alanı). C03/C04 mantığı değildir: aynı kayıp boss ödülünde de olur.
- Bu gözlem Chromium (Playwright, başsız) içindir. Android WebView'de doğrulanmadı.

**Öneri (KABUL BEKLİYOR, uygulanmadı — kayıt çekirdeği ChatGPT/P0 alanı):**
- Katı ödül işlemleri, IndexedDB `oncomplete` gelene kadar "kalıcı" sayılmasın, ya da bu sürede kullanıcıya bekleme göstersin.
- Alternatif: devirdeki son kayıt yazımı zaman aşımında yeniden denensin.

**Diğer notlar:**
- Tanılamalı varyantta her koşuda bir `pageerror: undefined` görüldü. Özgün stres betiğinde `errs=[]`. Tanılama kancasından kaynaklandığı varsayılıyor, doğrulanmadı.
- C03 E11 testi bu yarışı (kayıt → hemen yeniden yükleme) doğrudan sınadığı için yük altında nadiren KALDI verir. Gizlenmedi.

## 5. Görsel denetim (`kanit/ekran/`, 4 genişlik × 5 ekran = 20 PNG)

**Ekranlar:**
- `c04-etkinlik-gunluk` (Günlük sekmesinde kart)
- `c04-deneyim-gelisimi` (iksir, kart, seviye ödülleri, ustalık)
- `c04-ciftlik-karti` (çevrim dışı eğitimde KULLAN seçili)
- `c04-dukkan-deneyim`
- `c04-xp-zindani-gelisim`

**Otomatik denetim:** tüm C04 düğmeleri ≥44 px; yatay taşma yok.

**Elle bakılıp düzeltilenler:**
- Kart seçim kutusu, kapalıyken koyu zemin üstünde okunmuyordu. Altın/kapalı biçeme getirildi.
- Kart ekranının ekran görüntüsü artık toplama öncesinde ve kart görünür biçimde alınıyor.

## 6. Denge simülasyonu (`sim/sim_c04.py` → `sim/sonuc_c04.json`, `.md`)

**Model:**
- V29 XP modeli (`sim29.daily_parts`, `v29_egri.json`) değiştirilmeden içe alındı.
- **Doğrulama:** "yok" politikası V29 P50 Sv500 günlerini birebir verir (228 / 195 / 155 / 112).
- Oranlar adaptörden node ile okunur.

**Varsayımlar (TAHMIN):**
- İksir oturum başında içilir; zindan ve arena iksir süresi içinde yapılır.
- Kart her toplamada kullanılır.
- Verim eff = 1.

Seçilen aday **A1** (ilk aday ile karşılaştırma):

| Profil | Sv500 (iksirsiz) | yalnız ücretsiz kaynak | A1 dükkân + kart | ilk aday (2 İksir + 1 Büyük/gün, kart 4/hafta) | A1 dükkân altını / av altını (90 g) |
|---|---|---|---|---|---|
| 30 dk/gün | 228 g | 205 (−10%) | 165 (−28%) | 132 (−42%) | %35 |
| 1 saat | 195 | 180 (−8%) | 143 (−27%) | 115 (−41%) | %11 |
| 2 saat | 155 | 144 (−7%) | 120 (−23%) | 95 (−39%) | %5 |
| 4 saat | 112 | 105 (−6%) | 91 (−19%) | 76 (−32%) | %2 |

**Yorum:**
- İlk aday V29 temposunu %32–42 kısaltıyordu. Hafif oyuncuda av altınının %59–71'ini yiyordu. Bu nedenle kota düşürüldü (A1).
- A1'de etki en çok hafif oyuncudadır: 30 dakikalık oturumun tamamı tek iksirle kaplanır. Bu bir tasarım kararıdır (O-C04-P1).
- **Ücretsiz/VIP dengesi:** iksir ve kart yalnız oyun içi altınla ve ücretsiz kaynaklarla gelir. VIP farkı yalnız Kart +1/gün (VIP≥4, sunucu yetkisi).
  - Bu fark simüle edilmedi.
  - Haftalık 2 kart tavanı VIP'te de korunuyor, dolayısıyla etkisi haftada en çok 0 ek karttır. Fark yalnız aynı gün ikinci kartı almaktır.
  - Bu yüzden VIP bu adayda pratikte etkisiz. Açık parametre: O-C04-P4.

## 7. Açık parametreler (ADAY, kullanıcı kararı)

| Kod | Konu |
|---|---|
| O-C04-P1 | Dükkân kotası. A1: İksir 1/gün, Kart 2/hafta, Büyük İksir satılmaz. Hedef kısalma payı şartnamede yok. |
| O-C04-P2 | İksir çarpanları (×1,5 / ×2) ve süre (30 dk); 240 dk uzatma tavanı. |
| O-C04-P3 | Kart: ×2 ve 480 dk sınırı. Çevrim dışı tavanı (1200 dk) değişmedi. |
| O-C04-P4 | VIP kart kotası. Haftalık tavanla etkisiz; VIP haftalık tavanı da artırılmalı mı? |
| O-C04-P5 | XP zindanı için önerilen güç değeri şartnamede yok. Gösterilmedi. V29: Cehennem v14 ekipmanla kazanılamıyor. |
| O-C04-P6 | İksir gerçek saatle mi, oyun içi süreyle mi işlemeli? Aday: gerçek saat. |
| O-C04-T1 | = O-C03-T1. Kök neden bulundu (§4). Kayıt çekirdeği düzeltmesi onay bekliyor. |

## 8. Dosyalar ve doğrulama

| Dosya | SHA256 (ilk 16) |
|---|---|
| `patch_c04.py` | dcfdef0849fe2888 |
| `km_c04_adapter.js` | e4e0024b23e5e0c7 |
| `test/c04_browser.js` | 02ee74ac14577ae7 |
| `sim/sim_c04.py` | 4834f90eb25e3197 |

**Aday:**
- **HTML:** `c04.html`, SHA256 `532e129d94e1ef7dc1303b38cfde4ec1afe2ce8602210871b22df17341ab87ea`, CRC32 `9a4dee12`, 71.167.992 bayt.
- **ZIP:** `Kirik_Muhur_C04_V30a_XP_ADAY.zip`, tek `index.html`, SHA256 `47199405e27969b115e7dc250f8a17e1f44c6d9fa21d81f1d5ee8df2b19653a0`, CRC32 `e9020f40`, 53.276.489 bayt.

**Yeniden üretim:**
- Komut: `qa/C04-XP-Farm-Iksir-Zindan/build_candidate.sh ÇIKTI`.
- Zincir C01 → C02 → C03 → C04; her adımda `sha256sum -c`. Temiz klasörde tüm denetimler OK (C01–C04 HTML ve ZIP).

**Yapılmayanlar (yapılmış gösterilmez):**
- Fiziksel Android: **BEKLİYOR**.
- Gerçek sunucu testi yok. VIP yalnız istemci kuralı olarak sınandı; yerel VIP 0.
- Drive yedeği yok: bu oturumda Drive'a yükleme yapılmadı.
