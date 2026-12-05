# P0 bozuk Yeni Oyun niyeti — V15 kontrolü (05.12.2026)

Diğer dalın V4 bulgusu V15'te yeniden sınandı. Bulgu: IndexedDB'de niyet anahtarı var ama değeri `null`, `undefined`, metin, yanlış sürüm ya da yanlış yerel kayıt; ana IDB kaydı yok.

[test_intent_v15.py](test_intent_v15.py), 360 ve 393, sentetik profil. Sonuç **20/20 ×2**:
- Kahraman depoda ve oyunda aynı kalıyor.
- Sıfırlama tamamlanmıyor.
- Sonraki kayıt IDB'yi yeniden yazıyor ve bozuk anahtarı siliyor.
- Sayfa hatası yok.

Aynı durum, bayt bayt yeniden üretilen HUD `dcf04728` yapısında da denendi. O yapı açılışı durduruyor ve "KAYDI TEKRAR KONTROL ET" 3 kez + yeniden yükleme sonrası hâlâ kilitli ([ekran](gorsel/hud-null-niyet-kilit-360.jpg)). V15'te kahraman açılıyor ([ekran](gorsel/v15-null-niyet-360.jpg)).

HUD yapısında arşiv VM 50/50 ([TAP](legacy-vm-hud-dcf04728.tap)). Tam karşılaştırma: [Drive ↔ GitHub eşitleme](../../docs/DRIVE_GITHUB_ESITLEME_2026-12-05.md).
