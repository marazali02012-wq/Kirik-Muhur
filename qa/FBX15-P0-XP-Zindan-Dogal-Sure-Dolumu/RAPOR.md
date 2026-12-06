# Kırık Mühür FBX15 P0 · XP Zindanı doğal süre dolumu (yalnız QA)
Taban `411292b4c74645840bb08e88e7bd6b98b8e23393`, dal `kirik-muhur-3-224-superpowers-qa`. Önceki exact `832dbde5e0239f4e05908f70fc23b15678111d2c5c1d92bdbbfc4c6e696ef223`.
Aday HTML 70.027.065 bayt, SHA256 `14d7caa9c52b067811108330c51e38af627be7383526a7a0cb439667346319dd`. Tek index ZIP 52.488.460 bayt, SHA256 `801cdfaa313640d58fa86abf9b861b9063a3286f0e46a34caf2ee2b230118d6c`; CRC, üye ve tam HTML SHA yerelde doğrulandı. Özel Drive yedeği. Dağıtılan normal ürün/Play/canlı/ana dal aynı.

## X10, kök neden ve ALT3
Doğal QA saatinin 880 kare üst sınırı zafer/yenilgiyi kapsıyordu ama 150 saniyelik gerçek süre dolumuna ulaşmıyordu. Eski hızlandırılmış timeout gerçek 3.750 motor adımı kullansa da düzenli kayıt ve sayfa kapanışını bu doğal yolda doğrulamıyordu. Sonucu doğrudan çağırmak sahte, bütün QA'ya süre sınırını artırmak gereksiz, yalnız açık timeout sorgusu ile bu sınırı güvenli açmak seçildi.
- Yalnız `?qa=xp-dungeon-wave-fixture&clock=natural&outcome=timeout` ve ayrı `.clock.timeout` makbuz yuvası. QA Lv4 erkek Muhafız, iki canlı gerçek düşman, kontrollü sakin başlangıç (otomatik savaş kapalı, sentetik cooldown). Üretim savaş davranışı, hasar, kayıt anahtarı ve XP değişmedi. 40ms gerçek native sayaca dokunulmadı; sonuç elle çağrılmadı.
- Sürücü 3749. aktif karede durumu bilir; native `km388Finish('timeout')` ancak 3750. karede süre sıfır, 1. dalga, sağlıklı oyuncu ve iki sağlıklı düşman ile kabul edilir. Önceki damga + exact kayıt, reset ve yerel ayna denetimi; dünya ve sonuç makbuzu strict tek IndexedDB yazısı. XP +0/tek giriş; daha eski zafer/yenilgi/makbuz formatları ayrı.
- [Kung Fu Saga resmi kaynak](https://play.google.com/store/apps/details?gl=us&id=com.rxsjus.an.watt) yerleşim referansı; özgün arayüz aynen. Replica ortamda yok; yerel Chromium gerçek sahne, motor ve IndexedDB. Fiziksel Android kanıtı değil.

## TEST, RED ve gerçek ekran
- 360×800 ve 393×852: 5. karede gerçek sekme kapatıp aynı kareden devam. 360 native terminal IDB atomik abortunda önceki 3749. kare/XP17/hak kaldı; 393 native terminal kayıt bitip panel çıkmadan gerçek sekme kapandı. İki terminal iki kez daha açıldığında aynı +0 ve tek hak. [360 kanıt](TIMEOUT-360.json), [393 kanıt](TIMEOUT-393.json), [gerçek oyun kareleri](KANIT.webp).
- RED: +1 XP, önceki kareyi kaydırma, yanlış sonuç ve kalan süre sahteciliği reddedildi. `negative=1` ile ayrı yuva görünmüyor/veri kabul edilmiyor. [Yenilgi](LOSS-360.json), [zafer](TERMINAL-393.json), [sorgusuz stok +304/tekrar](STOCK.json) regresyonu aynı. 31 inline JS syntax.
- Geri dönüş: yalnız `timeout-clock.py` adımını atla. Görünmez gerçek sekme, eşzamanlı yazıcı, diğer sınıflar, fiziksel Android ve canlı test açık. Motor saniyesi cihaz veya duvar süresi garantisi değildir.

Süre motoru: 150,00 saniye, oyuncu 237 HP, iki canlı düşman, RNG 18383141; ana dünya 180→180 HP, Lv4/17 XP ve tek hak. Kapatma/yeniden açma, test adımları ve ölçüm dahil yerel zincir toplamı 360 için 202.35 sn, 393 için 197.38 sn. Bu fiziksel telefon performansı değildir.
