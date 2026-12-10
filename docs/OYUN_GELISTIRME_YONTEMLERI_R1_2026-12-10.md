# Oyun geliştirme yöntemleri — Uygulama rehberi R1
Tarih: 2026-12-10 | Arena Forge Pro + Kırık Mühür
Durum: Kullanıcı tarafından kayıt altına alınması istenen yöntem rehberi; uygulama/test tamamlandı anlamına gelmez. Mevcut AGENTS.md, şartname ve kullanıcı kararları üstün; oyunları yeniden yazma, ücretli servis açma, ana dal/canlı yayın değiştirme yok.

## 0. Çalışma protokolü
Önce aktif dal/HEAD, şartname, mevcut araçlar, lisanslar, testler ve doğrulanmış yedeği incele. Her yöntemi MEVCUT/KISMİ/EKSİK/BLOKE olarak kanıtla. Kullanılanı tekrarlama. Hata üret → kök neden → küçük aday → aynı koşullarda önce/sonra → regresyon → görsel kabul → cihaz testi gerekiyorsa açık bırak → commit ve readback. X10, RED TEAM, FACT CHECK, ALT3 (gerektiğinde), TEST ve /GÖRSEL-DENETİM geçerlidir. Komut adları gerçek araçlara bağlanan yerel çalışma etiketleridir, sihirli hazır komut değildir.

## 1. RIG-PIPELINE — IK, retarget, blend, 2.5D atlas
Araç: Blender/Python, mevcut lisanslı FBX, glTF/GLB, gerektiğinde Three.js.
Uygula: rig/kemik eşleme, rest pose, birim ve eksenleri doğrula; yürüme/atak/hasar/ölüm kliplerini retarget et; IK ile yere basan ayağı sabitle, silah socket'i ve el tutuşunu kontrol et; geçişleri blend et; root motion'u mevcut motor hareketiyle tek otoriteye bağla. Sabit kamera ve ışıkla şeffaf PNG/WebP atlası veya doğrulanmış GLB üret. Blender örneği: blender -b model.blend -P export_anim.py (dosya önce yazılmalı). Yetenek isabeti gerçek motor olayından gelsin. Uçan/dört ayaklı karakterler için ayrı rig.
Kabul: ayak kayması, penetrasyon, silah ayrılması, görünmez/kırık kare yok; iki takım/yön, normal ve özel saldırı, ölüm; aynı ölçek ve silüet; gerçek video/PNG dizisi. Arena 59 minyon: önce mevcut sıradaki tek minyon; Kırık Mühür: mevcut karakter/binek/boss akışına pilot. Orijinalden kötü aday geri alınır.
Kaynak: https://docs.blender.org/manual/en/latest/animation/constraints/tracking/ik_solver.html ; https://threejs.org/docs/

## 2. COMBAT-LAB — Deterministik ve headless savaş
Motoru mümkünse çizimden ayır; sabit simülasyon tick, seed'li RNG, kararlı olay sırası, açık komut günlüğü. Render FPS savaş sonucunu değiştirmesin. Mevcut kuralları koru. Aynı başlangıç+seed+komutlar için sonuç/state hash eşleşsin; kayıt tekrar oynatılabilsin. Node test runner veya mevcut test altyapısı ile küçük pilot, ardından binlerce senaryo (hedef, çalıştırılan sayı değil). Arena: 59 minyon eşleşmeleri, üç koridor, yetenekler, ölüm, kupa/ödül tekliği, online iki istemci. Kırık Mühür: görev/teslim, kule, zindan, boss, yeniden bağlanma. Sunucu gerçek sonucu otorite olarak doğrular; istemci hash'i güvenlik değildir.
Kabul: seed ve en küçük hata tekrarı kayıtlı; HP/hasar/ödül negatif veya çift değil, takılma ve hedef hatası mevcut kurallara göre test edilir. Node örneği: node --test (test dosyaları mevcutsa). Headless başarı görsel veya gerçek online maç kanıtı değildir.
Kaynak: https://nodejs.org/api/test.html ; https://gafferongames.com/post/fix_your_timestep/

## 3. FRAME-AUDIT / AUTO-QA — Görsel regresyon
Playwright ile gerçek oyun akışını aç; aynı seed, viewport, DPR, font, kamera, tick ve cihaz profilinde baseline/aday kareleri al. Savaş başlangıcı, yürüyüş, hazırlık, isabet, ulti, ölüm, ödül ve yoğun sahne; zaman serisi/video üret. Karşılaştırma: piksel farkı + insan gözü; hareketi sabitleyerek test etmek gerçek animasyon denetiminin yerine geçmez. Dinamik bölgeleri gerekçesiz maskeleme. Baseline yalnız onaylı sürümden.
Örnek: npx playwright test; expect(page).toHaveScreenshot('combat.png') (test tanımlanmalı); --update-snapshots sadece onaydan sonra. Arena 740x360/800x360; Kırık Mühür dikey gerçek ekran.
Kabul: fark raporu, PNG dizisi, video, hatanın zaman/tick bilgisi, HUD taşması/çakışması, silüet/renk/ayak teması; CI yeşil tek başına yeterli değil.
Kaynak: https://playwright.dev/docs/test-snapshots ; https://playwright.dev/docs/videos

## 4. STATE-MACHINE / DATA-DRIVEN
Bekleme→yürüme→hazırlık→isabet→toparlanma→ölüm durumlarını mevcut mekaniklerle tanımla; giriş/çıkış, öncelik, iptal, zaman aşımı, izinli geçişleri test et. XState ancak mevcut çözüm yetersizse. Minyon/boss/skill/item tablolarını şema ve benzersiz ID ile doğrula; mevcut değerleri ve kayıt uyumluluğunu koru. Kırık Mühür görev/ödül, Arena hedef/skill için pilot. Kabul: geçersiz geçiş yok, eski kayıt yüklenir, aynı kurallar/istatistikler korunur.
Kaynak: https://stately.ai/docs ; https://json-schema.org/

## 5. RED-TEST — Property-based, mutation, fault injection
fast-check ile rastgele ama seed'li komut dizileri; başarısız senaryoyu küçült; değişmez kurallar: tek ödül, yasak negatif kaynak, geçerli hedef, ölüm sonrası izinli davranış. StrykerJS ile seçilmiş saf mantık testlerindeki mutantları çalıştır; kaçan mutant için test ekle. Ağ/DB hatası, çift tıklama, gecikme, paket tekrarları, çökme ve yeniden bağlanmayı yalnız test ortamında enjekte et.
Örnek: npx stryker run (önce config ve test runner gerekir). Kabul: hata yeniden üretilebilir, düzeltme öncesi test kırmızı sonrası yeşil; eşdeğer mutantları ayrı açıkla, canlı veri/hesap kullanılmaz.
Kaynak: https://fast-check.dev/ ; https://stryker-mutator.io/docs/stryker-js/introduction/

## 6. VFX-LAB — Shader/partikül ve ortak efektler
Canvas/WebGL mevcut çizicisini ölç; öncelikle küçük shader/atlas pilotu (ateş, büyü, kılıç, gölge). Isabet anı motor olayına bağlı; efekt hitbox veya hasarı değiştirmez. PixiJS/Three.js yalnız karşılaştırma ile kazanım varsa; WebGL desteği olmayan/başarısız cihaz için mevcut 2D fallback. Renk ve yoğunluğu rolüne göre tutarlı tut; kullanıcı reddettiği efektleri geri getirme. Kabul: gerçek savaş videosu, temiz silüet/HUD, iki takım, düşük cihaz frame-time ve RAM; basit çizgiyi kaliteli efekt diye kabul etme.
Kaynak: https://pixijs.com/ ; https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API

## 7. PERF-BUDGET — Pooling, batching, instancing, glTF
Önce ölç (frame-time p50/p95, FPS, RAM, GC, draw call, yükleme, ısınma); sonra sık oluşturulan efektleri pool et (reset/release zorunlu), atlas/batching; GPU instancing sadece aynı uyumlu geometri/materyalde ve gerçek ölçümle. Skinned farklı animasyonlar otomatik instancing kazanımı değildir. Blender/glTF Transform ile gereksiz mesh/texture azalt, görünümü koru. Android WebView gerçek cihazda Perfetto/ADB; Spector.js ile WebGL kare incele. 30 FPS düşük cihaz/60 FPS uygun cihaz hedefi, garanti değil; p95 bütçesi yaklaşık 33.3/16.7 ms. Uzun savaşta bellek büyümesi ve GC sıçraması kontrolü.
Kabul: aynı yükte önce/sonra ölçüm, kalite kaybı yok, gerçek cihaz yoksa açık; bağımlılık/ZIP boyutu artışını raporla.
Kaynak: https://gltf-transform.dev/ ; https://spector.babylonjs.com/ ; https://perfetto.dev/docs/

## 8. ECONOMY-SIM / STRESS-TEST
Kırık Mühür: mevcut XP/seviye eğrisi, 200 sonrası yavaşlama, boss/zindan hakları, VIP, drop ve altın kaynak/harcama dengesini seed'li simülasyonla değerlendir; Arena: kart kazanımı, kupa ve ödül dengesi. Örnek oyuncu profilleri ve gün bazında dağılım/percentile, aşırı kazanç ve tıkanma raporu. Canlı fiyat veya kuralları kendiliğinden değiştirme. Test DB'de çoklu istemci, eşzamanlı ödül, limit, idempotency, RLS/atomiklik; sunucu yetkilendirmesi. Kabul: mevcut şartnameye uyum, çift ödül yok, yük ve gecikme ölçümü; gerçek servis yoksa üretim onayı yok.

## 9. REGRESSION-GATE — CI ve geri dönüş
Mevcut CI'a lint/syntax, mekanik unit, seed'li senaryo, gerçek akış Playwright, görsel fark ve performans raporunu kademeli ekle. CI artefaktı: commit, sürüm, komut, ortam, seed, sonuç, PNG/video, açık hata. Başarısız kritik test yayın engelidir. Yeni test önce gerçek hatayı yakalamalı; test sayısı kalite yüzdesi değildir. Tam kaynak/ZIP, hash, geri dönüş ve GitHub/Drive doğrulaması proje kuralına göre; ana dal veya canlıya izinsiz taşıma yok.
Kaynak: https://docs.github.com/en/actions

## 10. Uygulama sırası ve devam komutu
Arena: mevcut minyon sırası bozulmadan RIG-PIPELINE + FRAME-AUDIT pilotu; COMBAT-LAB, RED-TEST, VFX-LAB, PERF-BUDGET, REGRESSION-GATE. Kırık Mühür: P0 görev/kayıt/ödül önceliğini koru; COMBAT-LAB, STATE-MACHINE, RED-TEST, ECONOMY-SIM, FRAME-AUDIT, sonra görsel/performans. Mevcut çalışan aracı değiştirmek yerine genişlet.
Kopyalanabilir komut: "Önce yetkili AGENTS.md, şartname, güncel HEAD ve mevcut testleri oku. Oyun geliştirme yöntemleri R1 rehberini uygula: mevcut/kısmi/eksik/bloke envanteri çıkar; sıradaki yetkili işi seç; ilgili yöntemle önce gerçek hatayı üret, küçük aday yap, aynı seed/koşulda önce-sonra mekanik ve görsel test çalıştır. Kabul yoksa geri dön, sonraki maddeye geçme. Testleri, kanıtı, hash, commit, yedek ve açık engeli kaydet. Mevcut oyun görünümü/kuralları, ana dal ve canlı servis korunacak. Araç yoksa çalıştı deme; ücretli servis açma."
Not: Bu rehberdeki komutlar örnektir; dosyalar ve bağımlılıklar projede gerçekten mevcut olmadan çalıştırılmış sayılmaz. Kaynaklar başvuru adresleridir; sürüm/uyumluluk/lisans uygulama öncesi yeniden doğrulanır.

## 11. R1.1 — Ek araştırma ve uygulama yöntemleri (10.12.2026)
Bu ek R1'in zorunlu ön kontrolünün parçasıdır. Mevcut görev sırası ve kurallar değişmez. Kaynaklar araştırılmıştır; projeye entegrasyon veya test yapıldığı iddia edilmez.

### 11.1 SELF-PLAY AI — Bot vs bot ve strateji arama
Nordeus, Heroic: Magic Duel için self-play ile bir Deep RL ajanı eğitti. Biz önce GPU gerektirmeyen seed'li rastgele, agresif, savunmacı ve kaynak yönetimli kural botları kurabiliriz; aynı gerçek savaş motoruyla iki tarafta oynat, taraf değiştir, kart/deste/koridor bazında kazanma oranı, maç süresi ve enerji kullanımını ölç. Basit botlardan sonra ihtiyaç kanıtlanırsa Monte Carlo araması veya RL değerlendirilir. Eğitim ayrı ortamda; canlı eşleşme botu kendiliğinden değiştirilmez. Kabul: tekrar üretilebilir maç kayıtları, yeterli örnek sayısı, taraf/seed ayrımı, bilinmeyen destelerle doğrulama. Bot kazanma oranı insan dengesi değildir; önerilen denge değişiklikleri onay gerektirir.
Kaynak: https://engineering.nordeus.com/heroic-magic-duel-deep-rl/

### 11.2 GAME-FEEL — Vuruş ağırlığı ve okunabilirlik
Mevcut animasyonda anticipation (hazırlık), contact (isabet), follow-through (devam) ve recovery (toparlanma) karelerini çıkar. Silah ucu/hedef teması, tepki, gölge, kısa ses, isteğe bağlı yerel hit-stop ve kamera etkisini ayrı katmanda test et. Hit-stop yalnız sunum katmanını etkilesin; online tick, hasar ve saldırı süresi değişmesin. Efektler HUD'u veya karakteri kapatmasın; azaltılmış hareket/efekt seçeneğini koru. Kabul: aynı koşulda orijinal/aday video, isabet kareleri ve motor olayları eşleşir; giriş gecikmesi artmaz. Sarı çizgi gibi reddedilen efektleri geri getirme. Arena'da mevcut sıradaki minyon, Kırık Mühür'de mevcut sıradaki beceri ile pilot.
Kaynak: https://www.gamedeveloper.com/design/principles-of-virtual-sensation

### 11.3 GIT-BISECT — Hatanın ilk ortaya çıktığı commit
Ayrı temiz worktree'de aynı test ve kaynak/asset bağımlılıklarıyla iyi ve kötü commit seç. Örnek: git bisect start; git bisect bad BAD_SHA; git bisect good GOOD_SHA; git bisect run ./qa/repro.sh; git bisect reset. repro.sh önce yazılmalı: 0 iyi, 1 kötü, 125 test edilemeyen commit. Üretim dalında checkout/reset veya force push yapma. İlk kötü commit ve küçük diff kaydedilir; kök neden gerçek testle doğrulanır. Flaky test ve eksik tarihsel varlıklar varsa sonuç kesin sayılmaz.
Kaynak: https://git-scm.com/docs/git-bisect

### 11.4 SPATIAL-GRID — Hedef arama ve kalabalık sahne
Önce profiler ile hedef aramasını ölç. Arena'da mevcut üç koridor için koridor bazlı indeks; RPG'de gerekiyorsa sabit uzamsal grid. Hareket, spawn ve ölümde indeks güncellenir; menzil, koridor geçişi, eşit uzaklıkta deterministik tie-break ve özel hedefleme kuralları korunur. Eski tam tarama referans olarak aynı seed ile karşılaştırılır. Kabul: seçilen hedef/hasar/state hash aynı, sınırdaki birimler kaybolmaz, p95 CPU iyileşir; kazanım yoksa değişiklik yok.
Kaynak: https://github.com/munificent/game-programming-patterns/blob/master/book/spatial-partition.markdown

### 11.5 NETCODE-SYNC — Online gecikme ve tekrar bağlanma
Sunucu otoritesini ve mevcut protokolü koru; komut sıra numarası, tick ve snapshot sürümü ile eski/çift paketleri ayır. Uzak karakterler için snapshot interpolation, gerekirse yalnız geri alınabilir yerel animasyon/arayüz anticipation. Tam prediction/rollback ancak gerekçeli ayrı pilot. Kupa, hasar, zafer, ödeme ve ödül istemci tahmininden kesinleştirilmez. Test ortamında örnek RTT 50/150/300 ms, jitter, paket kaybı (taşıma protokolüne uygun), kopma ve yeniden bağlanma. Kabul: iki istemci ve sunucu nihai sonucu aynı; ödül tek, hayalet minyon yok; gecikme/yeniden bağlanma ölçülür.
Kaynak: https://mp-docs.dl.it.unity3d.com/netcode/2.1.1/learn/dealing-with-latency/

### 11.6 TEXTURE-COMPRESS — KTX2/Basis ve varlık bütçesi
Önce GLB/atlas boyutu, GPU belleği, açılış ve çözme süresini ölç. 3D için KTX2/Basis (ETC1S veya UASTC kalite karşılaştırması), 2D için şeffaf WebP/PNG atlas karşılaştırması; her modelde zorunlu değil. KHR_texture_basisu destekli yükleyici ve gerçek Android GPU formatı doğrulanır; eski 2D fallback saklanır. Bir pilot modelde önce/sonra aynı kamera, renk, alfa, normal map, boyut, RAM ve yükleme ölç. Tek HTML paketleme şartı korunur; transcoder maliyeti dahil ölç. Kabul: görünüm kabul edilir ve gerçek bütçe iyileşir.
Kaynak: https://www.khronos.org/ktx/ ; https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXDeveloperGuide.md

### 11.7 TRACE-DEBUG — İşlem kaydı ve mobil hata kökü
Playwright config içinde trace: 'retain-on-failure' veya 'on-first-retry'; npx playwright show-trace path/to/trace.zip. Ekran, ağ, DOM, konsol ve assertion kaydı ile hatayı yeniden üret. Canvas iç durumu için test-only tick/target/HP/event kaydı ekle, gerçek video ile eşleştir; sır ve kişisel veri kaydetme. Android WebView için debug yapı üzerinde Chrome DevTools/Perfetto ve ADB ile renderer bellek/GC/CPU ölç; üretimde debug açma. Kabul: aynı sürüm/seed/cihaz ile yeniden üretim, hatanın ilk olayının ve ilgili kaynak satırının kanıtı. Trace tek başına fiziksel cihaz testi değildir.
Kaynak: https://playwright.dev/docs/trace-viewer ; https://developer.android.com/develop/ui/views/layout/webapps/trace-webview

### 11.8 PAIRWISE-TEST — Kombinasyon kapsamı
NIST ACTS yaklaşımıyla kart/koridor/takım/mod/cihaz/bağlantı veya RPG VIP/seviye/zindan/çanta/kayıt durumlarını faktör olarak çıkar. Geçersiz kombinasyonları şartnameyle kısıtla; 2-way kapsam, kritik alanlarda 3-way ve doğrudan sınır/yarış testleri ekle. Çıktı tabloyu gerçek testlere bağla. Kabul: kapsanan çift/üçlü oranı, başarısız senaryo ve seed raporu; tüm kombinasyonlar denenmiş gibi sunma. Ödül ve güvenlikte pairwise tek başına yeterli değil.
Kaynak: https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/downloadable-tools

### 11.9 AI-EXPLORER — Durum/plan tabanlı otomatik keşif
Test botu yalnız izinli oyun eylemlerini yapar; durum grafiğinde yeni görev, menü, boss, zindan, ölüm ve yeniden başlatma geçişlerine öncelik verir. Önce BFS/heuristic arama veya seed'li eylem üretimi, sonra ihtiyaç halinde daha ileri planlama. Zaman ve adım sınırı, state hash ve ziyaret edilen durumlar kaydedilir. Takılma, erişilemeyen ekran, negatif kaynak, çift ödül için oracle tanımla; hata dizisini küçült ve regresyon testine dönüştür. Kabul: yeni kapsama ve gerçek yeniden üretilebilir hata; botun sadece dolaşması başarı değil. İnsan görsel/oynanabilirlik incelemesi ayrıca gerekir.
Kaynak: https://ijcai.org/proceedings/2025/1250 ; https://onlinelibrary.wiley.com/doi/10.1002/stvr.70002

### 11.10 Öncelik ve uygulama koşulu
Arena: mevcut sıradaki minyonda GAME-FEEL + TRACE-DEBUG; sonra COMBAT-LAB üzerinde SELF-PLAY, SPATIAL-GRID ve NETCODE-SYNC yalnız ölçüm/gerçek ihtiyaca göre. Kırık Mühür: P0 görev/kayıt/ödül önceliğinde TRACE-DEBUG, AI-EXPLORER, PAIRWISE-TEST, NETCODE-SYNC; görsel aşamada GAME-FEEL ve TEXTURE-COMPRESS. Her iki oyunda regresyon kökü için GIT-BISECT. Ücretli GPU, yeni motor, büyük bağımlılık veya canlı değişiklik bu ekle yetkilendirilmez. Yöntemleri aynı anda zorla uygulama; en küçük pilot, gerçek kanıt, önce/sonra ve geri dönüş şart.

## 12. R1.2 — Az bilinen ileri mühendislik teknikleri (10.12.2026)
Zorunlu rehberin devamıdır. Kaynaklar araştırıldı; yöntemler oyunlarda henüz uygulanmadı. Mevcut HTML5/2.5D görünümü, kurallar, görev sırası ve bütçe korunur. Aşağıdaki adlar çalışma etiketidir, hazır araç değildir.

### 12.1 DISTANCE-STRIDE — Mesafeye bağlı animasyon ve adım düzeltme
Epic'in Distance Matching/Stride Warping yaklaşımını mevcut FBX/atlas motoruna uyarla; Unreal'a geçme. Her yürüme klibi için kök mesafe eğrisi, sol/sağ temas aralığı ve doğal hız çıkar. Motorun gerçek katettiği mesafeye göre klip fazını seç, hız oranını makul sınırda tut. 3D rig varsa küçük adım/IK düzeltmesi; atlas ise çevrim fazı ve uygun hız varyantı kullan, kemik varmış gibi davranma. Hareket otoritesi oyun motorunda kalır. Kabul: aynı hız ve kamera ile önce/sonra temas sırasında ayağın dünya koordinatı sapması, klip sıçraması, duruş ve dönüş videosu; vuruş/menzil/tick değişmez.
Kaynak: https://dev.epicgames.com/documentation/unreal-engine/distance-matching-in-unreal-engine ; https://dev.epicgames.com/documentation/en-us/unreal-engine/pose-warping-in-unreal-engine

### 12.2 INERTIAL-BLEND — Kesintisiz poz geçişi
Gears of War 4'te kullanılan inertialization: geçiş anındaki eski ve yeni poz/hız farkını sakla ve kısa sürede sıfıra sönümle. 3D kemik dönüşlerinde quaternion uyumunu, kök ve ayak temasını koru. Önce tek karakterin yürüme-durma-atak geçişinde ölç; 2D atlaslarda gerçek kemik geçişi mümkün değilse yalnız uygun ara kareleri kullan. Ölüm ve isabet olaylarını geciktirme. Kabul: poz sıçraması ve geçiş CPU maliyeti önce/sonra; kesilen saldırı, ardışık yön değiştirme, gerçek video. Yumuşama vuruş hissini zayıflatıyorsa geri al.
Kaynak: https://gdcvault.com/play/1025165/Inertialization-High-Performance-Animation-Transitions

### 12.3 MOTION-SELECT / WARP — Hareket seçme ve temas uyumu
Ubisoft Motion Matching yaklaşımından küçük pilot: mevcut lisanslı FBX arşivinde hız, yön, poz ve temas fazı özelliklerini önceden çıkar; uygun klip parçasını düşük maliyetli arama ile seç. Sürekli klip değiştirmeyi engelle; az klipli minyonlarda basit state machine daha iyi olabilir. Saldırıda yalnız görsel silah/kol pozunu belirlenmiş temas noktasına sınırlı düzelt; motorun menzil, konum, hedef ve isabet otoritesini değiştirme. Geniş hareket verisi gerektiren learned motion matching veya eğitim zorunlu değil. Kabul: doğal geçiş, silah teması, orijinal mekanik sonuç ve mobil maliyet; mevcut animasyondan daha iyi değilse reddet.
Kaynak: https://www.ubisoft.com/en-us/studio/laforge/news/6xXL85Q3bF2vEj76xmnmIu/introducing-learned-motion-matching ; https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-warping-in-unreal-engine

### 12.4 GPU-BAKE — Kemik/vertex animasyon dokuları
NVIDIA GPU Gems yaklaşımı: aynı rig/modelin animasyon matrislerini offline dokuya pişir, vertex shader'da karakter başına klip/faz ile örnekle; alternatif VAT vertex konumlarını saklar ve farklı bellek maliyeti taşır. Önce tek tekrarlanan 3D modelle test, CPU skinning ve mevcut atlas ile kıyasla. Shader/float texture desteği, bellek, doku boyutu, geçiş ve ekipman bağlantılarını denetle. Runtime IK/kişiye özel deformasyon gereken modelde klasik rig veya atlas kalabilir. Kabul: gerçek Android'de aynı görüntüyle p95 frame-time, RAM ve çizim çağrıları; kazanç yoksa ekleme. 2D oyun için zorunlu değil.
Kaynak: https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-2-animated-crowd-rendering

### 12.5 DELTA-DEBUG — En küçük hata tekrarını bul
Hatalı maçın seed, başlangıç kaydı ve eylem listesini dondur. ddmin yaklaşımıyla komut parçalarını kaldırıp aynı hata imzasını yeniden ara; bağımlı eylemler ve geçersiz durumları UNRESOLVED olarak ayır. Önce hata tekrarı tutarlı olmalı. Sadece herhangi bir hata çıkması yeterli değil. Örnek hedef: uzun maçta çift ödül oluşturan eylemleri birkaç adıma düşür. Kabul: minimal senaryo, orijinal hatayla aynı assertion/iz, düzeltme öncesi kırmızı sonrası yeşil; regresyon fixture'ı kaydet. Git bisect kaynak değişimini, ddmin hata girdisini daraltır.
Kaynak: https://pm.st.cs.uni-sb.de/dd/ ; https://www.debuggingbook.org/html/DeltaDebugger.html

### 12.6 META-TEST — Metamorfik oyun testi
Kesin beklenen çıktı zor olduğunda şartnameden ilişkiler kur. Aynı seed/komutla 30 ve 60 FPS sonuçları aynı olmalı; yalnız görsel kalite ayarı değişince HP/ödül aynı kalmalı; eşdeğer snapshot yükleme sonrası devam aynı olmalı; taraf değişimi yalnız kurallar simetrikse eşdeğer olmalı. Her ilişkinin istisnasını yaz (özel koridor, yetenek, RNG sırası vb.). Kabul: gerçek motorla iki koşulun normalize state/olay karşılaştırması, kasıtlı hata ile testin yakalama gücü; ilişkiler mutlak doğru sonucu kanıtlamaz.
Kaynak: https://www.nist.gov/publications/metamorphic-testing-hybrid-simulation-validation

### 12.7 DESYNC-FINGERPRINT — İlk ayrışan tick ve alan
COMBAT-LAB/NETCODE-SYNC üzerine ekle: test ortamında kanonik state serialize et; entity ID sırası, RNG, tick, HP, hedef, ödül niyeti ayrı hash grupları. İki istemci ile sunucu yalnız eşdeğer otoritatif snapshot/tick üzerinde karşılaştırılır; görsel ve geçici tahmin alanları dışarıda. Kayıtlı komutları yeniden oynat; ilk ayrışan tick'i kümülatif hash veya sıralı tarama ile bul (tekil hash'ler tekrar eşitlenebileceği için kör ikili arama yapma). Ardından alan diff'i çıkar. Kabul: yapay desync'i ilk tick ve ilgili alanıyla yakala; gerçek iki cihaz testinde tek sonuç/ödül. Hash güvenlik veya anti-cheat yerine geçmez.
Kaynak: https://docs.coherence.io/2.0/manual/advanced-topics/competitive-games/determinism-prediction-rollback

### 12.8 QD-MAP — MAP-Elites ile sıra dışı deste/strateji keşfi
SELF-PLAY üzerinde CPU ile küçük arşiv kur. Arena'da davranış eksenleri örneğin ortalama kart maliyeti, savunma/agresiflik veya koridor kullanımı; her hücrede çeşitli seed/rakibe karşı iyi performans veren geçerli 12 kartlık deste sakla. Rastgele başlangıç, geçerli kart değişimi, yeniden değerlendirme, hücre güncellemesi. Kırık Mühür'de geçerli ekipman/beceri kombinasyonlarının aşırı güç veya ilerleme tıkanmasını araştır. İlk pilot rastgele arama ile aynı maç bütçesinde kıyaslanır; ayrı seed/rakip doğrulaması, kapsama ve kazanma oranı belirsizliği raporlanır. Dengeyi canlıda otomatik değiştirme; bot başarısı insan deneyimi değildir.
Kaynak: https://quality-diversity.github.io/papers.html

### 12.9 ASSET-GATE — 3D/atlas varlıklarının otomatik kabul kapısı
Blender export sonrası Khronos glTF Validator ile GLB/glTF doğrula; biçim hatası, eksik kaynak, bozuk accessor, desteklenmeyen extension engellensin. Ek proje kontrolü: kemik/weight, bind pose, NaN, boyut, eksen, klip/olay adı, sınır kutusu, şeffaf atlas kareleri ve lisans kaydı. Her varlığın hash ve üretim parametresini manifestte sakla. Test yükleyicide gerçek render/video ve karaktere özgü temas incelemesi şart; validator yeşili kalite onayı değildir. Forge Studio çıktıları varsa yalnız izinli kopyada aynı kontroller uygulanabilir, başka projeye izinsiz değişiklik yok.
Kaynak: https://www.khronos.org/gltf/ ; https://github.khronos.org/Vulkan-Site/tutorial/latest/Advanced_glTF/Tooling_Production_Pipeline/03_validation.html

### 12.10 WORKER-RENDER — OffscreenCanvas ve çizim ayrıştırma
Önce ana thread uzun görevlerini ve render maliyetini ölç. Android WebView'de Worker/OffscreenCanvas/transferControlToOffscreen desteğini gerçek cihazda dene; destek yoksa mevcut çizici. Ayrı adayda ağır çizim veya atlas hazırlığını worker'a aktar, UI ve input ana thread'de kalır; mesaj aktarımı, snapshot sırası, yaşam döngüsü ve context loss kontrol edilir. Transfer edilen canvas aynı anda ana thread'de çizilemez; fallback için yeniden canvas oluşturma gerekebilir. Tek HTML/CSP ve offline çalışmayı koru; SharedArrayBuffer veya WebGPU zorunlu değil. Kabul: aynı sahnede input gecikmesi, p95 frame-time, RAM ve açılış; gerçek cihaz faydası yoksa geri al.
Kaynak: https://developer.mozilla.org/en-US/docs/Web/API/OffscreenCanvas ; https://developer.chrome.com/docs/modern-web-guidance/guides/performance/large-scene-rendering

### 12.11 Uygulama sırası
En yüksek kısa vadeli fayda: Arena mevcut sıradaki minyonda DISTANCE-STRIDE + ASSET-GATE + INERTIAL-BLEND pilotu; online hata için DESYNC-FINGERPRINT ve DELTA-DEBUG; Kırık Mühür mevcut P0 sırasında META-TEST + DELTA-DEBUG + ASSET-GATE. QD-MAP, GPU-BAKE, MOTION-SELECT ve WORKER-RENDER ölçüm ve altyapı hazırsa sonraki pilotlardır. Mevcut şartname ve AGENTS.md önceliği değişmez. Her görevde ilgili teknik seçilir; ilgisiz veya pahalı olan zorlanmaz. GPU gerektirmeyen seçenek öncelikli; motor değişimi, ücretli hizmet, canlı yayın ve yeni oyun kuralı onayı bu rehberden çıkmaz.
