# FBX15 / P0–Q03: Kilitli dünya rotası takipteki yan görevi silmemeli

- Aktif dal: `kirik-muhur-3-224-superpowers-qa`. Oyun girdisi/değişen dosya: tek dosyalı `index.html`, yalnızca `startWorldRoute()`. Bu GitHub kaydındaki Python yaması kesin kaynak hash'inden yeni HTML'yi üretir; byte düzeyinde doğrulanmış tam oyun ayrı ZIP'tedir.
- Baz oyun commit'i: `66442d42e65a4596920f089fd1dfc9aa8f14b285`. Referans denetimi: `4ee6ee617be7388c3f623b299bacd72764a6f6a5`. Bu raporun commit SHA'sı GitHub commit başlığında yer alır (commit kendi SHA'sını içeremez).

## Kök neden ve ALT3

Büyük haritada Sisli Vadi kilidi rotayı doğru biçimde reddediyordu; ancak fonksiyon daha doğrulamadan görev ve antrenman odağını temizliyordu. Şifalı Yosun ilerlemesi 1/3 kalsa da etkin görev işareti kapanıp açınca ve yenileyince kayboluyordu. Düğmeyi tek başına devre dışı bırakmak ortak kod çağrılarını korumaz; temizleyip geri almak gereksiz durum yazımı yapar. Seçilen çözüm geçerli nokta ve bölge kilidi kontrolünü durum değişikliklerinden önce yapmak. Geçerli manuel rota davranışı ve kilit koşulu aynı.

## Test ve görsel denetim

- Kırmızı vaka, 393×852 çevrimdışı Chromium: eski oyun, Ruh Ormanı Şifalı Yosun 1/3, kilitli Sisli Vadi → Hedefe Yürü → Ruh Ormanı. İşaret ve görev odağı kayboldu; pencere/oyun tekrar açılınca da geri gelmedi. İlk test betiğinde CSS koordinatındaki alt piksel farkı tam dünya pikseline yuvarlandı, ardından hata tekrar üretildi.
- Yeşil vaka, 393×852 ve 360×800 çevrimdışı Chromium: aynı adımlar ve yenileme, Şifalı Yosun 1/3, işaret (980,560), 4509 altın ve başlangıçta durdurulmuş durum korundu; geçersiz rota başlamadı. Açık Arena Geçidi seçimi gerçek manuel rotayı başlattı; yan görev sayacı yine 1/3. Konsol hatası kaydedilmedi.
- [Önce/sonra gerçek oyun karesi](once-sonra.jpg): sağdaki karenin haritasındaki altın baklava işareti aynı yerde kaldı. Boyut aynı; Replica imgdiff yerleşim puanı iki Kırık Mühür karesi arasında %99, Kung Fu Saga ile benzerlik puanı değil. JSON, tekrar üretim betiği ve hedefli kaynak yaması bu dizinde. Görsel varlık veya çizim değiştirilmedi.
- 31 oyun JS betiği sözdizimi kontrolünden geçti. Kontrollü/sentetik test profili 16 ana, 12 yan görevle yeni HTML'de açıldı. ZIP bütünlüğü, HTML SHA-256 ve Drive kopyası doğrulandı. Çözünürlük testi fiziksel Android testi değildir.

## Kung Fu Saga, bu tur

[Oynanış rehberi, bölüm 2](https://www.youtube.com/watch?v=sx9Jm2SDStg): web oynatıcısında 00:16 ve 00:49 seçili konumlarda görünen oyun karelerinde görev satırı ve süreli karşılaşma aynı ekrandaydı. Kesintisiz izleme doğrulanmadı. [Oyuncunun bölüm 2 rehberi](https://medium.com/@anonnftgroup/part-2-of-the-kung-fu-saga-beginner-series-e61cf774daeb) görev satırından hedefe gidiş örneğini, [bölüm 5](https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b) ayrı sayaç ve NPC teslimini açıklıyor. Kilitli dünya rotası hatası Kırık Mühür'de üretildi; diğer oyunda aynı davranışın bulunduğuna dair iddia yok. Rehber/oyun varlığı kopyalanmadı. Araçlar: Chromium, Python, Node, Pillow/HPND, Replica imgdiff/MIT; yazılı kaynak ve video yalnızca referans.

## Paket ve sonraki kapı

- [Tam oyun test ZIP'i](https://drive.google.com/file/d/1-Y-wvQmA1ZmV-Z7uW9-hk-IzSInJIoAp/view) 52.43 MB / SHA-256 `acf06f7e116a139f9ab73e2e0d75b40793481caf49cb4371b213fa0ece70b7ff`. İç HTML SHA-256 `28799f87b2497e2ea4437566c9406d53576d2fc87d744c2f99054ff401c71bbe`.
- [Ayrı, sentetik test kaydı](https://drive.google.com/file/d/1lF-kxUSZOpfhXtM2O4IB570vaBH4cl6e/view), SHA-256 `1df7fef96eba04b308cf54cecc95cbafaac998d24f9d94a2f3602b75d42d137d`. Asıl oyuncu kaydının yerine konulmamalı.
- Q03 ve P0 genel kabulü açık. Sırada çalışan rotayı durdur → aynı hedefe devam → NPC'ye var ve teslim et birleşik testi; fiziksel düşük donanımlı Android ayrıca açık. P1/Kule Kat 4 açılmadı; ana dala aktarım ya da yayın yapılmadı.
