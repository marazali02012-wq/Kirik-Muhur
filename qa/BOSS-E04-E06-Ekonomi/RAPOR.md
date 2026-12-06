# E03–E06: ekonomi, XP eğrisi ve 1000 oyunculu profil simülasyonu (boss paketi 06.12.2026)

**Durum:** YEREL_TEST_GECTI (ölçüm + simülasyon). Değerler **öneri/TASLAK**; kesin kural değildir, kullanıcı onayı ister (02 §A, §C).
Simülasyon gerçek 191 günlük oyun testi değildir (02 §D). Fiziksel Android: BEKLİYOR.

## Yöntem ve kanıt düzeyi

| Girdi | Kaynak | Düzey |
|---|---|---|
| Av: dakikada öldürme, öldürme başına altın/toz/XP | `olcum_av.js` → `olcum_av.json`: gerçek V26 (a01dd0bf…), otomatik av, 5 seviye × 2 bölge × 90 sn, 0 hata, 0 ölüm | ÖLÇÜM |
| XP Zindanı: koşu başına öldürme, zafer/yenilgi | `olcum_xpzindan.py` → `olcum_xpzindan.json`: gerçek V26 doğal savaş (can kırpma yok), 11 koşu, low/v14 ekipman | ÖLÇÜM |
| Görev, arena, çevrimdışı, tavan, banka, mühür, mahzen, etkinlik formülleri | V26 kodundaki formüller (sim.py başlığı) | KOD |
| Boss ganimet altını, haklar | sunucu migration 0004 (loot-v1, B2 VIP 2/2/2/2/3/3/4/4, B3 2/gün) | KOD |
| Sabit yük 18 dk/gün, verim lognormal σ0.2, profillerin dakikası | varsayım | TAHMIN |

1000 oyuncu × 8 profil, aynı tohum (20261206): `python3 analiz.py v26` ve `python3 analiz.py v25cap` aynı girdiyle aynı `sonuc_*.json` üretir. Tablolar `python3 tablo.py` ile JSON'dan üretildi (`tablolar.md`); elle yazılmış sayı yok.

Ölçüm özeti — av (orman/kül geçidi, öldürme/dk): Sv20 24.7/28.7 · Sv60 32.6/38.5 · Sv150 42.4/49.6 · Sv300 45.0/50.2 · Sv480 41.7/50.2; öldürme başına ~8.1 altın, 0.89 toz, 19.9 XP.
XP Zindanı (doğal savaş): low ekipman Sv10 Normal 63 öldürme / Sv50 Zor 60 öldürme kazandı, Sv110 Kâbus ve üstü kaybetti; v14 ekipman Sv50/110/150 kazandı (93/69/49 öldürme), Sv300 ve Sv480 Kâbus kaybetti.

## Ana bulgular

1. **V26 XP Zindanı öldürme başına ödemesi baskın kaynak.** Formül koşu başına ~9 öldürme varsayıyor (`floor(Lt·95·8·zXP/90)`); doğal savaşta 49–93 öldürme ölçüldü (~7×). Sv≤200'de düzenli oyuncunun günlük net XP'si seviye ihtiyacının 15–25 katı (D/L). Sonuç: V26'da Sv500 ~70. gün, **tavan bağlayıcı** (hedef 180–210 gün).
2. **Sv300+ Kâbus XP Zindanı v14 ekipmanla kaybediliyor ve yenilgi 0 XP.** D/L 200'de 15.6 → 300'de 5.1'e düşüyor; bu yüzden salt "D / hedef hız" eğrisi (ALT3) mutlak ihtiyaçta Sv300 civarında **azalıyordu**; düzeltildi (ihtiyaç koşan en büyük). Ekipman ilerlemesi modelde sabit (v14) — gerçek oyuncu daha güçlü olabilir; bu, boss ekipmanı ölçülünce yeniden koşulmalı.
3. **Önerilen çözüm (kombinasyon, tek başına tavan düşürmek değil):**
   - XP Zindanı koşu ödülünü V25 tavanına bağla: koşu başına en çok `floor(Lt·95·0.8)·zXP` (öldürme başına ödeme bu tavana kadar sürer). = `v25cap` modu.
   - Seviye ihtiyacı **ALT1 parçalı güç**: `need = round(95·Sv·a)` (Sv≤200), `round(95·Sv·a·(Sv/200)^k)` (Sv>200), v25cap ile **a = 1.656, k = 0.772**.
   - Günlük tavan: hedef çizginin %15 üstü (gün 1 = Sv20; bkz. tavan tablosu), V26 bankası (10 seviye) korunur.
   - Sonuç (DUZENLI P50): Sv50 15 · Sv100 28 · Sv200 50 · Sv300 77 · Sv400 128 · **Sv500 191. gün**; 200 sonrası ihtiyaç/kapasite oranı **monoton artıyor** (0.23 → 0.65), ihtiyaç monoton.
   - Erken bölüm hedefin gerisinde (Sv50: 15 gün, hedef 7): eğri Sv≤200'de düz çarpan. Erken hedef istenirse Sv≤50 için a'yı düşüren ek parça önerilir (bir sonraki koşu).
4. **VIP4/VIP6 XP'yi değiştirmiyor** (VIP yalnız B1 ücret muafiyeti ve B2 hakkı) — kurala uygun; "hızlı oyuncu tavanı aşamaz" sağlandı: YOGUN P50 Sv500 179. gün (v25cap, ALT1 + tavan), tavanda geçen gün %14.
5. **Altın:** her bantta P25 net > 0 (YOGUN 401–500 hariç: günde 2 Sınav Mührü alımı Sv×40+Sv×80 = 120·Sv ≈ 60 000 altın gelirini aşıyor → **mühür fiyatı Sv500'de bağlayıcı**; Sv'ye doğrusal fiyat yerine bant tavanı önerilir).
6. **B1 ücreti:** taslak 0/500/1250/3000/6000/10000/20000 ile tek giriş DUZENLI P50 günlük net altının bölge 5–7’de %34–103’ü (P25 oyuncu 3 giriş yapamaz); öneri **0/550/700/800/900/950/950** (DUZENLI P50 net × %5, 50'ye yuvarlı). P25 (P30 profili) 3 girişi gelirinin %20–31'i ile öder, kalan yükseltmeye. Sunucu 0004 ve V27 yaması bu değerlerle güncellendi (TASLAK).
7. **Bölge 3–7'de boss yok** (8 aile Sv20–150): içerik açığı. V27'de bu bölgeler "YAKINDA" ve ücret alınmaz.
8. **Peri:** ihtiyaç 47500+950·(p−1), tavansız; Sv500 sonrası P50 **45 gün**. Kullanıcı hedefi yok; 60 gün için ihtiyaç ×1.33, 90 gün için ×2.0.

## E05 — eşdeğer seviye grandfather politikası (öneri)
- Seviye düşürülmez. Yeni eğride eski hesabın **toplam XP'si** değil **seviyesi** korunur; mevcut seviye içindeki XP oranı (xp/need) yeni ihtiyaca oranlanır (yuvarlama aşağı, tam sayı).
- Eski hesap yeni günlük tavanın üstündeyse: tavan `max(yeni_tavan(gün), mevcut_seviye)`; seviye, yeni tavan yakalayana kadar sabit kalır ve XP bankaya akar (V26 bankası 10 seviye; taşma kaybolmaz → banka sınırında XP kazanımı durur, ekranda yazar).
- Peri dönüşümü ve Peri XP'si etkilenmez.
- İstemci + sunucu tek veri sözleşmesi: `xp_curve_version`, tam sayı ihtiyaç tablosu (500 satır), aynı yuvarlama.

## E03 — set/füzyon/eritme/yükseltme aktarımı (kod incelemesi)
- Var: füzyon (`km3162Recipe`: r≤2 için 3, üstü 5 parça; yıldız `KM3164_STARS`; altın 40·t·r), set (`km3133Sets`: ilk 6 yuva, aynı kademe, nadirlik ≥2, 2/4/6 parça), eritme (`km332Value`: altın 5rt+10e, toz rt), yuva bazlı büyü (`state.slotEn`, ekipman değişince **korunur** = yükseltme aktarımı).
- Boss ganimeti (V27 yerel + sunucu loot-v1) aynı eşya yapısını üretir; set/füzyon/eritme bu eşyalarda çalışır (V27 testi 2.8: düşen eşya envantere girer).
- Açık: sunucu `km_boss_loot` eşyasının oyundaki `itemdef` eşlemesi ve sınıf/silah kuralı (S tarafı) — sunucu çevrim içi mod bağlanınca test edilecek. Set parçası özel şansı yok (E03 → öneri: ayrı tasarım, zorunlu değil).

## Tablolar (JSON'dan üretildi)

### Zindan modu: v26

**Mevcut V26 eğrisi (95·Sv, V26 tavanı)** — Sv ulaşma günü P10/P50/P90

| Profil | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 |
|---|---|---|---|---|---|---|
| P30 | 4/5/5 | 9/9/9 | 19/19/19 | 29/30/31 | 50/51/52 | 71/73/74 |
| DUZENLI | 4/5/5 | 9/9/9 | 19/19/19 | 29/29/30 | 49/50/51 | 69/70/72 |
| P60 | 4/5/5 | 9/9/9 | 19/19/19 | 29/29/30 | 48/49/50 | 68/69/70 |
| YOGUN | 4/4/4 | 9/9/9 | 19/19/19 | 29/29/29 | 48/48/48 | 67/67/68 |

Düzenli oyuncunun günlük net XP kapasitesi / seviye ihtiyacı (D/L): {'10': 21.15, '50': 24.96, '100': 24.16, '150': 20.8, '200': 15.58, '300': 5.13, '400': 5.0, '499': 4.86}

**Aday eğriler (önerilen tavanla)** — DUZENLI P50 gün; hedef 7/21/51/86/131/191

| Eğri | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 | Peri P50 | ihtiyaç/kapasite 200+ | oran monoton | ihtiyaç monoton | toplam XP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ALT1_parcali_guc | 15 | 26 | 52 | 104 | 204 | 306 | — | [0.392, 0.676, 0.974, 0.991, 1.009, 1.003] | False | True | 59,222,388 |
| ALT2_bant_tablosu | 10 | 23 | 53 | 126 | 304 | — | — | [0.492, 0.976, 1.617, 1.892, 2.216, 2.532] | True | False | 107,084,918 |
| ALT3_net_gunluk | 9 | 24 | 54 | 99 | 161 | 222 | 45 | [0.377, 0.53, 0.653, 0.575, 0.6, 0.588] | False | True | 44,295,850 |

**E06 profiller (ALT1, önerilen tavan)** — P10/P50/P90 gün; tavanda geçen gün oranı

| Profil | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 | Peri P50/P90 | tavanda gün |
|---|---|---|---|---|---|---|---|---|
| P30 | 13/15/17 | 22/26/30 | 44/52/62 | 92/106/123 | 196/213/231 | 303/321/— | —/— | 0.009 |
| P60 | 13/15/17 | 22/26/30 | 44/52/61 | 91/104/119 | 188/202/216 | 286/299/316 | —/— | 0.009 |
| DUZENLI | 13/15/17 | 22/26/30 | 44/52/61 | 91/104/120 | 189/204/221 | 289/306/326 | —/— | 0.009 |
| YOGUN | 9/10/12 | 18/18/19 | 44/44/44 | 76/79/83 | 173/176/181 | 271/274/278 | 45/45 | 0.155 |
| DUZENSIZ | 26/36/47 | 46/61/76 | 96/120/150 | 205/242/288 | —/—/— | —/—/— | —/— | 0.0 |
| VIP4 | 13/15/17 | 22/26/30 | 44/52/61 | 91/104/120 | 189/204/221 | 289/306/326 | —/— | 0.009 |
| VIP6 | 13/15/17 | 22/26/30 | 44/52/61 | 91/104/120 | 189/204/221 | 289/306/326 | —/— | 0.009 |
| DUSUK_EKIP | 16/19/22 | 34/39/45 | 132/138/145 | 230/237/244 | 329/—/— | —/—/— | —/— | 0.0 |

**E04 günlük net altın (gelir − Sınav Mührü alımı), ALT3 + önerilen tavan** — P25/P50/P90

| Profil | 1-50 | 51-150 | 151-200 | 201-300 | 301-400 | 401-500 |
|---|---|---|---|---|---|---|
| P30 | 3378/3868/5028 | 6513/7388/8923 | 8928/9452/10638 | 10311/10953/12279 | 11886/12482/13765 | 13897/14501/15751 |
| DUZENLI | 5377/6936/10161 | 9232/11382/16324 | 11858/14390/19507 | 13476/16049/21419 | 14997/17637/23017 | 16907/19463/24698 |
| P60 | 8830/10052/12671 | 14037/15935/20097 | 17885/19528/23617 | 19624/21433/25627 | 21401/23145/27352 | 23074/24788/28764 |
| YOGUN | 22422/26600/36404 | 25107/30930/44604 | 23235/30105/46002 | 15697/23100/39707 | 6058/13332/29875 | -9791/-2779/14556 |

| Bant | DUZENLI P50 net | P30 P25 net | aday %5 | aday %10 | P25: 3 giriş payı (%5) | (%10) |
|---|---|---|---|---|---|---|
| 1-50 | 6936 | 3378 | 350 | 700 | 0.311 | 0.622 |
| 51-150 | 11382 | 6513 | 550 | 1150 | 0.253 | 0.53 |
| 151-200 | 14390 | 8928 | 700 | 1450 | 0.235 | 0.487 |
| 201-300 | 16049 | 10311 | 800 | 1600 | 0.233 | 0.466 |
| 301-400 | 17637 | 11886 | 900 | 1750 | 0.227 | 0.442 |
| 401-500 | 19463 | 13897 | 950 | 1950 | 0.205 | 0.421 |

Bölge ücreti önerisi (%5): {'1': 0, '2': 550, '3': 700, '4': 800, '5': 900, '6': 950, '7': 950} · ALT1 a/k: {'a': 4.997, 'k': 0.0} · tavan önerisi (gün→Sv): {'1': 20, '7': 57, '21': 114, '51': 229, '86': 345, '131': 459, '165': 500, '191': 500}

### Zindan modu: v25cap

**Mevcut V26 eğrisi (95·Sv, V26 tavanı)** — Sv ulaşma günü P10/P50/P90

| Profil | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 |
|---|---|---|---|---|---|---|
| P30 | 10/10/10 | 18/18/18 | 32/32/32 | 45/45/46 | 66/67/68 | 87/89/90 |
| DUZENLI | 10/10/10 | 18/18/18 | 32/32/32 | 45/45/45 | 64/65/66 | 85/85/87 |
| P60 | 10/10/10 | 18/18/18 | 32/32/32 | 45/45/45 | 64/64/65 | 84/84/85 |
| YOGUN | 8/8/8 | 14/14/14 | 25/25/25 | 34/35/35 | 54/54/55 | 74/74/74 |

Düzenli oyuncunun günlük net XP kapasitesi / seviye ihtiyacı (D/L): {'10': 6.3, '50': 6.33, '100': 7.1, '150': 8.0, '200': 8.01, '300': 5.13, '400': 5.0, '499': 4.86}

**Aday eğriler (önerilen tavanla)** — DUZENLI P50 gün; hedef 7/21/51/86/131/191

| Eğri | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 | Peri P50 | ihtiyaç/kapasite 200+ | oran monoton | ihtiyaç monoton | toplam XP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ALT1_parcali_guc | 15 | 28 | 50 | 77 | 128 | 191 | 45 | [0.226, 0.302, 0.47, 0.534, 0.599, 0.648] | True | True | 29,578,767 |
| ALT2_bant_tablosu | 10 | 24 | 54 | 94 | 174 | 281 | 45 | [0.349, 0.457, 0.722, 0.845, 0.99, 1.131] | True | True | 46,964,602 |
| ALT3_net_gunluk | 10 | 25 | 55 | 92 | 138 | 198 | 45 | [0.35, 0.385, 0.463, 0.45, 0.6, 0.588] | False | True | 30,871,960 |

**E06 profiller (ALT1, önerilen tavan)** — P10/P50/P90 gün; tavanda geçen gün oranı

| Profil | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 | Peri P50/P90 | tavanda gün |
|---|---|---|---|---|---|---|---|---|
| P30 | 15/15/15 | 28/28/28 | 51/51/51 | 77/78/79 | 130/132/134 | 196/199/202 | 45/45 | 0.0 |
| P60 | 15/15/15 | 28/28/28 | 50/50/50 | 76/77/77 | 126/126/127 | 186/187/189 | 45/45 | 0.0 |
| DUZENLI | 15/15/15 | 28/28/28 | 50/50/51 | 76/77/78 | 127/128/129 | 189/191/194 | 45/45 | 0.0 |
| YOGUN | 12/12/12 | 22/22/22 | 44/44/44 | 73/73/73 | 118/119/119 | 179/179/179 | 45/45 | 0.144 |
| DUZENSIZ | 27/35/45 | 55/66/79 | 102/117/136 | 160/180/199 | 273/299/325 | —/—/— | —/— | 0.0 |
| VIP4 | 15/15/15 | 28/28/28 | 50/50/51 | 76/77/78 | 127/128/129 | 189/191/194 | 45/45 | 0.0 |
| VIP6 | 15/15/15 | 28/28/28 | 50/50/51 | 76/77/78 | 127/128/129 | 189/191/194 | 45/45 | 0.0 |
| DUSUK_EKIP | 15/15/15 | 28/28/28 | 61/61/61 | 100/100/101 | 150/151/152 | 212/214/217 | 45/45 | 0.0 |

**E04 günlük net altın (gelir − Sınav Mührü alımı), ALT3 + önerilen tavan** — P25/P50/P90

| Profil | 1-50 | 51-150 | 151-200 | 201-300 | 301-400 | 401-500 |
|---|---|---|---|---|---|---|
| P30 | 3397/3852/5048 | 6554/7452/9024 | 8998/9525/10714 | 10299/10929/12269 | 11902/12499/13779 | 13900/14483/15706 |
| DUZENLI | 5416/6995/10248 | 9330/11572/16615 | 11950/14527/19780 | 13512/16120/21520 | 15008/17650/22996 | 16864/19382/24543 |
| P60 | 8926/10108/12852 | 14248/16229/20488 | 18179/19865/23958 | 19712/21548/25817 | 21406/23131/27375 | 22972/24627/28606 |
| YOGUN | 22504/26630/36142 | 25024/30794/44358 | 23260/30122/46026 | 16431/23660/40017 | 5582/12902/29496 | -9887/-2878/14835 |

| Bant | DUZENLI P50 net | P30 P25 net | aday %5 | aday %10 | P25: 3 giriş payı (%5) | (%10) |
|---|---|---|---|---|---|---|
| 1-50 | 6995 | 3397 | 350 | 700 | 0.309 | 0.618 |
| 51-150 | 11572 | 6554 | 600 | 1150 | 0.275 | 0.526 |
| 151-200 | 14527 | 8998 | 750 | 1450 | 0.25 | 0.483 |
| 201-300 | 16120 | 10299 | 800 | 1600 | 0.233 | 0.466 |
| 301-400 | 17650 | 11902 | 900 | 1750 | 0.227 | 0.441 |
| 401-500 | 19382 | 13900 | 950 | 1950 | 0.205 | 0.421 |

Bölge ücreti önerisi (%5): {'1': 0, '2': 600, '3': 750, '4': 800, '5': 900, '6': 950, '7': 950} · ALT1 a/k: {'a': 1.656, 'k': 0.772} · tavan önerisi (gün→Sv): {'1': 20, '7': 57, '21': 114, '51': 229, '86': 345, '131': 459, '165': 500, '191': 500}

## Dosyalar ve SHA-256 (ilk 16)
- `olcum_av.js` f9b6cc00d68c0101…
- `olcum_av.json` 149fc2f424117b60…
- `olcum_xpzindan.py` bfe7efe29f81d536…
- `olcum_xpzindan.json` cca5565a569cc0b8…
- `sim.py` 727afe47abf8ce38…
- `analiz.py` b7fac784b0db7779…
- `tablo.py` d86d229876d2c8a3…
- `sonuc_v26.json` b9140c15bc32242a…
- `sonuc_v25cap.json` 81a56ed5be5ae3a4…
