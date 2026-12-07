# Kırık Mühür — Ekipman füzyonu, ganimet ve özel taş kuralları
07.12.2026 | Kullanıcı kararı + açık denge maddeleri. Bu belge kod yaması değildir.

## Kullanıcının son kararları
- Boss ganimetindeki yıldızlı ekipman doğrudan yalnız 2 yıldız olarak düşebilir. 3, 4 ve 5 yıldız doğrudan düşmez; füzyonla elde edilir.
- İşlem ayrı Füzyon / Birleştirme menüsünde yapılır.
- 5 adet kırmızı, 2 yıldızlı ekipman → 1 adet 3 yıldızlı ekipman.
- 3 yıldız sonrası pembe renkli ileri füzyonda özel taş gerekli. Kullanıcı 9 adet 3 yıldızlı önerisini cümle içinde geri çekti: 9 sayısı kesin tarif değildir.
- Pembe geçişin tam hedef yıldızı, eşya ve taş adedi, nadirlik ve başarı oranı henüz belirlenmedi.
- Kanat, binek ve ekipman geliştirme malzemeleri nadir olarak sınıflanır; düşüş oranları daha düşük tasarlanır.

- Özel taşın özgün adı **Rün Taşı** (kullanıcı önerisi, 07.12.2026). Referans işlevleri korunarak malzeme isimleri özgünleştirilebilir.

## Önceki kurallarla çakışma
- V30'un bosslardan 4/5 yıldız düşürme ve 4 yıldız garanti önerileri yeni kararla uyumsuz; yeniden tasarlanacak. Kule ve diğer doğrudan ödül kaynaklarının yıldız kuralı da kontrol edilecek; üst yıldızları füzyon dışından vermek kullanıcı niyetine aykırı olabilir.
- Önceki yıldız renk tablosunda 2 yıldız turuncu ve 3 yıldız kırmızıydı. Son görüşmede kırmızı 2 yıldız açıkça söylendi; renk ve nadirlik/yıldız eksenleri tüm kademeler için uzlaştırılmadan mevcut kayıtlar değiştirilmez.
- Eski kazanılmış eşyalar silinmez veya yıldızı düşürülmez.

## Referans ve denge
Kung Fu Saga ekran 135–138: ekipman füzyonu, 5 giriş yuvası, başarı gösterimi. 175/186: 3 yıldız kırmızı ekipmanı özel taşla kutsal ekipmana dönüştürme. 185 ve 187: canavar ekipmanı ve iç zırh için ayrı pembe füzyon taşları. Normal ekipman, pet ekipmanı ve iç zırh taşları birbirine karışmaz. Referansın kesin oranı ve bütün tarifleri bilinmiyor; yeni pembe tarif kullanıcı kararıyla netleşir.
Mevcut V29d test adayında ekipman düşme ihtimali B1 %30, B2 %40, B3 %70; B2 aile başına iki bağımsız malzeme zarı %35. Bunlar mevcut adayın değerleri, yeni onaylı oranlar değil.

## Açık işler ve kabul
- [ ] Her boss seviyesi/kademesi için 2 yıldızlı ekipman havuzu, renk, yuva ve gerçek düşüş olasılığı.
- [ ] 2→3 füzyonda 5 girdi; aynı yuva/kademe gibi uyumluluk şartlarını mevcut motorla doğrula; kullanıcıya göster.
- [ ] Pembe ileri füzyonun hedef yıldızı, taş tarifi, miktarı ve edinim kaynağı.
- [ ] Nadir geliştirme taşı, kanat ve binek özleri için düşük düşüş olasılıklarını seviye ve günlük haklara göre simüle et; kullanım/tüketim ile dengeli tut.
- [ ] B1/B2/B3, kule, sandık, garanti ve ödül yollarında üst yıldız kuralını doğrula.
- [ ] Yetersiz girdi, yanlış taş, çift tıklama, kayıt başarısızlığı, yeniden açılış ve eski eşya göçü testleri. Başarı oranı netleşmeden üretim koduna yeni olasılık ekleme.

Kaynak: [ana eksikler](KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md), [V30 ekonomi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md), [mevcut ganimet oranları](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/V29b-Birlesik/loot.csv).

## 07.12.2026 — ileri renk ve yıldız araştırması
Renk/nadirlik, yıldız ve ekipman kademesi birbirinden bağımsız eksenlerdir. Tek bir renk = tek bir yıldız varsayımı kullanılmayacak.

| Sistem | Referans bulgusu | Kırık Mühür karşılığı |
|---|---|---|
| Normal ekipman | Ekran 135/136: kırmızı 2 ve 3 yıldız; 5 giriş yuvası. Ekran 175/186: 3 yıldız kırmızı → 3 yıldız kutsal, özel taş gerekli. | 5 kırmızı 2★ → 3★ kesin; Rün Taşı ile kutsal/pembe geçiş önerisi. Kutsal ile pembe aynı kalite mi kesin değil; hedef yıldız ve tarif açık. |
| Pet ekipmanı | Ekran 185: kırmızı 3★ → pembe, özel taş. Ekran 001: renkli 4★ pet ekipmanından 25 adet sahiplik şartı ile 5★ füzyon açılımı; 25 adedin tüketildiği kanıtlanmadı. | Canavar Rünü (öneri); pembe ve çok renkli gelişim ayrı katalog. |
| İç zırh | Ekran 187: kırmızı → pembe, ayrı özel taş. Ekran 001: 17. kademe füzyonu, ileri Peri koşulu. | İç Zırh Rünü (öneri), ayrı katman ve tarif. |
| Kader | Ekran 190: ikili/üçlü nitelikli kader taşına özel füzyon malzemesi. | Çift Mühür Taşı (öneri), normal ekipman rünü tüketilmez. |
| Ruh ekipmanı | Resmi 23.02.2024 güncellemesi: pembe 1–3 yıldız Moodsoul ekipmanı. | Ruh Rünü (öneri), ayrı yıldız/kalite tablosu. |
| Normal ekipman alt renk | Oyuncu rehberinde aktarılan yükleme ipucu: turuncu 2★ → kırmızı 2★ → kırmızı 3★. | Kullanıcının doğrudan 2★ ganimet kuralı korunur; turuncu ara aşama zorunlu eklenmez. |

**Pembe sonrası:** Referans ekran 001 renkli pet ekipmanını doğruluyor ancak normal ekipman için pembe → çok renkli kesin geçişi, girdi sayısı, taş adedi, başarı oranı ve seviye koşulları açık kaynakta bulunamadı. Kırık Mühür tasarım adayı: kırmızı 3★ + Rün Taşı → pembe 3★; pembe sonrası çok renkli kalite için ayrı Prizma Rünü ve ileri füzyon. Her ikisi de test/denge adayıdır; kesin kullanıcı kararı olmayan miktar yazılmadı. Yıldız 4/5 yalnız füzyon; doğrudan boss ganimetinden çıkmaz. Yıldız/renk/kademe üç ayrı alan olmalı, üst kalite mevcut yatırımı silmemeli.

Kaynaklar:
- https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865 (resmi sürüm geçmişi)
- https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b (bağımsız oyuncu rehberi, yükleme ekranı aktarımı)
- https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md
- https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/158_68_YENI_EKRAN_METIN_DENETIMI.md

## Son kullanıcı görsel kararı — 07.12.2026
Ekipmanın kendisi yıldız seviyesine göre renk alacak; yıldız simgeleri sabit tek renkte ve sayıları açıkça görünür olacak. Yalnız çerçeveyi, yazıyı veya yıldız simgesini renklendirmek yeterli değildir. Çanta, kuşanılan ekipman ve eşya ayrıntısı aynı ekipman görsel rengini ve gerçek yıldız sayısını göstermeli. Bu karar görsel sunumu düzeltir; kesinleşmemiş ileri füzyon tariflerini veya eski kayıtları değiştirmez. Eski 1–5 renk tablosu ile son kırmızı 2★/3★ kararı arasındaki çakışma ayrıca korunur; belirsiz renk eşlemesi uydurulmaz. Gerçek oyun ekranı ve 1–5 yıldız görsel testi olmadan kabul verilmez.

## Kesin renk eşlemesi — 07.12.2026, son kullanıcı düzeltmesi
- 2★ ekipmanın kendi görseli kırmızı; 3★ ekipmanın kendi görseli de kırmızı kalır. 2★ → 3★ geçişinde yıldız sayısı artar, ekipman rengi değişmez. Yıldız simgeleri sabit tek renktedir.
- Bu karar eski 2★ turuncu eşlemesini geçersiz kılar. Diğer yıldızların renkleri bu konuşmada yeniden kesinleştirilmedi. Mevcut eşya verisi, ganimet ve füzyon kuralları korunur.
- Görsel kabul: gerçek 2★ ve 3★ eşyaların kendisi kırmızı görünmeli; yıldız sayıları sırasıyla 2 ve 3 olarak ayırt edilmeli. Çanta, kuşanım ve detay ekranında doğrulanmalı. Kod ve görsel test henüz açık.

## 07.12.2026 — Kullanıcı renk kararını referans araştırmasına bıraktı
Son sözlü talimat: sabit 1–5 yıldız renk tablosu konusunda tereddüt var; Kung Fu Saga sistemi esas alınarak araştır. Önceki sözlü beyaz/turuncu/kırmızı taslakları nihai matris olarak uygulanmaz. Yıldız simgeleri sabit renk, sayıları görünür; ekipmanın kendi özgün görseli kaliteye göre renk almalı.
- KFS ekran 135: kırmızı 2★ silah/zırh; 136: kırmızı 3★ silah/zırh; 137: kırmızı 2★ kolye/tılsım; 138: turuncu 2★ küpe/yüzük çıktısı ve 1★ girdiler. Ekran 200: kırmızı 2★ silah. Ekran 175/186: kırmızı 3★ → kutsal 3★ özel taşla. Ekran 185: kırmızı 3★ pet ekipmanı → pembe. Kaynak: 157_154 ve 158_68 referans dalı metin denetimleri, bu tur yeniden okundu; orijinal JPEG yeniden açılmadı.
- Bağımsız Kasım 2026 rehberinin aktardığı oyun yükleme ipucu: turuncu 2★ → kırmızı 2★ → kırmızı 3★. https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b . Resmi 23.02.2024 sürüm kaydı pembe 1–3★ ruh ekipmanını ayrıca doğrular: https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865 . Ruh ve pet ekipmanı normal ekipmanla karıştırılmaz.
- Referans sonucu: kalite rengi ve yıldız sayısı ayrı alanlar. Birden fazla kalite aynı yıldız sayısına sahip olabilir. Normal ekipman için referans tabanlı aday turuncu 2★ → kırmızı 2★ → kırmızı 3★ → özel taşla kutsal 3★. 1★ tüm renkleri, 4/5★ normal ekipman kesin renkleri, kutsal/pembe görsel eşitliği ve tarif oranları kanıtlanmadı. Yeni ara tarif veya kayıt göçü onaysız eklenmez; boss yalnız 2★ ve 5 kırmızı 2★ → 3★ kuralı korunur. Mevcut sanat özgün kalır. Kod ve gerçek görsel doğrulama açık.
