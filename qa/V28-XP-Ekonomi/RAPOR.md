# V28 XP ekonomisi: kalibrasyon (simülasyon, oyun yaması değil)

Bu klasör yalnız **hesap ve simülasyon** içerir. Oyun dosyasına uygulama ayrı yamadadır (`patch_v28_xp.py`).

## Yöntem
- Model: `qa/BOSS-E04-E06-Ekonomi/sim.py`. Profil başına 1000 oyuncu, numpy, sabit tohum 20261206.
- Ek kurallar (`calib.py`):
  - **Zindan koşu tavanı:** `floor(floor(Sv·95·0.8)·zorlukXP)`; öldürme başına `tavan/40`.
    - Gerekçe: ölçülmüş kazanılan koşularda 49–93 öldürme var. Bu yüzden tavana 40 öldürmede ulaşılır ve fazlası ödül vermez.
  - **Geri düşüş:** Sv≥150'de en üst zorluk kaybediliyorsa bir alt zorluğa düşülür. V26 modelinin 0 XP verdiği kök neden budur.
  - **Günlük 20 tur:** 15 tur × `floor(95·Sv·0.06)`. Peri XP'sine sayılmaz.
- XP ihtiyacı: `round(95·Sv·m(Sv))`. m, 7 düğüm arasında doğrusal (Sv1 = 1.0 sabit). Ortak koordinat inişiyle hedef günlere oturtuldu.
  - Hedef günler: Sv50 = 7, Sv100 = 21, Sv200 = 51, Sv300 = 86, Sv400 = 131, Sv500 = 191.

## Sonuç (`v28_sonuc.json`)
| Profil | Sv500 günü P10/P50/P90 |
|---|---|
| DÜZENLİ | 188/191/195 |
| P30 | 194/197/202 |
| P60 | 186/188/191 |
| YOĞUN | P50 163 (günlerin %20'sinde tavanda) |
| DÜZENLİ+MÜHÜR | P50 177 |
| DÜŞÜK EKİPMAN | P50 198 |
| DÜZENSİZ | Sv500'e ulaşmıyor |

- Hedef 180–210 gün: **DÜZENLİ 191 → sağlanıyor.**
- İhtiyaç seviye boyunca monoton artıyor.
- 200 sonrası günlük kazanç / ihtiyaç oranı düzenli yükseliyor: 0.32 → 0.63. Yani ilerleme kademeli ağırlaşıyor.
- Peri 100: DÜZENLİ 39 gün (V26: 33). Peri formülü değişmedi.
- **Sınav Mührü:** V26 fiyatı 40·Sv·k ile DÜZENLİ+MÜHÜR profili Sv401–500 arasında P25 −5109 altın açık veriyor (günlerin %69'u eksi).
  - Öneri: `k·min(40·Sv, 6000)`. P25 +8059 altın, eksi gün yok.
  - Sv30 fiyatları (1200/2400) değişmiyor.

## Sınırlar
- Model, oyunun koşu ölçümlerinden türetilmiş ortalamalar kullanır. Gerçek oyuncu verisi değildir.
- Günlük tavan tablosu (`tavan`) hedef günlerin 1.15 katıdır. Önde koşan oyuncu bunu aşamaz.
