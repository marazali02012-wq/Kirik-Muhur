# P1 Akın — temizlenmiş mahzenlerin hızlı tamamlanması (V23)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V22 `1787949a…` → V23 `82211a0f051f236066f05224f45d7117b920993cd0d59fbc2e35ae6164059268` ([paket](../../releases/P1-Akin-V23/BIRLESTIRME.md)) |
| Kaynak | [Kullanıcı komutu](../../docs/KOMUT_EKSIK_SISTEMLER_05122026.md) P1: "Akın bileti / daha önce temizlenmiş uygun içeriklerin hızlı tamamlanması; gerçek giriş hakkı, tek ödül ve bilet kaydı."<br>ANA_DUZEN F10: "yalnız gerçek zafer ve hak tüketimiyle; XP/ödül açığı yok". |
| Referans | `referans/kung-fu-saga` dalındaki yazılı ekran kayıtları:<br>• 098: "Hızlı Akın / Görevi kabul et";<br>• 099: akın maliyeti, kalan hak ve miktar seçimi, VIP şartı alınmaz;<br>• 163: Akın Bileti eşyası, kaynakları ve bağlı altın fiyatı.<br>Ekranların JPEG dosyaları GitHub'a ya da Drive'a yüklenmemiş; yalnız metin kayıtları var. |
| Değişiklik | [patch_sweep.py](patch_sweep.py): 2 çapa, ters çevirme V22'ye bayt bayt dönüyor, 33/33 JS temiz.<br>Yeni ödül, sayı ya da kayıt alanı **yok**. |
| Ana dosya | Ana `index.html`, kayıt anahtarı, Play ve canlı sürüm değişmedi. |

## Önce (V22)
Hazine Mahzeni ve Demir Mahzen'de tek yol "MÜCADELEYE GİR" idi. Her hak için 180 saniyelik dövüş gerekiyordu, hızlı tamamlama yoktu ([V22 RED](sonuc-v22-baseline-360.json)).

## Uygulama
**Kapsam:** ödülü sabit olan ve girişten önce gösterilen iki mahzen (Hazine Mahzeni, Demir Mahzen) için "HIZLI AKIN" düğmesi.

**Açılma koşulu:**
- O mahzende en az bir gerçek zafer kaydı (`bossLife.wins>0`) olmalı.
- Günlük hak kalmış olmalı (`km3102Access`).
- Saat geri alınmamış olmalı.

**Tüketim ve kayıt:**
- Tam olarak 1 günlük hak düşer (`km3101Reserve`).
- Zafer kaydı oluşur (`km3101Won`), gerçek zaferle aynı.

**Ödül:**
- Zaferin kendi işlevi kullanılır (`km3107Grant`): aynı altın ve ruh tozu.
- Demir Mahzen'de aynı 10 yuva sırası ve aynı K/nadirlik geçerli. Çanta doluysa eşya Ödül postasına gider.
- Günlük "Mücadele zaferi" etkinlik sayımı gerçek zaferdeki gibi işler.

**Kayıt güvenliği:**
- Tek katı kayıt yapılır.
- Kayıt yazılamazsa hak, altın, toz, çanta, posta, eşya sırası ve etkinlik geri alınır; üretilen eşya tanımı silinir.

**Ekran:** sonuç "Son akın: +470 altın, +22 ruh tozu" biçiminde gösterilir, düğme "hak yok" olarak kapanır. Henüz zafer yoksa düğme "önce 1 zafer" yazısıyla kapalı durur.

**Uygulanmayanlar (onay gerekli, BEKLIYOR):**
- Akın Bileti eşyası; kaynakları, fiyatı ya da günlük adedi bir ekonomi kararı.
- Miktar seçimi (birden çok hakkı tek dokunuşta harcama).
- XP Arenası ve XP Zindanı akını: ödül oyuncunun dövüşteki öldürmesine bağlı, hızlı tamamlama için bir XP değeri seçmek denge kararı.

## TEST
- [test_sweep.py](test_sweep.py): **13/13 × 4 boyut**. Sonuçlar: [320](sonuc-320.json) · [360](sonuc-360.json) · [393](sonuc-393.json) · [412](sonuc-412.json).
- **Gerçek dövüşler:**
  - Hazine Mahzeni, ekrandaki "MÜCADELEYE GİR" düğmesiyle.
  - Demir Mahzen, oyunun başlatma işleviyle.
  - Düşmanlar 1 can ile tutuldu, otomatik savaş kazandı (11.1 yöntemi).
- **Zaman:** test, gece yarısına denk gelmemek için sayfa açılışında ertesi gün 10.00 TSİ'ye kaydırıldı.

| Kontrol | 320 | 360 | 393 | 412 |
|---|---|---|---|---|
| Hiç zafer yok: HIZLI AKIN kapalı ("önce 1 zafer") | ✓ | ✓ | ✓ | ✓ |
| Hiç zafer yok: zorla çağrı reddedildi, hiçbir değer değişmedi | ✓ | ✓ | ✓ | ✓ |
| Gerçek zafer sonrası: akın açık, 1/2 hak, düğme ≥44 px, taşma yok | ✓ | ✓ | ✓ | ✓ |
| Akın, gerçek zafer ödülünün aynısını veriyor (altın, toz, eşya yok), 1 hak düşüyor, zafer +1 | ✓ | ✓ | ✓ | ✓ |
| Ekran sonucu yazıyor, düğme "hak yok", 0/2 | ✓ | ✓ | ✓ | ✓ |
| Hak yok: zorla çağrı reddedildi, değişiklik yok | ✓ | ✓ | ✓ | ✓ |
| Yeniden yükleme: altın, toz, zafer ve kullanılan hak kalıcı | ✓ | ✓ | ✓ | ✓ |
| Ertesi gün 2/2; kayıt yazma reddedildi: akın iptal, her şey geri alındı | ✓ | ✓ | ✓ | ✓ |
| Tek hak varken arka arkaya iki çağrı: yalnız biri ödendi | ✓ | ✓ | ✓ | ✓ |
| Saat geri alındı: reddedildi, kayıt değişmedi | ✓ | ✓ | ✓ | ✓ |
| Demir Mahzen: gerçek zafer, sonra akın 240/22 ve sıradaki yuva; çanta dolu ise Ödül postası | ✓ | ✓ | ✓ | ✓ |
| Ekran notu posta eşyasını adlandırıyor | ✓ | ✓ | ✓ | ✓ |
| Sayfa hatası yok | ✓ | ✓ | ✓ | ✓ |

![önce/sonra](gorsel/once-v22-sonra-v23.jpg)

Görseldeki sıra soldan sağa:
1. V22: yalnız Gir düğmesi.
2. V23: zafer sonrası akın açık.
3. Akın sonrası: sonuç satırı, hak yok, 0/2.
4. Demir Mahzen.

Görsel denetim: düğme oyunun ikincil kahverengi tarzında ve Gir'in altında. 320 px'te taşma yok.

## Gerileme (V23)
- 08.1 35/35 · 08.2 32/32 · 09.1 32/32.
- 11 Kule 19 · Kaynak 13 · XP Arenası 19 · XP Zindanı 19 · Bilet 19.
- 12.1 20/20 · 12.2 22/22 · 10.1 21/21.
- Niyet 20/20 · İade 13/13 · VM [50/50](legacy-vm-v23.tap) · HUD `0/237`.
- Son sürümler V23 üzerinde: G01 takvim 13/13 · G04 V20 18/18 · G04 V21 11/11.

## P1 "Günlük aktivite puanı" maddesinin denetimi (yeni kod yok)
Mevcut 3.131 defteri (`km3131`) bu maddenin mekaniğini zaten taşıyor:

| Bölüm | İçerik |
|---|---|
| Etkinlik puanı | Günlük av 12 avda 40, 2 görev teslimi 40, 1 mücadele zaferi 20 (en fazla 100) |
| Günlük basamaklar | 40/80/100 |
| Haftalık | 3 ve 5 giriş, 240 puan |

- G04 (V20/V21) ve G01 (V22) bu defterin üstünde çalışıyor; V13 günlük av emirleri korunuyor.
- Referanstaki farklar (KFS 097/098):
  - Etkinlik listesinde daha çok içerik puan veriyor.
  - Basamaklar 20/50/90/130/180.
  - 20 turlu ödül görevi var.
- Bunların hepsi yeni puan ve ödül değeri demek; denge kararı olduğu için **BEKLIYOR (onay)**. Önerilecek değerler ayrıca işaretlenecek, uygulanmadı.

## Durum: KONTROLLU_TEST_GECTI (fiziksel onay bekliyor)
- **BEKLIYOR:** Akın Bileti ekonomisi, miktar seçimi ve XP akını (onay).
- **BEKLIYOR:** fiziksel Android.
