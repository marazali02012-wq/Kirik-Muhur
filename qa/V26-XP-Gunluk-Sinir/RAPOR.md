# V26: günlük seviye sınırı, sürekli dalga XP Zindanı ve altınla Sınav Mührü (06.12.2026)

**Durum: TEST ADAYI.** Ana `index.html`, ana dal ve canlı sürüm değişmedi. Paket: [releases/P0-V26-XP-Gunluk-Sinir](../../releases/P0-V26-XP-Gunluk-Sinir/BIRLESTIRME.md).

- **Kaynak:** Kung Fu Saga'dan yalnız sistem mantığı alındı (günlük seviye sınırı, süreli dalga zindanı, sınav bileti alımı). Adlar, görseller ve metinler oyunun kendisine ait.
- **Taban:** V25 `9625eaef…`.
- **Yama:** [patch_v26_xp.py](patch_v26_xp.py), geri alınabilir (`--revert`). Ters yama V25 ile `cmp` eşit.
- **V26 HTML:** `a01dd0bf…` (71032571 bayt).

## Kurallar

| Sistem | Kural |
|---|---|
| Günlük seviye sınırı | Karakter günü 1 = Sv20, sonra her gün +10, en çok Sv500. Sınırdaki XP 10 seviyelik "banka"da birikir. Gün dönünce (TSİ 00.00) banka seviyeye çevrilir. Peri (Sv500+) etkilenmez. |
| Eski kayıt | `born = bugün − ceil((Sv−20)/10)`. Mevcut seviye hep sınırın içindedir; seviye asla düşmez. Saklanan `born` değiştirilmez. |
| XP Zindanı | 150 sn sürekli dalga; dalga başına min(4, dalga+1) rakip. Öldürme başına `floor(L·95·0.8·zorlukXP/9)`, burada L = min(başlangıç Sv, bir üst zorluğun açılış Sv'si). Süre sonunda ayakta kalmak zaferdir ve öldürme sayısı kadar XP verir. Ölüm ya da çıkış 0 XP verir. Günde 2 hak. |
| XP Arenası | Zafer ödülüne aynı L kırpması uygulanır. Günde 3 hak (V25 ile aynı). |
| Sınav Mührü | Altınla günde en çok 2 alım: 1. alım Sv×40, 2. alım Sv×80 altın. Biletle girişte günlük 2 sınırı aynen kalır. VIP yok. |

## Testler

| Test | Sonuç |
|---|---|
| [test_v26.js](test_v26.js) (Node Playwright, gerçek tıklama) | 320 / 360 / 393 / 412 px: her genişlikte **34/34** ([kanit/](kanit/)) |
| Sunucu aynası (`online/test/systems.test.js`) | Aynı XP formülü ve sınırlar; online birim testleri toplam 33/33 ([A0 raporu](../A0-Cevrimici-Temel/RAPOR.md)) |
| V25 regresyonu (16 Python testi, 360 px) | Aşağıdaki tabloda |

## Testlerin bulduğu gerçek hatalar (düzeltildi)

1. **Kayan nokta hatası.** Öldürme başı XP `L·95·0.8/9·1.8` ile hesaplanınca Sv245 ve Sv490'da (Cehennem) bir eksik çıkıyordu. Formül tam sayıya çevrildi: `L·95·8·round(xp·100)/9000`. Test, eski farkı `[[4,245],[4,490]]` olarak belgeliyor.
2. **Küçük mühür düğmesi.** "ALTINLA AL" düğmesi 33 px yüksekliğindeydi. 44 px'e çıkarıldı.
3. **CSS yamasının oyunu bozması.** CSS yaması JS dizesinin içine satır sonu ekleyince SyntaxError oluşuyor ve başlat düğmesi kapalı kalıyordu. Satır sonu kaldırıldı. Bu hata `test_v26.js` ilk çalıştırmada yakalandı.
4. **Sınırda kırpılan ödülün gizlenmesi.** V25 regresyonunda bulundu. Banka doluyken zindan zaferinde XP doğru kırpılıyordu, ancak `km3132Award` sonucunda `capped` alanı yoktu. Oyuncu 383 öldürmeye karşı "+3324 XP" görüyor, "sınırda birikti" notunu görmüyordu.
   - **Düzeltme:** `capped: r106.capped || granted < min(allowed, room)`.
   - **Yeni kontrol 3.10:** düzeltme öncesi yapıda (`a6243aac…`) 33/34 ile kırılıyor, düzeltilmiş yapıda dört genişlikte 34/34 geçiyor.

## Görsel denetim (360 px)

Kanıt: [muhur-al-360.jpg](kanit/muhur-al-360.jpg), [zindan-sonrasi-360.jpg](kanit/zindan-sonrasi-360.jpg).

- Taşma yok.
- Zorluk kartları dört sütuna sığıyor.
- Mühür satırı: 0 mühür, 0/10 kırık, biletle giriş 0/2. Günlük hak bitmeden "ALTINLA AL" bilgisi görünür, giriş düğmesi kapalı.

## V25 regresyonu (V26'ya karşı)

Ortam: 360 px, Chromium, Python Playwright. Testler önceki sürümlerin klasörlerindeki testlerdir; hiçbiri V26 için değiştirilmedi.

Fark gösteren testler ayrıca `scratchpad` kopyalarıyla yeniden çalıştırıldı. Kopyalarda yalnız tabloda yazan satır değişti; depodaki testler aynen kaldı.

| Test | V26 sonucu | Açıklama |
|---|---|---|
| material_ledger | 35/35 | |
| star_colour | 32/32 | |
| companion_wing | 32/32 | |
| tower_peri | 19/19 | |
| resource_vault | 13/13 | |
| xp_arena_difficulty | 19/19 | |
| daily_hunt | 22/22 | |
| flying_shoes | 21/21 | |
| calendar | 13/13 | |
| reward_centre | 18/18 | |
| reward_centre_v21 | 11/11 | |
| sweep | 13/13 | |
| personal_boss | 15/15 | |
| dungeon_ticket | 60 sn zaman aşımı | **Beklenen tasarım farkı.** V25 testi zindanın dalgalar bitince 60 sn içinde kapanmasını bekliyor; V26 zindanı 150 sn sürer. Bekleme 200 sn yapılınca **19/19**. |
| offline_training | 19/20 | **Test kısayolu.** Test Sv35'e konsoldan `state.level=35` ile geçiyor. Doğum günü düşük seviyeye göre kaldığı için karakter günlük sınırın üstünde; XP 95·35−1'de durup kalanı bankaya gidiyor (kayıp yok). Kısayolda `cap106` Sv35'e göre hesaplanınca **20/20**. |
| xp_difficulty | 17/19 (bekleme 200 sn) | **Beklenen tasarım farkı.** İki kontrol V25'in koşu başı ödülünü (`floor(35·95·0.8)·1.25 = 3325`) arıyor. V26 öldürme başına ödeme yapıyor: ekranda "369 XP · süre boyunca dalga". Zaferde ödül sınırda kırpıldı; bu durum 4. hatanın bulunmasını sağladı. |
| P0 test_resume (V25 devam) | 15/17 | **Beklenen tasarım farkı.** R1/R2, dalgalar bitince zafer bekliyor; V26'da zafer süre sonunda. Devam kuralları `test_v26.js` 3.4–3.6'da V26'ya göre test edildi. |

Yukarıdaki sonuçlar düzeltme öncesi yapıya (`a6243aac…`) aittir. Düzeltilmiş yapı (`a01dd0bf…`) için tam regresyon aşağıda.

### Düzeltilmiş yapı (`a01dd0bf…`, paketteki sürüm)

16 testin tamamı yeniden çalıştırıldı.

- **Aynen geçen 13 test:** material_ledger 35/35, star_colour 32/32, companion_wing 32/32, tower_peri 19/19, resource_vault 13/13, xp_arena_difficulty 19/19, daily_hunt 22/22, flying_shoes 21/21, calendar 13/13, reward_centre 18/18, reward_centre_v21 11/11, sweep 13/13, personal_boss 15/15.
- **Fark gösteren 3 test:** dungeon_ticket, offline_training ve xp_difficulty, yukarıdaki beklenen farklarla aynı. Kopyalarla alınan sonuçlar:
  - dungeon_ticket: 19/19
  - offline_training: 20/20
  - xp_difficulty: 17/19
- **P0 test_resume:** 15/17.
  - R1'in devam kontrolleri geçiyor: teklif çıkıyor, aynı dalgadan dönülüyor, can ve süre korunuyor, yeni hak harcanmıyor.
  - Kırılan yalnız `win()` çağrısı. V25 zaferi dalgalar temizlenince verirdi; V26'da zafer süre sonunda gelir.
  - R2'de günlük hak 1'den 2'ye çıkıyor, çünkü R1 koşusu bittiği için R2 yeni bir koşu açıyor. Bu, devamın hak harcaması değil.

**Yeni hata yok.** Kalan farkların hepsi V26 tasarımından (süreli dalga, öldürme başı XP, günlük sınır) ya da test kısayolundan kaynaklanıyor.

## Bekleyenler

- **Fiziksel Android:** BEKLİYOR (cihaz erişimi yok).
- **Drive yedeği:** yapılmadı (bkz. paket notu).
- **Onay:** ana `index.html`'e alınması kullanıcı kararı.
