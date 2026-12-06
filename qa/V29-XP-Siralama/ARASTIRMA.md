# Referans oyun sistemleri araştırması (yalnız sistem mantığı; ad, çizim ve görünüm alınmaz)

Kaynak düzeyi:
- **DOĞRULANDI:** kamuya açık bir kaynakta açıkça yazıyor.
- **BULUNAMADI:** kamuya açık kaynakta yok. Tahmin yazılmadı.

| Sistem | Bulgu | Düzey | Kaynak |
|---|---|---|---|
| Çevrim dışı kasma (Offline Grinding) | Var. Süre sınırlı. 2 saat ve 5 saat süre uzatma kartları ödül olarak dağıtılıyor. | DOĞRULANDI | [Dudcode kod listesi](https://www.dudcode.com/code/kung-fu-saga-may-2024-codes/), [Gamer Tweak](https://gamertweak.com/kung-fu-saga-codes/) |
| EXP iksiri (EXP Potion) | 1,5× XP, 1 saat. Ödül paketlerinde veriliyor. | DOĞRULANDI (ikincil kaynak) | [Dudcode](https://www.dudcode.com/game/kung-fu-saga/) |
| Savaş gücü | Güç (Battle Power) belirleyici ölçü; oyun ödemeye dayalı ilerlemeye yakın olarak tanımlanıyor. | DOĞRULANDI (rehber) | [BlueStacks rehberi](https://www.bluestacks.com/blog/game-guides/avatars-saga/avs-beginner-guide-en.html) |
| Trial Field | Kural, ödül ve süre bilgisi kamuya açık kaynakta yok. | BULUNAMADI | — |
| Level Sack | Kural ve miktar bilgisi kamuya açık kaynakta yok. | BULUNAMADI | — |
| Seviye sıralaması ve ödülleri | Sıralama ölçütü ve ödül tablosu bulunamadı. | BULUNAMADI | — |

## Kırık Mühür için sonuç (özgün tasarım)
- **Çevrim dışı gelişim zaten var.** V27'de birikim en çok 1200 dakika. Süre uzatma kartı gibi bir eşya ileride eklenebilir; bu bir XP tavanı değil, süreye bağlı kaynaktır.
- **EXP iksiri karşılığı.** Süreli XP çarpanı, ekonomi simülasyonu yapılmadan miktar belirlenmez (komut maddesi). V29 simülasyonunda bu kaynak **yok**.
- **Trial Field ve Level Sack** için güvenilir kaynak yok. Tasarım bunlara dayanmadı. Kullanıcı oyun içi ekran görüntüsü verirse yalnız kural mantığı çıkarılır.
- **Sıralama.** Seviye sıralaması güç sıralamasından ayrı tasarlandı (komut). Ayrıntı: `SIRALAMA.md`.
