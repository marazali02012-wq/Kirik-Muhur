# FBX15 / P0–Q03: Köy–orman sınırında görünürlük ve kayıt kontrolü

Aktif dal: `kirik-muhur-3-224-superpowers-qa`. Baz QA kaydı `e70517a06037a918f10015818c1ca4c2bb5fafeb`. Oyun HTML'i değişmedi; bu commit yalnız yeniden üretim, sonuç ve gerçek oyun kareleri ekler. [Tek HTML test ZIP'i](https://drive.google.com/file/d/1nPDE8XRBuWSufsUA1UpjHtZzEL56D6Pq/view), bu tur geri indirilip CRC ve hash yeniden doğrulandı: ZIP `d90dd6d422fb53349bb04c6137fef9c124d330e2218325bd2ff2bbb02d830ba6`, HTML `36da3e8bff08d877dbe65d6ee380d459ee9a5f9de7ba02152494752b432888d7`. Modifiye oyuncu kaydı kullanılmadı.

## Kaynak ve test sınırı

[MDN visibilitychange](https://developer.mozilla.org/en-US/docs/Web/API/Document/visibilitychange_event) ve [Chrome Page Lifecycle](https://developer.chrome.com/docs/web-platform/page-lifecycle-api): gizlilik bildirimi, kayıt ve yaşam döngüsü ayrı kontrollerdir. [Kung Fu Saga resmî mağaza sayfası](https://play.google.com/store/apps/details?hl=en-US&id=com.rxsjus.an.watt) ve [ilk el oyuncu rehberi](https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b) oyun ve çevrimdışı ilerleme referansı; çevrimdışı ilerleme ile durdurulan canlı avın geri dönüşü aynı şey değildir. Burada çevrimdışı gelişim eklenmedi ve diğer oyunun gizli sekme davranışı iddia edilmiyor. Önceki [av görsel karşılaştırması](../fbx15-p0-q03-canli-av/RAPOR.md) korunur; yeni video karesi doğrulanmadı.

Gerçek Chromium freeze/resume denemesi bu başsız çalıştırıcıda yaşam döngüsü/görünürlük olaylarını üretmedi; dört koşuda bekleme zaman aşımı aldı. Temiz küçük sayfa aynı davranışı gösterdi; bu sonuç oyun başarısızlığı veya başarı kanıtı değil. Tam Chrome test indirmesi HTTP 403 verdi. Bunun yerine yalnız tarayıcı içinde görünürlük olayı enjeksiyonu uygulandı (Android işletim sistemi testi değil). Profil hazırlığından sonra oyun HUD dokunuşu, otomatik yürüyüş, bölge geçişi ve canlı hedef seçimi gerçek oyunda yürüdü.

## Sonuç ve görsel denetim

- 2 çözünürlük × aktif/duraklatılmış = **4/4 görünürlük benzetimi**. Diken Sürüsü 1/3 aktifken hareket başladı, sonra kapıya ulaşmadan belgeye gizli olayı verildi. 1,1 sn konum sabit. Gizli olay anındaki kayıt konumu, köy, görev seçimi, 1/3, altın ve duraklatma bayrağı doğru.
- Aktif rota görünürlük geri gelince ormana yürüyüp yaşayan `km366thorn4` hedefine geçti. Kullanıcı rotayı durdurmuşsa dönüşte köyde ve hareketsiz kaldı; yalnız DEVAM ET'e basınca geçiş oldu. Sayaç 1/3 ve teslim makbuzu 0 değişmedi.
- [Gerçek oyun kareleri](bolge-arka-plan.jpg) sol: geri dönüşte duraklatılmış 1/3, sağ: devamdan sonra Ruh Ormanı ve yaşayan Diken Kurdu. Bunlar uygulama arka plana atılmış fiziksel telefon görüntüleri değildir. Oyunda görsel değişiklik olmadığı için görsel piksel farkı üzerinden başarı uydurulmadı. Araçlar: Chromium, Playwright/Apache-2.0, Pillow/HPND, Python.
- Sırada, bölge geçişinden hemen önce gizli olaydan sonra sekmenin tamamen sonlanması ve temiz açılışta son konum/av kaydının geri gelmesi (laboratuvar); fiziksel Android arka plan ve işlem sonlanması ayrı açık. Ana dal, P0 genel kabulü, P1/Kule Kat 4 ve yayın değişmedi.
