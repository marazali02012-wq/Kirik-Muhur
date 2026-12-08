# P0 — Kül Geçidi / Kıvılcım Özü
- Aday: V30a P0 Yan Görev Ödülü, HTML SHA-256 `ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f`. Oyun HTML'i ve denge değiştirilmedi.
- Dal: `handoff/claude-v30-20261207`; taban: `90e2b230476e70c1703bd5dc0729850992a57dc0`.
- Temiz kadın Kül İzci, gerçek Chromium dokunuşları. İlk 11 ana görev, 11. görevden önce kilit, Kül Geçidi'nde söz konusu NPC'den kabul. Oyun saati, profil ve güç enjekte edilmez.
- Zincir: 0/4 kabul → 1/4 durdur/kapat/aç → devam → 4/4 → Münzevi Sela rotası (kaynak NPC kimliği `hermit`) → tek makbuz ve art arda iki yeniden açılış. NPC ödülü gösterilen miktarlardan ayrı doğrulanır; avdan gelen toplamları NPC ödülü diye sayma.
- Beklenen: +130 altın, +170 XP, +4 ruh tozu; güvenli kayıt onayı gelmeden ödül penceresi geçmemeli. 320/412 tarayıcı sonuçları ve ekranlar Actions çıktısında, başarı kadar başarısızlık da saklanır.
- Durum: İlk kayıt: test kodu hazırdı; sonuç aşağıda. Fiziksel Android, P0 genel kabulü ve yayın açık. Bu değişiklik yalnızca QA / CI; geri alma yolu bu test commit'ini geri almak.

## Doğrulandı: 08.12.2026
[GitHub Actions 48061537387](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/48061537387) iki iş de başarılı; kullanılan QA commit 34c4b8c09b63cab483ef404dc851f25080c2d99d. İki ZIP indirildi; SHA-256, CRC, iç rapor ve oyundan altı ekran görüntüsü bağımsız doğrulandı. Bağımsız denetleyicinin ilk okuması eski şemadaki üst seviye sınıf alanını aradı; doğru `end.cls/gen` yolu ile tekrar okundu. Bu bir oyun/CI hatası değildi.

| Ekran | Süre | Son altın / toplam XP / ruh tozu | Makbuz | Artefakt SHA-256 |
|---|---:|---|---:|---|
| 320×568 | 8,5 dk | 2645 / 4315 / 148 | 1 | `bfb01f6561bf0ea8f5a9d8b487f6188fb7bf5b4a093c895e665a397c927ec90d` |
| 412×915 | 8,6 dk | 2634 / 4288 / 153 | 1 | `a7e5bf7b9379ed42d67056cbc2f8aa66406db791bad6b482a849782fb2848910` |

Temiz kadın Kül İzci profili: 11 ana görevin her biri bir makbuz, önceden kilitli, NPC kabulü 0/4, yeniden açılışta 1/4 ve manuel duruş, devam ile 4/4, +130 altın/+170 XP/+4 ruh tozu ve yalnızca bir makbuz. Av ganimeti toplamları NPC ödülüne katılmadı. İki sonraki açılışta altın/XP/toz ve tek makbuz korundu.
[Oyun içi denetim: 320 px ara açılış ve 412 px ödül](kivilcim-320-412.webp). Ana dal, oyun HTML'i ve dağıtım değişmedi. Fiziksel Android açık. Sırada aynı Kül Geçidi'nde aynı düşmana sayan iki açık avın (Kıvılcım Özü/Kül Nöbeti) görev ve ödül ayrımı; 13 doğal ana görevden sonra.
