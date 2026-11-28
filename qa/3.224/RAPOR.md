# Kırık Mühür 3.224 — Ödül görünümü
- Temel: 3.223 ZIP SHA256 3ba414f57f00a7428033c988f340a365527d4959462b009ec486f826fb728fb3, CRC doğru.
- Kök neden: km325ShowReward XP=0 için koşulsuz kart basıyor ve seviye ödülü için npc+title birleştiriyor. Sadece render ve görünen sürüm değişti; bakiye, kayıt ve ödül işlemleri değişmedi.
- TDD: 3 yeni testten eski kodda iki beklenen hata, bir koruma testi başarılı; düzeltme sonrası 17/17 Node test sonucu (14 eski test dosyası + 3 yeni test) başarılı.
- Gerçek Chromium HTML, kayıtsız inceleme zorlanmış ve storage engelli; karakter oluşturma, dünya girişi, kontrollü seviye 10 ödülü; 320/360/393/412 px taşma/düğme denetimi başarılı. Ekran görüntüsü 360 px öncesi/sonrası karşılaştırıldı. KFS_Referans_10.zip içindeki 20 referansın önizlemeleri incelendi; bu arşivde doğrudan seviye ödülü ekranı saptanmadı. Özgün ortak tema korundu.
- Fiziksel Android, normal kayıt, doğal seviye ilerlemesi doğrulanmadı; 08.1/T01 açık. Ana index.html GitHub'da değişmedi. Bu işlem sadece yerel 3.223 test dosyasına uygulanacak yama.
- Yeni HTML SHA256 df9636b689333633cd4ef12d502d45a10bae1e1d571d80d420b2a3109fd87ed8.
- Tam ZIP CRC doğrulandı. SHA256 057e034860194dcca665bca6b8dd6452ff8e435a799555011e8caf6ef5fae998. İki 27.258.695 baytlık ham parça tekrar birleştirme testi başarılı.
- Kullanım: doğrulanmış 3.223 ZIP'i aç; python patch_3_224.py /yol/index.html çalıştır; test dosyasını oyun dizinindeki tests/ klasörüne koyup node --test tests/*.test.cjs çalıştır.
