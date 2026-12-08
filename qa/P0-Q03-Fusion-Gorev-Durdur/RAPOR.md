# V30a P0: Birleşik adayda görev durdurma ve sürdürme

- Dal: `handoff/claude-v30-20261207`. Kaynak adayı [70f3b99](https://github.com/marazali02012-wq/Kirik-Muhur/commit/70f3b99bececdcce7ce418891111ab34014bd413); HTML SHA256 `5c3e74f83f4eb9a062254fc4c30bd6399d2790b2bc09fb24972d3d9b018f2c80` testten önce doğrulandı.
- Oyun ve kayıt kodu değişmedi. [Aynı tam TEST ZIP](https://drive.google.com/file/d/1Kj9oB3GlKCsgKCavjotACEcBbgxksW0U/view), 53260787 B, CRC32 `156bd3b6`, ZIP SHA256 `d7400be8bcb644402583f6f37151bcb66e6d6148f648da5d65f66d39804a36bb`.
- Chromium 142, 360×800, boş profil: ilk savaş görevine yürürken DURDUR ile 1,5 sn sabit konum, otomatik yürüyüş/savaş kapalı, ilerleme ve ödül aynı. DEVAM ET ile rota döndü. İlk 3 görev tek ödül makbuzlarıyla, son durum Sv3/426 altın. [JSON](ana-gorev-360.json).
- Chromium 142, 393×852, **kontrollü yan görev**: dokunmayla rota durdu, parmakla 65,1 oyun birimi manuel hareket. Yenilemede duraklatma ve ilerleme korundu; devam sonrası hedef 1→2 ilerledi. [JSON](yan-gorev-393.json). İki testte sayfa hatası yok.
- [Dört gerçek oyun ekranı](Gorev-Durdur.webp): 360 durdur/devam, 393 yeniden açılış/ikinci hedef. 360'ta geçici görev bildirimi üst sağ ikonlarla kısmen örtüşüyor; düzeltildi sayılmadı. Yerleşim ve [Kung Fu Saga referansı](https://play.google.com/store/apps/details?id=com.rxsjus.an.watt) korundu.
- Tekrar: `CHROME=/path/to/chrome python live_pause.py index.html 360 out 2 3`. Yan görevde mevcut `q03_touch_suspend.py` ve `run_legacy.py` kullanıldı.
- Sırada [tam zincir 360/412](https://github.com/marazali02012-wq/Kirik-Muhur/actions/runs/47984596850) sonucu, Görev 13 ölüm/dirilme ve fiziksel Android. Bu QA kaydı yayın kabulü değil. Geri dönüş: yalnız bu QA kaydı/liste maddesi kaldırılır.
