# P0 — XP giriş hakkı iadesi: dövüş açılmadan kapanan giriş (V16)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V15 `dd4224a4…` → V16 `29868a824f805e1fe961547202be4026fb3d4b3aa5b0f39778d7e5346881c3fe` ([paket](../../releases/FBX15-P0-XP-Giris-Iadesi-V16/BIRLESTIRME.md)) |
| Kaynak RED | FBX15 XP raporlarındaki açık RED. Giriş hakkı (ve Sınav Mührü) giriş anlık kaydında düşüyor. Dövüş açılmadan uygulama ölürse o günün hakkı boşa gidiyor. Diğer hattın denemeleri bu yüzden reddedilmişti. |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_entry_refund.py): 12 çapa, her biri tek eşleşme, ters çevirme V15'e bayt bayt dönüyor. 33/33 JS sözdizimi temiz. |
| Ana dosya | Ana `index.html`, kayıt anahtarı `SAVE_V32`, Play ve canlı sürüm **değişmedi**. Yeni alanlar aynı kaydın içinde (`entry1104`, `refund1104`). |

## KÖK NEDEN
`km388Start` hakkı harcıyor ve `km390Checkpoint` ile kaydı yazıyor (localStorage + IndexedDB). Dövüş sahnesi bundan sonra açılıyor. Ancak kayıtta neyin harcandığı ve dövüşün başlayıp başlamadığı tutulmuyordu. Açılışta yalnızca "Zindan yarıda kaldı" deniyor, hak geri gelmiyordu.

## Çözüm
1. **Giriş işareti:** giriş anlık kaydı, harcamadan önceki satırları birebir taşıyor: günlük satır, boss cüzdanı, Sınav Mührü defteri. Ayrıca `fought:0` yazılıyor.
2. **Dövüş işareti:** ilk gerçek hasarda (oyuncu HP düştü, ya da bir düşman öldü veya hasar aldı) aynı kayda `fought:1` yazılıyor. Bu kayıt localStorage'a yazılıyor **ve IndexedDB'ye de** yazılıyor (bkz. RED TEAM 3).
3. **Açılış iadesi:** iade için şunların hepsi gerekli:
   - kayıt yarıda kalmış olmalı;
   - işaret `fought:0` olmalı;
   - giriş aynı günde yapılmış olmalı;
   - saat girişten geri alınmamış olmalı;
   - o mod için bugün iade kullanılmamış olmalı (`refund1104`, mod başına günde 1).

   Koşullar tutarsa satırlar aynen geri konuyor ve oyuncuya "Giriş tamamlanamadı • giriş hakkı / Sınav Mührü iade edildi" deniyor.
4. **Kayıt yazılamazsa:** iade bellekte kalıyor. Mesaj "kayıt yazılamadı, ilk başarılı kayıtta kalıcı olacak" diyor. Diskte ya işaret duruyor (sınır yok) ya da iade ile sınır tek kayıtta birlikte yazılıyor. İşaret kaybolmuyor, iade iki kez verilmiyor.
5. **Mesaj:** açılış IndexedDB kopyasından yapılırsa "güvenli kopyadan yüklendi" bildirimi artık iade satırını ezmiyor, sonuna ekleniyor.

**Tasarım kararı (kullanıcı veto edebilir):** iade yalnızca dövüş hiç başlamadıysa, aynı gün içinde ve mod başına günde 1 kez veriliyor. Hasar alındıktan sonra kapatmak hakkı yakıyor; böylece "kötü giden dövüşü kapatıp hakkı geri al" açığı oluşmuyor.

## RED TEAM — test sırasında bulunan ve düzeltilen gerçek hatalar
1. **İlk tasarımda bir başarısız iade kaydı sonraki kayıtta işareti siliyordu.** Normal kayıtlar işareti hep `null` yazdığı için iade kalıcı olarak kayboluyordu. Çözüm: başarısızlıkta geri alma yok, iade bellekte tutuluyor (madde 4).
2. **IndexedDB bildirimi iade mesajını eziyordu (360 px'de görüldü).** İade yapılıyordu ama oyuncu görmüyordu. Çözüm: madde 5.
3. **Ani kapanışta dövüşülmüş giriş iade edilebiliyordu.** Test, tarayıcının tamamını SIGKILL ile öldürüyor. Bu durumda `fought:1` yalnızca localStorage'a yazılmıştı ve diske gecikmeli gidiyor. IndexedDB'de `fought:0` kopyası kaldığı için iade veriliyordu. Çözüm: dövüş işareti IndexedDB'ye de yazılıyor (madde 2).

Kalan pencere: ilk hasar ile IndexedDB'nin bitmesi arasındaki birkaç milisaniye. Bu pencerede uygulama ölürse iade verilebilir. Bu kabul edilen sınır; hak yanmaz, en fazla bir kez geri verilir.

## TEST
- [test_entry_refund.py](test_entry_refund.py): kalıcı Chromium profili, dokunmatik 360×800, 393×852 ve 412×915, sentetik profil ([seed](seed.json)).
- **Kapanış modeli:** tarayıcı sürecinin tamamı SIGKILL ile öldürülüyor, aynı profille yeniden açılıyor. Yalnızca diske ulaşan veri kalıyor; bu, Android'in uygulamayı aniden kapatmasının en yakın masaüstü modeli.
- İlk sürüm yalnızca sekme sürecini öldürüyordu. Bu modelde Chromium bazen eski bir localStorage görünümü verdi (izleme kaydıyla kanıtlandı), bu yüzden bırakıldı.
- Test anahtarları (saat kaydırma, yazma reddi) depolamada değil, sayfa başlangıç betiğinde tutuluyor.
- Kararlılık: 360 ve 393'te 3'er tekrar, 412'de 1 çalıştırma, hepsi 13/13.

| Kontrol | 360 | 393 | 412 |
|---|---|---|---|
| RED reproduced: right spent on disk, marker unfought, no fight | ✓ | ✓ | ✓ |
| reopen: arena right given back, toast says so | ✓ | ✓ | ✓ |
| reopen: disk clean (no marker, refund recorded) | ✓ | ✓ | ✓ |
| cap: second interrupted arena entry the same day is not refunded | ✓ | ✓ | ✓ |
| fight progressed: marker fought=1 on disk | ✓ | ✓ | ✓ |
| fought entry closed: right stays spent, no refund | ✓ | ✓ | ✓ |
| ticket entry interrupted: ticket spent on disk before | ✓ | ✓ | ✓ |
| ticket entry: Sınav Mührü and daily ticket use given back | ✓ | ✓ | ✓ |
| boot refund save denied: refund kept in memory; disk marker or refund+cap together | ✓ | ✓ | ✓ |
| next save made the refund durable: no second refund, marker gone, cap set | ✓ | ✓ | ✓ |
| clock moved back: no refund | ✓ | ✓ | ✓ |
| normal win: result saved, no marker left | ✓ | ✓ | ✓ |
| no page errors | ✓ | ✓ | ✓ |

### Önce / sonra (aynı kapanış, 360×800)
[red_entry_baseline.py](red_entry_baseline.py) yalnızca A senaryosunu çalıştırır.
- **V15** ([sonuç](red-v15-360.json)): hak **3 → 2**. Mesaj yalnızca "güvenli kopyadan yüklendi"; RED yeniden üretildi.
- **V16** ([sonuç](red-v16-360.json)): hak **3 → 3**. Mesaj: "Giriş tamamlanamadı • giriş hakkı iade edildi • güvenli kopyadan yüklendi".

![önce V15 / sonra V16](gorsel/once-v15-sonra-v16-360.jpg)

Görsel denetim: mesaj 360 px'de iki satıra sığıyor, kırpılma yok. HUD, görev paneli ve çiçek menüsü değişmedi. Ekran görüntüleri: [360](gorsel/v16-iade-360.jpg) · [393](gorsel/v16-iade-393.jpg) · [412](gorsel/v16-iade-412.jpg).

## Gerileme (V16)
Hepsi V16 üzerinde, 360×800, Chromium:

| Set | Sonuç |
|---|---|
| 08.1 malzeme tablosu | 35/35 |
| 08.2 yıldız rengi | 32/32 |
| 09.1 yoldaş / kanat | 31/31 |
| 11 Kule 500 / Peri | 19/19 |
| 11.1 Kaynak zindanı | 13/13 |
| 11.1 XP Arenası zorluk | 19/19 |
| 11.1 XP Zindanı zorluk | 19/19 |
| 11.1 Zindan bileti | 19/19 |
| 12.1 çevrim dışı eğitim | 20/20 |
| 12.2 günlük av | 22/22 |
| 10.1 Uçan Ayakkabı | 21/21 |
| V15 bozuk niyet kontrolü | 20/20 |
| Eski VM (3.224–3.238) | 50/50 |
| PvE yenilgi HUD (360 ve 393) | `0/237`, `0%`; hata yok |

## Açık işler (dürüst durum)
- Fiziksel Android cihazda test **yapılmadı** (erişim yok). Ani kapanış masaüstü Chromium'da tarayıcı sürecinin tamamı öldürülerek denendi.
- 30/60 FPS, ısınma ve dokunma gecikmesi bu iş için **ölçülmedi**.
- Madde 2'deki milisaniyelik pencere bilinçli olarak kabul edildi.
