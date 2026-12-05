# G01 Etkinlik takvimi — gerçek haklar, sayaçlar ve Türkiye saati (V22)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V21 `7d957fab…` → V22 `1787949a773e2789654ac13cec35d018d23bad06538590c578c02fa4de290a49` ([paket](../../releases/G01-Etkinlik-Takvimi-V22/BIRLESTIRME.md)) |
| Kaynak | [Kullanıcı komutu](../../docs/KOMUT_EKSIK_SISTEMLER_05122026.md) P1 G01: "günlük/haftalık saat çizelgesi, yaklaşan/aktif/biten etkinlik, geri sayım, gerçek erişim, haklar, Türkiye saati ve ileride otoriter sunucu saati. Kaynaklardaki çelişkili gün/saatleri kopyalama." |
| Değişiklik | [patch_calendar.py](patch_calendar.py): 4 çapa, ters çevirme V21'e bayt bayt dönüyor, 33/33 JS sözdizimi temiz. Yeni etkinlik, ödül, hak ya da erişim kuralı **yok**. |
| Ana dosya | Ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi. Kayda yeni alan eklenmedi. |

## Önce (V21)
- Takvim sekmesinde yalnız iki sabit "Açık" kartı vardı: "Günlük etkinlik" ve "Haftalık görevler".
- Altında "Saatli canlı etkinlikler henüz uygulanmadı" notu duruyordu.
- Hak, geri sayım, boss yeniden doğuşu ya da erişim düğmesi yoktu. V21'de yeniden üretildi ([sonuç](sonuc-v21-baseline-360.json)).

## Uygulama
Her satır, içeriğin kendi kayıt kaynağından okunuyor: `km3102Access`, `km3103Wallet`, `km122Ledger`. Düğmeler var olan ekranları açıyor.

| Bölüm | İçerik |
|---|---|
| Türkiye saati | Cihaz saati + 3 saat. "Sunucu saati yok" açıkça yazıyor. |
| Aktif | Hakkı kalanlar:<br>• XP Arena ve XP Zindanı (kalan hak);<br>• Hazine Mahzeni ve Demir Mahzen;<br>• Mühür Denemesi (bilet x/6, giriş 2 bilet);<br>• Kül Lordu ve Kadim Kolos ("zaferden sonra 60 / 30 dk yeniden doğuş");<br>• Günlük av emirleri. |
| Yaklaşan | Boss yeniden doğuş sayacı (gerçek `readyAt`), günlük yenilenme 00.00 TSİ, haftalık yenilenme Pazartesi 00.00. |
| Bugün biten | Bugünkü hakkı bitenler ve 00.00'a geri sayım. |
| Kilitli | Gerçek gereksinim, ör. "Hikâye görevi 46 gerekli". |
| Saat hatası | Saat geri alınmışsa uyarı gösteriliyor, satırlar kilitleniyor, düğme yok. |

- **Canlı:** geri sayımlar her saniye işliyor. Biri sıfıra ulaşınca sekme, kayıt kaynaklarından yeniden çiziliyor; boss yeniden doğuyor ya da gece yarısında haklar geliyor.
- **Saatli canlı etkinlik tanımlanmadı:** "Akşam avı 2× puan" gibi bir etkinlik ödül, süre ve oran gerektirir; bunlar denge kararıdır ve onaysız uygulanmadı. Takvim altyapısı yeni bir zaman penceresi eklenince satır olarak gösterecek biçimde hazır.
- **Referans:** Kung Fu Saga etkinlik saatleri kopyalanmadı (komut: "çelişkili gün/saatleri kopyalama").

## TEST
- [test_calendar.py](test_calendar.py): **13/13 × 4 boyut**. Sonuçlar: [320](sonuc-320.json) · [360](sonuc-360.json) · [393](sonuc-393.json) · [412](sonuc-412.json).
- **Gerçek dövüşler:**
  - Hazine Mahzeni iki kez, kendi "Gir" düğmesiyle.
  - Kül Lordu, oyunun başlatma işleviyle.
  - Düşmanlar 1 can ile tutuldu, otomatik savaş kazandı (11.1 testlerindeki yöntem).
- **Zaman:** sayfa açıkken canlı olarak kaydırıldı. Sayaçların sıfırlanması çalışan sayfada görüldü.

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Türkiye saati gösteriliyor (UTC+3), "henüz uygulanmadı" yok | ✓ | ✓ | ✓ | ✓ |
| Her satır kendi kayıt kaynağıyla aynı (hak, bilet, emir, kilit) | ✓ | ✓ | ✓ | ✓ |
| Yaklaşan: günlük 00.00 ve haftalık Pazartesi 00.00 gerçek zamanları | ✓ | ✓ | ✓ | ✓ |
| Düğmeler en az 44 px, yatay taşma yok | ✓ | ✓ | ✓ | ✓ |
| "Git" (XP Arena) var olan XP Arena ekranını açıyor | ✓ | ✓ | ✓ | ✓ |
| "Git" (Hazine Mahzeni) "Gir" düğmeli ekranı açıyor | ✓ | ✓ | ✓ | ✓ |
| Gerçek Hazine Mahzeni zaferi sonrası "Kalan hak 1/2" | ✓ | ✓ | ✓ | ✓ |
| Haklar bitince "Bugün biten" ve 00.00'a geri sayım | ✓ | ✓ | ✓ | ✓ |
| Gerçek Kül Lordu zaferi sonrası "Yaklaşan"da ~60 dk yeniden doğuş | ✓ | ✓ | ✓ | ✓ |
| Canlı: yeniden doğuş sıfırlanınca Kül Lordu açık ekranda "Aktif"e dönüyor | ✓ | ✓ | ✓ | ✓ |
| Canlı: 00.00 TSİ geçince Hazine Mahzeni yeniden 2/2 | ✓ | ✓ | ✓ | ✓ |
| Saat geri alındı: uyarı, satırlar işaretli, "Git" yok | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

**Testte bulunan ve düzeltilen hata:** saat geri alınınca satırlar "saat hatası" grubuna giriyordu, ama ekranda bu grubun bölümü yoktu ve satırlar kayboluyordu. Av emirleri satırı ise "Aktif" kalıyordu. İkisi de düzeltildi.

![önce/sonra](gorsel/once-v21-sonra-v22.jpg)

Görsel denetim: 320 px'te başlık, saat kutusu ve satırlar sığıyor. Saat kutusu oyunun mavi sayaç kutularıyla aynı tonda. Biten ve kilitli satırlar soluk.

## Gerileme (V22, 360×800)
- 08.1 35/35 · 08.2 32/32 · 09.1 32/32.
- 11 Kule 19 · Kaynak 13 · XP Arenası 19 · Bilet 19.
- 12.1 20/20 · 12.2 22/22 · 10.1 21/21.
- Niyet 20/20 · İade 13/13 · VM [50/50](legacy-vm-v22.tap) · HUD `0/237`.
- **XP Zindanı 18/19 → test düzeltmesi → 19/19:**
  - "Geri sayım s:dd:ss" kontrolü, gece yarısına bir saatten az kaldığında oyunun doğru yazdığı "dd:ss" biçimini reddediyordu (`km3102Time`).
  - Aynı hata **V21'de de** 23.20'de 18/19 olarak tekrarlandı; yani V22 değişikliği değil, saate bağlı bir test hatası.
  - Kontrol "s:dd:ss ya da son saatte dd:ss" olarak düzeltildi. Asıl amacı korundu: üç haneli dakika reddediliyor.
  - Düzeltmeden sonra V22'de 19/19.

## Durum: KONTROLLU_TEST_GECTI (fiziksel onay bekliyor)
- **BEKLIYOR:** saatli canlı etkinlik (ödül, süre ve oran için kullanıcı denge onayı).
- **BEKLIYOR:** otoriter sunucu saati (P7).
- **BEKLIYOR:** fiziksel Android.
