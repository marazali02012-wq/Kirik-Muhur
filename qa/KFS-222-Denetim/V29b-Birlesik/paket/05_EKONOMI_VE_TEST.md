# Ortak ekonomi ve zorluk protokolü
## Gerçek veri zorunluluğu
İlk adım tüm oyun tablolarının runtime dump'ı. Her item için item_id, kademe R1–R10, slot, class, cinsiyet, nadirlik, yıldız, + seviye, minLevel, bind, maxStack, stat, source_id, consume_recipe, altın/toz/malzeme maliyeti. Her boss için content_id, family_id, bölge, minLevel, önerilen güç, HP/ATK/DEF, cooldown, hasar türleri, hedef, süre, respawn, hak/pool, ücret, loot_id, ilk/tekrar ödül, yenilgi/çıkış politikası. Ayrı drop tablosunda drop_id, loot_id, koşul, ağırlık/olasılık, adet, roll_group, garantili, slot/class ağırlığı, bağlanma ve kaynak sürümü. Bağımsız zar ile ağırlıklı seçim karıştırılmasın; her exclusive grubun toplamı 1 (veya %100), bağımsız zarlar ayrı.

## Ölçülebilir ganimet modeli
1. A: sadece bağımsız rastgele; B: rastgele + kullanılabilir parçaya dönüşen tekrarlar; C: rastgele + seçmeli parça/garanti eşiği. Bu üç öneri karşılaştırılacak, hiçbiri onaysız kesin kural değil.
2. Eşya düşüşü × doğru kademe × uygun sınıf × hedef slot × hedef yıldız = koşullu etkin olasılık; bağımsızlık yoksa ortak dağılım. n koşuda başarı 1−(1−p)^n yalnız bağımsız sabit p için. Set toplama, füzyon tüketimi, stok ve upgrade ekonomisi için Monte Carlo gerekli.
3. B1 sınırsız; B2 2/3/4; B3 2. Her profil günün gerçek süresinde zindan rotası, respawn ve yol süreleri, boss kayıpları, altın, bilet, çanta, NPC görevleri, offline ve uyku dikkate alınarak çalışsın. 24 saat online ile offline aynı anda işlenmesin. B1'e gizli günlük kesim tavanı ekleme. Vip ücret muafiyeti B1 ganimet bonusu değildir.
4. R1–R10 her kademe için 1★,2★,3★,4★,5★ ilk uygun parça, 50% set, tam set, hedef + güçlendirme süresini hesapla. Seviye başına hangi ekipmanın erişilebilir olduğu kaynak koddan alınır; 50 seviye = 1 kademe gibi uydurma eşleme yok.
5. 30/90/180/365/730 gün; 0,5/1/2/4/8/24 saat × VIP0/4/6/8 (VIP8+ taslak ayrı). En az 10.000 örnek önerilir; tohum ve sürüm kaydı, P10/50/90 ve başarısız/sansürlü örnekler. Gerçek oyuncu sayısı değil. Ölçülemeyen katsayılara duyarlılık aralığı. Sonuç dosyasında level/peri, power, slot doluluk, star, set, gold_in/out, material_in/out, win/lose, rare_wait, bottleneck, time_budget, VIP_cost (gerçek fiyat onaysız yok).
6. Uzun vadeli kabul: PvE ilerleme mümkün, şanssız oyuncu kalıcı tıkanmıyor; en ileri item seviyeyle uyumlu, 3 ayda bütün son ekipmanların tamamlanması varsayılan hedef değil; normal 500 için 180–210 gün 1 saatlik düzenli profil referansı, zorunlu tavan değil. Peri ve ileri içerik için gerçekçi ayrı hedef onayı. P90 ekipman bekleme ve P10 bütçe açıklarını raporla, keyfi kesin hedef uydurma.

## Zorluk kalibrasyonu
Her boss ailesinde önerilen güç altı/uygun/üstü üç ekipman profili × sınıflar × Normal/Zor/Kâbus/Cehennem (yalnız mevcut zorluklu içeriklerde). Ölç: doğal TTK, ölüm, hasar, iyileşme, beceri kullanım, bekleme, döngü, ganimet/dk, ödül/altın. Hp ve atk ile sınırlı değil; yetenek paternleri ve hedef seçimi otomatik savaşta anlamlı olmalı. Kullanıcı manuel kontrol istemiyorsa refleks tabanlı zorunlu mekanik ekleme. Cehennem Sv300 kaybı, Arena 1–9 sn, V29b malzeme değeri özellikle yeniden ölçülsün.

## Test matrisleri
- Normal/kilit/çanta dolu/yetersiz bakiye/yanlış eşya/negatif değer/çift tıklama/çift istek/ölüm/yenilgi/süre/kopma/geri açılma/saat geri alma/iki cihaz/sürüm göçü.
- Test türlerini ayır: statik veri doğrulama, sentetik kontrol, doğal savaş, uzun süre, gerçek Android, gerçek bulut. 320×568, 360×800, 393×852, 412×915. Ekran görüntüsü referans karşılaştırması.
- RED: sahte XP, client loot, hak sıfırlama, saat, yarış, ödül makbuzu, negatif/taşan stok, başarısız ödeme, veri rollback, eski kayıtla ödül tekrar, aynı item iki sahip. Test hatayı gerçekten yakalamalı; testi gevşetmek çözüm değildir.
- Birleştirme kabulü: sürüm SHA, bağımsız test, geçmiş regresyon, veri bütünlüğü, fiziksel ve bulut engellerinin açık işaretlenmesi, kullanıcı onayı.

## Çıktılar
`loot.csv`, `boss.csv`, `items.csv`, `recipes.csv`, `source_sink.csv`, `profiles.json`, `sim_results.csv`, `winrates.csv`, `red_results.json`, `unknowns.csv`. Boş şablonları doldurmak Claude'un görevi; kanıtsız yüzdeler doldurulmasın. Bu ZIP yalnız protokolü sağlar, simülasyon yapılmış gibi göstermez.
