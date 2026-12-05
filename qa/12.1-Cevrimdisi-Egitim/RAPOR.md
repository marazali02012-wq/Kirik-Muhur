# 12.1 Çevrim dışı eğitim (V10)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V9 `30ad1b0b…` → V10 `a7bdaafd…` ([paket](../../releases/12.1-V10-Cevrimdisi/BIRLESTIRME.md)) |
| Karar | Kullanıcı "Devam" dedi: önerilen değerler. Sayılar tek tabloda (`KM121`). |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_offline_training.py). 31/31 JS sözdizimi temiz. |

## Önceki durum (KÖK NEDEN)
Etkinlik › Günlük ekranında "Çevrim dışı eğitim henüz kapalı" yazıyordu. Eski menü kaydı "Mekanik hazırlanıyor" diyordu. Kayıtta süre alanı, ödül ve saat koruması yoktu.

## Kurallar (önerilen değerler)
- Sv 10'da açılır.
- Süre yalnız oyun kapalıyken veya arka plandayken birikir. İki kalp atışı/kayıt arasında en az 5 dakika boşluk olmalıdır. Oyun açıkken birikmez.
- Tavan 20 saattir (referans değeri, KFS-E23).
- Dakika başı XP = ⌊Sv × 95 / 800⌋ (en az 1). Tam 20 saat, o seviyenin yaklaşık 1,5 seviyelik XP'sidir. Sv 500'den sonra Peri eğrisi kullanılır. Peri tavanında toplama kapanır.
- Toplama tek **sıkı kayıt** ile yapılır. Kayıt başarısız olursa seviye, XP, Peri ve bekleyen süre geri alınır.
- Cihaz saati geri alınırsa süre birikmez ve çapa geriye gitmez. Toplama, zindan/arena XP'si ile aynı `km3132Blocked` korumasıyla reddedilir.
- Saat ileri alınırsa kazanç 20 saatle sınırlıdır. Saat geri getirilince çapa gelecekte kalır. Bu yüzden hile, sonraki birikimi aynı miktarda geciktirir.
- `off121` alanı olmayan eski kayıtlar yüklendiği anda çapa alır. Geriye dönük ödül verilmez.
- Zindan/kule koşusunda çapa koşu anlık görüntüsünde ilerletilir. Savaş süresi çevrim dışı sayılmaz.

Uygulanmayanlar (gerçek kaynak yok, sahte sistem eklenmedi):
- 1,5× EXP iksiri (1 saat) ve Farm Kartı ile süre yükleme.
- İki cihaz/sunucu saati doğrulaması. Bu iş 14.x sunucusuna bağlı.

## TEST
[test_offline_training.py](test_offline_training.py), Chromium, dokunmatik 360×800 ve 393×852, sentetik profil, gerçek yeniden açılış. Saat, oyun kayıt anahtarı dışında tutulan bir QA kaydırmasıyla değiştirildi. Kaydırma yalnız sayfa kapalıyken uygulandı.

| Kontrol | 360 | 393 |
|---|---|---|
| Sv 10 altında birikme yok | geçti | geçti |
| Etkinlik › Günlük kartı gerçek (0:00/20:00, kural metni, "henüz kapalı" yok) | geçti | geçti |
| Boş ekran: 0:00 / 20:00, düğme kapalı, taşma yok | geçti | geçti |
| Oyun açıkken 3 dk birikmiyor | geçti | geçti |
| 2 saat kapalı → açılışta 120 dk; ekranda 2:00 ve tam XP; oran formülü | geçti | geçti |
| RED: toplamada kayıt reddi → XP/seviye aynı, 120 dk korunuyor | geçti | geçti |
| Toplama tam oran×dk XP veriyor, süre sıfırlanıyor; ikinci dokunuş yok; yeniden açılışta çift toplama yok | geçti | geçti |
| 30 saat kapalı → 20 saat | geçti | geçti |
| RED: saat 10 saat geri → birikme yok, çapa gelecekte, düğme kapalı, `km121Claim` reddi | geçti | geçti |
| Saat düzelince çapa ilerliyor, tavan 20 saat, toplama oran×1200 | geçti | geçti |
| Alanı olmayan eski kayıt + 5 saat → geriye dönük ödül yok | geçti | geçti |
| 6 dk kalp atışı boşluğu (arka plan) → 6 dk | geçti | geçti |
| Sayfa hatası | 0 | 0 |
| Toplam | **20/20** | **20/20** |

Regresyon V10'da yapıldı:
- XP zindanı zorlukları 19/19 (393).
- Kule 500 ve Peri 19/19 (393).
- Pet/binek/kanat 31/31 (393).
- Arşiv VM 50/50 ([TAP](legacy-vm-v10.tap)).

Test düzeneği notu: ilk koşuda saat kaydırması sayfa açıkken yapıldı. Bu yüzden `pagehide` kaydı ileri saatle çapayı ilerletti ve 30 saat testi 0 verdi. Bu durum, saat ileri giderken oyunun açık olması anlamına gelir ve doğru davranıştır. Test, kaydırmayı sayfa kapandıktan sonra uygulayacak şekilde düzeltildi.

## /GÖRSEL-DENETİM
- [Özet: 2 saat, toplandı, saat geri (393 ve 360)](gorsel/egitim-ozet.jpg)
- [Etkinlik kartı 393](gorsel/etkinlik-kart-393.jpg)

Mevcut parşömen kart, altın düğme ve başlık dili korundu. Kilitli düğme soluk görünüyor, saat uyarısı iki satırda okunuyor ve yatay taşma yok.

## FACT CHECK
- Referans: depo kaydı KFS-E23/E24 (20 saat; 1,5×/1 saat iksir).
- Kung Fu Saga Play sayfası bu tur yeniden okunmak istendi. Sayfa otomatik okuyucuya yalnız 158 karakterlik bir gezinti iskeleti döndürdü; açıklama okunamadı. Yeni kanıt yok.

## Sınırlar
- **Fiziksel Android yapılmadı.** Android'de arka plana alma ve bildirim davranışı gerçek cihazda ölçülmedi.
- Denge: Sv35'te 20 saat = 4.800 XP (Sv35 seviye ihtiyacı 3.325). Doğal 1→500 eğrisiyle birlikte ayarlanacak.
