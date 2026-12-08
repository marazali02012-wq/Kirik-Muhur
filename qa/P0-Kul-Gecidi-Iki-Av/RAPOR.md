# P0 — Kül Geçidi'nde aynı düşmana sayan iki av
Aday V30a: HTML SHA256 `ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f`; dal `handoff/claude-v30-20261207`. Taban `d337f23c4a758974a2083fbda72ed33270df53d4`. Yalnız QA/CI, oyun değişikliği yok.

Temiz kadın Kül İzci, saat/kayıt/güç enjekte edilmez. 13 ana görev gerçek tarayıcı dokunuşuyla bitirilir. Aynı harita ve aynı Kül Kıvılcımı türü, iki aktif görev: Münzevi Sela'dan Kıvılcım Özü (4), Geçit Bekçisi Varan'dan Kül Nöbeti (6). İlk kısmi sayımda durdur ve diğerine geç; iki aktif sayacı kısmi ilerlemede yeniden aç, her avı sırayla bitir. Yalnız takip edilen av artmalı; NPC/ödül kutusu ve yerel kayıt makbuzları [0,0] → [1,0] → [1,1]. Ayrı ödüller +130/+170/+4 ve +180/+350/+5; iki yeni açılışta değişmemeli.

320/412 Actions, sonuç ve gerçek oyun kareleri bekleniyor. Başarısız koşu kanıtı saklanır. Fiziksel Android, genel P0 ve yayın açık. Geri dönüş: bu QA commit'ini geri al.

## İlk koşu ve ölçüm onarımı
- Actions 48070696039: 320 ve 412 iki iş de RED. 13 ana görev tek makbuzla geçti; aynı haritada ilk av seçildikten sonra 110 ms dış örnekleme tam 1/4 anını yakalayamadı ve gerçek av 4/4 teslim gördü. Kül Nöbeti henüz alınmadı; çift sayaç testi kabul edilmedi. RED kaydı korunur.
- Yeni denetim route tıklamasından önce oyun içi kare izleyicisini açar, kısmi sayaç sıçramasını kaydeder ve aynı gerçek HUD DURDUR düğmesini klikler; tam 1 yerine pozitif ve bitmemiş sayaç şartı. Aynı karede tamamlanırsa geçmez ve iz kaydedilir. Oyun saati, hasar, kayıt veya görev durumuna yazılmaz. Yeniden açılış ve iki makbuz koşulları değişmedi. 320/412 tekrar testi bekleniyor.

## Doğrulanan sonuç: 320 ve 412 piksel
- [Actions 48088838890](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48088838890) iki iş PASS; 320 iş 147556607307, 412 iş 147556607873. İki av 1/1 kısmi ilerlemede birlikte yeniden yüklendi; ardından 4/4 ve 6/6 ayrı tamamlandı. Ödüller 130 altın/170 XP/4 malzeme ve 180 altın/350 XP/5 malzeme. Makbuzlar [1,1] ve ödüller iki yeniden açılışta değişmedi.
- Görsel kanıt ve test çıktıları: [320](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48088838890/artifacts/16182493073), [412](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48088838890/artifacts/16181044502). Bunlar tarayıcı testleri, gerçek Android değil. Oyun kodu ve yayın değişmedi.
