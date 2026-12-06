# 12.2 Günlük av emirleri (V13)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V12 `5afc79d8…` → V13 `1ff98dc8…` ([paket](../../releases/12.2-V13-Gunluk-Av/BIRLESTIRME.md)) |
| Karar | Kullanıcı "Listeden devam bitir hepsini" dedi: önerilen değerler (`KM122`). |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_daily_hunt.py). 33/33 JS sözdizimi temiz. |
| Referans | Kung Fu Saga Play sayfası bu tur iki adresle okundu; yine yalnız 158–174 karakterlik gezinti iskeleti döndü, açıklama okunamadı. Yeni kanıt yok. |

## Önceki durum
Etkinlik › Günlük'te yalnız genel "Günlük av: 12 düşman" sayacı vardı. Eski Etkinlik notu "Günlük av henüz uygulanmadı" diyordu. Menüdeki "Günlük av ve görevler" maddesinin gerçek kuralı yoktu.

## Uygulama
| Değer (önerilen) | |
|---|---|
| Açılış | 1. ana görev (günlük planla aynı) |
| Emirler | Her gün Türkiye saatiyle 00.00'da en çok 3 emir. Havuz, oyunda gerçekten doğan ve bölgesi açık yaratıklar: Gölge/Ruh Ormanı (0), Taş Nöbetçi/Kırık Tapınak (2), Diken Kurdu/Ruh Ormanı (10), Kül Kıvılcımı/Kül Geçidi (10). Güne göre döner, gün içinde sabit; yeni bölge ertesi gün katılır. |
| Hedef | 6 / 8 / 10 av, yalnız yazılı bölgede; boss ve hikâye yaratıkları sayılmaz |
| Ödül (tek sefer) | altın = yaratık altını × hedef × 2; ruh tozu 2/4/6; XP = ⌊Sv×95×(0,10/0,15/0,20)⌋ + yaratık XP × hedef ("yan" XP; normal av bütçesini tüketmez) |
| Avla | Kahraman bölgeye kendisi yürür, gelişim avıyla aynı otomatik savaşı yapar, bölge boşalınca yeniler, emir dolunca durur. Görev düğmesi, yan görev, harita rotası, gelişim avı, zindan girişi veya manuel mod avı iptal eder. Av kaydedilmez, yeniden açılışta kendiliğinden başlamaz. |
| Kayıt | `hunt122` alanı. Ödül tek sıkı kayıtla; kayıt hatasında altın, toz, XP, seviye ve emir geri alınır. Cihaz saati geri alınınca sayma ve ödül durur. Bozuk alan temizlenir. |

Ek: menü kuralı `daily` gerçek ("Av emirleri x/3 · 00.00 yenilenir"); eski "henüz uygulanmadı" notu kaldırıldı.

## Kök neden ve düzeltmeler (geliştirme sırasında)
- İlk tasarımda emir kartında "Haritada" düğmesi vardı. Oyun tamamen otomatik ve manuel saldırı yok; bu yüzden emir oyuncu tarafından yerine getirilemiyordu (sahte sistem riski). Gerçek "Avla" otomatik av eylemi eklendi.
- İlk görsel denetimde HUD "ANA GÖREV" ve bölge içinde takılı "HARİTA ROTASI" gösteriyordu. Kök neden: durum satırı her kare yeniden yazılıyor ve bölge içi rota ancak hedef noktaya 48 px yaklaşınca temizleniyordu. Av denetimi rota denetiminden önceye alındı, doğru bölgede rota bırakılıyor; durum satırı ve başlık av emrini gösteriyor.

## TEST
[test_daily_hunt.py](test_daily_hunt.py), Chromium, dokunmatik 360×800 ve 393×852, sentetik profil (Sv35, 16 görev). Gerçek dokunuş: ETKİNLİK › Günlük › Avla / Al, görev düğmesi. Emir, gerçek yürüyüş ve otomatik savaşla doldu.

| Kontrol | 360 | 393 |
|---|---|---|
| 1. görevden önce kilitli; havuz gerçek doğumlarla aynı | geçti | geçti |
| Bozuk alan (hikâye bossu, negatif sayı, sahte alındı) temizlendi | geçti | geçti |
| 3 emir, güne göre dönüş, 6/8/10 | geçti | geçti |
| Kartlar gerçek, "Avla", "henüz uygulanmadı" yok, yatay taşma yok | geçti | geçti |
| Menü kuralı gerçek | geçti | geçti |
| Başka bölgede av sayılmıyor | geçti | geçti |
| Avla: ekran kapanır, HUD av emrini gösterir; görev düğmesi durdurur | geçti | geçti |
| Avla: kahraman başka bölgeden yürüdü, otomatik savaş emri doldurdu, av kendiliğinden durdu | geçti | geçti |
| Hedeften fazla sayılmıyor; kart "Al" | geçti | geçti |
| Ödül formülü; kayıt hatasında tam geri alma | geçti | geçti |
| Tek ödeme, ikinci alma reddi, yeniden açılışta korunuyor | geçti | geçti |
| Saat 2 gün geri: sayma ve ödül reddi | geçti | geçti |
| Ertesi gün: yeni dönmüş emirler, sıfır | geçti | geçti |
| Sayfa hatası | 0 | 0 |
| Toplam | **22/22** | **22/22** |

Regresyon V13 (393): çevrim dışı 20/20, ayakkabı 21/21, kaynak zindanı 13/13, XP zindanı 19/19, kule 19/19, malzeme 35/35, yoldaş 31/31, arşiv VM 50/50 ([TAP](legacy-vm-v13.tap)).

## /GÖRSEL-DENETİM
- [Emirler, av sürüyor, hazır, alındı (393)](gorsel/ozet-393.jpg); 360 kareleri `gorsel/` içinde.
- Mevcut Etkinlik kart düzeni kullanıldı; yeni sanat yok, referans görseli kopyalanmadı.
- Aynı bölgedeki gerçek avlar diğer emre de yazılıyor (Gölge avında Diken Kurdu 5/10); bu doğru davranış.

## Sınırlar
- Emir havuzu bugünkü dört alan yaratığıyla sınırlı; 46 sonrası yeni bölgeler (10.1 açık) gelince havuza eklenmeli.
- Akın Bileti, haftalık av ve kaynak kurtarma yok.
- **Fiziksel Android yapılmadı.**
