# 11.1 Zindan bileti: Mühür Yeşimi Kırığı → Sınav Mührü (V15)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V14 `493397f2…` → V15 `dd4224a4…` ([paket](../../releases/11.1-V15-Zindan-Bileti/BIRLESTIRME.md)) |
| Karar | "Kopya yap demiyorum, referans al; sistem aynı, isimler farklı." KFS-E17, ref 160 (parça → Füzyon › Zindan Bileti → deneme zindanı bileti) ve ref 157 (biletle ek giriş). |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_dungeon_ticket.py). 33/33 JS sözdizimi temiz. |

## Uygulama (özgün adlar)
Referanstaki mekanik korundu; adlar ve görünüm özgün.

| Referans kavramı | Kırık Mühür |
|---|---|
| Yeşim kolye parçası | **Mühür Yeşimi Kırığı** |
| Deneme zindanı bileti | **Sınav Mührü** |
| Füzyon › Zindan Bileti | Füzyon › **Zindan bileti** ekranı |

- **Kaynak:** yenilen her düşmanda %10 (normal av, `killEnemy`). Çevrim dışı eğitimin her tam saati 1 kırık verir. İkisi de XP Zindanı açılınca başlar (3. ana görev + Sv4).
- **Tarif:** 10 kırık + 200 altın = 1 Sınav Mührü. Cüzdan yolu `fusion` ve sıkı kayıt kullanılır; kayıt hatasında kırık, bilet ve altın geri alınır. ÜRET ve HEPSİNİ ÜRET var.
- **Kullanım:** XP Zindanı'nın 2 günlük hakkı bitince her bilet 1 ek giriş verir, günde en çok 2. Biletle giriş günlük hak sayacını değiştirmez; hak ve bilet ayrıdır.
- **Giriş:** bilet, gerçek giriş anlık kaydında düşer. Giriş kaydı yazılamazsa bilet ve günlük kullanım geri verilir. Zorluk seçimi biletle girişte de geçerlidir.
- **Erişim:** XP Zindanı detayında "SINAV MÜHRÜYLE GİR" ve "BİLET ÜRET ›" düğmeleri; ayrıca Füzyon › Zindan bileti.
- **Güvenlik:** cihaz saati geri alınınca düşüş, üretim ve biletle giriş kapanır. Kırık sınırı 999, bilet sınırı 99. Bilinmeyen alanlar temizlenir (`km1103San`).
- **Fark (bilinçli):** referansta parça adedi görünmüyor; burada şeffaflık için kırık adedi gösteriliyor.

## TEST
[test_dungeon_ticket.py](test_dungeon_ticket.py), Chromium, dokunmatik 360×800 ve 393×852, sentetik profil ([seed](seed.json)).
- Gerçek dokunuşlar: Füzyon › Zindan bileti › HEPSİNİ ÜRET / ÜRET ve ZİNDAN › XP Zindanı › SINAV MÜHRÜYLE GİR.
- Düşüş gerçek `killEnemy` yolundan geçer; yalnızca o vuruşta `Math.random` sabitlendi.
- Biletle giriş gerçek bir zaferle bitti.

| Kontrol | 360 | 393 |
|---|---|---|
| closed before the XP dungeon opens | ✓ | ✓ |
| normal kill drops a fragment at 10%, not above | ✓ | ✓ |
| offline claim save failure: fragments rolled back | ✓ | ✓ |
| offline claim: 1 fragment per full hour | ✓ | ✓ |
| craft screen opened from fusion, ÜRET and HEPSİNİ ÜRET (2) | ✓ | ✓ |
| craft save failure: fragments, ticket, gold unchanged | ✓ | ✓ |
| HEPSİNİ ÜRET: 20 fragments + 400 gold -> 2 tickets | ✓ | ✓ |
| 1 fragment left: both buttons closed, says not enough | ✓ | ✓ |
| ÜRET: exactly 1 ticket from 10 fragments | ✓ | ✓ |
| rights left: ticket entry disabled, says use rights first | ✓ | ✓ |
| rights used: normal entry closed, ticket entry open | ✓ | ✓ |
| cancelled entry: ticket and daily count restored | ✓ | ✓ |
| ticket entry: 1 ticket spent, daily right count untouched | ✓ | ✓ |
| ticket run is a real XP dungeon win with XP | ✓ | ✓ |
| 2 ticket entries per day: third disabled and forced entry refused | ✓ | ✓ |
| reload keeps fragments, tickets, daily use | ✓ | ✓ |
| clock back: no drop, craft refused, no ticket entry | ✓ | ✓ |
| next day: ticket use resets, tickets kept | ✓ | ✓ |
| no page errors | ✓ | ✓ |
| Toplam | **19/19** | **19/19** |

İlk koşuda testin kendi hatası bulundu: 11 kırıkla HEPSİNİ ÜRET'e zorla dokunuldu, oysa düğme doğru olarak kapalıydı. Test düzeltildi; oyun kodu değişmedi.

Regresyon V15 (360):

| Test | Sonuç |
|---|---|
| XP Arenası | 19/19 |
| XP zindanı | 19/19 |
| Günlük av | 22/22 |
| Çevrim dışı | 20/20 |
| Ayakkabı | 21/21 |
| Kaynak zindanı | 13/13 |
| Kule | 19/19 |
| Malzeme | 35/35 |
| Yoldaş | 31/31 |
| Arşiv VM | 50/50 ([TAP](legacy-vm-v15.tap)) |

## /GÖRSEL-DENETİM
- Ekran görüntüleri (360; aynı adlarla 393 de var):
  - [Üretim ekranı](gorsel/360-bilet-uret.jpg)
  - [Üretildi](gorsel/360-bilet-uretildi.jpg)
  - [Hak varken](gorsel/360-zindan-hak-var.jpg)
  - [Biletle giriş](gorsel/360-zindan-biletle.jpg)
  - [Zafer](gorsel/360-bilet-zafer.jpg)
- Taşma yok. Mevcut ekran kalıbı kullanıldı; referans görseli kopyalanmadı.
- Görsel denetimde bulunan metin hatası: "her yenilgide %10", oyuncunun kaybettiği an gibi okunuyordu. "yenilen her düşmanda %10" olarak düzeltildi, sonra tüm testler yeniden koştu.
- Kung Fu Saga Play sayfası (`com.rxsjus.an.watt`) bu tur gerçek içerik döndü. Bulunanlar: başlık ve kısa açıklama "Dark Wukong"; metinde "zindan" bir kez geçiyor. Yeşim, bilet ve füzyon ayrıntısı yok, bu yüzden kaynak hâlâ repo referans kayıtları (ref 157, 160).

## Sınırlar
- Kişisel boss bileti (girişte 2 adet → kişisel boss ganimeti) açık.
- Kırık düşüş oranı ve fiyatı önerilen değerler; 1→500 ekonomi eğrisiyle birlikte gözden geçirilmeli.
- **Fiziksel Android yapılmadı.**
