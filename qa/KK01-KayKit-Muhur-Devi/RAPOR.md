# KK01 — Mühür Devi KayKit tarzında (V19)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V18 `2b259175…` → V19 `d8dd64e0924def597ad5f1c1b4a67b1c4ecf23e6608b0bcb66face4fcc3742a2` ([paket](../../releases/KK01-KayKit-Muhur-Devi-V19/BIRLESTIRME.md)) |
| Kullanıcı isteği | "Kiykat çizgilerini kullan" → Mühür Devi "KayKit ile yeniden yap"; "hazırları kullan, lazım olursa parçaları kullan". |
| Kaynak | KayKit Character Pack: Adventurers 1.0, `Knight.glb` (CC0, Kay Lousberg). Kaynak: GitHub `KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0`. Model, doku ve animasyonlar KayKit'in kendisi. |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_kaykit_devi.py): V18 Mühür Devi atlası KayKit atlasıyla değişti. Çizim boyu 229 → 294 oldu, çünkü kadraj genişledi; ekrandaki boy V18'e yakın. `kmCastDraw` içine önbellek yedeği eklendi (aşağıda). Ters çevirme V18'e bayt bayt dönüyor. 33/33 JS sözdizimi temiz. |
| Ana dosya | Ana `index.html`, kayıt anahtarı, Play ve canlı sürüm **değişmedi**. Boss istatistikleri ve ödül değişmedi. |

## Yapım ([kaykit_devi.py](3d/kaykit_devi.py), Blender 5.3)
- **İki birleşim denendi:**
  - A: Barbar'ın ayı başlığı ile şövalye.
  - B: Şövalye, 1 elli kılıç ve dikenli kalkan.
  - B seçildi; mühür muhafızı fikrine daha yakın duruyor.
- **Renk** (yalnız doku pikselleri değişti, [doku](3d/muhur-devi-doku.png)):
  - gri zırh → mühür moru;
  - mavi kumaş → mor;
  - koyu deri → mühür altını.
  - Ten rengi korundu.
- **Düzeltilen kırpılmalar:**
  - 2 elli kılıç ilk denemede kadrajdan taşıyordu; 1 elli kılıca geçildi.
  - Ortografik kadraj 5.2'ye, çözünürlük 256 px'e çıkarıldı.
  - En küçük kenar boşluğu 6 px.
- **Animasyonlar** (KayKit'in kendi klipleri): Idle, Walking_A, 1H_Melee_Attack_Chop, Spellcast_Raise, Hit_A, Death_A. 8 yön, 176 kare.

## KÖK NEDEN — 3D modelde ara sıra eski modelin görünmesi (V18'de de vardı)
- **Belirti:** dövüşte animasyon değişirken (ör. yürüme → saldırı) bir iki kare eski kod modeli görünüyordu.
- **Neden:**
  - `kmCastGet` atlası hareket başına ayrı resim olarak çözüyor.
  - Yeni hareketin resmi henüz hazır değilken `kmCastDraw` `false` dönüyordu ve çağıran taraf eski modele düşüyordu.
- **Çözüm:**
  - `KM_CAST_LAST` en son çizilmiş hazır atlası model başına tutuyor (en çok 4 model).
  - Yeni resim çözülene kadar o atlasın ilk karesi çiziliyor.
  - Bu düzeltme tüm 3D kadroyu kapsıyor.
- **Ölçüm** (12 sn gerçek dövüş, oyun içi çizim çağrısı sayımı): V18'de 4 kez eski model ve 4 eksik kare; V19'da 0 ve 0.

## TEST
[test_kk01.cjs](test_kk01.cjs): V17 ve V19 aynı oturumda karşılaştırıldı. Chromium, dokunmatik, sentetik profil. **14/14** (320×568, 360×800, 393×852, 412×915). Sonuçlar: [320](sonuc-320.json) · [360](sonuc-360.json) · [393](sonuc-393.json) · [412](sonuc-412.json).

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Kat 5 Mühür Devi açılıyor (büyük, görsel tower) | ✓ | ✓ | ✓ | ✓ |
| Lobide yatay taşma yok | ✓ | ✓ | ✓ | ✓ |
| V17'de atlas yok, eski model çiziliyor | ✓ | ✓ | ✓ | ✓ |
| Boss istatistikleri V17 ile aynı | ✓ | ✓ | ✓ | ✓ |
| 176 karenin hepsi dolu | ✓ | ✓ | ✓ | ✓ |
| Savaşta `muhur-devi` çiziliyor; yürüme, saldırı, darbe ve büyü hareketleri dahil | ✓ | ✓ | ✓ | ✓ |
| Başka kimlik ve kopya tanım devi çizmiyor | ✓ | ✓ | ✓ | ✓ |
| Kat 10 Kolos, Kat 3 Rün Askeri, Kat 1 Kemik Nöbetçisi değişmedi | ✓ | ✓ | ✓ | ✓ |
| Kapsam tam olarak 25 Mühür Devi katı | ✓ | ✓ | ✓ | ✓ |
| Atlas yüklenemezse eski çizim devreye giriyor | ✓ | ✓ | ✓ | ✓ |
| Gerçek öldürme: zafer ve tek ödül V17 ile aynı, ölüm atlası çiziliyor | ✓ | ✓ | ✓ | ✓ |
| Gerçek savaşta titreme yok (ilk 3D kareden sonra eski model 0 kez) | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

### Önce / sonra (V17 · V18 · V19 · V19 ölüm karesi)
![360](gorsel/once-sonra-360.jpg)

Diğer boyutlar: [320](gorsel/once-sonra-320.jpg) · [393](gorsel/once-sonra-393.jpg) · [412](gorsel/once-sonra-412.jpg)

**Görsel denetim:**
- V19 şövalyesi mor zırhlı ve altın kenarlı; boyu V18'e yakın.
- Ölüm karesi yere düşüş anını gösteriyor, kadraj içinde kalıyor.
- HUD, görev paneli ve beceri düğmeleri değişmedi.

## Gerileme (V19)
Hepsi V19 üzerinde, 360×800, Chromium:

| Set | Sonuç |
|---|---|
| 08.1 malzeme · 08.2 yıldız rengi | 35/35 · 32/32 |
| 09.1 yoldaş / kanat (ödül penceresi bekleme kontrolü dahil) | 32/32 |
| 11 Kule/Peri · 11.1 Kaynak · XP Arenası · XP Zindanı · Zindan bileti | 19 · 13 · 19 · 19 · 19 (hepsi tam) |
| 12.1 çevrim dışı · 12.2 günlük av · 10.1 Uçan Ayakkabı | 20/20 · 22/22 · 21/21 |
| V15 bozuk niyet · V16 giriş iadesi | 20/20 · 13/13 |
| Eski VM (3.224–3.238) | [50/50](legacy-vm-v19.tap) |
| PvE yenilgi HUD | `0/237`; hata yok |

## Açık işler
- Sanat kabulü sizde. V18 (özgün kutu dev) ile V19 (KayKit şövalye) arasında seçim yapılmadı; ikisi de ayrı aday olarak duruyor.
- Kullanıcı kararıyla (05.12.2026, "karakterleri yapma, sistem olaylarını yap") kadronun geri kalanının KayKit'e geçişi **durduruldu**.
- Fiziksel Android, FPS ve ısınma ölçülmedi.
