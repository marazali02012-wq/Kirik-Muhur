# G01 — Kırık Mühür gerçek oyun görsel varlıkları çizim listesi
29.11.2026. Bağlı plan: [Görsel kalite ve düzen uygulama listesi](GORSEL_KALITE_DUZEN_UYGULAMA_LISTESI.md).
Amaç: poster veya sahte ekran değil, mevcut HTML5 oyununa ayrı ayrı bağlanabilen özgün grafik varlıkları. Aynı ailedeki ikonlar/çerçeveler set halinde üretilebilir; her parça ayrı dosya olarak ayrılır. Ekranlar tek tek gerçek oyun kodunda kurulur.
Sanat yönü: mevcut KayKit 2.5D/piksel dünyasıyla uyumlu özgün doğu-fantastik, eskitilmiş altın/bronz, koyu yeşim ve sıcak parşömen; okunabilirlik, küçük ekran ve performans öncelikli. Referans grafikleri kopyalanmaz.
## A — Panel parçaları
- [ ] A01 Ana panel çerçevesi — ilk çizim; dikey, şeffaf merkez ve dış alan, yazı/ikon/karakter yok, köşe ve kenarları 9 dilim için uygun. **Çizildi:** 1024×1536 RGBA PNG, merkez ve dış köşelerin şeffaflığı kontrol edildi. 9 dilim, optimizasyon, GitHub varlık dosyası ve HTML entegrasyonu açık.
- [ ] A02 Küçük bilgi paneli
- [ ] A03 Sekme paneli
- [ ] A04 Açılır pencere
- [ ] A05 Ödül paneli
- [ ] A06 Uyarı paneli
## B — Butonlar
- [ ] B01 Ana altın; B02 ikincil koyu; B03 kilitli; B04 aktif sekme; B05 pasif sekme; B06 kapat; B07 geri.
## C — Sistem ikonları
- [ ] C01 Rol; C02 Çanta; C03 Depo; C04 Demirci; C05 Mücevher; C06 Füzyon; C07 Beceri; C08 Görev; C09 Posta; C10 Etkinlik; C11 Harita; C12 Boss; C13 Kule; C14 Zindan; C15 Pet; C16 Binek; C17 Kanat; C18 Kader/gelişim. Yalnız mevcut doğrulanmış işlevlere bağla.
## D — Durum ve kaynak ikonları
- [ ] D01 Saldırı; D02 Savunma; D03 HP; D04 Kritik; D05 Kaçınma; D06 İsabet; D07 Zırh kırma; D08 Güç; D09 Altın; D10 Ruh tozu; D11 Mücevher; D12 Kilit; D13 Uyarı; D14 Onay. Oyunda olmayan istatistikleri etkin gösterme.
## E — Nadirlik çerçeveleri
- [ ] E01 Mevcut oyundaki doğrulanmış nadirlik sınıfları için ayrı renkli çerçeveler. Yeni nadirlik uydurma.
## F — Ekipman yuvaları
- [ ] F01 Silah; F02 Kask; F03 Zırh; F04 Eldiven; F05 Bacak koruyucu; F06 Bot; F07 Kolye; F08 Yüzük; F09 Tılsım; F10 Küpe. Pet/binek/kanat yuvaları kendi mevcut ekran yapısı doğrulanınca ayrı.
## G — Gerçek oyun ekranlarına uygulama
- [ ] Önce ortak tasarım pilotu Rol. Ardından G01–G10 ana görsel planındaki sıra; çanta, depo, ekipman, demirci, mücevher, setler ve füzyon ayrı gerçek ekranlar. Başka sistemler kendi sırada.
## Her varlık için kabul
1. Çizim → görsel denetim → şeffaflık/kesim/ölçek/kenar kontrolü → mobil boyuta uygun PNG/WebP optimizasyonu → gerçek HTML'ye bağlama → 320/360/393/412 ekran testi → kaynak ve önce/sonra kanıtı.
2. Üretildi, denetlendi, entegre edildi ve kabul edildi farklı durumlardır. Bir çizim tek başına tamamlanmış kabul edilmez.
3. Ana index.html, mevcut kayıt ve mekanikler korunur. Bu belge oluşturulduğunda hiçbir yeni varlık entegre edilmiş değildir.
