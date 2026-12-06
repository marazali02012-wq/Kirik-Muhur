# V28 durumu: GEÇERSİZ (kullanıcı 06.12.2026 "XP ve seviye sıralaması düzeltmesi" komutu)

Komut:
- "Günlük toplam XP kazanımına yapay sınır koyma."
- "XP kazanımını belirli bir seviyeye ulaşınca durdurma."
- "XP zindanı için önerilen koşu başına XP tavanını şimdilik uygulama."
- "V27 üzerinden devam et."

Bu nedenle V28 yamasındaki üç kural **uygulanmaz**:
- günlük seviye tavanı tablosu,
- XP Zindanı koşu tavanı (`patch_v28_xp.py`),
- sunucu migration 0005 taslağı. Bu taslak commit edilmedi.

Klasör kayıt olarak kalır: kalibrasyon yöntemi ve kök neden bulguları.

Yeni çalışma: `qa/V29-XP-Siralama/`.
- Sınav Mührü fiyat tavanı (V28 madde 7) bu komutta yeniden değerlendirilecek. V29 oyun yamasında ayrıca belirtilir.
- B2 malzeme yaması `patch_v28_b2.py` V28 tabanlıdır. V27 tabanına taşınması açık iş.
