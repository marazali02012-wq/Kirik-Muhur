# Kırık Mühür — Kullanıcı onayı bekleyen kararlar

Tarih: 06.12.2026.

Bu maddeler oyun dengesini, ekonomiyi ya da oyuncunun gördüğü metni değiştirir. Bu yüzden onaysız uygulanmadı.

Her madde için şunlar kayıtlıdır:
- kanıt;
- öneri;
- etkisi.

Onay gelene kadar mevcut davranış korunur.

| # | Karar | Kanıt | Öneri / seçenekler | Etki |
|---|---|---|---|---|
| O1 | XP Arenası zorluğu | [11.1-XP-Denge-Olcumu-V24](../qa/11.1-XP-Denge-Olcumu-V24/RAPOR.md): Arena ekipmanla 0,6–9,9 sn'de, çıplak kahramanla bile her zorlukta kazanılıyor. | A: yalnız Arena düşman canı ×4–6. B / C: raporda. | Arena XP hızı |
| O2 | Günlük XP hızı | Aynı ölçüm: günde yaklaşık 3,0–5,3 seviye. | Raporda. | İlerleme temposu |
| O3 | V16 XP giriş iadesi politikası | [FBX15-P0-XP-Giris-Iadesi](../qa/FBX15-P0-XP-Giris-Iadesi/) | Savaş başlamadan kapanınca hak iadesi. Sınırsız iade açılmaz. | Hak güvenliği |
| O4 | V25 devam noktası yazma aralığı | [P0-XP-Mucadele-Devam](../qa/P0-XP-Mucadele-Devam/RAPOR.md): ani çökmede en fazla 2 sn geri dönülür. | 2 sn kalsın ya da 1 sn olsun (ölçüm p95 0,4 ms). | Kayıt sıklığı |
| O5 | Devamın diğer zindanlara yayılması | V25 yalnız XP Arenası / XP Zindanı. | Boss / kule / kaynak zindanı için aynı model. | Kapsam |
| O6 | Gelişim avı bölgesi | [P0-Q01-Dogal-Zincir](../qa/P0-Q01-Dogal-Zincir/RAPOR.md): görev 13 kapısında (Sv 9–11) "Gelişim avı" hep Ruh Ormanı'nda. Oradaki Gölge yaratıkları Sv 13; 7 doğal koşuda (4 genişlik, 3 sınıf) toplam 10 ölüm oldu: 6'sı Kül Geçidi'nde beklerken, 4'ü Ruh Ormanı avında; hepsi görev 13 kapısında. | Avı kahraman seviyesine uygun düşman/bölgeye yönlendirmek ya da bekleme süresinde ormanın Sv 13 grubuna saldırmamak. | Denge, ölüm sıklığı |
| O7 | Hikâye kapısında tehlikeli bölgede bekleme | Görev 13 kilitliyken kahraman Kül Geçidi'nde (Sv 15 düşmanlar) bekliyor ve saldırıya uğrayıp ölüyor. | Kilit açılana kadar güvenli noktaya dönüş. | Denge / akış |
| O8 | Açılış ekranı sürüm etiketi | Alt satırda "Yerel kayıt · 3.231-P0.8-FBX10 TEST" yazıyor; çalışan sürüm V25. | Etiketin güncellenmesi ya da kaldırılması. | Oyuncuya görünen metin |
| O9 | "Test aşaması" / "Savaş beklemede" metinleri | Önceki turlardan. | Metin düzeltmesi. | Oyuncuya görünen metin |
| O10 | P1 değerleri (günlük aktivite, kilometre taşları, Farm Kartı / EXP iksiri) | [KOMUT](KOMUT_EKSIK_SISTEMLER_05122026.md) P1 | Değer tablosu onayı. | Ekonomi |
| O11 | 6'lı set bileşimi | KOMUT P2 | Onay gerekli (komutta belirtilmiş). | Ekipman |
| O12 | V26 test adayının ana `index.html`'e alınması | [V26 raporu](../qa/V26-XP-Gunluk-Sinir/RAPOR.md), [paket](../releases/P0-V26-XP-Gunluk-Sinir/BIRLESTIRME.md): 4 genişlikte 34/34, V25 regresyonu | Onay ya da düzeltme isteği. | Tüm oyuncular |
| O13 | Sunucu hasar tavanı (`combat_ceiling`, TASLAK) | [A0 raporu](../qa/A0-Cevrimici-Temel/RAPOR.md): `gear_mult 3`, `dmg_per_s_mult 4`, `crit 1.5`, `min_wave_ms 1500`, `tol_ms 1500` | Gerçek ekipman tablosuyla ölçüp kalibre etmek (X18). | Hile yakalama ↔ haksız red |
| O14 | Kayıt aktarımı politikası (`import`, TASLAK) | A0 raporu, N07 | Doğrulanamayan altın kırpılır; görevler ödülsüz tamamlandı sayılır; tek sefer. Seçenekler: kırpma sınırı, eşya aktarımı. | Eski oyuncunun ilerlemesi |
| O15 | Supabase bulut test projesi | A0 raporu "Engeller" | Ücretsiz katmanda ayrı `kirik-muhur-test` projesi + yalnız o projeye anahtar (ortam ayarına; depoya değil). | A0 kapanışı |
| O16 | GitHub / Supabase / Context7 MCP kimlik doğrulaması | [ARAC_DURUMU](ARAC_DURUMU_06122026.md) | OAuth ya da belirteç, ortam ayarlarına. | Araçlar |
| O17 | B2 Gelişim Boss girişi: ayrı altın ücreti olsun mu, VIP ücret muafiyeti olsun mu? | [Boss komutu 01 §3](KOMUT_BOSS_ZINDANI_06122026/01_BOSS_KESIN_SARTNAME.md) "Açık karar" | Ücretli ve ücretsiz varyant simülasyonla karşılaştırılacak; test adayında açık config. | B2 ekonomisi |
| O18 | B2 oturum süresi (süresiz / 20–40 dk) | Aynı | Ölçüm sonrası öneri; onaysız zorunlu süre eklenmez. | B2 ekonomisi |
| O19 | Bölge 3–7 seviye aralıkları ve VIP8+ B2 hakları | Boss komutu 01 §1, §3 | Taslak; VIP üst sınırı belirlenmeden açılmaz. | VIP kuralları |
| O20 | Boss süreleri (Sv50 10 dk ve Sv100 30 dk dışındakiler), giriş altını, drop/yıldız oranları | Boss komutu 01 §5, 02 §A–B | Simülasyon raporuyla öneri. | Ekonomi |
| O21 | Kişisel boss eksik kuponu altınla karşılama | Boss komutu 01 §4 | Ayrı config olarak test; onay gerekli. | B3 ekonomisi |
| O22 | V26 günlük seviye sınırının 180–210 gün hedefine göre yeniden ayarlanması | Boss komutu 02 §C: V26 sınırı Sv500'e 49. günde izin veriyor | Simülasyon + ALT3 eğri önerisi; mevcut kayıt seviyesi düşürülmez. | İlerleme temposu |
| O23 | Yıldız renkleri ve yıldızın hangi nadirliklere açılacağı | [K04 envanter](../qa/BOSS-K04-Envanter/RAPOR.md) §4: mevcut 1 Altın / 2–3 Kızıl / 4 Pembe / 5 Prizmatik, yalnız nadirlik 5; kullanıcı kuralı 1★ beyaz / 2★ turuncu / 3★ kırmızı / 4★ yeşil / 5★ çok renkli | Kullanıcının renk kuralına geçiş, mevcut eşyaların yıldızı korunarak. Füzyon kuralı değişmez. | Eşya görünümü |
| O24 | KM-B035 "Orman Gölgesi" modeli | K04: bu adla varlık yok, `shade` (Gölge) var | `shade` boss varyantı ya da yeni varlık işi | Görsel |
| O25 | B1 bölge ücretleri 0/550/700/800/900/950/950 altın (eski taslak 0/500/1250/3000/6000/10000/20000) | [E04–E06 raporu](../qa/BOSS-E04-E06-Ekonomi/RAPOR.md): DUZENLI P50 günlük net altının %5'i; P25 oyuncu 3 girişi gelirinin %20–31'iyle öder | Sunucu 0004 ve V27 bu değerlerle (TASLAK) | B1 ekonomisi |
| O26 | XP eğrisi: XP Zindanı koşu tavanı (`floor(Lt·95·0.8)·zXP`) + ALT1 ihtiyaç (a=1.656, k=0.772) + %15 önde günlük tavan; eşdeğer seviye grandfather | Aynı rapor §E05/E06: DUZENLI P50 Sv500 191. gün, 200 sonrası oran monoton | Oyuna uygulanmadı; onaydan sonra V28 yaması + sunucu aynası | İlerleme temposu (O22'nin cevabı) |
| O27 | Sınav Mührü altın fiyatı Sv×40/Sv×80 yüksek Sv'de geliri aşıyor (YOGUN 401–500 net eksi) | Aynı rapor bulgu 5 | Bant tavanı önerisi | Altın ekonomisi |
| O28 | V27 test adayının ana `index.html`'e alınması | [V27 raporu](../qa/V27-Boss-Zindanlari/RAPOR.md), [paket](../releases/P0-V27-Boss-Zindanlari/BIRLESTIRME.md): 4 genişlik 44/44, regresyon | Kişisel boss hakkı 3→2, bilet 6→4 oyuncuya görünür değişiklik | Sürüm |
| O29 | E08 içerik planı: bölge/harita/boss adları, günlük 20 tur ödülleri, Peri hedef süresi | [E08 planı](../qa/BOSS-E08-Icerik/PLAN.md) | Plan; uygulama onaydan sonra | İçerik |
| O30 | V29 test adayı (tavansız XP, zindan öldürme başı K_z, V29 eğrisi) ana `index.html`'e alınsın mı? O22/O26/O27 V28 önerileri bu komutla **iptal** | [V29 raporu](../qa/V29-XP-Siralama/RAPOR.md), [paket](../releases/P0-V29-XP-Siralama/BIRLESTIRME.md): 4 genişlik 25/25, RED 5/5, regresyon | Onay ya da düzeltme isteği | Tüm oyuncular |
| O31 | Seviye sıralaması ödül miktarları (açılış ilk 3: unvan/binek/kanat/pet/sandık; haftalık: unvan + sandık) | [SIRALAMA.md](../qa/V29-XP-Siralama/SIRALAMA.md) §5 | Ekonomi simülasyonu sonrası; şimdilik TASLAK kodlar | Ekonomi |
| O32 | ALT3: 24 saat oynayan profil (Sv500 32 gün) sıralamayı ele geçirir. Önerilen: av XP'si sunucuda doğrulansın (B); haftalıkta azalan getiri (C) | SIRALAMA.md §8 | Ödüllü sıralama canlıya açılmadan karar | Adalet |
| O33 | Sıralama ekranının oyuna eklenmesi | SIRALAMA.md | 3A–3E aşama kabulünden sonra | Arayüz |
| O34 | V29b: B2 zar başarısı ruh tozu yerine türlü malzeme (taş/kanat özü/evrim özü/mücevher) | [V29b raporu](../qa/V29b-B2-Malzeme/RAPOR.md), [paket](../releases/P0-V29b-B2-Malzeme/BIRLESTIRME.md): 4 genişlik 19/19, boss 44/44, XP 25/25 | Onay; malzeme değeri ekonomi simülasyonu açık | B2 ekonomisi |
| O35 | V29c/V29d: Kung Fu Saga arayüz dili. Bütün iç menüler parşömen, boss menüsünde bölge renkleri; yalnız CSS | [GORSEL_ICERIK.md](../qa/V29-Gorsel-Icerik/GORSEL_ICERIK.md) §3–3b, [V29d paketi](../releases/P0-V29d-KFS-Tum-Arayuz/BIRLESTIRME.md): 34 ekran × 4 genişlik kontrast 0; B2 19/19 ×4, XP 25/25, boss 44/44; HUD 0 piksel fark | Onay ya da renk/ölçü düzeltmesi | Arayüz |
| O36 | Demirci altın formülü ve günlük/seviye ödüllerinin Sv bandıyla ölçeklenmesi — **V30'da yeniden yazıldı** | [EKONOMI_V30 §6](../qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md): av altını sayılınca altın açığı yok; önceki "1204 gün / yalnız B1" iddiası yanlıştı (DENETIM_222 §5 düzeltmesi). Asıl dengesizlik ruh tozu fazlası (S0 1s 730. gün ≈957 bin) | Altın formülü değişmesin; toz için kalıcı tüketim (O41-b V30a eğrisi) | Altın/toz ekonomisi |
| O37 | S57 hazine avı / anahtar / puan takası (şans mekaniği) açılsın mı? | DENETIM_222 S57, Y09: ref 121/179/184/213–215 | Şans oranı açık yazılır, ücretsiz kaynak; ödeme yok (T06) | Kapsam |
| O38 | S61 sosyal kapsamı: arkadaş/hediye var, ilişki/evlilik/casus dahil mi? | DENETIM_222 S61: ref 054/110–112/159/162/164/180 | Sunucu (A6) ve kişisel veri kuralları sonrası | Kapsam |
| O39 | Ganimet modeli B (tamir edilemeyen Kadim → parça, N parça → hedef yuva Kadim) + kişisel garanti (P B3 girişi Kadim'siz → en yüksek yasal −1) | [EKONOMI_V30 §2–3](../qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md), 10 000 oyuncu × 730 gün: N=3/5 ve P=120/200 tam 5★'ı ≤4 gün değiştiriyor; P=120 ilk 4★'ı 232→210 gün öne çekiyor (1s). Belirleyici kol kule yıldız kuralı (O41-a). Sunucu: 0007 (kapalı varsayılan), testler P01–P05 | **N=5, P=120**, yalnız O41-a (kule −2) ile birlikte; tek başına kule −1 ile anlamsız | Ganimet/ekonomi |
| O40 | (a) Etiket "R"+kademe → "K"+kademe; R1–R10 görsel çizim ailesi = ⌈K·10/24⌉ · (b) canlı katalog boss-v1 → boss-v2 (22 yeni aile Sv160–500 + 3 Peri) · (c) boss → set parçası bağı · (d) parça/Peri ekipmanı ekseni (tam 5★ sonrası) | [EKONOMI_V30 §4, §7, §8](../qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md); G01 12×10 çizim; 0008 + K01/K02; KFS sürüm notu: boss→12 parça set (ARASTIRMA_V30) | (a) önerilir, kayıt değişmez; (b) sunucu hazır, geçiş onayla; (c)/(d) ILERI | Ekipman/arayüz metni |
| O41 | (a) Kule günlük ekipman yıldızı: yasal en yüksek −1 → **−2** · (b) yoldaş/kanat V30a: açık tavan ⌊Sv/5⌋≤100, 9 evrim kapısı (3·evre öz), 10+ azalan etki ve artan altın/toz · (c) düzensiz oyuncu: kademe değişiminde yedek taşıma | [EKONOMI_V30 §3, §5](../qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md): −1 ile 1s tam 5★ gün 285 ve sonra 445 gün gelişmesiz; −2 ile gün 522 / 211 gün; −3 ile 730 günde tam 5★ yok. V30a TEST paketi `releases/P0-V30a-Yoldas-Gelisim`, test 10/10 + regresyon 88/88 | (a) −2; (b) V30a ana oyuna aday; (c) test adayı olarak denenir | Uzun oyun temposu |

Bekleyen dış koşullar:
- **Fiziksel Android:** BEKLİYOR. Cihaz erişimi yok; emülasyon sonucu fiziksel test sayılmaz.
- **Gerçek sunucu / iki cihaz senkronu:** Yerel Supabase yığınında test edildi (iki istemci, tek yazıcı oturum). Bulut projesi ve iki fiziksel cihaz olmadan tamamlandı denmez.
- **KFS 222 ekranın görüntüleri:** 47'si depoda (`f7f6033`). Kalan 175'in ZIP'leri (`KFS_Referans_01–10.zip`, `kunfu referans.zip`) ne GitHub'da ne Drive'da var; yalnız yazılı kayıtları var. Yüklenirse aynı araçlarla ikinci görsel tur yapılır.
- **Drive yedeği (V26, V27, V29):** Yapılmadı. 53 MB'lık paket Drive bağlantı aracına içerik olarak geçirilemiyor. Paket GitHub dalında.
