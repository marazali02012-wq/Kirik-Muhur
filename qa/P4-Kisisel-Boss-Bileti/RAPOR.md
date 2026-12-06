# P4 Kişisel boss bileti ve 2 bilet giriş koşulu — doğrulama ve iki ekran düzeltmesi (V24)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5–6 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V23 `82211a0f…` → V24 `ab7d0fd7a51dcc31ef523f50b65b612bb000450eb7118e284a6e7f65f0900a9c` ([paket](../../releases/P4-Kisisel-Boss-V24/BIRLESTIRME.md)) |
| Kaynak | [Kullanıcı komutu](../../docs/KOMUT_EKSIK_SISTEMLER_05122026.md) P4: "Kişisel boss bileti ve 2 bilet giriş koşulu: mevcut kontrolleri doğrula, günlük kaynağı/ganimeti/hakları birbirinden ayır." |
| Değişiklik | [patch_boss_screen.py](patch_boss_screen.py): 2 çapa (1 metin, 1 CSS), ters çevirme V23'e bayt bayt dönüyor, 33/33 JS temiz.<br>Bilet, hak, ganimet ya da kart kuralı **değişmedi**. |
| Ana dosya | Ana `index.html`, kayıt anahtarı ve canlı sürüm değişmedi. |

## Doğrulanan mevcut kurallar (V23'te zaten doğru)
Mühür Denemesi (bireysel boss):

| Kural | Değer |
|---|---|
| Günlük hak | 3, kaydı `bossLife` |
| Günlük boss bileti | 6, kaydı `bossWallet` |
| Girişte harcanan | 2 bilet + 1 hak, birlikte ve dövüşten önce |
| Zafer ödülü | 35 altın, 3 toz, Çırak Miğfer; günün ilk zaferinde 1 yenileme kartı |
| Yenilgi | hak ve bilet gider, ödül yok |
| Ayrım | hak ve bilet ayrı sınırlar: 1 bilet + 3 hak ile giriş yok; 6 bilet + 0 hak ile de giriş yok |
| Yenileme kartı | Kül Lordu'nun 60 dakikalık yeniden doğuşunu sıfırlıyor |
| Saat geri alınırsa | giriş kapanıyor |

Kayıtlar yeniden yüklemede korunuyor.

## Testte bulunan iki hata (V23 → V24)
1. **Yanlış kural yazısı:**
   - Boss ekranı "Çanta doluysa ekipman altın ve toza dönüşür" diyordu.
   - Gerçek ödül kodu (`km3107Grant` → `km200Place`) çanta doluyken eşyayı **Ödül postasına** gönderiyor. Testte miğfer postaya gitti, dönüştürme olmadı.
   - Yazı gerçek kurala çevrildi: "Çanta doluysa ekipman Ödül postasına gider."
2. **Dokunma hedefi:**
   - "MÜCADELE ET" 360 px'te 42 px yüksekliğindeydi.
   - "MÜCADELE ET", "YENİLE (1 KART)" ve "MÜHÜR KULESİ →" düğmelerine en az 44 px verildi.

![önce/sonra](gorsel/once-v23-sonra-v24.jpg)

## TEST
[test_personal_boss.py](test_personal_boss.py) gerçek dokunuşla ilerliyor: ZİNDAN → BOSS → Bireysel/Elit → MÜCADELE ET ve YENİLE (1 KART).
- Zafer: düşmanlar 1 canda tutuldu (11.1 yöntemi).
- Yenilgi: oyunun kendi ölüm yolu.
- Zaman: test başında ertesi gün 10.00 TSİ'ye kaydırıldı.

**Sonuç:** V23 [13/15](sonuc-v23-once-360.json) (iki hata yukarıda) → V24 **15/15 × 4 boyut**: [320](sonuc-320.json) · [360](sonuc-360.json) · [393](sonuc-393.json) · [412](sonuc-412.json).

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Gün başı 3/3 hak, 6/6 bilet, ekran kuralı, düğme ≥44 px, taşma yok | ✓ | ✓ | ✓ | ✓ |
| Giriş: 2 bilet ve 1 hak birlikte düşüyor | ✓ | ✓ | ✓ | ✓ |
| Zafer: gösterilen ganimet ve 1 yenileme kartı | ✓ | ✓ | ✓ | ✓ |
| İkinci zafer: ikinci kart yok; çanta dolu → Ödül postası | ✓ | ✓ | ✓ | ✓ |
| Ekran yazısı gerçek çanta-dolu kuralıyla aynı | ✓ | ✓ | ✓ | ✓ |
| Yenilgi: hak ve bilet gidiyor, ödül yok | ✓ | ✓ | ✓ | ✓ |
| Hak ve bilet bitti: düğme kapalı, zorla giriş reddi | ✓ | ✓ | ✓ | ✓ |
| Ertesi gün 3/3 hak ve 6/6 bilet | ✓ | ✓ | ✓ | ✓ |
| 1 bilet + 3 hak: "Giriş bileti yetersiz", red | ✓ | ✓ | ✓ | ✓ |
| 6 bilet + 0 hak: red (iki sınır ayrı) | ✓ | ✓ | ✓ | ✓ |
| Kül Lordu gerçek zafer → 60 dk; YENİLE kartı harcıyor, boss hazır | ✓ | ✓ | ✓ | ✓ |
| Sayaç yokken kart kullanılamıyor | ✓ | ✓ | ✓ | ✓ |
| Saat geri alındı: red, kayıt aynı | ✓ | ✓ | ✓ | ✓ |
| Yeniden yükleme: hak, bilet, kart, zafer kalıcı | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

**Sınır:** girişteki kayıt reddi denenmedi. Giriş, localStorage ya da IndexedDB kopyalarından biri yazılınca geçerli sayılıyor (`km390Checkpoint`). Bu tasarım P0 kayıt sürümlerinde ayrıca test edildi.

## Gerileme (V24, 360)
- 08.1 35 · 08.2 32 · 09.1 32.
- Kule 19 · Kaynak 13 · XP Arenası 19 · XP Zindanı 19 · Bilet 19.
- 12.1 20 · 12.2 22 · 10.1 21.
- Niyet 20 · İade 13 · VM [50/50](legacy-vm-v24.tap) · HUD `0/237`.
- Akın 13/13 · G01 13/13 · G04 V21 11/11 · G04 V20 18/18 (aşağıdaki test düzeltmesinden sonra).

## G04 testinde tarih hatası (kök neden ve düzeltme)
- **Belirti:** gece yarısından sonra `test_reward_centre.py` **V23'te de** 15/18 verdi; yani V24 değişikliğinden bağımsız.
- **Kök neden 1:** profilde 5 Aralık'tan kalmış, alınmamış bir giriş ödülü var (`event131.day=20792`). Oyun bunu sonraki her gün doğru biçimde "süresi geçti" listesine yazıyor; test, listenin boş başlayacağını varsayıyordu. Test bu yüzden yalnız profilin oluşturulduğu gün geçiyordu.
- **Kök neden 2:** pazar günü çalışınca "ertesi gün" adımı yeni haftaya geçiyordu.
- **Düzeltme:**
  - Açılıştaki mevcut kayıtlar başlangıç noktası alınıyor. Test kendi ürettiği tam 3 kaydı birebir arıyor; beklenti gevşetilmedi.
  - Test her zaman salı 10.00 TSİ'de başlıyor.
- **Sonuç:** V23 ve V24'te 18/18 ([sonuç](../G04-Odul-Merkezi/sonuc-v24-tarih-duzeltmesi-360.json)).

## Durum: KONTROLLU_TEST_GECTI (fiziksel onay bekliyor)
- **Açık:** kişisel boss ganimet tablosunun ileri kademeleri ve öneri gücü (denge onayı).
- **Açık:** fiziksel Android.
