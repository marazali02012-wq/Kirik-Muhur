# G01 — Kırık Mühür gerçek oyun görsel varlıkları çizim listesi
29.11.2026. Bağlı plan: [Görsel kalite ve düzen uygulama listesi](GORSEL_KALITE_DUZEN_UYGULAMA_LISTESI.md).
Amaç: poster veya sahte ekran değil, mevcut HTML5 oyununa ayrı ayrı bağlanabilen özgün grafik varlıkları. Aynı ailedeki ikonlar/çerçeveler set halinde üretilebilir; her parça ayrı dosya olarak ayrılır. Ekranlar tek tek gerçek oyun kodunda kurulur.
Sanat yönü: mevcut KayKit 2.5D/piksel dünyasıyla uyumlu özgün doğu-fantastik, eskitilmiş altın/bronz, koyu yeşim ve sıcak parşömen; okunabilirlik, küçük ekran ve performans öncelikli. Referans grafikleri kopyalanmaz.
## A — Panel parçaları
- [ ] A01 Ana panel çerçevesi — ilk çizim; dikey, şeffaf merkez ve dış alan, yazı/ikon/karakter yok, köşe ve kenarları 9 dilim için uygun. **Çizildi:** 1024×1536 RGBA PNG, merkez ve dış köşelerin şeffaflığı kontrol edildi. **GitHub PNG kaydı doğrulandı.** 9 dilim, optimizasyon ve HTML entegrasyonu açık.
- [ ] A02 Küçük bilgi paneli — **Çizildi:** 2172×724 RGBA PNG, dış köşe alfa 0, iç dolgu mevcut. **GitHub PNG kaydı doğrulandı.** Optimizasyon ve HTML entegrasyonu açık.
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

---

# G01 çizim listesi — 29.11.2026
Önceki bu adlı belge hedef dalda 404 döndürdü. Bu kayıt kullanıcının 29.11.2026 açık talimatından yeniden oluşturulmuştur; eski listenin tamamının kurtarıldığı iddia edilmez.
| Kimlik | Varlık | Çizildi | Optimize | Entegre | Test |
|---|---|---|---|---|---|
| A01 | Ana panel | Önceki bildirim; kaynak bulunamadı | Doğrulanmadı | Hayır | Açık |
| A02 | Küçük bilgi paneli | Önceki bildirim; kaynak bulunamadı | Doğrulanmadı | Hayır | Açık |
| A03 | Sekme paneli | Evet | Evet, 720x99 WebP 12800 B | Hayır | Bağımsız bileşen 4/4; gerçek oyun açık |
| A04 | Açılır pencere | Evet | Evet, 576x716 WebP 54,7 KB | Hayır | Önceki oturum bağımsız bileşen 4/4; oyun açık |
| A05 | Ödül paneli | Açık | Açık | Açık | Açık |
| A06 | Uyarı paneli | Açık | Açık | Açık | Açık |
| B | Ana/aktif/pasif/kilitli/geri/kapatma butonları | Açık | Açık | Açık | Açık |
| C | Ana sistem ikonları | Açık | Açık | Açık | Açık |
| D | İstatistik/kaynak ikonları | Açık | Açık | Açık | Açık |
| E | Nadirlik çerçeveleri | Açık | Açık | Açık | Açık |
| F | Ekipman yuvaları | Açık | Açık | Açık | Açık |
| G | Gerçek oyun ekranlarına uygulama | Açık | Açık | Açık | Açık |
A03: assets/g01/A03_sekme_paneli.webp; qa/G01/A03/asset-test.html; qa/G01/A03/RAPOR.md.
G01 ortak temel tamamlanmadan tüm ekranlara yayılma. 3.243 tam HTML ve görsel kalite listesi kurtarılmalı. A01/A02 kaynak PNG’leri 05.12.2026’da `g01-gorsel-varliklar` birleşimiyle bu dala alındı (`assets/ui/g01/`).
A04: assets/g01/A04_acilir_pencere.webp; qa/G01/A04/asset-test.html; qa/G01/A04/RAPOR.md.

## 04.12.2026 — Durum güncellemesi
Eski tablonun yerine: A01–A06, B01–B07, C01–C18, D01–D04 ve D07–D14, E01'in beş çerçevesi, F01–F10 mevcut ekranlara bağlandı. D05/D06 hazır ancak oyunda doğrulanmış gösterge olmadığından pasif. G: gerçek çanta/depo/posta, ekipman ve zindan/beceri örnekleri doğrulandı; tüm oyun ekranı, fiziksel Android ve giyilebilir yeni 3D set açık. Yeşim Mühür kadın tılsımı detayında 4 gerçek 3D açı ve GLB sunar. Aday paketi için [rapor](../qa/3.231-FBX15-G01-Gorsel-3D/RAPOR.md).

## Görsel kaynak dalı — 29.11.2026
`g01-gorsel-varliklar` yalnız görseller için main üzerinden açıldı. İki orijinal PNG Base64 → Git blob → tree → commit → dal güncelleme yöntemiyle başarıyla yüklendi; GitHub dosya boyutu ve blob SHA yerel orijinallerle eşleşti. Kayıtlı dosyalar:
- `assets/ui/g01/A01_ana_panel.png` — 1597904 bayt, SHA256 `056984ac3525b6ed0c529bff12b3594ecfdc568eea48fd38844d2995688bc6d8`
- `assets/ui/g01/A02_kucuk_bilgi_paneli.png` — 1437384 bayt, SHA256 `001a38c287447224cf4b4155f86f7750c963a59af749e20e4a86b2d5e44782b8`
ZIP: `Kirik_Muhur_G01_A01_A02.zip`, 2878789 bayt, SHA256 `9d0b30ed436c0645fd6e7b5a035f0bc6ee35483e8715c116808775f0abac3e86`. CRC ve orijinal dosya baytları doğrulandı. A01/A02 yüklemeleri doğrulandı; sıradaki çizim A03. PNG/ZIP doğrudan aktarılamazsa aynı Base64 yöntemini kullan: yerelde 4096 karakterlik satırlar halinde kodla, dosyayı bağlayıcı üzerinden eksiksiz oku, Git blob oluştur, ağaca ekle ve dalı güncelle; SHA ve boyutu doğrula. HTML entegrasyonu ayrı aşamadır.

## 04.12.2026 — G01 KayKit görsel paketi
- A01–A04 mevcut kaynaklardan doğrulandı; A05 önceki WebP kaynağından geri alındı. A06 ile B–F (55 yeni varlık, beş E renk varyantı dahil) üretildi. Toplam 60 ayrı WebP: 6 panel, 7 buton, 18 sistem ikonu, 14 durum/kaynak ikonu, 5 nadirlik çerçevesi, 10 ekipman yuvası.
- Nadirlikler doğrulanmış FBX10 HTML içindeki KM332_RAR: Sıradan, Nadir, Destansı, Efsanevi, Kadim. Yeni oyun nadirliği eklenmedi.
- Dört Chromium telefon görünümünde 60/60 açıldı, yatay taşma yok, uyarı açma/kapatma geçti. Görsel taramada 36–44 CSS px ikonlar kontrol edildi; bu bağımsız bileşen testi, gerçek oyun veya fiziksel Android testi değil.
- Özel Drive paketinin ZIP CRC'si ve yeniden indirme SHA-256 değeri doğrulandı: `7df728096a086fde45ad54bd6559ceb8b50c5f199ca940f0c41e0c35765a98c2`. Özel paylaşım bağlantısı bu herkese açık depoya yazılmadı. Dosya manifesti ve QA sonucu burada.
- G (gerçek oyun entegrasyonu ve Rol pilotu), fiziksel Android ve sanat kabulü açık. Ana index, kayıt ve mekanikler değişmedi.

## 04.12.2026 — R1–R10 çizim eki
24 temel KayKit uyumlu çizim, 12 eşya ailesi × 10 kademe = 120 WebP. Önceki 60 WebP korunarak toplu pakete eklendi. Kademe renkleri nadirlikten ayrı; ilk 10 gerçek ad aynen korundu. 4 sanal telefon boyutunda 120/120 açıldı, 40 kademe filtresi geçti. Özel Drive ZIP SHA-256: `1dc70a7d47a4882865910a568954f7321ca463150cc8cc4db428811817196916`. Oyun entegrasyonu ve fiziksel Android açık.

## 04.12.2026 — Yıldız rengi kararı (önceki R paletinin yerine)
R kademesi renk seçmez. 1 yıldız beyaz, 2 turuncu, 3 kırmızı, 4 yeşil, 5 çok renkli. Örneğin R1 ve R10 için üç yıldız aynı kırmızıdır. 24 şeffaf eşya çizimi ve ortak CSS tüm 600 ekipman × kademe × yıldız kombinasyonunu üretir. Önceki 60 G01 varlığı korunur. Dört Chromium telefon boyutunda 600/600 kombinasyon; eşleşme, filtre ve yatay taşma testi geçti. Bu test oyunda entegrasyon veya fiziksel Android testi değildir. Oyun kodu, yıldız ekonomisi ve nadirlik sistemi değiştirilmedi. Drive ZIP yeniden indirme SHA-256: `5b2552a932b783f93d2dd1819f7568ae7e4dab47540420182fa702fb9de3f6d5`.
