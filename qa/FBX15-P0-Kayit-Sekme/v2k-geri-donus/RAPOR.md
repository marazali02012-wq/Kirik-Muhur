# FBX15 P0 | V2K kontrollü geri dönüş testi (ayrı QA aracı)
5 Aralık 2026 · `kirik-muhur-3-224-superpowers-qa`; kaynak/kanıt temeli `1d71f855de9b7a10875adda46bc914f6c456df72`. Güncel V4 ve orijinal V2 paketleri, kayıt şeması/oturum kilidi, oynanış, ana dal ve canlı değişmedi. V2K **güncelleme veya oyuncu sürümü değildir**; dokunulmamış V2 ile karıştırılmamalı. Yeni Oyun bu geri dönüş aracında kapalıdır; V4'te açık ve değişmedi.

## Kök neden ve karar
Orijinal V2, aynı profilde tek yazıcılığı alabildiğinde bilmediği V4 işlem kaydını yok sayarak eski yerel kopyayı geri getirir. V4'te yapılan değişiklik eski indirilmiş dosyanın davranışını değiştiremez. Üç seçenek: yalnız manuel uyarı; bütün kullanıcıların depolama sürümünü yükseltip eski dosyayı zorunlu kilitleme; değişmeyen şema üzerinde korumalı ayrı geri dönüş aracı. İkincisi eski istemci/cihaz regresyonu riskiyle yapılmadı. Üçüncü seçenek seçildi; yayın önlemi olarak orijinal V2 aynı profilde **kullanılmamalı**.

V2K mevcut tek-yazıcılığı alır; ana kayıtla aynı IndexedDB okuma işleminde V4 işlem anahtarının varlığına bakar. İşlem anahtarı varsa (değeri bozuk/boş olsa da) veya sorgu başarısızsa hiçbir kayıt yazmaz, güvenli açılış uyarısı verir. Açık işlem yoksa normal V2 geri dönüş davranışı çalışır. Ayrı eski aynalama ve kurtarma girişleri de muhafız geçmeden yazamaz. [W3C IndexedDB](https://www.w3.org/TR/IndexedDB/); [Kung Fu Saga mağaza görseli](https://play.google.com/store/apps/details?hl=en&id=com.rxsjus.an.watt) yalnız görsel referans. Varlık kopyalanmadı. Karşılaştırma gerçek Chromium ekranı, Replica değil.

## QA matrisi
360×800 ve 393×852 Chromium:
- Native V4 sıfırlaması commit etti, eski sekmenin tamamlanma işleyicisi çalışmadan kapanış. V2K önce yazıcı olamadı; devralınca da sıfırlamayı geri almadı. Yerel ve IndexedDB verileri/işlem kaydı aynen korundu; V2K kapatılıp V4 açıldığında **onaylı** sıfırlama tamamlandı.
- Native işlem iptalinde V2K güvenli açıldı; 16 görev, 4509 altın ve tek makbuz korundu. Çift teslim iki kez reddedildi.
- V4'e dönüldüğünde yerel kayıt silme hatasında V4 eski kopyayı geri yükledi, 4509 ve tek makbuz korundu; normal V2K açılışı da sonra geçti.
- Boş işlem anahtarı ve işlem anahtarı okuma hatasında yazma/silme ve normal oyun yok. İşlem yoksa V2K→V4 açılışları, tek makbuz ve reddedilen mükerrer teslim doğrulandı.
- 31 JS syntax; fiziksel Android/WebView, canlı ve ana sürüm ayrı açık. [Gerçek ekran](proof.webp). Tam sonuç `sonuc.json`. Eski RED kaydı silinmedi.

Ayrı [V2K test ZIP'i](https://drive.google.com/file/d/1dlpVwLjB78KIatX98jtNHunRyoS5KFvy/view?usp=drivesdk), 52.474.424 bayt, tek index.html; SHA256 `79bd2d03558675874fc56d178c331340cfa687072a375ace0854c37bff39c93f`, HTML `d0ffe573dd99781dae62d6c885a38c9930c41dc4b9c354e5b63ccaefe48f91d9`. Geri indirme, CRC, yalnız sahip. Güncel [V4 test ZIP'i](https://drive.google.com/file/d/1tzHDp-K4BwpFlbGZdT3r_u3s84-2dal7/view?usp=drivesdk) aynen korunur. Geri alma: geçici V2K testini bırak, güncel V4'e dön. Bekleyen işlem varsa orijinal V2'yi açma.

Yeniden üretme: doğrulanmış V2/V4 HTML'leri (V2 `v2.html`, V4 `v4.html` ve aynı dosyanın `index.html` kopyası), `patch-rollback.py v2.html rollback.html`. `seed.json`, `close.py`, `prior.py` önceki V3 QA'dan; `prior.py` girdi HTML özeti V4 özeti `5b9a082d5301a0b206eda699083cf71bf50be61145c9fc79dcf6bcd2cea7728b` olmalı. `CHROME=/.../headless_shell python verify.py 360 pending`; `393` ve `abort remove-denied null key-fault clean` diğerleri. Engellenen bekleyen işlemde V4'e dönüş yalnız testi başlatan sentetik kayıt için; gerçek kullanıcı kaydına burada dokunulmadı.

12/12 yerel Chromium olgusu geçti.
