# Parity raporu: Kırık Mühür V25 ↔ Kung Fu Saga (sistem ve akış)

- **Tarih:** 2026-12-06.
- **Araç:** Replica v1.0 `/replica-diff`; `parity.py` bu dosyanın altındaki otomatik bölümü üretti.
- **Girdi:** `replica/features.csv` (130 satır, kaynaklar `recon.md` içinde).

**Parity'nin anlamı:** Aynı işi yapmak, aynı görünmek değil. Puan oyuncunun yapabildiği işleri sayar. Referansın görünümü, adları ve içeriği hedef değildir.

## Özet

| ölçü | değer |
| --- | --- |
| Özellik puanı | **61,1 / 100** (116 satır sayıldı) |
| Zorunlu (must) | **21 / 25** |
| Yerleşim puanı | ölçülmedi (aşağıya bakın) |
| Karar | **Yayına hazır değil:** 4 zorunlu özellik eksik |

Eksik 4 zorunlu özelliğin hepsi görev/XP döngüsünde:
1. **Günlük seviye sınırı:** V26 taslak, test edilmedi.
2. **Günlük ödül görevi (20 tur):** yok.
3. **Hikâye uzunluğu:** 46 görev, yaklaşık Sv36'da bitiyor; referansta ana görev Sv70+ açılışlara gidiyor.
4. **Günlük içerik ızgarası:** kısmi.

Kullanıcının "görevler neden az" sorusunun ölçülmüş karşılığı budur.

## Yerleşim (layout) farkı: çalıştırılmadı

- **Nedenler:**
  1. Referans ekranları depoda değil; kullanıcı arşivinde duruyor.
  2. Aynı durum ve aynı görüntü boyutunda çift ekran yok.
  3. Proje kuralına göre referansın görünümüne yaklaşmak hedef değildir (`CLAUDE.md`).
- **`imgdiff.py` ne zaman kullanılacak:** Yalnız kendi önce/sonra karşılaştırmamızda (`--mode pixel`).
- **Uyarı:** Elle yapılan görsel denetim, otomatik fark ölçümü sayılmaz.

## Davranış farkları (akış bazında)

| akış | referans | Kırık Mühür V25 | karar |
| --- | --- | --- | --- |
| F01 ana görev | NPC ve ödül sonrası otomatik devam sayacı; görev başına 0–1 dokunuş | Görev başına 1 dokunuş (`#trackBtn`); Q01 doğal zincir 0–20 geçti | **Düzelt (could):** "tam otomatik" kuralına uygun, isteğe bağlı otomatik devam |
| F02 seviye kapısı | Oyuncu günlük içeriğe yönlenir: ödül görevi, Deneme Alanı | "Gelişim şartları" ve orman avı. Görev 13 kapısında 7 koşuda 10 ölüm (O6/O7) | **Düzelt:** ödül görevi kapı doldurucu olur; O6/O7 onayı bekliyor |
| Hikâye sonrası | Ana görev sürer (Sv70 kutsal silah, Sv77 dönüş görevi) | Görev 46'da bitiyor: "yeni bölümler bekleniyor" + günde 3 sefer | **Düzelt (must):** yeni bölümler ve ödül görevi |
| F04 XP zindanı | 180 sn, en çok 10 dalga, EXP/dk | 150 sn, 3 dalga, sabit ödül | **Düzelt:** V26 taslağı; sürekli dalga, öldürme başına XP |
| F10 günlük | İçerik kartları ızgarası, seviye kilidi, etkinlik puanı 20…180, ödül görevi 0/20 | 3 günlük görev, av emirleri, sefer; puan eşikleri 40/80/100 | **Düzelt (must):** ızgara |
| F03 Akın | Ödül görevi Akın biletiyle hızlı biter | Akın yalnız Hazine Mahzeni'nde (V23) | **Düzelt (should)** |
| Ziyaretler arası hafıza | Sunucu hesabı | Yerel kayıt + IndexedDB kopyası; XP savaşı kaldığın yerden devam (V25) | **Koru:** çevrim dışında referanstan iyi |
| F12 ölüm | Boss haritasında yeniden doğma sayacı | Köyde yeniden doğ düğmesi (4×6/6) | **Koru** |

## İlk 5 iş (yapım sırası)

1. **V26'yı bitir:** Günlük seviye sınırı, sürekli dalgalı XP Zindanı ve altınla bilet. Gerçek akış testi, RED, regresyon, yedek. Bir zorunlu ve iki "should" kapanır.
2. **Ödül Görevi (günde 20 tur):**
   - Mevcut bölge ve NPC'lerle kısa gerçek görevler: avla, topla, konuş.
   - XP merkezi ödül yolundan geçer ve günlük seviye sınırına tabidir.
   - Tek makbuz, 00.00 sıfırlama, kaldığın turdan devam.
   - Bir zorunlu kapanır.
3. **Günlük içerik ızgarası:**
   - Kartlar: Ödül Görevi 0/20, XP Zindanı, XP Arena, Kişisel boss, Hazine Mahzeni, Kule, Çevrim dışı eğitim.
   - Her kartta seviye kilidi ve hak; etkinlik puanı eşikleri.
   - Var olan haklar okunur, yeni sahte hak yazılmaz.
4. **Hikâye uzatma planı (47+, Sv36 → Sv70):**
   - Önce `/replica-architect` ile bölüm, kapı ve sistem açılış planı yazılır, sonra özgün metinle yapılır.
   - Bölüm ve bölge adları Kırık Mühür'ün kendi dünyasından olur.
5. **EXP iksiri ve günlük sınırlı dükkan:** Yalnız oyun içi kaynakla; ücretli altın yok. Değerler onay ister (O10).

**Notlar:**
- Sunucu gerektiren satırlar (lonca, PvP, sıralama, takım) gerçek sunucu (T05) olmadan yapılmaz. Bu yüzden "Çevrim içi" alanı 0 kalır.
- Fiziksel Android testi: BEKLİYOR.

---

## Otomatik çıktı (`parity.py --markdown`)

## Parity: 61.1 / 100

features 61.1  (116 counted, must-haves 21 of 25 done)

Not shippable yet: 4 must-have features are not done.

## By area, weakest first
- Çevrim içi                     0.0  (9 features)
- Ekonomi                       40.0  (6 features)
- Günlük                        47.6  (13 features)
- Gelişim                       47.8  (11 features)
- Zindan                        52.8  (11 features)
- Yoldaş                        53.8  (10 features)
- Karakter                      57.9  (12 features)
- Görev                         67.3  (12 features)
- Ekipman                       82.4  (18 features)
- Beceri                        83.3  (4 features)
- Kader                         85.7  (4 features)
- Dünya                         89.3  (6 features)

## Missing, in build order
- [must] Gelişim: Günlük karakter seviye sınırı; sınırda XP birikir, ertesi gün açılır, no  (KFS kullanıcı tarifi (06.12.2026 onay) | KM V26 taslak yama (0caa771), test edilmedi)
- [must] Görev: Günlük ödül görevi NPC'si: günde 20 tur, XP + gümüş, no  (KFS 097 'Ödül Görevi 0/20',098 | KM yok; hikâye sonrası XP kaynağı eksik (kullanıcı: 'görevler neden az'))
- [must] Görev: Hikâye uzunluğu ileri seviyelere kadar (KFS Sv70+ ana görev açılışları), partial  (KFS 079 Sv70,207 Sv77 görev | KM hikâye 46 görevde ~Sv36'da bitiyor: 'yeni bölümler bekleniyor')
- [must] Günlük: Günlük görev ızgarası: içerik kartları, hak, seviye kilidi, partial  (KFS 097 | KM 3 günlük görev + günlük av emirleri + sefer; KFS'deki içerik ızgarası yok)
- [should] Ekonomi: Günlük sınırlı mağaza (stok, 00.00 yenileme), no  (KFS 033 | KM Dükkan 'Geliştirilecek')
- [should] Gelişim: EXP iksiri (1,5x / 2x, süreli), no  (KFS 126,158 | KM yok)
- [should] Gelişim: XP zindanı biletini altınla satın alma (günde 2), no  (KFS mağaza (bağlı altın) | KM V26 taslak (Sv*40 / Sv*80 altın))
- [should] Gelişim: XP zindanında öldürme başına XP, süre boyunca dalga, no  (KFS 129 EXP/dk | KM V25 3 dalga + sabit ödül; V26 taslakta sürekli dalga)
- [should] Görev: Ödül görevini hızlı bitirme (Akın) ve Akın bileti, no  (KFS 099,163 | KM Akın yalnız Hazine Mahzeni için (V23))
- [should] Günlük: Başarılar: kategori puanı, eşik ödülleri, no  (KFS 041,120 | KM yok)
- [should] Karakter: 1. dönüş / ikinci sınıf (görevle, yeni avatar ve beceri), no  (KFS 207 Sv77 | KM 'İkinci sınıf ve terfi' planlı, mekanik yok)
- [should] Beceri: Pasif beceri kitapları (Çigong benzeri), partial  (KFS 077 | KM Tarikat yazmaları (2 kitap))
- [should] Ekipman: İlahi / kutsal silah (aşama ve beceri), partial  (KFS 079 Sv70,001 | KM İLAHİ MÜHÜR kademe 1, hikâye 28/28)
- [should] Ekonomi: Para birimleri: gümüş, bağlı altın, onur, etkinlik jetonları, partial  (KFS 033-038 | KM altın + ruh tozu + malzemeler)
- [should] Ekonomi: Posta: ek ödül, al, saklama süresi, partial  (KFS 010 | KM yalnız çanta dolunca ödül postası)
- [should] Günlük: Etkinlik puanı ve eşik ödülleri, partial  (KFS 097 20/50/90/130/180 | KM günlük 40/80/100, haftalık 700)
- [should] Zindan: Boss lobisi: önerilen güç, olası ganimet önizlemesi, partial  (KFS 144,199 | KM 'Önerilen güç' var; ganimet önizlemesi sınırlı)
- [should] Zindan: Dünya/elit boss (yerel): yeniden doğma süresi, günlük hak, partial  (KFS 143-146,196-206 | KM Kül Lordu (elit), Kadim Kolos (yerel dünya); katmanlı çoklu liste yok)
- [should] Zindan: Hikâye zindanı (süre, hedef, çıkış), partial  (KFS 029,101 | KM hikâye bossları görev zincirinde; ayrı menü 'Mekanik hazırlanıyor')
- [should] Zindan: Kaynak zindanları: zorluk sekmeleri, 2/2 hak, partial  (KFS 191,192 | KM HAZİNE MAHZENİ 2/2 (altın + malzeme); EXP/pet kaynak zindanı yok)
- [could] Dünya: Duyuru ekranı, no  (KFS 001 | KM yok)
- [could] Ekipman: Canavar donanımı, no  (KFS 001,189 | KM yok)
- [could] Ekipman: Füzyonda başarı oranı gösterimi, no  (KFS 135,138 | KM başarı oranı yok)
- [could] Ekipman: Gizli silah, no  (KFS App Store 2023 notu | KM 'Mekanik hazırlanıyor' yer tutucusu)
- [could] Ekipman: İç zırh (aşamalı ayrı donanım katmanı), no  (KFS 001,166-170 | KM yok)
- [could] Ekonomi: Altın / bağlı altın mağazası (oyun içi kazanılan altınla), no  (KFS 034,035,156-190 | KM yok; ücretli altın alınmaz)
- [could] Ekonomi: Takas / tarifle üretim, no  (KFS 085 | KM yok)
- [could] Gelişim: Dünya seviyesi bonusu (sunucu ortalamasına göre EXP), no  (KFS 156 | KM yok; yerel eşdeğer ayrı tasarım ister)
- [could] Gelişim: Farm Kartı ile çevrim dışı süreyi uzatma, no  (KFS 156 | KM yok)
- [could] Gelişim: Savaşta EXP/dk göstergesi, no  (KFS 129 | KM yok (V26 HUD'da toplam +XP))
- [could] Görev: Toplama görevi türü: ilerleme çubuğu ve kaynak düğümü, no  (KFS 047 | KM toplama düğümü yok)
- [could] Günlük: Aylık giriş (2/7/14/21/28 gün ödülleri), no  (KFS 042 | KM yok)
- [could] Günlük: Festival / kutlama puanı, no  (KFS 086 | KM yok)
- [could] Günlük: Kaynak kurtarma (kaçırılan günlük), no  (KFS 128 | KM yok)
- [could] Günlük: Kilometre taşları (yükseltme hedefleri), no  (KFS 040 | KM yok (onay O10))
- [could] Günlük: Sınırlı süreli etkinlikler, no  (KFS 081,127 | KM yok)
- [could] Günlük: Toplam giriş etkinliği, no  (KFS 066 | KM yok)
- [could] Kader: Kader çıkarma, no  (KFS 095 | KM yok)
- [could] Karakter: Ad değiştirme, no  (KFS 182 | KM yok)
- [could] Karakter: Dönüşüm sistemi ve seti, no  (KFS 2024 dönüşüm | KM 'Mekanik hazırlanıyor')
- [could] Karakter: Görünüm: silah görünümü, formasyon, çerçeve, balon, no  (KFS 016-019 | KM yok)
- [could] Karakter: Sınıf değiştirme taşı, no  (KFS 172 | KM yok)
- [could] Karakter: Unvanlar (stat ve kaynak), no  (KFS 021 | KM 'Mekanik hazırlanıyor')
- [could] Yoldaş: Binek evrimi, no  (KFS 052 | KM 'Mekanik hazırlanıyor')
- [could] Yoldaş: Kutsal Asker / Dünya Kutsal koleksiyonu, no  (KFS 087,119 | KM yok)
- [could] Yoldaş: Pet evrimi ve ekipmanı, no  (KFS 023 yıldız,106 aşama | KM 'Mekanik hazırlanıyor')
- [could] Yoldaş: İlahi yaratıklar, no  (KFS 173 ruh canavarı şekli | KM 'Mekanik hazırlanıyor')
- [could] Yoldaş: Şekiller: büyü, Kutsal Asker, savaşçı özü, no  (KFS 210-212 | KM yok)
- [could] Zindan: Boss ganimet günlüğü, no  (KFS 150 | KM yok)
- [could] Zindan: Katmanlı uçurum (çok katlı boss zindanı), no  (KFS 2024 Demonic Abyss | KM 'Mekanik hazırlanıyor')
- [could] Zindan: Meydan okuma kitabı / kahraman meydan okuması, no  (KFS 031,076 | KM yok)
- [could] Zindan: İlham paneli (savaşta hasar artışı), no  (KFS 125 | KM yok; referansın ücretli kaynağı alınmaz)
- [could] Çevrim içi: Arkadaşlar, no  (KFS 054 | KM yerel API, canlı yok)
- [could] Çevrim içi: Dünya sohbeti, no  (KFS 005,115 | KM yerel API, canlı yayın yok)
- [could] Çevrim içi: Lonca (üyelik, rol, bağış, lonca bossu, savaşı), no  (KFS 088,089 | KM sunucu sözleşmesi, oynanabilir değil (T05))
- [could] Çevrim içi: Ortak dünya bossu (ortak can, katkı), no  (KFS 145,206 | KM sunucu gerekli)
- [could] Çevrim içi: Pazar ve müzayede, no  (KFS — | KM sunucu sözleşmesi)
- [could] Çevrim içi: PvP turnuva / arena (gerçek rakipler, sıra ödülü), no  (KFS 116,117,139-141,216 | KM sunucu gerekli)
- [could] Çevrim içi: Sıralamalar, no  (KFS 102-113 | KM sunucu gerekli; istemci skoru kabul edilmez)
- [could] Çevrim içi: Takım PvP savaş alanı, no  (KFS 217-219 | KM sunucu gerekli)
- [could] Çevrim içi: Takım ve takım zindanları, no  (KFS 100,193-195 | KM yerel API hazır, canlı yok (T05))
- [could] Beceri: Tarikat bölümleri: DEF eşikleri, ödül, beceri açılışı, partial  (KFS 075 | KM Mühür Disiplinleri 0/8)
- [could] Dünya: Bölge giriş sinematiği, partial  (KFS 027 | KM bölge bandı; sinematik yok)
- [could] Ekipman: Çantayı düzenleme / toplu yutma, partial  (KFS 008 | KM toplu eritme (smelt-batch) var; sıralama doğrulanmadı)
- [could] Ekipman: Üstün özellikler (rastgele 3 ek stat), partial  (KFS 200 | KM üst nitelik (08.1 E04) var; rastgele üretim doğrulanmadı)
- [could] Görev: Bölüm geçiş kartı ve hikâye giriş kartı, partial  (KFS 004,071,142 | KM km201 hikâye bölüm stili; tam ekran kart doğrulanmadı)
- [could] Görev: NPC konuşmasında ikonlu ödül + otomatik devam sayacı, partial  (KFS 006,049,062 | KM NPC teslimi ve ödül var, otomatik devam sayacı yok)
- [could] Günlük: Saatli etkinlik takvimi, partial  (KFS 220-222 | KM Takvim sekmesi var, saatli etkinlik yok (G01 V22))
- [could] Karakter: Sınıf sayısı (KFS 6 sınıf), partial  (KFS 172 | KM 3 sınıf)
- [could] Karakter: Yetenek puanları, partial  (KFS App Store 2023 'seviye puanlı yetenek' | KM Terfiler > Yetenekler sekmesi; derinlik doğrulanmadı)
- [could] Yoldaş: Binekle dünyada dolaşım, partial  (KFS 051,053 | KM 09.1 denetimi; tam sürüş doğrulanmadı)
- [could] Yoldaş: Pet becerileri, partial  (KFS 024 | KM pet var; beceri ayrıntısı doğrulanmadı)
- [could] Zindan: Kule başlangıç geri sayımı, partial  (KFS 056 | KM kat süresi var; 3 sn sayaç doğrulanmadı)

## Left out on purpose (not scored)
- Sunucular arası zindan ve savaş: KFS 001,171 | çoklu sunucu ağı tek oyunculu yerel oyunda kurulamaz
- Sunucu seçimi: KFS 002 | yerel tek kayıt; sahte sunucu listesi eklenmez
- İlişki / evlilik / çiçek / cazibe: KFS 054,110-112,162,164,180 | gerçek oyuncu ilişkisi; sahte oyuncu yok
- Casusluk sistemi: KFS 159 | sunucuya bağlı sosyal sistem
- Ücretli yükleme paketleri ve ilk yükleme: KFS 028,039,083,084 | ücretli sistem kopyalanmaz (kullanıcı kuralı)
- VIP: KFS 060 VIP kilidi,205 V7 | ödeme sistemi (T06) ve kullanıcı onayı olmadan kapalı
- Hazine avı / şans çekilişi / puan takası: KFS 121,213-215 | şans/ücret mekaniği onaysız alınmaz
- Gizemli market (indirimli süreli teklif): KFS 131 | ücret/indirim alınmaz
- Referansın adları, karakterleri, çizimleri, müziği, haritaları ve görünümü: korunan içerik; Kırık Mühür'ün özgün dünyası (Fener Köyü, Kül Geçidi, Ruh Ormanı...) kullanılır

## Yours, not in the original (not scored)
- Hikâye sonrası günlük sefer (3/gün)
- XP Arena (PvE, günde 3)
- Peri dönüşümü Sv500 sonrası
- Ekipman zindanı (Demir Mahzen)
- Ödül merkezi: hazır/alınmış/süresi geçmiş
