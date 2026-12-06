# Recon haritası: Kung Fu Saga (Android/iOS) → Kırık Mühür

- **Kapsam:** Tek oyunculu ilerleme döngüsü ve onu besleyen sistemler. Bunlar görev, seviye/XP, ekipman, yoldaş, zindan/boss, günlük/haftalık ve ekonomi. Çevrim içi sistemler listelenir ama sunucu olmadan yapılamaz.
- **Kimin için:** Kırık Mühür; özgün dünyası olan, dikey ve tam otomatik HTML5 RPG.
- **Tarih:** 2026-12-06.
- **Yöntem:** Replica v1.0 `/replica-recon`. Yeni veri toplanmadı: kaynaklar, kullanıcının kendi hesabından aldığı ekran görüntüleri ve daha önce okunmuş web sayfalarıdır.
- **Kırık Mühür tarafı:** V25 (`9625eaef…`) kodu ve tarayıcıda gerçek menü taraması.
  - Kontrollü durum yalnız tarama içindir: Sv160, 46 görev. Bu, oynanış testi sayılmaz.
  - Betikler ve çıktıları: `replica/kanit/` (`menu_probe.py`, `menu_click.py`, `menu_plan.py`, JSON çıktıları, `make_features.py`).

**Kural:** Referanstan yalnız ne yapıldığı ve oyuncunun nasıl ilerlediği alınır, yani sistem, akış ve denge mantığı. Ad, karakter, çizim, müzik, harita ve arayüz görünümü özgün kalır (bkz. `CLAUDE.md`). Referans görselleri depoya girmez.

## Kaynaklar

| # | kaynak | URL / yer | not |
| --- | --- | --- | --- |
| 1 | Kullanıcının kendi hesabından 150 ekran | `referans/kung-fu-saga` dalı: `referanslar/kung-fu-saga/150_EKRAN_TAM_INCELEME_VE_UYGULAMA.md` | 001–150; görüntüler kullanıcı arşivinde, depoda değil |
| 2 | 154 ekranın metin denetimi | aynı dal: `157_154_EKRAN_METIN_DENETIMI.md` | küçük yazılar okundu; okunamayan açık bırakıldı |
| 3 | 68 yeni ekran (155–222) | aynı dal: `158_68_YENI_EKRAN_METIN_DENETIMI.md` | mağaza, zindan, boss, şekil, PvP, takvim |
| 4 | Yazılı ekran okuma, ek referanslar | aynı dal: `156_YAZILI_EKRAN_OKUMA.md`, `151_154_EK_REFERANSLAR.md`, `EKRAN_INCELEMESI.md` | 001 duyurusu, 002–004, 045 |
| 5 | App Store kaydı ve sürüm geçmişi | https://apps.apple.com/tr/app/kung-fu-saga-martial-path/id1660688865 | 2023–2024 eklemeleri: meridyen, gizli silah, ruh ekipmanı, dönüşüm, Abyss |
| 6 | Başlangıç rehberleri | https://medium.com/@anonnftgroup/part-2-of-the-kung-fu-saga-beginner-series-e61cf774daeb , https://medium.com/@anonnftgroup/kung-fu-saga-beginner-guide-part-3-first-skytower-fate-chest-and-the-forge-80b5d3f8a05a , https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b | görev akışı, kule, kader, demirci |
| 7 | Kod sayfası (EXP iksiri, çevrim dışı kart) | https://www.dudcode.com/game/kung-fu-saga/ | ödül adları |
| 8 | Görev karşılaştırması | `docs/KIRIK_MUHUR_KUNG_FU_SAGA_GOREV_KARSILASTIRMASI.md` | ana görev, NPC, yan görev, 20 turluk ödül görevi |
| 9 | Kullanıcının XP tarifi ve onayı | sohbet, 06.12.2026 | günlük seviye sınırı, 6 giriş, ölüm veya çıkışta XP yok |
| 10 | Tür karşılaştırmaları (yalnız bağlam) | `155_ileri_seviye_web_referanslari.md` (WEB-161…176) | başka oyunlar; değer kopyalanmaz |

## Ana döngü

1. Görev izleyiciye dokunulur; kahraman otomatik yürür, savaşır ve NPC'ye teslim eder. Bu sırada XP ve ekipman kazanır.
2. Seviye kapısı gelince günlük içerikle XP toplanır: ödül görevi, Deneme Alanı (XP zindanı), boss ve çevrim dışı farm.
3. Güç ekipman, yoldaş ve kaderle artırılır; bir sonraki hikâye adımı yeni bir sistem açar.

## Ekranlar

| ID | ekran | nasıl gelinir | amaç | ana bileşenler | görülen durumlar | KFS ekran no |
| --- | --- | --- | --- | --- | --- | --- |
| S01 | Duyuru / giriş | açılış | güncelleme notu, oyuna giriş | duyuru metni, onar, gir | dolu | 001, 003, 155 |
| S02 | Sunucu seçimi | girişten | sunucu ve bölge | önerilen, sunucum, durum | dolu | 002 (kapsam dışı) |
| S03 | Karakter seç / oluştur | giriş | sınıf, cinsiyet, yuva | büyük model, yuvalar, Oyuna Gir | boş yuva, dolu | 045 |
| S04 | Hikâye / bölüm kartı | hikâye adımı | bölüm geçişi | tam ekran kart, Gir | — | 004, 071, 142 |
| S05 | Dünya HUD | oyun | ana yüzey | portre, seviye, güç, kaynak, görev izleyici, beceriler, sohbet, menü | erken, şehir, ileri açılış | 005, 046, 067, 114, 134 |
| S06 | NPC konuşma + ödül | görev hedefi | hikâye, teslim | NPC yakın plan, ikonlu ödül, Ödül Topla, oto devam sayacı | konuşma, teslim | 006, 048, 049, 062 |
| S07 | Seviye/güç artışı bildirimi | ödül sonrası | ilerleme geri bildirimi | seviye, güç, kazanılan eşya | — | 007 |
| S08 | Çanta | menü | eşya ve ekipman | kahraman, yuvalar, tür sekmeleri, ızgara, kapasite, düzenle/yut | dolu, ileri kademe | 008, 070, 136 |
| S09 | Depo | çanta | saklama | üst depo, alt çanta, aktar | dolu | 009, 132 |
| S10 | Posta | menü | sistem mesajı, ek ödül | ek, al, hızlı topla/sil, saklama süresi | ekli, eksiz | 010, 025 |
| S11 | Beceri | menü | beceri ve sıra | seçili ikon, etki, kilitli/açık, sürükle | — | 011 |
| S12 | Eşya ayrıntısı | çantada dokun | karar | değerlendirme, seviye, yuva, statlar, sınıf/cinsiyet, Kuşan | kuşanılabilir, kilitli | 012, 200 |
| S13 | Rol / özellikler | menü | karakter özeti | model, güç, seviye/XP, normal/üstün özellik | — | 013, 208 |
| S14 | Terfi (Wuxun) | rol | sınıf terfisi | mevcut/sonraki, güç ve malzeme şartı | yeterli, yetersiz | 014 |
| S15 | Dekor koleksiyonu | rol | görünüm ve bonus | kıyafet, silah, formasyon, çerçeve, balon, pelerin | aktif, kilitli | 015–020 |
| S16 | Unvan | rol | stat ve kaynak | aktiflik, kaynak | — | 021 |
| S17 | Pet | menü | yoldaş gelişimi | kazanım, yıldız, beceri, malzeme, yükselt | kazanım, gelişim | 022–024 |
| S18 | Bölge girişi | harita | atmosfer | sinematik, dokun-geç | — | 026, 027 |
| S19 | Hikâye zindanı | görev | anlatı savaşı | süre, çık, hedef, ödül | aktif | 029, 101 |
| S20 | Demirci | menü | ekipman yükseltme | mevcut/sonraki, kaynak, tek/10 yükselt, yatay seçim | yeterli, yetersiz | 030 |
| S21 | Meydan okuma kitabı | menü | önerilen güç sınavı | seviye, önerilen güç, kabul | — | 031, 076 |
| S22 | Giriş takvimleri | etkinlik | süreklilik ödülü | 7 gün, aylık 2/7/14/21/28, toplam giriş | alındı, hazır | 032, 042, 066 |
| S23 | Mağazalar | menü | kaynak takası | ürün kartı, fiyat, limit, −/+, 00.00 / pazartesi yenileme | stokta, tükendi | 033–038, 118, 156–190 |
| S24 | Ücretli paketler | — | — | — | — | 028, 039, 083, 084 (kapsam dışı) |
| S25 | Kilometre taşı / başarı | etkinlik | uzun hedef | kategori puanı, eşik ödülü | — | 040, 041, 120 |
| S26 | Seviye ödülleri | etkinlik | seviye ödülü | seviye listesi, topla | hazır, alındı | 043, 044, 080 |
| S27 | Toplama görevi | görev | kaynak toplama | ilerleme çubuğu, düğüm | — | 047 |
| S28 | Binek | hikâye / menü | kazanım, gelişim, sürüş | model, yıldız, beceri, eğitim | kazanım, sürüş | 050–053 |
| S29 | İlişki / çift | — | — | — | — | 054 (kapsam dışı) |
| S30 | Kule | menü | katlı mücadele | kat, ilk temizlik ödülü, 3 sn sayaç, sonraki kat sayacı, sıralama | zafer | 055–058, 068, 069 |
| S31 | Kader | rol | stat taşları | dairesel yuvalar, çanta, yükselt, erit, füzyon, çıkar | kilitli yuva | 059, 063–065, 092–095 |
| S32 | Elmas işleme | demirci | taş yuvaları | ekipman çevresinde yuvalar, aşama şartı | kilitli | 060, 133 |
| S33 | Görev penceresi | görev izleyici | görev ayrıntısı | ana/yan sekmesi, hedef 4/15, ödül ikonları, Git | — | 073, 074 |
| S34 | Tarikat / Çigong | menü | pasif güç | DEF eşikleri, bölüm hedefi, kitap şartları | — | 075, 077 |
| S35 | Sistem ön gösterimi | hikâye | sonraki açılış | model, "SvX Ana Görevi Bitir", Onayla(8) | önizleme, kazanım | 072, 078, 079 |
| S36 | Etkinlik / festival / takvim | etkinlik | süreli içerik | kart, saat, puan eşiği, haftalık tablo | yok, aktif | 081, 086, 127, 220–222 |
| S37 | Takas / üretim | etkinlik | tarifle üretim | tarif, stok, Üret | — | 085 |
| S38 | Kutsal Asker koleksiyonu | menü | koleksiyon bonusu | dört parça, görev şartı | — | 087, 119 |
| S39 | Lonca | menü | sosyal | liste, katıl, oluştur | — | 088, 089 (sunucu) |
| S40 | Günlük menüsü | menü | günlük plan | içerik ızgarası, hak, seviye kilidi, etkinlik puanı 20/50/90/130/180, farm süresi | kilitli, açık | 096, 097 |
| S41 | Ödül görevi NPC'si | günlük | günlük XP | 20 tur, XP+gümüş, kabul, Hızlı Akın | 0/20 | 098, 099 |
| S42 | Görev/takım sekmesi | HUD | takım | oluştur, yakındakiler | — | 100 (sunucu) |
| S43 | Sıralamalar | menü | rekabet | 12 kategori | — | 102–113 (sunucu) |
| S44 | Sohbet | HUD | iletişim | kanal | — | 115 (sunucu) |
| S45 | Turnuva / arena | menü | PvP | rakip, güç, kalan hak, sıra ödülü | — | 116, 117, 139–141, 216 (sunucu) |
| S46 | Hazine avı | — | — | — | — | 121, 213–215 (kapsam dışı) |
| S47 | Deneme Alanı (XP zindanı) | günlük | XP | giriş kartı Sv60 / 180 sn / 10 dalga, hak, geri sayım, EXP/dk | aktif | 122–124, 129, 130 |
| S48 | İlham paneli | boss | hasar artışı | maliyet, oto seçenek | — | 125 |
| S49 | Verimlilik | HUD | XP hızlandırma | EXP iksirleri, çevrim dışı farm, dünya seviyesi bonusu | 0 dk, dolu | 126, 156 |
| S50 | Kaynak kurtarma | günlük | kaçırılanı alma | maliyet, kazanım | — | 128 |
| S51 | Ekipman füzyonu | demirci | üst eşya | hedef, girişler, başarı oranı, hızlı ekle | eksik, tam | 135, 137, 138 |
| S52 | Boss lobisi | menü | boss seçimi | katman, boss listesi, önerilen güç, ganimet, takip, kalan hak | canlı, ölü | 143, 144, 196–206 |
| S53 | Boss savaşı ve sonuç | lobi | ganimet | hedef HP, yeniden doğma, ganimet, ganimet günlüğü | zafer, yenilgi | 145–150 |
| S54 | Kaynak zindanları | zindan | EXP/pet malzemesi, gümüş | zorluk sekmeleri, 2/2 hak | açık, kilitli | 191, 192 |
| S55 | Takım zindanları | zindan | ortak | kaptan, oda | — | 193–195 (sunucu) |
| S56 | Dönüş ve şekiller | rol | sınıf dönüşü, şekil | yeni avatar, kanat/büyü/Kutsal Asker/savaşçı özü | aktif değil | 207, 209–212 |
| S57 | Takım savaş alanı | etkinlik | PvP | kayıt saati, kamp | — | 217–219 (sunucu) |

## Akışlar

```
F01 Ana görev döngüsü
    S05 görev izleyiciye dokun → otomatik rota → S06 NPC → (savaş / topla) → S06 ödül → S07 → sonraki görev
    mutlu yol dokunuşu: görev başına 0-1 (KFS otomatik devam sayacı); KM görev başına 1 (#trackBtn)
    kenar: seviye kapısı, ölüm, çanta dolu, görev ortasında kapanış, cihaz saati geri
F02 Seviye kapısını geçme
    S33 "Sv X gerekli" → S40 günlük → S41 ödül görevi / S47 Deneme Alanı / S52 boss / S49 çevrim dışı → XP → kapı açılır
    kenar: XP hakkı bitti, güç yetersiz, günlük seviye sınırı
F03 Günlük ödül görevi (20 tur)
    S40 → S41 kabul → kısa görev (avla / topla / konuş) → teslim → tur+1 … 20/20; Akın bileti ile hızlı bitir
    kenar: gün değişimi 00.00, tur ortasında kapanış, Akın bileti yok
F04 Deneme Alanı (XP zindanı)
    S40 → S47 giriş kartı (hak) → 3-2-1 → dalgalar (180 sn / 10 dalga) → EXP → çıkış
    kenar: ölüm (XP yok), süre doldu, hak yok → bilet
F05 Ekipman güçlendirme
    S08 → S20 yükselt (tek / 10) → güç ↑ ; S33 yan hedef "2 ekipmanı +10" tamam
F06 Füzyon / elmas / kader
    S51 hedef seç → giriş yuvaları → füzyon ; S32 taş işle ; S31 yuva / erit / füzyon
F07 Kule
    S30 kat seç → 3 sn → zafer → ödül → otomatik sonraki kat → kader yuvası açılır
F08 Boss
    S52 katman → boss seç (önerilen güç, ganimet, kalan hak) → S53 savaş → ganimet / yenilgi → yeniden doğma
F09 Sistem açılışı
    ana görev SvX → S35 ön gösterim → kazanım penceresi (Onayla) → ilgili menü (S17 / S28 / kanat / kutsal silah)
F10 Günlük döngü
    00.00 sıfırlama → S40 ızgara → etkinlik puanı eşikleri → S22 giriş takvimi → S26 seviye ödülü
F11 Çevrim dışı farm
    oyun kapalı → süre birikir (≤20 sa) → dönüşte EXP ; Farm Kartı / EXP iksiri hızlandırır
F12 Ölüm
    S53 / dünya yenilgisi → yeniden doğma (sayaç veya köy) → göreve dönüş
```

## Bileşenler

| bileşen | varyantlar | durumlar | kullanıldığı yer |
| --- | --- | --- | --- |
| HUD üst şerit | erken, ileri | açılan ikon, kilitli | S05 |
| Görev izleyici | ana, yan, zindan hedefi | aktif, kilitli (SvX), tamam | S05, S33 |
| Beceri halkası + otomatik savaş anahtarı | — | bekleme, kilitli | S05, S47, S53 |
| NPC diyalog kartı | konuşma, teslim | oto devam sayacı | S06 |
| Ödül satırı (ikon + sayı) | XP, gümüş, eşya | — | S06, S33, S41, S53 |
| Ödül / kazanım penceresi | Ödül Topla, Onayla(n) | sayaç | S06, S30, S35 |
| Sekmeli iç menü | başlık, ×, geri, alt sekmeler | seçili | tüm iç ekranlar |
| Eşya ızgarası | çanta, depo, kader çantası | dolu, boş, kilitli | S08, S09, S31 |
| Eşya ayrıntı kartı | ekipman, malzeme | kuşanılabilir, seviye yetersiz | S12, S23 |
| Mevcut/sonraki karşılaştırma bloğu | stat, seviye | yeterli, yetersiz | S14, S17, S20, S31 |
| Maliyet + eylem düğmesi | tek, ×10, füzyon | yetersiz kaynak | S20, S51 |
| Hak sayacı | 2/2, 3/3, 0/20 | dolu, bitti, 00.00 sayacı | S40, S41, S47, S52, S54 |
| Zorluk sekmeleri | Kolay/Normal/Zor/Seçkin | kilitli (Sv) | S47, S54 |
| Savaş HUD | süre, hedef portre/HP, çıkış, EXP/dk | — | S19, S30, S47, S53 |
| Geri sayım 3-2-1 | — | — | S30, S47 |
| Önizleme modalı | büyük model, şart metni | kilitli | S35, S56 |
| Takvim tablosu | gün × saat | boş hücre | S22, S36 |
| Mağaza kartı | fiyat, limit, −/+ | tükendi | S23 |
| Bildirim (toast) | ödül, uyarı | — | tümü |

## Çıkarılan veri modeli

```
Karakter     id, sınıf, cinsiyet, seviye, xp, güç, karakterGünü
             kanıt: S03, S13, kullanıcı XP tarifi   güven: yüksek
Görev        id, tür (ana | yan | ödül | etkinlik), hedef {tip: avla|topla|konuş|yükselt, sayı},
             ödüller [], kapı {sv, güç}, açtığı sistem
             kanıt: S06, S33, S41, F01   güven: yüksek
GörevGünlüğü görevId, durum, sayaç, makbuz (tek ödül)   kanıt: S33   güven: orta
ÖdülGörevi   gün, tur (0..20), aktifGörev, akınBileti   kanıt: S40, S41   güven: yüksek
GünlükHak    içerikId, gün, kullanılan, en çok, bilet, sıfırlama 00.00   kanıt: S40, S47, S52, S54   güven: yüksek
EtkinlikPuanı gün, puan, alınanEşikler [20,50,90,130,180]   kanıt: S40   güven: yüksek
SeviyeSınırı doğumGünü, günlükSınır, biriken XP   kanıt: kullanıcı tarifi   güven: orta (değerler kullanıcıdan)
Eşya         id, yuva, kademe/aşama, kalite rengi, yıldız, +seviye, elmas [], statlar, üstün statlar (3 rastgele)
             kanıt: S12, S20, S32, S51   güven: yüksek
Kader        yuva, kalite, stat türü, seviye   kanıt: S31   güven: yüksek
Yoldaş       tür (pet | binek), seviye, yıldız, beceriler, aşama   kanıt: S17, S28   güven: yüksek
Şekil        tür (kanat | büyü | Kutsal Asker | savaşçı özü), aktif, döngü   kanıt: S56   güven: orta
Boss         id, katman, seviye, önerilen güç, yenidenDoğmaAnı, ganimet tablosu, günlük hak   kanıt: S52, S53   güven: yüksek
Kule         kat, ilkTemizlik [], kader yuvası açılışları   kanıt: S30   güven: yüksek
ParaBirimi   gümüş, altın, bağlı altın, onur, etkinlik jetonları   kanıt: S23   güven: yüksek
MağazaÜrünü  eşya, fiyat, para birimi, limit, dönem (gün | hafta | kalıcı), seviye şartı   kanıt: S23   güven: yüksek
Posta        ekler, süre, alındı   kanıt: S10   güven: yüksek
GirişTakvimi tür (7 gün | aylık | toplam), alınan günler   kanıt: S22   güven: yüksek
Başarı       kategori, puan, eşikler   kanıt: S25   güven: orta
```

**İlişkiler:**
- Karakter 1-n: Eşya, Yoldaş, Kader, GünlükHak, GörevGünlüğü.
- Görev 1-n: Ödül.
- Boss n-n: Ganimet.

## Özellik matrisi

Ayrıntı `features.csv` dosyasında: 130 satır.

| öncelik | satır |
| --- | --- |
| must | 25 |
| should | 37 |
| could | 59 |
| skip | 9 |

Ayrıca 5 satır yalnız Kırık Mühür'e ait (original = no); bunlar puana girmez.

`clone` sütunundaki her değer V25 kodu ya da tarayıcı taramasıyla kanıtlıdır:
- **"Mekanik hazırlanıyor"** ya da **"Geliştirilecek"** gösteren menü kartı `no` sayıldı.
- **V26 taslak yama** test edilmediği için `no` sayıldı.

## Kapsam dışı (kopyalanamaz ya da kopyalanmamalı)

- **Referansın kendisi:** adları, karakterleri, çizimleri, müziği, haritaları ve arayüz görünümü.
- **Ücretli sistemler:** yükleme paketleri, VIP, şans çekilişi/hazine avı, indirimli gizemli market (kullanıcı kuralı; ödeme altyapısı T06 yok).
- **Gerçek oyuncu ağı:** sunucu seçimi, sunucular arası, ilişki/evlilik/çiçek, casusluk.
- **Sunucu gerektirenler** (lonca, takım, sohbet, PvP, sıralama, ortak dünya bossu, pazar): matriste `no` olarak duruyor. Gerçek sunucu (T05) gelmeden yapılmaz ve tamamlandı denmez.

## Boyut

Ekranlar 57, akışlar 12, varlıklar 18.

Zor kısımlar:
- 20 turluk görev üreticisi;
- hikâyenin Sv36'dan Sv70+'ya uzatılması (yeni bölümler, özgün yazı);
- günlük seviye sınırının kayıt göçüyle birlikte çalışması;
- sunucu gerektiren sosyal katman.

**Boyut:**
- KFS'nin tamamı: XL (yeniden kapsamlanmalı).
- Tek oyunculu çekirdek: L.

**Sonraki adım:** `/replica-diff` (sonuç `parity.md`), ardından eksikler için `/replica-architect` ve `/replica-build`.
