# CLAUDE CODE — KIRIK MÜHÜR ARAÇ KURULUMU VE ÇALIŞMA KOMUTU
Depo: marazali02012-wq/Kirik-Muhur. Son doğrulanmış aktif dal ccr-73eb4179-ft2htl. Daha güncel doğrulanmış dal varsa onu esas al. Bu komut oyun geliştirme listesinin yerine geçmez.

## 1. Envanter ve kurulum
- Önce mevcut CLAUDE.md, AGENTS.md, .claude/skills, .agents/skills, eklenti ve MCP envanterini oku. Replica v1.0 önceki kayıtta kurulu; 11 komutu doğrula, yeniden kurma. Claude Code sürümünü, oturum türünü, izin ve ağ durumunu kontrol et.
- Resmi marketplace ve mevcut kurulum dokümanından eklenti adlarını ve kapsamı doğrula. Aşağıdaki sırayla eksikleri kur; zaten çalışanı değiştirme. Üçüncü taraf kodunu incele, güvenilir kaynağa ve sürüme sabitle. Kurulum izni/kota/ağ engelini açık kaydet; yetki atlatma.
- İlk grup: Superpowers, Playwright, GitHub, Supabase, Security Guidance, Code Review. İkinci grup: Context7, Chrome DevTools, Claude Code Setup. İhtiyaç halinde Code Simplifier ve Frontend Design (oyunu yeniden tasarlama).
- /plugin menüsünde Discover ve Installed sekmelerini kontrol et; resmi marketplace için /plugin install <doğrulanmış-ad>@claude-plugins-official. CLI destekleniyorsa claude plugin --help ile gerçek komutları doğrula. Eklentiyi proje kapsamına kur; global ayarı izinsiz değiştirme. Gerekirse /reload-plugins. Kimlik doğrulama gerektiğinde yalnız gerekli erişimi talep et. Ücretli servis açma.
- GitHub ve Supabase için en az yetki: önce salt okunur bağlantı; yalnız bu depo ve ayrılmış test projesine erişim. Ana dal, canlı veri, ödeme, gizli anahtar ve başka projeler korunur. Gizli anahtarları HTML, commit, log veya ZIP'e yazma.

## 2. Kullanım ve gerçek doğrulama
- Superpowers: sistematik debugging, önce RED sonra GREEN, plan ve kontrollü uygulama. Mevcut görevleri baştan yazma.
- Replica: Kung Fu Saga referansındaki mekanik ve ilerleme farklarını mevcut 130 özellik matrisi ile karşılaştır. Her tur yalnız ilgili kapsam; araştırma bitmeyen döngüye dönüşmesin. Yeni delil yoksa kesin değer uydurma.
- Playwright: XP/level, zindan, günlük hak, kayıt, görev teslimi, 320/360/393/412 genişlik, iki ayrı tarayıcı profili. Hem gerçek UI tıklamaları hem RED testleri. Kurulu tarayıcı ve çalıştırılan komutla kanıtla.
- Chrome DevTools: gerçek performans izi, FPS/kare zamanı, bellek, ağ gecikmesi ve JS hataları. Masaüstü emülasyonunu fiziksel Android sanma.
- Supabase: test ortamında Auth, RLS, sunucu yetkili XP/ödül/para, atomik işlem ve idempotency; oyuncular arası veri sızıntısı ve istemci manipülasyonu testleri. Mevcut canlı projeye dokunma.
- GitHub: aktif geliştirme dalında küçük commit, test raporu, geri dönüş yolu, SHA256 ve ZIP CRC kaydı. Force push, ana dal merge ve yayın onaysız yok.
- Code Review ve Security Guidance: değişiklikleri incele; gerçek testin yerini tutmaz. Context7: yalnız kullanılan kütüphanelerin sürümüne uygun doküman.
- Her araç için KURULU / ÇALIŞTI / ENGELLİ / KURULMADI, sürüm, doğrulama komutu, kanıt ve risk kaydı oluştur. Sadece eklenti dosyası bulunması çalıştığını kanıtlamaz.

## 3. Claude Code modları (isteğe bağlı; gerekli ise)
Resmi örnekler: blast-radius (riskli komut öncesi inceleme), replay-theater (değişiklikleri inceleme), token-weather (bağlam takibi). Önce kaynak ve izinleri incele; claude plugin validate ile hooks/calls kontrolü yap. Modlar süreç içinde kullanıcı yetkileriyle çalışabilir; sandbox dışında davranabilir. Otomatik izin veren, güvenlik kontrollerini gevşeten, sınırsız döngü veya harcama açan mod kurma. Bulut oturumunda UI çizimi olmayabilir. Zorunlu değil; standart skill/hook yeterliyse onu kullan.
- İhtiyaç varsa proje içi basit kontrol skill'leri ve hook'lar ekle: /km-red-team (risk ve kötü durumlar), /km-qa (gerçek test ve görsel denetim), /km-online (sunucu güvenliği), /km-checkpoint (test/commit/hash kanıtı). Bunlar özel oluşturulacak skill adlarıdır, hazır resmi eklenti değiller. Skill/hook eklemeden önce mevcut eşdeğerleri kontrol et; güvenli durdurma ve geri dönüşü test et.
- Alt ajanlar: mimar, uygulayıcı, bağımsız QA, güvenlik denetçisi. Salt okunur incelemeleri paralel yap; aynı dosyayı eşzamanlı yazdırma. Plan mode yalnız plan için, sonra uygulama. Test başarısızsa düzeltmeden bir sonraki bağımlı maddeye geçme.

## 4. Kurulumdan sonra
Araç kurmakla işi bitmiş sayma. Önceki online öncelikli tüm sistemler ZIP'indeki listeye kaldığın yerden dön; önce P0 güvenlik ve çevrim içi test altyapısı, ardından XP/level/zindan ve diğer bağımlı sistemler. Kullanıcı onayı gerektiren kararları ayır, bağımsız güvenli işleri sürdür. Kurulum, oyun kodu değişikliği ve gerçek testleri ayrı raporla. Her gerçek gelişmeyi GitHub'a kaydet. X10, RED TEAM, KÖK NEDEN, FACT CHECK, ALT3, TEST, /GÖRSEL-DENETİM.
