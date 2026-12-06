# G04 Ödül merkezi — süresi geçen ödüller ve "Hepsini al" (V20)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V19 `d8dd64e0…` → V20 `83290b9f259583bf4fbdbd86c71d6d57ff0ebb127465c0db118b4123a6b90d82` ([paket](../../releases/G04-Odul-Merkezi-V20/BIRLESTIRME.md)) |
| Kullanıcı isteği | "Karakterleri yapma, sistem olaylarını yap" → "Listeden devam et". Kontrol listesi G04: "Ödül merkezi: hazır/alınmış/süresi geçmiş; otomatik görev ödülünü tekrar alma yok." |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_reward_centre.py): 6 çapa, her biri tek eşleşme. Ters çevirme V19'a bayt bayt dönüyor. 33/33 JS sözdizimi temiz. |
| Ana dosya | Ana `index.html`, kayıt anahtarı `SAVE_V32`, Play ve canlı sürüm **değişmedi**. Yeni alan aynı kaydın içinde: `event131.expired`. |

## Önce yapılan kontrol (iş tekrarı yok)
- **Mevcut ekran:** Etkinlik > Ödüller sekmesi (3.131) zaten çalışıyor. Bütün gerçek günlük, haftalık ve görev ödüllerini tek tek veriyor.
- **"Merkezi ödül sistemi henüz uygulanmadı" notu:** eski bir çizim kodunda duruyor. O kodun yerini 3.131 aldığı için not oyuncuya artık **görünmüyor**.
- **Gerçek boşluklar:**
  1. **Süresi geçen ödüller:** Gün veya hafta kapandığında hazır ama alınmamış ödüller iz bırakmadan kayboluyordu. Oyuncu ne kaçırdığını göremiyordu. G04 "süresi geçmiş" durumunu istiyor.
  2. **Toplu alma yok:** Yedi hazır ödül için yedi ayrı dokunuş ve yedi ayrı kayıt gerekiyordu.
  3. **Menü maddeleri:** "Ödül merkezi" ve "Etkinlik takvimi" maddeleri, ekranları çalıştığı halde "Mekanik hazırlanıyor" durumundaydı.
     - Bu maddeler şu anki arayüzde listelenmiyor; değişiklik yalnızca menü verisinin tutarlılığı için.
- **Yeni ödül kaynağı ya da miktar değişikliği yok.** Altın, ruh tozu ve Uçan Ayakkabı miktarları 3.131 tablosundakiyle aynı.

## Uygulama
- **Özet satırı** (Ödüller sekmesinin üstünde): Hazır · Alındı · Süresi geçti sayıları ve **HEPSİNİ AL (n)** düğmesi.
  - Düğme 44 px yüksekliğinde, oyunun kırmızı "Al" düğmesiyle aynı stilde.
  - Kapalıyken "HAZIR ÖDÜL YOK" ya da "SAAT HATASI" yazıyor.
- **HEPSİNİ AL — tek işlem:**
  - Hazır ödüllerin hepsi tek cüzdan planında toplanıp tek kayıtla veriliyor.
  - Giriş ödülü alınınca yeni açılan haftalık giriş ödülü de aynı işlemde alınıyor (en çok 4 tur).
  - Kayıt yazılamazsa cüzdan, alınan işaretleri, giriş günü ve Uçan Ayakkabı geri alınıyor; oyuncuya "ödüller iptal edildi" deniyor.
  - Korumalar tek tek alma ile aynı: dövüşte, zindan girişinde, ölüyken, kayıt kilitliyken ya da saat geri alınmışken çalışmıyor.
- **Süresi geçti:**
  - Gün dönümünde, o gün hazır olup alınmamış ödüller kaydediliyor.
  - Hafta dönümünde haftalık ödüller "hafta" kaydı olarak ekleniyor.
  - En çok 12 kayıt tutuluyor.
  - Listede tarihiyle gösteriliyor; düğmesi her zaman kapalı ("Süresi geçti"), alınamaz.
  - Bozuk kayıt temizleniyor: bilinmeyen kimlik, negatif ya da kesirli gün ve tekrar eden kayıt atılıyor.
- **Menü:** "Ödül merkezi" maddesi "n hazır ödül · m süresi geçti", "Etkinlik takvimi" maddesi "Haftalık giriş x/7" gösteriyor ve ilgili sekmeyi açıyor.

## RED TEAM — kontrol edilen kötüye kullanım yolları
| Yol | Sonuç |
|---|---|
| Kayıt yazılamazken HEPSİNİ AL | Hiçbir şey verilmiyor, hiçbir ödül alındı işaretlenmiyor, giriş günü eklenmiyor |
| İkinci kez alma (toplu ve tek tek) | Reddediliyor, cüzdan değişmiyor |
| Süresi geçen ödülü alma | Reddediliyor; ertesi günün sayacı sıfırdan başlıyor |
| Cihaz saatini geri alma | Düğme "SAAT HATASI" ve kapalı; işlev `clock` ile reddediyor |
| Kayıt alanını bozma (`expired`) | Temizleniyor, 12 kayıtla sınırlı, tekrar yok |
| Kapat-aç | Süresi geçen liste diskte ve yeniden açılışta aynı |

## TEST
- [test_reward_centre.py](test_reward_centre.py): gerçek dokunuşlarla Etkinlik → Ödüller → HEPSİNİ AL.
- **İlerleme:** oyunun kendi sayacı `km3131Count` ile sağlandı. Av, görev teslimi ve boss zaferi de aynı çağrıyı yapıyor.
- **Zaman:** gün ve hafta atlaması, 12.1 ve 12.2'deki gibi sayfa başlangıcında saat kaydırarak yapıldı.
- **Ortam:** Chromium, dokunmatik, sentetik profil ([seed](seed.json)).
- **V20: 18/18**, dört boyutta: [320](sonuc-320.json) · [360](sonuc-360.json) · [393](sonuc-393.json) · [412](sonuc-412.json).
- **Önce:** aynı test V19'da çalıştırıldı ([sonuç](sonuc-v19-baseline-360.json), 3/3). Toplu alma ve süresi geçen kaydının olmadığı, dünkü alınmamış ödüllerin iz bırakmadan kaybolduğu doğrulandı.

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Özet: yalnız giriş hazır, düğme sayıyı gösteriyor, en az 44 px | ✓ | ✓ | ✓ | ✓ |
| Yatay taşma yok | ✓ | ✓ | ✓ | ✓ |
| Günlük ilerlemeden sonra 7 gerçek ödül hazır | ✓ | ✓ | ✓ | ✓ |
| Kayıt reddi: cüzdan, alınanlar ve giriş günü geri alındı | ✓ | ✓ | ✓ | ✓ |
| Hepsini al: +400 altın, +40 ruh tozu, +1 Uçan Ayakkabı (üst sınıra kadar) | ✓ | ✓ | ✓ | ✓ |
| 7'si de alındı olarak işaretli, diskte de | ✓ | ✓ | ✓ | ✓ |
| Sonra düğme kapalı, "Alındı 7" | ✓ | ✓ | ✓ | ✓ |
| İkinci alma reddediliyor (toplu ve tek tek) | ✓ | ✓ | ✓ | ✓ |
| Ertesi gün günlük alınanlar sıfırlanıyor, haftanın giriş günü korunuyor | ✓ | ✓ | ✓ | ✓ |
| Gün dönümü: Günlük av, onun 40 puanı ve Günlük giriş "süresi geçti" oldu | ✓ | ✓ | ✓ | ✓ |
| Süresi geçen kartlar görünüyor, düğme kapalı | ✓ | ✓ | ✓ | ✓ |
| Süresi geçen ödül alınamıyor, cüzdan aynı | ✓ | ✓ | ✓ | ✓ |
| Liste diskte ve yeniden açılışta aynı | ✓ | ✓ | ✓ | ✓ |
| Hafta dönümü: hazır haftalık ödüller hafta kaydı olarak süresi geçti | ✓ | ✓ | ✓ | ✓ |
| Bozuk alan temizleniyor (12 sınırı, tekrar yok) | ✓ | ✓ | ✓ | ✓ |
| Saat geri alındı: "SAAT HATASI", alma reddediliyor | ✓ | ✓ | ✓ | ✓ |
| Menü maddeleri artık "Mekanik hazırlanıyor" değil | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

### Önce (V19) / sonra (V20)
![önce/sonra](gorsel/once-v19-sonra-v20.jpg)

**Görsel denetim:**
- **Bulunan ve düzeltilen hata:** düğme ilk sürümde açık olduğu halde gri, yani kapalı gibi görünüyordu. Oyunun "Al" stili verildi.
- **320 px:** özet üç sütuna sığıyor; "Süresi geçti" yazısı kırpılmıyor.
- **Süresi geçen kartlar:** soluk görünüyor, tarihleri okunuyor.
- **Değişmeyenler:** HUD ve alt menü.

Ekran görüntüleri:
- Hazır: [320](gorsel/v20-hazir-320.jpg) · [360](gorsel/v20-hazir-360.jpg) · [393](gorsel/v20-hazir-393.jpg) · [412](gorsel/v20-hazir-412.jpg)
- Süresi geçti: [320](gorsel/v20-suresi-gecti-320.jpg) · [360](gorsel/v20-suresi-gecti-360.jpg)

## Gerileme (V20)
Hepsi V20 üzerinde, 360×800, Chromium:

| Set | Sonuç |
|---|---|
| 08.1 malzeme · 08.2 yıldız rengi | 35/35 · 32/32 |
| 09.1 yoldaş / kanat | 32/32 |
| 11 Kule/Peri · 11.1 Kaynak · XP Arenası · XP Zindanı · Zindan bileti | 19 · 13 · 19 · 19 · 19 (hepsi tam) |
| 12.1 çevrim dışı · 12.2 günlük av · 10.1 Uçan Ayakkabı | 20/20 · 22/22 · 21/21 |
| V15 bozuk niyet · V16 giriş iadesi | 20/20 · 13/13 |
| Eski VM (3.224–3.238) | [50/50](legacy-vm-v20.tap) |
| PvE yenilgi HUD | `0/237`; hata yok |

## Açık işler
- **G04'ün kalan kısmı:**
  - Başarı ödülleri ve sandıklar henüz yok; oyunda bunların gerçek kaynağı yok, sahte ödül eklenmedi.
  - Posta yoluyla ödül sunucu aşamasına (H) bağlı.
- **G01 Etkinlik takvimi:** saatli canlı etkinlikler hâlâ yok ("Saatli canlı etkinlikler henüz uygulanmadı" notu doğru, korunuyor). Sıradaki iş bu.
- Kung Fu Saga referans sayfası bu turda yeniden incelenmedi.
- Fiziksel Android, FPS ve ısınma ölçülmedi.

---

# G04 tamamlama — Uçan Ayakkabı tavanı, seviye ödülleri, ödül postası (V21)

| Alan | Kayıt |
|---|---|
| Temel → aday | V20 `83290b9f…` → V21 `7d957fab4461e4994f97b41cc879e60a528e23afb22d65ad093bc8868a1d5386` ([paket](../../releases/G04-Odul-Merkezi-V21/BIRLESTIRME.md)) |
| Kaynak | Kullanıcının yüklediği komut ([KOMUT_EKSIK_SISTEMLER_05122026.md](../../docs/KOMUT_EKSIK_SISTEMLER_05122026.md)), P1 G04: "seviye … ödülleri; hak edildi/teslim edildi/kaçırıldı; tek teslim, dolu çanta, yeniden giriş. Gerçek olmayan ödül gösterme." |
| Değişiklik | [patch_reward_centre_v21.py](patch_reward_centre_v21.py): 9 çapa, ters çevirme V20'ye bayt bayt dönüyor, 33/33 JS sözdizimi temiz. Ödül miktarı ve yeni ödül kaynağı yok. |

## KÖK NEDEN — tavandayken giriş ödülündeki Uçan Ayakkabı kayboluyordu
- `km3131Claim`, Uçan Ayakkabıyı `Math.min(KM1010.cap, sayı+1)` ile ekliyor.
- Oyuncu 99/99 iken günlük giriş ödülü alınıyor, altın ve toz veriliyor, ama ayakkabı sessizce siliniyordu.
- V20'de yeniden üretildi ([sonuç](sonuc-v20-baseline-ayakkabi-360.json)): +30 altın, ayakkabı 99 → 99.

**ALT3:**
1. Fazla ayakkabıyı altına çevirmek denge kararı gerektirir; onaysız yapılmadı.
2. Ödülü ödül postasına koymak olmadı; posta yalnız ekipman tutuyor.
3. **Seçilen:** alma reddediliyor ve nedeni söyleniyor.
   - Kart "Ayakkabı dolu" yazıyor; HEPSİNİ AL bu ödülü almıyor.
   - Oyuncu bir ayakkabı kullanınca ödül alınabiliyor.
   - Gün biterse ödülün süresi geçer; bu, alınmamış her ödülle aynı kural.

## Seviye ödülleri ve ödül postası
- **Önce yapılan kontrol:** Sv5, Sv10 ve Sv15 ödülleri (`KM335_LVREW`) oyunun kendi 2 saniyelik döngüsüyle otomatik veriliyor.
- **Dolu çanta:** ekipman var olan yerleştirme kodu (`km200Place`) ile ödül postasına gidiyor. Ödül beklemiyor, kaybolmuyor. İlk taslaktaki "çanta dolu, bekliyor" durumu bu yüzden **yanlıştı ve kaldırıldı**.
- **Ödül merkezinde gösterilenler:**
  - Her seviye ödülünün durumu: Teslim edildi / Sv n / Otomatik gelir.
  - Ödül postasında bekleyen eşya sayısı ve çanta doluluğu. "Aç" düğmesi var olan Posta sayfasını açıyor.
- Yeni alma yolu yok; otomatik ödül iki kez alınamıyor.

## TEST
- [test_reward_centre_v21.py](test_reward_centre_v21.py): **11/11 × 4 boyut**.
  - Sonuçlar: [320](sonuc-v21-320.json) · [360](sonuc-v21-360.json) · [393](sonuc-v21-393.json) · [412](sonuc-v21-412.json).
  - V20'de RED yeniden üretildi: 2/2.
- V20'nin ana testi V21'de: **18/18 × 4** ([360](sonuc-v21-g04ana-360.json)).

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Tavanda: giriş kartı "Ayakkabı dolu" ve kapalı, HEPSİNİ AL boş, başlıkta 0 hazır | ✓ | ✓ | ✓ | ✓ |
| Tavanda: tek tek ve toplu alma reddediliyor (`fly`), hiçbir şey kaybolmuyor | ✓ | ✓ | ✓ | ✓ |
| Tavanın bir altında: HEPSİNİ AL (1) +30 altın +3 toz verir, ayakkabı tavana ulaşır | ✓ | ✓ | ✓ | ✓ |
| Sv5/10/15 "Teslim edildi" (oyunun kendi teslimi) | ✓ | ✓ | ✓ | ✓ |
| Yatay taşma yok | ✓ | ✓ | ✓ | ✓ |
| Sv15'e ulaşılmamış: kart "Sv 15" | ✓ | ✓ | ✓ | ✓ |
| Sv15'e ekran açıkken (oyun duraklatılmışken) ulaşıldı: "Otomatik gelir", henüz verilmedi | ✓ | ✓ | ✓ | ✓ |
| Oyun Sv15 ödülünü kendisi bir kez veriyor: +500 altın +12 toz, dolu çantada ekipman postaya gidiyor | ✓ | ✓ | ✓ | ✓ |
| Merkezde Sv15 "Teslim edildi" ve postada bekleyen eşya görünüyor | ✓ | ✓ | ✓ | ✓ |
| "Aç" var olan Ödül postası sayfasını açıyor | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

**Testte bulunan ve düzeltilen hatalar:**
- **"Aç" düğmesi:** ilk sürümde Çanta'yı açıyordu, çünkü envanter açılırken sayfa Çanta'ya sıfırlanıyor. Düğme artık var olan Posta sekmesini seçiyor.
- **320'deki "Otomatik gelir" kontrolü (testin kendi yarışı):** test, seviyeyi ekran açılmadan önce yükseltiyordu ve oyun ödülü o arada teslim etti. Teslim doğruydu. Test, seviyeyi ekran açıkken yükseltecek şekilde düzeltildi; beklenti gevşetilmedi.

![V21](gorsel/v21-ayakkabi-seviye-posta.jpg)

## Gerileme (V21, 360×800)
- 08.1 35/35 · 08.2 32/32 · 09.1 32/32.
- 11 Kule 19 · 11.1 Kaynak 13 · XP Arenası 19 · XP Zindanı 19 · Bilet 19.
- 12.1 20/20 · 12.2 22/22 · 10.1 Uçan Ayakkabı 21/21.
- Niyet 20/20 · İade 13/13 · VM [50/50](legacy-vm-v21.tap) · HUD `0/237`.

## G04 durumu: KONTROLLU_TEST_GECTI (fiziksel onay bekliyor)
| Komuttaki parça | Durum |
|---|---|
| Günlük ve haftalık giriş, etkinlik puanı, görev ödülleri | V20: hazır/alındı/süresi geçti, HEPSİNİ AL |
| Seviye ödülleri | V21: durum görünür, otomatik teslim, dolu çanta → posta |
| Dolu çanta / tavan | V21: Uçan Ayakkabı tavanı; ekipman → posta |
| Yeniden giriş, tek teslim | V20 testleri: diskte kalıcı, çift alma yok |
| Başarı ödülleri | **BEKLIYOR:** oyunda başarı ödülü kaynağı yok (P1 "Başarı, unvan" maddesi ayrı iş). Sahte ödül gösterilmedi. |
| Fiziksel Android | **BEKLIYOR** |
