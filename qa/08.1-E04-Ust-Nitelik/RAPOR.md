# 08.1 / KFS-E04 · Üstün nitelikler: gerçek etki, ekipman farkı, sınırlar

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V5 `82b30d82…` → V6 `887ed0ec…2c57cac` ([paket](../../releases/08.1-V6-Nitelik/BIRLESTIRME.md)) |
| Değişiklik | [patch_tr_percent.py](patch_tr_percent.py): yalnız gösterim. "%0.5" → "%0,5" (çanta başlığı ve karşılaştırma farkı). Savaş formülü değişmedi. |

## Denetim
Oyunda gösterilen üstün nitelikler **Kritik** ve **Zırh kırma**. İkisi de `km215Stats` ile hesaplanıyor, `baseStats` sırasında `state.player.km215Combat`'a yazılıyor ve gerçek vuruş (`km215Damage`) bu nesneyi kullanıyor. Kritik = kuşanılı saldırı ekipmanlarının yıldız toplamı (≤%20), vuruş ×1,5. Zırh kırma = SAL taşı seviyesi/2 (≤%25), düşman savunmasının etkisini azaltıyor. Düşman→oyuncu hasarı `saldırı×çarpan − SAV×0,35`, en az 1.

## TEST (Chrome for Testing 158, 360 ve 393, geçti)
| Kontrol | Sonuç |
|---|---|
| Temel 100 SAL / 100 SAV | 65 hasar |
| Kritik %10, zar 0,05 / 0,2 | 98 (kritik) / 65 |
| Negatif veya NaN kritik/zırh kırma | 0 sayılır, 65 |
| Kritik 999 → %20 sınırı (zar 0,199 / 0,2) | kritik / değil |
| Zırh kırma %25 ve 999 | 74 (sınır) |
| Negatif saldırı, taşma | `null`, vuruş yok |
| SAV 1000'e karşı 1 SAL | en az 1 |
| 3 yıldızlı silah kuşanma | Kritik 0 → 3; karşılaştırma kutusu +3 |
| SAL1 taşı silaha | Zırh kırma 0 → 0,5 |
| Gerçek vuruş yolu, `Math.random` 0 / 0,99 | kritik 544 / normal 363 |
| Çantada gösterim | V5 "%0.5" (**RED**) → V6 "%0,5" |
| Regresyon V6 | Bacaklık zinciri, savaş duraklatma, doğal 75 sn oyun + Yeni Oyun, arşiv VM 50/50 |

[Önce/sonra](gorsel/nitelik-once-sonra.jpg).

## Açık kalan (E04)
Referans listesindeki isabet/kaçınma, kritik hasarı/direnci, hasar azaltma, gerçek hasar/direnç gibi nitelikler oyunda **yok**. Bunlar yeni savaş dengesi ve kaynak (eşya/taş/terfi) kararı gerektiriyor; referans değerleri kopyalanmayacak. Eklenirse her biri için formül, kaynak, ekran ve bu testteki sınır/fark denetimi uygulanmalı. Fiziksel Android yok.
