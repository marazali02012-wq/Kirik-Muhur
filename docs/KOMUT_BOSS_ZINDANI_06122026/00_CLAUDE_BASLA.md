# KIRIK MÜHÜR — Boss ekonomisi ve uzun ömürlü MMORPG | 06.12.2026

**Görev:** Bu paketi aç, içindeki bütün dosyaları oku ve önceki 106 maddelik çevrim içi öncelikli komut listesine ekle. Bu paket oyun kaynak kodu değil, uygulanacak yeni kesin kullanıcı kuralları, araştırma, denge taslağı ve kabul testleridir. Önceki görevler silinmez. Çelişen boss ve XP kurallarında bu son kullanıcı kararları geçerlidir.

Depo: https://github.com/marazali02012-wq/Kirik-Muhur
Son incelenen geliştirme dalı: `claude/new-session-5q0boy`; bilinen commit `1154de9450b1274d057a479b313c4d70e0bbe8fe`. Daha yeni commit varsa onu esas al; bu SHA'ya geri dönme. `main`, Play ve canlı ortamları değiştirme. Arena Forge Pro ve Forge Studio veritabanlarıyla karıştırma.

## Uygulama sırası
1. AGENTS.md, CLAUDE.md, kesin şartname, ana kontrol listesi, önceki ZIP komut matrisi, `replica/recon.md`, `replica/features.csv`, `replica/parity.md`, onay bekleyenler ve mevcut sunucu migrations/adapter/test dosyalarını oku. Bütün dalları güncel commit ile değerlendir. Eski çalışmaları tekrar etme. Yeni kuralları önce kayıt altına al; eski 'VIP yok' kuralını bu dar kapsamda güncelle (gerçek para ve ödeme açma izni değildir).
2. A0 çevrim içi temelini kesme. Önce boss veri sözleşmesi, kalıcı kimlikler, sunucu zamanı, cüzdan, VIP yetkisi, hak ve ganimet işlemlerini ortak altyapıya bağla. Ayrı test dalı ve geri dönüşlü yamalar. Yerel Supabase testini gerçek uzak servis diye gösterme; ücretsiz ayrı test projesi yoksa yerelde devam et. Ücretli hizmet, yeni abonelik veya başka oyunun DB'sini kullanma.
3. `01_BOSS_KESIN_SARTNAME.md` ile üç ayrı boss sistemini ve bölge menülerini uygula. `02_DENGE_VE_XP.md` ile ücret, ganimet ve XP ekonomisini birlikte dengele. `03_REFERANS_KANITLARI.md` ile alt mekanikleri Replica karşılaştırmasına ekle. Referansların ad ve grafiklerini kopyalama.
4. `04_SUNUCU_VE_KABUL_TESTI.md` ve `05_GOREV_TAKIBI.csv` maddelerini sırayla gerçekleştir. Önce işlev, sonra gerçek görüntü ve cihaz kabulü. Yerel kaynak kodu, gerçek kullanıcı düğmeleri, güvenlik, hata enjeksiyonu ve regresyon. X10, RED TEAM, KÖK NEDEN, FACT CHECK, ALT3, TEST, /GÖRSEL-DENETİM.
5. Bir görev tamamlanmadan sonraki bağımlı göreve geçme. Erişim engelinde bağımsız işleri sürdür. Her anlamlı değişiklik commit, test logu ve SHA-256 ile GitHub'a kaydedilsin. Test HTML/ZIP gerekiyorsa CRC/SHA, Drive yedeği ve 30 MB altı parçalar. Ana dal/yayın onaysız yok.

## En önemli ayrım
- Kullanıcının kesin kuralları: 3 boss sistemi, normal oyun altını, 1. sistemde sınırsız hak, 2. sistemde VIP'e göre 2/3/4/... giriş, 3. sistemde 2 giriş ve en yüksek ekipman ihtimali, 150'ye kadar 8 boss ailesi, Sv50 10 dk, Sv100 30 dk, Sv200 sonrası XP dikleşmesi, Sv500 hedefi 6–7 ay, 100 Peri seviyesi.
- Bizim denge önerilerimiz: diğer boss süreleri, altın tutarları, drop oranları, sınıf/zorluk gereksinimleri ve giriş oturum ayrıntıları. Bunlar değişken veri tablosu ve test adayıdır; referans oyundan doğrulanmış gerçek değer gibi gösterilmez. Kullanıcı maliyet hesabını geliştiriciye devretmiştir: simülasyonla gerekçelendir, raporla.
- Referans bulguları ve bizim kurallarımız farklıdır. Örneğin referansta V7 kişisel boss +1 hakkı görülse de bizim kişisel boss için kullanıcı yalnız 2 hak istemiştir. V7 avantajını kendiliğinden ekleme.
- Yeni sistemin testini mevcut çalışan V25/V26, görev, kule, XP zindanı, kayıt, ödül postası ve çevrim içi altyapıdan bağımsız sanma. Birleştirilmiş regresyon gereklidir.
