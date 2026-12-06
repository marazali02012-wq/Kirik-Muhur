# P0 V25 — XP Zindanı / XP Arenası: aktif savaşta sayfa kapanınca mücadele kaybolmasın

| ID | sürüm | durum | kanıt | dosyalar | önce/sonra | test | Android | SHA/ZIP | commit | risk | sonraki |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0-XP-DEVAM | V25 | DÜZELTİLDİ (Chromium) | RED V24: devam noktası yok, teklif yok · V25 17/17 × 4 genişlik | `patch_resume.py`, `test_resume.py` | V24: kapanış = hak gider, savaş kaybolur · V25: aynı gün kaldığın yerden devam, yeni hak yok, tek ödül | 4×17/17, reg25 tamamı, kesinti matrisi 35/35 | BEKLİYOR (fiziksel cihaz yok) | HTML `9625eaef…`, ZIP `01fe7dee…`, CRC `8bf9a801` | bu commit | aşağıda | P1 sırası |

## Yeniden üretme (RED)
- V24 ve QA dalının stok teşhisi (`kirik-muhur-3-224-superpowers-qa`, `e9a26d7`) aynı sonucu veriyor.
- Gerçek menüden XP Zindanı'na girilip savaş başladıktan sonra sayfa kapanırsa yeniden açılışta aktif mücadele yok. Hak harcanmış, XP verilmemiş.
- `test_resume.py` V24'te: devam noktası yok, teklif yok, `km1105Go` tanımsız ([log](red-v24-360.log)).

## KÖK NEDEN
1. Aktif savaş yalnız bellekte duruyor (`km388Run`, `state.enemies`).
2. Savaş sırasında diske yazılan tek şey giriş öncesi dünya + `entry1104.fought=1` işareti (`km1104Mark`).
3. Açılış (`km1104Boot`) bu işareti görünce yalnız "Zindan yarıda kaldı" diyor; geri dönülecek bir savaş durumu yok.
4. İkinci kusur: XP yenilgisi ve süre dolumu diske yazılmıyordu. Son kayıt hâlâ "savaş sürüyor" işaretiydi. Devam eklenirse "ölünce sekmeyi kapat, eski noktadan devam et" istismarı açılırdı.

## ALT3
| Seçenek | Karar |
|---|---|
| A. QA dalının köprülerini almak (`?qa=` sentetik mod, 40 ms deterministik adım, ayrı IndexedDB yuvası) | Reddedildi: farklı taban (`dcf04728…`), yalnız QA modu, normal oyunda etkisi yok; kendi raporu "oynanabilir devam değildir" diyor. V25 çapalarına uymuyor. |
| B. Savaş başlamışsa da hakkı iade etmek | Reddedildi: sınırsız ücretsiz yeniden deneme (kayıp yakınken kapat → yeni tam savaş). Komut: "sınırsız ücretsiz iade açma". |
| C. Var olan tek kayıt JSON'unun `entry1104` alanına doğrulanmış devam noktası (`live`) eklemek; açılışta aynı gün devam | **Seçildi.** Tek yazıcı, tek kayıt, mevcut iki kopya (localStorage + IndexedDB) altyapısı; yeni hak/bilet harcanmaz; ödül yalnız oyunun kendi `km3132Settle` kaydında. |

## Değişiklik (V24 → V25, `patch_resume.py`, ters yama V24'ü bayt bayt geri verir)
- **Devam noktası:** dalga, kalan süre, zorluk, başlangıç seviyesi, kahraman can/MP/konum, düşman can/konum/ölü.
  - İlk vuruşta, sonra 2 sn'de bir, dalga geçişinde ve sayfa gizlenirken/kapanırken (`pagehide`, `visibilitychange`) yazılır.
  - Kayıt 3,3 KB. Yazma p50 0,2 ms, p95 0,4 ms (masaüstü Chromium, [ölçüm](olcum_maliyet.py)); Android ölçülmedi.
- **Doğrulama (`km1105LiveSan`):**
  - Dalga 1..dalga sayısı; süre 0..içerik süresi; zorluk tablo içinde.
  - Düşman sayısı dalgaya tam eşit; can ≥ 1; en az bir düşman ayakta.
  - Yalnız XP Arenası / XP Zindanı; savaş başlamış (`fought=1`); aynı TSİ günü; saat geri alınmamış.
- **Devam (`km388Start(def, resume)`):**
  - Hak ve bilet yeniden harcanmaz.
  - Düşman statları oyunun kendi `km3132Spawn` tablosundan yeniden kurulur. Kayıttan yalnız can/konum/ölü bilgisi alınır ve can maks. cana kırpılır.
  - Kayıt doğrulanamazsa giriş iptal edilir ve bekleyen devam korunur.
- **Arayüz:**
  - Açılışta "YARIM KALAN MÜCADELE" penceresinde iki seçenek: KALDIĞIN YERDEN DEVAM ET / MÜCADELEYİ BIRAK.
  - XP içerik ekranında da "KALDIĞIN YERDEN DEVAM ET" düğmesi var.
  - Düğmeler 44 px. Bırakınca XP yok, hak harcanmış kalır.
- **Yenilgi / süre dolumu:** XP içeriklerinde anında işaretsiz dünya kaydı yazılır, yani eski noktaya dönülemez. Zafer zaten ödül + işaretsiz dünya tek kayıtta (`km3132Settle`).

## TEST (`test_resume.py`, 320/360/393/412: 17/17)
- **R1 Zindan:**
  - Dalga ≥2'de kapanış; açılışta teklif. Hak aynı (yeni hak yok), XP yok.
  - DEVAM: açılışın yüklediği kayıttaki dalga, süre, kahraman canı ve tüm düşman canları birebir.
  - Zafer: ödül oyunun formülüyle tam bir kez. Yeniden açılış: teklif yok, XP aynı.
- **R2:** devam → yeniden kapanış → yine devam. Aynı koşu, aynı süre; tek hak, tek ödül.
- **R3 Arena BIRAK:** hak harcanmış, XP yok; teklif bir daha gelmez.
- **R4:** boss öldürür, çıkış yapılmadan sayfa kapanır → teklif yok, XP yok, kayıtta devam noktası yok.
- **R5:** gün geçince teklif yok; yeni günün hakkı tam (3).
- **R6:** açılış doğrulayıcısı gerçek kaydı kabul ediyor. Şu 9 kurcalama türü reddediliyor: dalga 9, fazla düşman, süre 0, aşırı süre, can 0, hepsi ölü, savaşılmamış, başka içerik, zorluk 9. 1e9 düşman canı maks. cana kırpılıyor.
- **R7:** içerik ekranındaki devam düğmesi gerçek (≥44 px, koşuya döner). Sayfa hatası 0.

**Regresyon (V25, 360):** [regresyon-v25.txt](regresyon-v25.txt) — hepsi PASS:
- 11 eski paket ve niyet;
- VM 50/50, PvE HUD, iade 13/13;
- G01 13/13, G04 18/18 + 11/11;
- P1 Akın 13/13, P4 kişisel boss 15/15;
- P4 kesinti matrisi 35/35.

Görseller: [teklif 320](teklif-320.jpg) · [teklif 360](teklif-360.jpg) · [teklif 393](teklif-393.jpg) · [içerik ekranı 393](icerik-ekrani-393.jpg).

## RED TEAM / FACT CHECK
- **Çift ödül:**
  - Zafer kaydı işaretsiz yazılır.
  - Zafer kaydı yazılamazsa diskte devam noktası kalır ve ödül hiç verilmemiştir. Devam edilip yeniden kazanılırsa yine tek ödül.
  - İki sekme aynı kayıttan devam ederse son yazan kazanır. Ödüller toplanmaz, birbirinin üzerine yazar.
- **Kayıp yakınken kapatma:**
  - Eski noktaya dönüş en çok 2 sn geriye gider. Sayfa kapanırken ayrıca güncel nokta yazılır.
  - Ölüm anında yenilgi kalıcıdır.
  - Kalan risk: kapanış anında `pagehide` yazılamazsa en fazla 2 sn'lik geri dönüş. PvE XP içeriği için kabul edildi; karar kullanıcıda.
- **Süre:** sayfa kapalıyken mücadele süresi işlemez (oyun içi süre kaydedilir). Devam aynı gün ile sınırlı.
- **Kapsam:** yalnız XP Arenası ve XP Zindanı. Diğer zindanlarda (Hazine/Demir/Mühür/elit/dünya/kule) davranış V24 ile aynı: savaş başladıysa hak harcanır.
- **Test düzeneği notu:** paralel yük altında Chromium, sayfa değişirken son localStorage yazısını bazen kaybetti. Testler kurulumu oyunun kendi `km390Checkpoint`'iyle (IndexedDB'yi bekler) yapıyor. Oyunun kendi kayıtları zaten iki kopya.

## Açık
- Fiziksel Android: BEKLİYOR. Gerçek uygulama kapanışı, arka plan ve ısınma ölçülmedi.
- Diğer zindanlara devam genişletmesi: kullanıcı kararı.
