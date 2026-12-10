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
