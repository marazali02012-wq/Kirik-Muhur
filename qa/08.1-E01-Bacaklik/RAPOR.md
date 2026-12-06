# 08.1 / KFS-E01 · 10. yuva Bacaklık — uçtan uca doğrulama

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Oyun | V5 HTML `82b30d82…061f3` ([paket](../../releases/FBX15-P0-Q03-Gecit-PvE-HUD/BIRLESTIRME.md)). **Kod değişikliği yok.** |
| Kabul ölçütü (KFS-E01) | 10. yuvanın ganimet, çanta, stat, kayıt göçü, tak/çıkar, güçlendirme, mücevher, füzyon ve set etkisi test edilir; önceki 6'lı set dengesi korunur. |

## Bulgu
Bacaklık (`legs`) daha önceki FBX turlarında `KM332_SLOT_ORDER`, `KM335_SLOTKEYS`, yeni kayıt şeması, kahraman/çanta/demirci ekranları ve kadın/erkek/İşlemeli görselleriyle eklenmişti; ana listede ise yalnız "eksik" olarak duruyordu. Bu tur gerçek oyunda bütün zincir sınandı.

## TEST (Chrome for Testing 158, 360×800 ve 393×852, ikisi de geçti)
Kontrollü sentetik profil: kayıt testlerinin 16 görevli profili, `legs` anahtarı silinerek eski kayıt gibi yüklendi; ardından demirci/mücevher/füzyon açılsın diye Sv20 ve kaynak verildi (oyuncu kaydı değil).

| Adım | Sonuç (393) |
|---|---|
| Eski kayıt göçü (equipment/slotEn'de `legs` yok) | `legs:null`, yuva seviyesi 0, açılış engeli yok |
| Ganimet havuzu | Kademe 1'de yok, kademe ≥2'de var (mevcut kural) |
| Eşya | "Mühürlü Bacaklık" K2 R3, yalnız SAV 9, Sv6 şartı |
| Kuşan | SAV 27→36, SAL değişmedi, güç 381→395 |
| Demirci +3 | 240 altın, 6 toz; SAV 36→41 |
| Mücevher | Uygun türler yalnız SAV/HP; SAL taşı reddedildi; SAV1 takıldı, +2 |
| Füzyon | 3 adet K2 R1 → 1 adet K2 R2 Bacaklık; girdiler tüketildi |
| Çıkar | Eşya + yuva + taş bonusu birlikte düştü (−16) |
| Yeniden açılış | Eşya, +3, taş ve statlar birebir korundu |
| Ekranlar | Çanta 10 yuva, Bacaklık +3 görünür; kahraman SAV 43; taşma yok |
| Sayfa hatası | 0 |

## Set dengesi (bilinçli olarak değiştirilmedi)
`km3133Sets` 6 parçalık seti ilk altı yuvadan sayıyor: silah, kask, zırh, eldiven, çizme, **tılsım**. Bacaklık sete dahil değil. Referans 6 temel + 4 aksesuar düzeni bacaklığı temel, tılsımı aksesuar sayıyor. Değiştirmek mevcut oyuncuların set bonusunu değiştirir; şartname "önceki 6'lı set dengesi korunur" dediği için dokunulmadı. **Karar kullanıcıya bırakıldı** (açık madde).

## /GÖRSEL-DENETİM
[393 çanta/ekipman](gorsel/393-ekipman.jpg), [kahraman](gorsel/393-karakter.jpg), 360 eşleri. Bacaklık simgesi mevcut KayKit/G01 çizgisinde, sol sütunda Eldiven'in altında; yuvalar hizalı. Fiziksel Android yok.
