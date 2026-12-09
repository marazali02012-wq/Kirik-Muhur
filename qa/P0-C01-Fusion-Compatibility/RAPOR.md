# C01 kırmızı yıldız füzyonu: V30a aktarım kapısı

İncelenen aday: [C01 core](https://github.com/marazali02012-wq/Kirik-Muhur/blob/d44d4489f293d613a4a0435fd90c9bf0c14567ca/qa/C01-Ekipman-Fuzyon/km_c01_core.js) ve [adaptör](https://github.com/marazali02012-wq/Kirik-Muhur/blob/d44d4489f293d613a4a0435fd90c9bf0c14567ca/qa/C01-Ekipman-Fuzyon/km_c01_adapter.js). Hedef dal V30a, c8e23978632cad0b569ecc47cf522346cea17a1a. Önceki 180/180 birleşik P0 kanıtı C01 için kanıt sayılmaz.

- Aday `pay → consume → make → stamp → save` ile küresel cüzdan, çanta ve öğe sözlüğünü kayıt öncesi değiştiriyor. Adaptör `!!save(false, null, true)` kullanıyor; tamamlanmayı bekleyen bir Promise başarısız olsa bile boolean olarak true. Core da o anda olumlu makbuz döndürüp ikinci işlem kilidini açıyor.
- İzole gerçek aday C01 çekirdeği + kontrollü gecikmeli/iptal olan kayıt: beş geçerli kırmızı 2★ girdi bellekte tüketildi, tek çıkış ve makbuz erken gösterildi; simüle kalıcı kopyada beş girdi ve eski bakiye kaldı. Fixture’daki 40 altın yalnız belirteç, gerçek kırmızı tarif ücreti iddiası değil. Bu izole kayıt sözleşmesi RED; fiziksel cihaz veya tamamlanmış V30a + C01 tarayıcı testi değil.
- [V30a mevcut P0 sözleşmesi](../P0-T01-Fusion-Native/RAPOR.md): kayıt onayına kadar geçici dünya, ret durumunda hiçbir harcama/öğe kaybı yok, eşzamanlı ikinci işlem reddedilir. Eski C01 adapter'ını veya dalı birleştirme.
- Sonraki test: sadece kırmızı tarif kurallarını mevcut atomik işlemin staging yoluna bağla. Beş geçerli girdi, yanlış renk/çift girdi retleri, bekleyen abort, çift tıklama, gerçek native IndexedDB onayı + yeniden yükleme, mevcut normal füzyon regresyonu. Canlı, oyun HTML'i, ana dal ve yayın değişmedi.

Çalıştırma: aday core dosyasını yerel `core.cjs` olarak al ve `node compat-red.cjs /path/to/core.cjs` çalıştır. Çıktıda RED’in gözlendiğini doğrula.
