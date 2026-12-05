# FBX15-P0 | Yeni Oyun kayıt niyeti V4 (TEST)
5 Aralık 2026 · Yalnız `kirik-muhur-3-224-superpowers-qa` · Temel: `8e6e646fe254be584542c6bd91d95767aeb628af`. Canlı/ana dal/Play ve gerçek oyuncu kaydı yok. Oyun sürüm etiketi ve sanat değişmedi; V4 test paketi adıyla ayrıldı.

## Kök neden ve dar onarım
V3, IndexedDB'de bir değer olarak duran `null` veya `undefined` ile hiç niyet kaydı olmamasını aynı gördü. İki genişlikte her iki bozuk değerde de eski kayıtla açılışı etkinleştirdi ve açılışta yerel ayna yazıları yaptı. Sentetik örnekte kayıt kaybolmadı; güvenli açılış koşulu ihlal edildi. V4 aynı işlemin içinde `getKey()` ile anahtar varlığını ayrı okur; anahtar varsa bozuk değer de güvenli engel yoluna girer. Yeni sıfırlama da var olan bozuk anahtarın üzerine yazmaz. Şema, profil anahtarları, oynanış ve çizimler değişmedi.

ALT3: Değeri kontrol etmek yokluğu ayıramıyordu; ayrı işlem araya yazma yarışı katardı; aynı işlemde anahtar ve değer seçildi. [W3C IndexedDB](https://www.w3.org/TR/IndexedDB/) bu ayrımı doğrular. [Kung Fu Saga resmî mağaza görseli](https://play.google.com/store/apps/details?hl=en&id=com.rxsjus.an.watt) mevcut oyun görünümü için incelendi; kayıt davranışına kanıt değildir. Görselde gerçek Chromium giriş ekranları yan yana, değişiklik yalnız doğrulanamayan kaydın uyarısı. Replica çalıştırılmadı; görsel kanıt Playwright Chromium.

## Sürüm sınırı ve güvenli kullanım
Mevcut V2, bekleyen V3/V4 sıfırlamasını anlamaz. 360/393'te belirtilen noktada V2 aynı profilin tek yazıcısı olduğunda 4509 altınlı eski veriyi tekrar IndexedDB'ye kopyaladı. Yeni sürüm döndüğünde iki kayıt korundu, açılış engellendi. Tamamlanmamış sıfırlama varken aynı profilde V2'ye dönülmemeli. Temiz geçişte (işlem niyeti yok) V4→V2→V4'te mevcut 16 görev, 4509 altın ve tek görev makbuzu korundu. İki sürümü yan yana çalıştırma yayın kabulü değil. Sonraki iş: ortak profile geri dönüşü güvenli kılacak sürüm sınırı; önce yalıtılmış alternatifler ve Android/WebView davranışı. Fiziksel Android ve genel P0 açık; ileri modlar kilitli.

## Tam test paketi
[Tek index.html, özel Drive](https://drive.google.com/file/d/1tzHDp-K4BwpFlbGZdT3r_u3s84-2dal7/view?usp=drivesdk), 52.474.967 bayt. ZIP SHA-256 `ed107b7e4db7b3e7537d823318e8fc37fac72057181ac7c98d3e426bf2524355`; HTML `5b9a082d5301a0b206eda699083cf71bf50be61145c9fc79dcf6bcd2cea7728b`. Drive'dan geri indirildi; aynı baytlar, CRC ve iç HTML özeti doğrulandı. Erişim yalnız sahip. Önceki V2 ve V3 paketleri değiştirilmedi.

[Önce / sonra ve ayrı sürüm sınırı](kontrol.webp). `patch-v4.py`, `RUN.sh`, `boundary.py` ile tekrar üretilebilir; `prior.py` ve sentetik `seed.json` önceki kardeş QA klasöründen. `boundary-sonuc.json` RED ve yeşil vakaları ayrı gösterir, `regression-result.json` önceki akışları kaydeder. 

### Ölçüm özeti
- 360/393 Chromium: V4 10 olumlu sınır testi; 8 bozuk niyet denemesi (null, undefined, bozuk içerik, uyumsuz sürüm) ve 2 temiz sürüm dönüşü. Açık kalan iki V2 karışık sürüm denemesi RED, başarı sayılmadı. V3 kontrolünde ayrı 4 boş-değer RED ve 2 V2 sınır RED.
- Ayrı önceki akış regresyonu: 22 Chromium senaryosu (sekme kapanışı/yerel ret/iptal/çelişki/tek sahip/yeni kahraman). `first-new-v4.py`, V4'te reset niyetinin gerçekten yokluğunu anahtar üzerinden ölçer; eski testin yalnız nesne değerini denetleyen ifadesi bu nedenle güncellendi. 31 gömülü JavaScript bloğu `node --check` geçti.
