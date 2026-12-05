# G01 Rol pilotu — Kahraman ekranında KayKit-60 ikon boşlukları (V17)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V16 `29868a82…` → V17 `f45f98a810e49968011df0c2a0516d96bb3b590075183afafab8c813501653cb` ([paket](../../releases/G01-Rol-Pilot-V17/BIRLESTIRME.md)) |
| Kaynak | Drive `Kirik_Muhur_G01_KayKit_60_Gorsel.zip`. 60/60 WebP, [manifest](../G01/KayKit-60/manifest.json) SHA-256 değerleriyle birebir aynı. |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_g01_role.py): 7 çapa, her biri tek eşleşme; ters çevirme V16'ya bayt bayt dönüyor. 33/33 JS sözdizimi temiz. Yalnızca görünüm değişti: olay işleyici, kayıt alanı ve mekanik değişmedi. |
| Ana dosya | Ana `index.html`, kayıt anahtarı, Play ve canlı sürüm **değişmedi**. |

## Önce yapılan kontrol (iş tekrarı yok)
- **3D kadro:** Drive'daki 44 GLB'nin oyunda kullanılanları zaten 8 yönlü 3D atlas olarak çiziliyor (`KM_CAST_ART`): Taş Nöbetçi, Gölge 1-3, Kül Kıvılcımı, Yankı, Kristal, Demir, Rün Bekçisi, Kemik Nöbetçisi, Diken Kurdu, NPC'ler. Yeniden dönüştürülmedi.
- **G01 paketi:** oyunda zaten var (`km-g01-visual-pass`); alt menü, çanta, demirci ve ödül ekranlarında ikon ve panel kullanıyor.
- **Bulunan boşluklar (kök neden):**
  - Haritada `.km-g01-atk/.km-g01-def/.km-g01-hp` seçicileri var, ama Kahraman ekranındaki istatistik kutuları bu sınıfları hiç almıyordu. Bu yüzden ikon gösterilmiyordu.
  - Terfiler ve Kostüm haritada yoktu; metin glifleri (♜ ✦) kullanılıyordu.
  - Kanat'ta ikon ve "◇" glifi aynı anda görünüyordu.

## Uygulama
| Yer | G01 ikonu |
|---|---|
| Saldırı · Savunma · Can | D01 kılıç · D02 kalkan · D03 kalp (mevcut eşleme, sınıf bağlandı) |
| Mana · Hız · Altın | D11 mavi kristal · D05 tüy (**tek yeni gömülü varlık**, 5,7 KB) · D09 altın |
| Terfiler · Kostüm · Kanat | D08 yumruk · C01 miğfer · C17 kanat (glifler kaldırıldı, yazılar korundu) |

- İkonlar kutuların sol kenarında, dikeyde ortalı ve 18 px. İlk denemede kutunun üstüne konduklarında iki satırı yaklaşık 40 px uzatıp alt düğmeleri aşağı itmişti; bu düzeltildi.
- **Onayınıza açık seçim:** Terfiler için yumruk ve Kostüm için miğfer ikonları en yakın eşleşmeler. Pakette "terfi" ve "kostüm" için özel ikon yok.

## TEST
[test_g01_role.py](test_g01_role.py): aynı oturum V16 (önce) ve V17 (sonra) üzerinde ayrı ayrı çalıştırıldı. Chromium, dokunmatik, 320×568, 360×800, 393×852 ve 412×915, sentetik profil. **28/28.** [Sonuç](sonuc.json)

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| 6 istatistik kutusunun hepsinde yüklenmiş ikon (128 px kaynak) | ✓ | ✓ | ✓ | ✓ |
| İkon kutudaki yazıyla çakışmıyor | ✓ | ✓ | ✓ | ✓ |
| Kutu konumu ve boyu V16 ile piksel piksel aynı | ✓ | ✓ | ✓ | ✓ |
| Terfiler/Kostüm/Kanat: ikon var, yazı korunmuş, glif yok, en az 44 px | ✓ | ✓ | ✓ | ✓ |
| Düğme konumu ve boyu V16 ile piksel piksel aynı | ✓ | ✓ | ✓ | ✓ |
| Düğmeler aynı ekranları açıyor (Terfi, Kostüm, Kanat) | ✓ | ✓ | ✓ | ✓ |
| Yatay taşma yok, sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

### Önce (V16) / sonra (V17)
![360](gorsel/once-v16-sonra-v17-360.jpg)

Diğer boyutlar: [320](gorsel/once-v16-sonra-v17-320.jpg) · [393](gorsel/once-v16-sonra-v17-393.jpg) · [412](gorsel/once-v16-sonra-v17-412.jpg) · [ikon kataloğu](gorsel/g01-ikon-katalogu.png)

## Gerileme (V17)
Hepsi V17 üzerinde, 360×800, Chromium:

| Set | Sonuç |
|---|---|
| 08.1 malzeme · 08.2 yıldız rengi | 35/35 · 32/32 |
| 09.1 yoldaş / kanat | 30/31 → aynı test yeniden çalıştırılınca 31/31 (aşağıya bakın) |
| 11 Kule/Peri · 11.1 Kaynak · XP Arenası · XP Zindanı · Zindan bileti | 19 · 13 · 19 · 19 · 19 (hepsi tam) |
| 12.1 çevrim dışı · 12.2 günlük av · 10.1 Uçan Ayakkabı | 20/20 · 22/22 · 21/21 |
| V15 bozuk niyet · V16 giriş iadesi (tüm tarayıcı kapanışı) | 20/20 · 13/13 |
| Eski VM (3.224–3.238) | [50/50](legacy-vm-v17.tap) |
| PvE yenilgi HUD (360 ve 393) | `0/237`, `0%`; hata yok |

**09.1 tek hata, önceden var olan rastgele hata:**
- Tek başarısız kontrol "no horizontal overflow". Hata kaydında `None` yazıyor; yani `km3124Category('growth',1)` sonrasında `.km3129screen` hiç bulunamadı.
- Aynı test **V16'da da** aynı şekilde başarısız oldu (30/31). V17'de yeniden çalıştırınca 31/31 geçti.
- Yani bu V17'nin getirdiği bir sorun değil; testte zamanlamaya bağlı, önceden var olan bir rastgele hata. Test gevşetilmedi, kök neden ayrı bir açık iş.

## Açık işler
- Sanat kabulü sizde (V-G07). Otomatik test, sanat onayı yerine geçmez.
- Fiziksel Android, FPS ve ısınma ölçülmedi.
- Rol ekranı dışındaki G01 boşlukları (örneğin Beceri ve Kader sekmeleri) ayrı maddeler olarak kaldı.
- 09.1 testindeki rastgele `.km3129screen` hatasının kök nedeni bulundu: test, ikinci seviye ödülü penceresini beklemiyordu; oyun doğru davranıyor. [Ayrıntı](../09.1-Yoldas-Kanat/RAPOR.md#test-kararsızlığının-kök-nedeni-05122026-v18-üzerinde)
