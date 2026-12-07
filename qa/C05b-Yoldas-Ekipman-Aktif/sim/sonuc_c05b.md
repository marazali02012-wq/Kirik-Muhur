# C05b simülasyonu — yoldaş ekipmanı, aktif beceriler, VIP haftalık kart (ADAY)

## 1. Güç etkisi (km324Power, seviye temeline göre)

| Sv | Başlangıç (Yeşil 0★, binek +5) | Orta (Mavi 2★ +5, binek +10) | Tam (Mor 3★ +10, binek +20) | Tam: SAL / CAN / SAV / tilki hasarı |
|---|---|---|---|---|
| 50 | +%1.47 | +%3.06 | +%5.88 | +%4.57 / +%12.35 / +%6.0 / +%16.3 |
| 100 | +%1.35 | +%2.83 | +%5.66 | +%4.57 / +%12.35 / +%6.0 / +%16.3 |
| 200 | +%1.38 | +%2.83 | +%5.64 | +%4.57 / +%12.35 / +%6.0 / +%16.3 |
| 300 | +%1.37 | +%2.86 | +%5.65 | +%4.57 / +%12.35 / +%6.0 / +%16.3 |
| 500 | +%1.39 | +%2.85 | +%5.64 | +%4.57 / +%12.35 / +%6.0 / +%16.3 |

## 2. Aktif becerilerin sürekli etkisi

- Gök Pençesi: boss DPS +%1.52 (oyuncu vuruşu 0,76 sn).
- Geyik Hücumu: yalnız binekten inişte; sürekli savaşta üst sınır +%2.53 (pratikte binek savaşta iner, çoğu dövüşte bir kez).
- Tilki Fırtınası: tek hedefte 0; 4+ düşmanda tilki çıktısına +%31.5 (tilki toplam hasarın küçük payı).

## 3. İlerleme ve altın (günde 3 boss zaferi, kota tam)

| Sv | Eşya/hafta | Mor 0★ eşdeğeri/hafta | 5 yuva Mor 3★ (hafta) | Binek +20×4 (hafta) | Dükkân altını / haftalık av altını | Tüm geliştirme altını (av haftası) |
|---|---|---|---|---|---|---|
| 100 | 10.25 | 0.545 | 247.8 | 8.5 | 0.048 | 0.57 |
| 300 | 10.25 | 1.589 | 85.0 | 8.5 | 0.061 | 0.73 |
| 500 | 10.25 | 1.589 | 85.0 | 8.5 | 0.09 | 1.08 |

## 4. VIP haftalık Çiftlik Kartı

Bir kartın haftalık XP payı en kötü durumda %1.61 (Sv 50–500, 30 dk–4 sa profilleri; sim29).

| Aday | VIP0..10 ek kart | VIP4 üst sınır | VIP10 üst sınır | Uygun |
|---|---|---|---|---|
| A_[0..0,1,1,1,1,1,1,1] | [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1] | %1.61 | %1.61 | evet |
| B_[..1,1,2,2,3,3,3] | [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 3] | %1.61 | %4.84 | evet |
| C_[..1,2,2,3,3,4,5] | [0, 0, 0, 0, 1, 2, 2, 3, 3, 4, 5] | %1.61 | %8.07 | hayır |
| D_[..2,2,3,3,4,4,5] | [0, 0, 0, 0, 2, 2, 3, 3, 4, 4, 5] | %3.23 | %8.07 | hayır |

Seçilen: **B_[..1,1,2,2,3,3,3]** · adaptör değeri seçilenle aynı: **EVET**.
C04 öncesi durum: VIP4+ günlük +1 kart haftalık 2 sınırına takıldığı için haftalık kazanç 0 idi (J11 RED kanıtı).
