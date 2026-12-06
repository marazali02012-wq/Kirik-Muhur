# KIRIK MÜHÜR — ANA GELİŞTİRME KOMUTU / 06.12.2026

Bu paket önceki `Kirik_Muhur_Claude_Eksik_Sistemler_Komutu.zip` dosyasının kapsamını koruyan ve çalışma sırasını değiştiren yeni ana komuttur. **Çevrim içi temel altyapısı artık ilk geliştirme önceliğidir; gelişmiş multiplayer modları altyapıdan sonra gelir.** Kung Fu Saga'nın XP, level, görev, zindan, ekonomi ve bütün ilerleme mekaniklerini referans al. Kırık Mühür'ün özgün kimliğini koru. Bu paket oyun kaynak kodu değil, uygulanacak mühendislik görevleri ve kabul şartlarıdır.

## 1. Başlangıç

- Depo: https://github.com/marazali02012-wq/Kirik-Muhur
- Claude dalı: `ccr-73eb4179-ft2htl`; son incelenen commit `862ff25102db80d8d0b04f53938ddd9966b14380` (06.12.2026 05:57 TSİ). Daha yeni commit varsa doğrula ve onu kullan.
- Son doğrulanmış test adayı V25: HTML SHA256 `9625eaefbc98244b3012359615c233f3f130f2f38299dd142d54422f2d4add32`, ZIP SHA256 `01fe7dee486fbbf3f6de7ceb0ed3de2340eee38df44a4ebac45c9fc558344689`.
- V26 XP taslağı `0caa7711d67c3a6a97a62fac316750eeb48dd915`: test edilmemiştir. Gerçek akış, RED ve regresyon kabulü olmadan V26'yı temel alma.
- QA dalı `kirik-muhur-3-224-superpowers-qa`, son incelenen `c9e0ddeea5fe6e2c014fd5317d38edadb37e57e1`: üçüncü dalga devamı ayrı QA düzeneğinde doğrulandı; ana oyuna doğrudan alınmış değildir.
- Önce `AGENTS.md`, `CLAUDE.md`, kesin şartname, ana kontrol listesi, `docs/KOMUT_EKSIK_SISTEMLER_05122026.md`, `docs/ONAY_BEKLEYENLER.md`, `replica/recon.md`, `replica/features.csv`, `replica/parity.md`, KFS-E01–E37 ve T01–T08 belgelerini oku. Bütün dallar ve mevcut test/Drive yedeklerini karşılaştır. Eski liste ve onayları silme.
- Yeni talimat, eski belgelerdeki “sunucu yok / sonra yapılacak” önceliğini değiştirir: ayrı geliştirme/test ortamında güvenli online altyapı hazırlığına izin verilir. Ücretli kaynak açmak, canlı veriyi değiştirmek, ana dala birleştirmek, Play'e yayınlamak veya üçüncü taraf erişim izni vermek için yeni onay gerekebilir. Mevcut çalışan yerel oyun korunacak.

## 2. Öncelik ve bağımlılıklar

| Yeni sıra | İş | Önceki tahmini hazırlık | Çıkış şartı |
|---|---|---:|---|
| A0 | Güvenli mevcut temel + gerçek çevrim içi altyapı | Motor %85, online %5 | V25 regresyonu + test sunucusunda iki hesap, iki cihaz, kayıt ve tek ödül |
| A1 | Temel motor, savaş, görev, XP/LVL ve zindan | %85 / %80 / %70 | V26 gerçek test; güvenli görev kapıları; XP döngüsü; 20 tur |
| A2 | Karakter, ekipman ve kaynak ekonomisi | %65 / %70 / %55 | Sunucu/yerel ortak kurallar ve edinim→tüketim→ödül zinciri |
| A3 | Pet, binek, kanat | %60 | Evrim, donanım, kaynaklar ve gerçek stat/savaş etkisi |
| A4 | Boss, kule, zindan ve hikâye | %70 | Doğal 1–500+100 peri gelişim yolu, içerik çeşitliliği |
| A5 | İleri seviye sistemler | %30 | Kader, meridyen, ruh, kutsal ekipman, dönüşüm ve endgame |
| A6 | Gerçek sosyal/çok oyunculu içerikler | %5 | İki gerçek istemci, yetkili sonuç, kopma, tek teslim |
| A7 | Görsel kalite ve fiziksel Android kabulü | %50 | Bütün işlev ve cihaz kabul kapıları; yayın ayrı onay |

Bu yüzdeler önceki danışmanlık tahminleridir, ölçülmüş tamamlanma oranı değildir. Replica 61,1/100 ayrı referans uyumu ölçüsüdür (21/25 zorunlu özellik); oyun hazırlığıyla karıştırma. Görsel denetim ve güvenlik her aşamada yapılacak, yalnız sona ertelenmeyecek.

## 3. Uygula

1. `01_CEVRIMICI_ALTYAPI_ONCELIK.md`: A0 işini hemen başlat. Aynı anda V25/V26 yerel güvenlik işlerinin sürmesi için ayrı dal/ortak sözleşme kullan. İki ekip varsa biri backend, biri mevcut oyun motoru; aynı dosya üzerinde eşzamanlı yazma yapma. Tek ekip varsa küçük bir online dikey dilim önce, sonra A1; online altyapıyı bütün diğer sistemler bitene kadar bekletme.
2. `02_KUNGFU_XP_LVL_ZINDAN.md`: A1 ve A4 için kesin iş sırası ve XP test matrisi. V26'yı yeniden yapma; mevcut taslağı gerçek kabul testlerinden geçir.
3. `03_TUM_SISTEMLER_GOREV_LISTESI.md`: önceki görevlerin tamamı ve yeni sıra eşlemesi. Bütün alt maddeleri izle; aynı işi iki kez yapma. Bu liste ayrıntılı kapsamdır; ilk iki dosya öncelik ve kabulü değiştirir.
4. `04_TEST_VE_TESLIM_KAPILARI.md`: her görevde geçerli test, GitHub, SHA256, ZIP, görsel ve fiziksel Android koşulları.
5. `05_TAKIP_MATRISI.csv`: görev kimliklerini ana kontrol listesi ve KFS-E/P/Q/V/T kimlikleriyle ilişkilendir. Başlangıç durumları doğrulama bekler; tamamlandı diye işaretleme. GitHub'da her ilerlemeyi kaydet.

6. `06_MODLAR_VE_MUCADELE_ICERIKLERI.md`: 25 mod/içerik alt kabulü. Önce A0 altyapısı, sonra ilgili aşamalarda modlar; A6 çok oyunculu içerikler gerçek sunucu doğrulamasından sonra. 106 ana görev korunur, ek satırlar tekrar geliştirme emri değildir.

**Sadece planlama/rapor üretme.** Her güvenli ve izinli iş için kod, test ve geri dönüşü olan sürüm üret. Engelli dış bağımlılıklar yüzünden bütün listeyi durdurma; bağımsız güvenli işi sürdür. Ücretli hizmet, yeni denge politikası ve canlı dağıtım onayı beklerken mevcut onaylı özellikleri koru. Karakter/kadro çizimi şimdilik durdurulmuş; sistem arayüzü ve zorunlu görsel hata düzeltmeleri devam eder. Arena Forge Pro ve Forge Studio'ya dokunma.
