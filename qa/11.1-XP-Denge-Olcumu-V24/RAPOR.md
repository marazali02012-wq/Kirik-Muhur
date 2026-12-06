# 11.1 XP Arenası / XP Zindanı — denge ölçümü (V24, yalnız ölçüm)

| ID | sürüm | durum | kanıt | dosyalar | önce/sonra | test | Android | SHA/ZIP | commit | risk | sonraki |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P3-XP-DENGE | V24 (oyun kodu değişmedi) | ÖLÇÜLDÜ · KARAR BEKLİYOR | 48 gerçek savaş, 6 JSON | `balance_matrix.py`, `xp_*-*.json` | değer değişmedi | sayfa hatası 0 / 48 | BEKLİYOR | yeni paket yok | bu commit | denge kararı olmadan değer değiştirilmez | kullanıcı onayı |

Yöntem: oyunun kendi girişi (`km388Start`), otomatik savaş, can/hasar kısayolu yok. Süre = oyun içi saniye (`def.time - run.left`).
Ekipman: **bare** hiç yok · **low** her yuvada seviyeye uygun sıradan eşya +0 · **v14** nadirlik 3 + demirci +5 (V14 ölçümüyle aynı).
XP payı = oyunun formülü `km3132DiffPrize` / seviye ihtiyacı (seviye×95).

## XP Arenası (süre sınırı 90 sn, tek rakip, günde 3 hak)
| Zorluk / Sv | bare | low | v14 | XP payı / zafer |
|---|---|---|---|---|
| Normal Sv10 | 2,2 sn | 0,9 sn | 0,7 sn | %45 seviye |
| Normal Sv30 | 3,6 | 0,8 | 0,6 | %45 |
| Zor Sv30 | 6,6 | 3,1 | 0,8 | %56 |
| Zor Sv50 | 7,3 | 4,5 | 0,8 | %56 |
| Kâbus Sv80 | 12,5 | 8,0 | 4,5 | %68 |
| Kâbus Sv110 | 12,3 | 9,4 | 5,9 | %67 |
| Cehennem Sv150 | 17,2 (kalan can %6) | 14,6 | 9,2 | %81 |
| Cehennem Sv200 | 17,9 (kalan can %4) | 14,9 | 9,9 | %81 |

Hepsi zafer, **ekipmansız kahraman dahil**. Ekipmanlı kahraman 0,6–9,9 sn'de bitiriyor; 90 sn sınırının en fazla %20'si kullanılıyor.

## XP Zindanı (150 sn, 3 dalga, günde 2 hak)
| Zorluk / Sv | bare | low | v14 | XP payı / zafer |
|---|---|---|---|---|
| Normal Sv10 / Sv30 | 13,9 / 13,6 | 7,0 / 6,2 | 6,3 / 6,4 | %80 |
| Zor Sv30 / Sv50 | 17,6 / 17,4 | 13,5 / 14,0 | 6,1 / 6,8 | %100 |
| Kâbus Sv80 / Sv110 | **yenilgi** (3. dalga) | 18,9 / 18,7 | 13,8 / 15,0 | %120 |
| Cehennem Sv150 / Sv200 | **yenilgi** (2. dalga) | **yenilgi** (3. dalga) | 19,6 / 20,9 | %144 |

## Bulgular
1. **Arena 1–9 sn sorunu doğrulandı ve kök nedeni ölçüldü.** Aynı zorlukta arena rakibi zindan dalgasından çok daha kolay: Kâbus/Cehennem zindanı ekipmansız kaybedilirken arena ekipmansız kazanılıyor. Arenada tek rakip var; ortak `KM3132_DIFF` can/saldırı çarpanları arenaya ayrıca ölçeklenmiyor.
2. Zorluk farkı ekipmanlı kahramanda neredeyse kayboluyor: v14 ile Normal ve Zor arenada ikisi de 0,6–0,8 sn sürüyor.
3. Günlük XP: arena 3 × %45–81 + zindan 2 × %80–144 ≈ **günde 3,0–5,3 seviye**, ve bu seviyeden bağımsız (ödül seviye×95 ile ölçekli). 1→500 eğrisiyle birlikte karar verilmeli.
4. Hata yok: 48 savaşta sayfa hatası 0, seçilen zorluk koşuya doğru geçiyor (`diffRun`).

## ÖNERİ — uygulanmadı, kullanıcı onayı gerekir
- **A (önerilen):** yalnız arenaya özel rakip can çarpanı (ör. ×4–6). Hedef: v14 ekipmanla 20–45 sn, ekipmansız Kâbus/Cehennem'de yenilgi riski. Tek değer, tek yer; zindan etkilenmez.
- **B:** arenaya 2–3 rakip veya dalga ekleme. Daha çok değişiklik ve yeni test gerektirir.
- **C:** olduğu gibi bırakmak (arena = kısa günlük XP). Bu durumda menüde "kısa savaş" diye açıkça yazılmalı.
- XP miktarı (günde 3–5 seviye) ayrı bir karar; 1→500 doğal ilerleme simülasyonuyla birlikte ele alınmalı.

Kullanım: `python3 balance_matrix.py <html> <seed> <xp_arena|xp_dungeon> <bare|low|v14> <out.json>`
