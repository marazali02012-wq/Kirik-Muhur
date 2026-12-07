# C01 — 2★ arzı ve 3★ erişimi simülasyonu (Monte Carlo, 200 tohum)
Komut: `node sim/ekonomi_2yildiz.js <aday.html> sim/sonuc_90gun.json`. Sabitler gerçek HTML'den okunur (KM27_LOOT, KM27_STAR, KM27_STARMIN, KM27_FAM, KM3163_REQ, KM3101_RULES); zar sırası `km27Loot` ile aynıdır.

**Varsayımlar (onaylı değil, açıkça):** B1 günlük öldürme hafif 3 / orta 10 / yoğun 25; B2 2 hak (VIP0), B3 günlük hak oyundaki değer; oyuncu sabit seviye bandında (tablo Sv150 = K10) ve kendi seviyesine kadar kule katlarını geçmiş, kule günlük ödülünü her gün alıyor. Füzyon: aynı yuva + aynı kademe 5×2★ → 3★ (mevcut motor kuralı), maliyet mevcut formül 40·K·7 altın.

Kurallar: **TABAN** (V30a), **A** = yıldızlı her boss Kadim'i 2★ (K<4 → 0★) — **aday kural**, **B** = yalnız özgün 2★ zarı 2★, diğer yıldızlar 0★.

| Gün | Profil | 2★ toplam (boss+kule) T / A / B | Taban 1★ | Taban doğrudan 3★ | Toplam 3★ T / A / B | İlk füzyon günü T / A / B (gün+1 = yok) | A füzyon altını / boss altını |
|---|---|---|---|---|---|---|---|
| 7 | hafif | 7.31 / 7.88 / 7.31 | 0.48 | 0.09 | 0.09 / 0 / 0 | 8 / 8 / 8 | 0 / 4313.25 |
| 7 | orta | 7.41 / 8.370000000000001 / 7.41 | 0.76 | 0.2 | 0.2 / 0 / 0 | 8 / 8 / 8 | 0 / 6478.13 |
| 7 | yogun | 7.72 / 9.32 / 7.72 | 1.25 | 0.35 | 0.35 / 0 / 0 | 8 / 8 / 8 | 0 / 11271.75 |
| 30 | hafif | 31.25 / 33.88 / 31.25 | 2.12 | 0.52 | 0.6 / 0.67 / 0.09 | 30.65 / 28.23 / 30.65 | 1876 / 18663 |
| 30 | orta | 31.8 / 35.65 / 31.8 | 3.06 | 0.8 | 0.93 / 1.1 / 0.13 | 30.46 / 26.54 / 30.46 | 3094 / 27939.75 |
| 30 | yogun | 33.04 / 39.53 / 33.04 | 5.29 | 1.2 | 1.59 / 2.38 / 0.39 | 29.39 / 22.67 / 29.39 | 6664 / 47995.13 |
| 90 | hafif | 93.53 / 101.03999999999999 / 93.53 | 6.22 | 1.29 | 14.26 / 16.73 / 12.96 | 35.13 / 29.12 / 35.13 | 46830 / 55549.5 |
| 90 | orta | 95.17 / 106.47 / 95.17 | 9.15 | 2.15 | 16.2 / 18.14 / 14.04 | 33.48 / 26.91 / 33.48 | 50792 / 83572.88 |
| 90 | yogun | 99.01 / 118.82 / 99.01 | 16.22 | 3.58 | 19.55 / 20.11 / 15.96 | 31.08 / 22.7 / 31.08 | 56308 / 144232.13 |


## Sonuç
- **A, 2★ arzını bozmaz:** 2★ arzı her profilde tabandan yüksek (90 gün yoğun 99 → 119). 1★ ve 3–5★ doğrudan düşüş sıfır.
- **3★ erişimi:** 30 ve 90 günde A ≥ taban (90 gün hafif 14,3 → 16,7; yoğun 19,6 → 20,1); ilk füzyon daha erken (hafif 35 → 29 gün). B tabanın altında kalır (12,96) → reddedildi.
- **Kayıp:** ilk 7 gün tabandaki şans eseri doğrudan 3★ (0,09–0,35 adet) A'da yok. Bu, "3★ yalnız füzyon" kuralının doğrudan sonucu.
- **Altın:** A'da füzyon altını boss altınının hafif profilde %84'ü (90 gün). C03 ekonomi işinde altın dengesi ayrıca ölçülmeli.
- Kule günlük ödülü 2★ arzının ana kaynağı (90/90 gün); yalnız boss ile aynı yuva+kademede 5 adet toplamak hafif profilde çok yavaş. Sv150 üstü boss ailesi C02'de eklenince yeniden çalıştırılmalı.
