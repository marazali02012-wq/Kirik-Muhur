# R1–R24 ekipman kademe sağlaması — 07.12.2026

## Gerçek güncel aday (koddan okundu)
CI 47857137260, iki paket parçası 16076727774 ve 16076837591 yeniden birleştirildi. ZIP CRC temiz, tek index.html. ZIP SHA256 2e954fcee25bfcd6697874bbdb71f95b0105d06ff5df7482f4f08ac7cded238d; HTML SHA256 8d9eb0d83a46c295805717c2e9e3fea2996ea6249597bf8017d3ff8004133936.
KM3163_REQ = [0,1,6,11,16,21,...Array.from({length:19},(_,i)=>50+i*25)]. km3163Tier(l) seviyeye göre en yüksek açılan kademeyi seçiyor, km332Make req alanını km3163Req(tier) ile atıyor. 24 değer, artan sıra, R24=500 kontrol edildi.

| Kademe | Mevcut kuşanma alt sınırı |
|---|---:|
| R1 | 1 |
| R2 | 6 |
| R3 | 11 |
| R4 | 16 |
| R5 | 21 |
| R6 | 50 |
| R7 | 75 |
| R8 | 100 |
| R9 | 125 |
| R10 | 150 |
| R11 | 175 |
| R12 | 200 |
| R13 | 225 |
| R14 | 250 |
| R15 | 275 |
| R16 | 300 |
| R17 | 325 |
| R18 | 350 |
| R19 | 375 |
| R20 | 400 |
| R21 | 425 |
| R22 | 450 |
| R23 | 475 |
| R24 | 500 |

## Kung Fu Saga çapraz kanıtı
- Ekran 070: Sv46 çantada 2. ve 3. kademe ekipman.
- Ekran 144: Sv60 boss, 4. kademe ganimet; ekran 149: Sv100 boss, 5. kademe ganimet.
- Ekran 207: Sv77 karakterin dönüşüm ekranında 5–6. kademe ekipman açılımı.
- Ekran 044: Sv150 ödülünde 6. kademe; Sv180 ödülünde 8. kademe.
- Ekran 200: kırmızı 2★ silah, kuşanma Sv60; bu kayıtta kademe ayrıca doğrulanmadı.
- Ekran 135–138: kademe ve yıldız ayrı füzyon alanları. Bağımsız oyuncu rehberi 2. kademe ekipmanın +10 geliştirme sınırını ve üst kademelerde yükselen tavanı aktarıyor: https://medium.com/@anonnftgroup/kung-fu-saga-beginner-guide-part-3-first-skytower-fate-chest-and-the-forge-80b5d3f8a05a
- Referans kaynak: referans/kung-fu-saga dalı 157_154_EKRAN_METIN_DENETIMI ve 158_68_YENI_EKRAN_METIN_DENETIMI. Orijinal JPEG'ler bu tur açılmadı.

## Karar ve açıklar
Boss seviyesi, ganimet kademesi, ödül açılma seviyesi ve kuşanma alt sınırı aynı kavram değildir. KFS R1–R24 tam kuşanma tablosu bulunamadı. Mevcut aday Sv60 için R6, Sv100 için R8 seçiyor; KFS örnekleri farklı ilerleme ritmi gösteriyor. Bu nedenle yukarıdaki tablo **mevcut Kırık Mühür kodu**, birebir KFS tablosu veya yeni kabul edilmiş denge değildir. Kullanıcının 24 artan kademe şartı korunur. R1–R24, 10 yuva, yıldız, kalite, geliştirme ayrı alan; Peri100 ayrı ilerleme. Erken kademe temposu, boss havuzu, R24→Peri, tüm kuşanma sınırları ve eski kayıt uyumluluğu test edilmeden tablo değiştirilmez. Kod değişmedi, fiziksel Android ve tam oyun sınır testi açık.


## Çok oyunlu referans sağlaması — kullanıcı talimatı
Kung Fu Saga ana referans; eksik mekanikler diğer oyunlarla karşılaştırılır, sayı ve görseller doğrudan kopyalanmaz.

| Kaynak | Doğrulanan mekanik | Kırık Mühür için denetim |
|---|---|---|
| Black Desert Mobile (resmi) | Kalite ve geliştirme seviyesine ayrı rezonans bonusları; uygun ekipmanlar arasında geliştirme aktarımı, ileri kalite istisnaları | R kademesi, kalite, yıldız ve + geliştirme bağımsız; set/rezonans ve yatırımın korunması mevcut sistemlerle karşılaştırılacak |
| Diablo Immortal (resmi ve rehber) | Eşya kalitesi ile geliştirme rankı ayrı; aynı ekipman yuvasına rank aktarımı | Yeni R kademesine geçerken geliştirme yatırımı, uygun yuva, kopya ödül ve kayıt kesintisi denetimi |
| MU Online (resmi) | Eşya geliştirme ve + seviyesine bağlı görsel parlama; üst kalite ekipman üretimi ayrı | Ekipmanın kendi görseli ve + geliştirme efekti ayrıştırılacak; görünüm, yıldız ve gerçek güç tutarlı olacak |

Kaynaklar:
- https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=52
- https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=14
- https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal
- https://www.wowhead.com/diablo-immortal/guide/rank-transfer-items-gear
- https://muonline.webzen.com/en/gameinfo/guide/detail/32
- https://muonline.webzen.com/es/gameinfo/guide/detail/384

### Entegrasyon kabul kapıları
1. 24 R kademesinin eşiklerinde bir önceki seviye / eşik / sonraki seviye; 10 ekipman yuvası ve sınıf koşulu; Peri geçişinde kayıt korunması.
2. Her boss/zindan havuzundaki eşya R kademesi, kuşanma gereksinimi ve ilerleme bantları uyumlu; yıldızlı boss drop yalnız 2★.
3. 1–5 yıldız görünürlüğü, ekipmanın kendi kalite rengi, sabit renk yıldız simgesi, + geliştirme ve set bonusları ayrı. Kesin olmayan renk/füzyon değerleri referans kanıtı veya denge testi olmadan üretime alınmaz.
4. Eşya değişiminde mevcut geliştirme yatırımı, mücevher, set etkisi ve kaydın korunması; yeni aktarım özelliği ancak mevcut mekanik eksikse ayrı aday olarak değerlendirilir.
5. Gerçek tarayıcı, native kayıt abort ve yeniden açılış, ekran görüntüsü, ekonomi simülasyonu ve fiziksel Android kabulü ayrı.

Bu çalışma referans denetimidir; yeni R tablosu veya oyun kodu değişikliği değildir. Diğer oyunlardan KFS'nin eksik tam R1–R24 seviye eşlemesi çıkarılamaz; Kırık Mühür'e özgü denge gerekir.
