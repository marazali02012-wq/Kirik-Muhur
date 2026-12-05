# FBX18 — Kule büyük boss'u Mühür Devi için 3D atlas (V18)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V17 `f45f98a8…` → V18 `2b259175d786bfd874f0426fd19ebebc90ce6963bbad2bb96aec0db169987de1` ([paket](../../releases/FBX18-Kule-Muhur-Devi-V18/BIRLESTIRME.md)) |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_muhur_devi.py): `KM_CAST_ART`'a tek yeni model (`muhur-devi`), bir kapsam işlevi (`kmGiantTowerDef`) ve bir çizim kancası. Ters çevirme V17'ye bayt bayt dönüyor. 33/33 JS sözdizimi temiz. |
| Ana dosya | Ana `index.html`, kayıt anahtarı, Play ve canlı sürüm **değişmedi**. Denge, ödül, kayıt ve kat verisi değişmedi; yalnız savaş çizimi. |
| Durum | **Test adayı, sanat onayı sizde.** Kullanıcı onayı olmadan ana oyuna eklenmez. |

## Kapsam (FACT CHECK)
- Kule'de her 5. kat büyük boss. 4 dev sırayla döner: Mühür Devi, Taş Yargıcı, Köz Hükümdarı, Ufuk Kolosu.
- Son üçü zaten 3D atlas kullanıyor (Mühür Kolosu, Kül Lordu, Kadim Kolos). Kat 1–3 askerleri de 3D (Kemik Nöbetçisi, Gölge Bıçağı, Rün Askeri).
- **Mühür Devi** (görsel `tower`; kat 5, 25, 45 … 485, toplam 25 kat) hâlâ kodla kutulardan çizilen eski modeli (`km3111Model`) kullanıyordu. Bu iş yalnız bu 25 katı kapsar.
- Kat seçim portresi (`km3106Portrait`) değişmedi; kapsam dışında bırakıldı.

## Drive FBX kaynakları — kullanılabilir mi? (RED TEAM)
1. **Ortak FBX Animasyon Arşivi, 06 Quaternius Büyük Canavarlar.** 16 model (Orc, Yeti, Demon, MushroomKing, Ninja…), CC0, lisans dosyası ZIP içinde.
   - Başsız Chromium'da three.js FBXLoader ile render edildi.
   - **Sonuç: bu boss için kullanılmadı.** Paketin adı "Ultimate Platformer Pack". Modeller büyük yuvarlak gözlü, çizgi film tarzında. Oyundaki özgün low-poly 3D kadronun (Kolos, Kül Lordu, Rün Askeri) yanında belirgin tarz çatışması yaratıyor (bkz. denetim paftaları).
   - Ayrıca FBXLoader ile saldırı ve yürüme pozlarında el, ayak ve silah parçaları gövdeden kopuyordu. Güvenilir dönüşüm ayrıca Blender ile yapılmalı.
2. **"FBX Orijinal" klasörü** (32 FBX + 2 paket, envanter JSON okundu). Adlar Mixamo animasyonlarına benziyor; kaynak ve lisans kaydı yok. ZIP'ler ~17 MB ve Drive bağlayıcısının 10 MB indirme sınırını aşıyor. Kullanılmadı.
3. **Seçilen yol:** önceki kule bosslarıyla aynı yöntem. Blender'da özgün model, aynı kamera, ışık ve 8 yön ([muhurdevi.py](3d/muhurdevi.py), [Rün Askeri hattı](../FBX15-Q01-Kule-Run-Askeri/3d/) yardımcılarını kullanır).
   - Ödünç varlık yok.
   - Eski modelin kimliği korundu: mor levha zırh (`#6c4a86`), altın üçlü taç, eflatun kenarlar, göğüste menekşe mühür taşı.
   - Ekstra: sırtta mühür tableti, omuzlarda kristal sivriler. Uzun etek ve pelerin yok.
   - Ortam: Blender 5.3 (`bpy`, Python 3.13), Workbench, Mesa EGL.

## Model
- [muhur-devi.glb](3d/muhur-devi.glb): SHA-256 `4e9a9ff2f073f1a6d122bc443fec84eb1579764ece57fee20d4d554a1210dff9`, 2.662 üçgen, 8 animasyon. Khronos glTF doğrulayıcı: **0 hata, 0 uyarı** ([sonuç](3d/khronos.json)).
- Atlas: 8 yön × 6 hareket. Kare sayıları: bekleme 4, yürüme 4, saldırı 4, büyü hazırlığı 4, darbe 2, ölüm 4. Toplam 176 kare, kenar kırpması 0.
- Kare boyutu 216 px. Diğer bosslar 144 px kullanıyor. İlk denemede 144 px kare 229 px'e büyütülünce bulanıktı; bu yüzden 1,5 kat çözünürlük. HTML +1,24 MB.
- Ölüm karesi 1,38 kat geniş kamerayla çekilip aynı oranda büyütülüyor (Mühür Kolosu ile aynı sistem, ölçüldü: 155/112 = 1,38).

![atlas](gorsel/muhur-devi-atlas.jpg)

## Görsel denetim — bulunan ve düzeltilenler
1. **Renk:** ilk render çok koyuydu (renkler iki kez gama düzeltmesinden geçmişti) ve mor neredeyse siyah görünüyordu. Mevcut kadro gibi doğrudan değer kullanıldı, mor doygunluğu artırıldı.
2. **Netlik:** 144 px kare bulanıktı. 216 px'e çıkarıldı.
3. **Hata yakalandı:** çözünürlük satırına eklenen yorum, satırın kalanını yorum yaptı ve kareler 1920×1080 çıktı. Yamadaki kenar kırpma kontrolü bunu yakaladı ve yama yazılmadı; satır düzeltildi.
4. **Kalan sanat farkı:** yeni dev, eski kodla çizilen modelden daha az parlak ve daha az doygun mor. Göğüs mühür taşı açık eflatun, neredeyse beyaz okunuyor. Bu sizin onayınıza açık.

## TEST
[test_muhur_devi.cjs](test_muhur_devi.cjs): aynı oturum V17 (önce) ve V18 (sonra) üzerinde ayrı ayrı çalıştırıldı.
- Ortam: Chromium, dokunmatik; 320×568, 360×800, 393×852, 412×915; sentetik profil.
- Giriş: gerçek Kule lobisinden Kat 5'e "Mücadele Et" ile giriliyor.
- Sonuç: **13/13** her boyutta ([320](sonuc-320.json) · [360](sonuc-360.json) · [393](sonuc-393.json) · [412](sonuc-412.json)).

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Kat 5 açılıyor: büyük boss, görsel `tower`, Mühür Devi | ✓ | ✓ | ✓ | ✓ |
| Lobide yatay taşma yok | ✓ | ✓ | ✓ | ✓ |
| V17'de 3D atlas yok, eski model çiziliyor (RED yeniden üretildi) | ✓ | ✓ | ✓ | ✓ |
| Boss istatistikleri V17 ile aynı (HP, saldırı, savunma, hız, konum) | ✓ | ✓ | ✓ | ✓ |
| 176 karenin hepsi oyun çizicisiyle dolu çiziliyor | ✓ | ✓ | ✓ | ✓ |
| Savaşta `muhur-devi` çiziliyor | ✓ | ✓ | ✓ | ✓ |
| Yürüme, saldırı, darbe ve büyü hazırlığı da yeni atlasla | ✓ | ✓ | ✓ | ✓ |
| Başka kimlik veya kopya kat tanımı devi çizmiyor | ✓ | ✓ | ✓ | ✓ |
| Kat 10 Mühür Kolosu, Kat 3 Rün Askeri, Kat 1 Kemik Nöbetçisi V17 ile aynı | ✓ | ✓ | ✓ | ✓ |
| Kapsam tam olarak 25 Mühür Devi katı (5…485) | ✓ | ✓ | ✓ | ✓ |
| Atlas yüklenemezse eski çizim devreye giriyor | ✓ | ✓ | ✓ | ✓ |
| Gerçek öldürme: zafer, ödül farkı V17 ile aynı, ölüm atlası çiziliyor | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

### Önce (V17) / sonra (V18)
![360](gorsel/once-v17-sonra-v18-360.jpg)

Diğer boyutlar: [320](gorsel/once-v17-sonra-v18-320.jpg) · [393](gorsel/once-v17-sonra-v18-393.jpg) · [412](gorsel/once-v17-sonra-v18-412.jpg)

## Gerileme (V18)
Hepsi V18 üzerinde, 360×800, Chromium:

| Set | Sonuç |
|---|---|
| 08.1 malzeme · 08.2 yıldız rengi · 09.1 yoldaş/kanat | 35/35 · 32/32 · 31/31 |
| 11 Kule 500/Peri · 11.1 Kaynak · XP Arenası · XP Zindanı · Zindan bileti | 19 · 13 · 19 · 19 · 19 (hepsi tam) |
| 12.1 çevrim dışı · 12.2 günlük av · 10.1 Uçan Ayakkabı | 20/20 · 22/22 · 21/21 |
| V15 bozuk niyet · V16 giriş iadesi (tüm tarayıcı kapanışı) | 20/20 · 13/13 |
| Eski VM (3.224–3.238) | [50/50](legacy-vm-v18.tap) |
| PvE yenilgi HUD (360 ve 393) | `0/237`, `0%`; hata yok |

## Açık işler (dürüst durum)
- **Sanat onayı sizde.** Otomatik test sanat kabulü yerine geçmez. Tripo kuralları gereği onay olmadan ana oyuna eklenmez.
- Kat seçim portresi hâlâ eski kod modelini gösteriyor. Bu ayrı bir madde; onaydan sonra aynı atlasla bağlanabilir.
- Fiziksel Android, FPS, ısınma ve 216 px atlasın bellek etkisi cihazda **ölçülmedi**. Oyun önbelleği atlas pikseli sınırı (3,4 M) içinde: bir hareket 1,49 M piksel.
- Kung Fu Saga referansı bu turda yeniden incelenmedi. Ölçek önceki kule boss raporlarındaki referans incelemesine dayanıyor. Replica Diff aracı yok; önce/sonra karşılaştırması elle yapıldı.
- Quaternius CC0 canavarlar tarz uyumsuzluğu nedeniyle bu boss'ta kullanılmadı. Mixamo benzeri FBX'lerin kaynağı ve lisansı doğrulanmadı.
