# E08: 46 görev sonrası özgün içerik ve günlük 20 tur ödül görevi — plan (06.12.2026)

**Durum: KODLANDI (plan + veri sözleşmesi).** Oyuna uygulanmadı; bölge/hikâye adları ve ödül sayıları kullanıcı onayı ister.
**V29 güncellemesi (06.12.2026):**
- Günlük seviye tavanı, koşu tavanı ve ALT1/V28 eğrisi iptal edildi (`qa/V28-XP-Ekonomi/IPTAL.md`).
- Görev XP'si V29 eğrisine (`qa/V29-XP-Siralama/v29_egri.json`) göre kalibre edilecek.
- Aşağıdaki "tavan" ifadeleri geçersizdir. Kural şudur: hikâye günlük XP'nin bir payıdır, XP kazanımına sınır yoktur.
- Uygulama O29 onayını bekliyor (adlar, ödüller). Ödül miktarları ekonomi simülasyonu olmadan kesinleşmez.

Referans oyundan yalnız döngü mantığı alınır (günlük 20 tur, aktiflik, hızlı bitirme); ad, karakter, harita, metin ve görsel özgündür.

## 1. Bugünkü durum (V26/V27 koddan)
- `KM323_STORY`: 34 ana görev (av 14, inceleme 7, toplama 6, konuşma 5, keşif 2), bölgeler köy/orman/arena/kül geçidi/sis vadisi; toplam görev XP'si 14 149 (son görev 900 XP). Yan görevlerle birlikte 46 görev, ilerleme ~Sv36'da bitiyor (03 §kanıt, `replica/parity.md`).
- Sonrası yalnız tekrar görevi (3/gün, ~130 XP), av emri ve zindanlar. E06 simülasyonunda düzenli oyuncu V26 eğrisiyle Sv50’ye 5. günde, önerilen ALT1 eğrisiyle 15. günde ulaşıyor → hedef 180–210 günün %90’dan fazlası hikâyesiz.
- Görev motoru zaten veri güdümlü (`kind/zone/count/points/returnNpc/coin/xp/material`): yeni içerik yeni kod değil, yeni veri + az sayıda yeni `kind`.

## 2. İlke
1. Görev XP'si tek ledger yolundan geçer (`km3132Award`, kaynak `main`/`side`). V29 eğrisiyle kalibre edilir: **hikâye günlük XP'nin %15–25'i**, kalanı av, zindan, arena ve çevrim dışı. V29'da günlük tavan yoktur; hikâye payı yalnız denge hedefidir.
2. Görev ödülü seviyeye ölçeklenir: `xp = round(95·Sv·k_kind)`, `coin = round(Sv·c_kind)`; k/c tablo verisi (aşağıda), tam sayı, istemci+sunucu aynı.
3. Her bölge = ana zincir + 2 yan zincir + bölge bossu bağlantısı (B1/B2 bölgesiyle aynı Sv bandı) + 1 yeni mekanik (aşağıda). Aynı av emrinin kopyası yasak: bir zincirde ardışık iki görev aynı `kind`+`id` olamaz (doğrulayıcı kuralı).
4. Bölge 3–7'nin boss ailesi (E04 bulgu 7) hikâye zinciriyle birlikte açılır: zincirin son görevi bölge bossunu "tanıtır", boss menüdeki "YAKINDA" kalkar.

## 3. Bölge zinciri planı (özgün adlar — TASLAK)

| Bölge | Sv | Harita (yeni ortam) | Ana zincir (görev) | Yan zincir | Yeni mekanik | Boss ailesi (B1/B2/B3) |
|---|---|---|---|---|---|---|
| 1 Acemi Ovası | 1–50 | mevcut (köy, orman, arena, kül geçidi, sis vadisi) · KFS yönü: orman alanı | mevcut 34 + **Sv36–50 köprü 10** | Ahır/yoldaş 4 | eşlik (NPC'yi koru) | mevcut 3 (Sv20/35/50) |
| 2 Demir Sınır | 51–150 | Demir Kale avlusu, sur dibi · KFS yönü: beyaz taş avlu + mavi-gri kiremit | 30 | zanaat 6, kervan 6 | kervan eşliği, iki aşamalı kuşatma | mevcut 5 (Sv65–150) |
| 3 Kül Yaylası | 151–200 | kül tarlaları, lav köprüsü · kor çatlakları | 24 | maden 6 | zamanlı köprü (alan hasarı) | 3 yeni (Sv160/180/200) |
| 4 Kristal Derin | 201–300 | kristal mağara, yankı salonu · soğuk su paleti | 30 | ışık bulmacası 8 | ışık yansıtma (inceleme sırası) | 4 yeni (Sv220–300) |
| 5 Sis Kalesi | 301–400 | kale bahçesi, kuleler · avlu + sis | 30 | gizli muhafız 8 | gizlenme (görüş konisi) | 4 yeni (Sv320–400) |
| 6 Son Mühür | 401–500 | mühür tapınağı, kırık gök · KFS yönü: dairesel arena | 36 | Peri hazırlığı 10 | mühür onarımı (çok noktalı) | 4 yeni (Sv420–500) |
| 7 Peri Diyarı | Peri 1–100 | yüzen adalar · KFS yönü: lotus su + basamak taşları | 40 (Peri) | kanat/yoldaş evrimi 10 | uçuş geçidi (mevcut uçan ayakkabı) | 4 yeni (Peri) |

Harita yönü ve eskizler: [V29c GORSEL_ICERIK](../V29-Gorsel-Icerik/GORSEL_ICERIK.md) (Kung Fu Saga görsel dili, özgün çizim).

Toplam ≈ 210 ana + 66 yan yeni görev. Takvim: bölge başına içerik paketi = harita + görev verisi + boss ailesi + test; sıra 1→2→3 (bölge 2 bosları hazır olduğu için önce hikâye, sonra 3).

## 4. Günlük 20 tur ödül görevi (veri sözleşmesi)
- Günde **20 tur**; her tur tek kısa hedef (2–5 dk). TSİ 00.00 sıfırlanır; tur sırası günlük tohumla seçilir (sunucuda `day + character_id` → aynı gün aynı liste; istemci seçemez).
- Tur havuzu (`kind`): av (bölge yaratığı), toplama, inceleme, B1 boss öldür, B2 boss öldür, kule katı, kaynak zindanı, XP Arenası, ekipman yükselt/erit/füzyon, yoldaş besle. **Aynı `kind` en çok 4 kez/gün, art arda iki kez değil** → tek tip zorunlu tekrar olmaz (02 §D).
- Ödül: tur başına `xp = round(95·Sv·0.06)`, `coin = round(Sv·3)`; **5/10/15/20. turda sandık** (malzeme + 1 bilet seçeneği yok — bilet yalnız mevcut kaynaktan). 20 turun toplamı ≈ 1.2·L XP (D/L'nin ~%10–20'si; E05 bütçesi içinde).
- Hızlı bitirme (referans mantığı): tur başına 1 "anında tamamla" yalnız o turun hedefi zaten bugün başka içerikte yapılmışsa (çift sayım yok, ödülü para/VIP ile satın alma yok).
- Tur durumu kayıt alanı: `daily20 {day, seed, i, done[20], chest[4]}`; sunucuda `km_daily_usage('daily20')` + makbuz; istemci tur sonucunu bildirmez, ilgili içeriğin sunucu makbuzundan sayılır (öldürme bildirimi güvenilmez kuralı).
- Aktiflik puanı: tur 5 puan, sandık eşikleri 25/50/75/100; mevcut etkinlik 250/gün ile birleşmez (ayrı sayaç, toplam altın E04 tablosuna eklenir).

## 5. Ödül katsayıları (TASLAK, E05 sonrası kalibre)

| kind | k_xp (·95·Sv) | c_coin (·Sv) | malzeme |
|---|---|---|---|
| talk / inspect | 0.10 | 2 | 1 |
| collect / explore | 0.15 | 3 | 2 |
| hunt (n yaratık) | 0.12 + 0.01·n | 3 | 2 |
| eşlik / kuşatma / bulmaca | 0.25 | 5 | 3 |
| bölge sonu (boss tanıtımı) | 0.50 | 10 | 5 + bölge malzemesi |

Bölge ana zinciri toplamı ≈ bölgeye düşen günlerin hikâye payı (%15–25) ile doğrulanır: `sim.py`ye `story_xp(Sv)` eklenip E06 yeniden koşulacak (kabul: DUZENLI P50 Sv500 180–210 gün kalır).

## 6. Kabul testleri (uygulanınca)
1. Veri doğrulayıcı: her görevin bölgesi/NPC'si/noktaları var; ardışık aynı av yok; ödül formülle aynı (tam sayı).
2. Gerçek oyun 4 genişlik: Sv36 köprüsünden bölge 2 zincirine geçiş, eşlik görevi, günlük 20 turun 4 sandığı, gece yarısı sıfırlama, yeniden açılışta kalıcılık.
3. Sunucu: tur sayımı makbuzdan, aynı makbuz iki tura sayılmaz; RED: istemci "tur bitti" yazamaz.
4. `sim29.py` yeniden çalıştırılır: hikâye + 20 tur eklenince 1 saatlik profilin P50 değeri 180–210 gün referansına yakın kalır (zorunlu sınır değil).

## 7. Açık kararlar (kullanıcı)
- Bölge/harita/boss adları ve görsel yönü (özgün; referans görseli kullanılmaz).
- 20 tur ödülleri ve sandık içeriği; anında tamamlama kuralı.
- Peri zinciri hedef süresi (E04 bulgu 8: şu an 45 gün).
