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
