# C01 — Yeni kuralla çelişen mevcut test beklentileri (öneri; `online/` DEĞİŞTİRİLMEDİ)

**Ayrı yama:** [`server/online_test_beklenti_c01.patch`](server/online_test_beklenti_c01.patch) — `git apply --check` `online/` üzerinde temiz. Yama uygulanmış geçici kopyada doğrulandı: aday göç yokken 99/102 (yeni beklentiler RED), aday göçle **102/102** (GREEN). Yama ChatGPT alanına uygulanmadı; entegrasyon onayında uygulanır.

Bu üç test `online/test/` altında, ChatGPT P0 alanında. C01 aday göçü uygulanınca başarısız oluyorlar; çünkü
**07.12.2026 kullanıcı kararıyla geçersiz kalan** davranışı (boss/parça/garantiden doğrudan 3–5★) bekliyorlar.
Taban paket 102/102, aday ile 99/102 (kanit/log/sunucu-*.log). Başarısızlık silinmedi; entegrasyon onayında aşağıdaki beklenti değişikliği önerilir.

| Test | Satır | Eski beklenti | Yeni kurala göre öneri | Gerekçe |
|---|---|---|---|---|
| `boss.test.js` BZ-E01/E02 | `assert.equal(b3.max_star, 3)` | Sv150 B3 en yüksek 3★ | `assert.equal(b3.max_star, 2)`; ek: `s3+s4+s5 === 0` | Boss doğrudan yalnız 2★ |
| `katalog_v2.test.js` V30-K02 | `[16, 5, 4]` ve `[24, 5]` | Sv300 → 4★, Sv500 → 5★ (zorlanmış zar) | `[16, 5, 2]` ve `[24, 2]`; başlık "R16 ganimeti en çok 2★" | Aynı |
| `parca.test.js` V30-P03 | `stars 3` ve `craft(4)` Sv400 | Parça → 3★, Sv400 → 4★ | 3★/4★ üretim `KM_LOCKED` ve parça korunur; 2★ üretim başarılı | Parça doğrudan üretimdir, füzyon değildir. **Açık karar O-C01-4** (aşağı) |

Not: O39 parça/garanti modeli zaten TASLAK ve varsayılan kapalı. Kullanıcı 3★+ parçaların ne olacağını (dönüştürme, iade, füzyon girdisi) karar verirse V30-P03 buna göre yeniden yazılmalı.
