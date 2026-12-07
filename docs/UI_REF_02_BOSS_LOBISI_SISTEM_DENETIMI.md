# UI-REF-02 — Boss lobisi: sistem ve görsel karşılaştırma
Kaynak: kullanıcı arşivi `kunfu referans.zip` genel 199, 201, 203, 204 (orijinal görseller incelendi); referans dalı 144–150 ve 196–206 yazılı kayıtları. Yetkili kural: docs/KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md (06.12.2026 boss kararları). Görsel kaynaklar oyuna dahil edilmez.
## Karşılaştırma
| İşlev | Referans | Mevcut kaynak | Lobi adayında |
|---|---|---|---|
| Katman/boss seçimi | Katman ve seçili boss ayrı | B1/B2 bölge girişi, liste sonradan | Önizleme ücretsiz; bölgeye giriş ayrı onay |
| Boss modeli | Seçili hedef modeli | km3106Portrait, gerçek varlık | Aynı işlev, visual alanı |
| Ganimet | Nadir ganimet önizlemesi | KM27_LOOT / KM29_B2X / KM29_MAT | Garanti ve olası ayrı; RNG çağrılmaz |
| Hak/ücret | Giriş öncesi görünür | km27Fee, km27B2Left, km3101Status, km3103Wallet | Alt giriş alanında; mevcut hesaplar |
| Canlı/yenilenme | Hazır veya süre | km3101Status, km27cd | Seçim kartında ve önizlemede |
| Kişisel boss | Ayrı kategori, seviye/bilet/hak | B3 ortak 2 hak, 2 bilet | Ayrı alt sekme; km3102Access |
| Giriş | Kullanıcı onayı | km27Admit, km388Start | Aynı callback; seçim savaş başlatmaz |
| Ganimet geçmişi | Ayrı günlük | km27St().log | Açılır panel, son 5 kayıt |
| Diğer bosslar | Dünya/ortak içerikler | Yerel prototip ve çevrim içi kilitleri | Ayrı erişim, sunucu varmış gibi gösterilmez |
## Açık sistem farkları (arayüzle tamamlanmış sayılamaz)
- KM27_REG 7 bölge tanımlıyor, KM27_FAM 8 aileyi ilk iki bölgeye dağıtıyor. 3–7 boş; yeni boss/ganimet/denge uydurulmaz.
- km27Vip() çevrim dışı VIP0 döndürür; ücret muafiyeti ve ek hakların canlı sunucuda doğrulanması ayrıca gerekir. Satış yok.
- Sv50 600 sn ve Sv100 1800 sn kesin; diğer süreler, ücretler ve düşüş oranları şartnamede taslak. Referansın ekonomi değerleri alınmadı.
- km27Admit, km27Card, km27Leave eski senkron kayıt yolunu kullanıyor; P0 native-ack denetimi ayrıca açık. Arayüz değişikliği bu güvenliği tamamlamaz.
- Savaş haritaları, boss animasyonları, fiziksel Android ve çoklu oyuncu sistemi ayrı kabul maddeleridir.
## Kabul
4 genişlikte gerçek screenshot, taşma ve dokunma alanı, sekmeler, boş bölgeler, salt okunur önizleme, B1 ücret/B2 hak/B3 bilet ve gerçek savaş başlangıcı, önceki XP ve kayıt regresyonu. İlk koşu 47833442824, sonuç henüz onaylanmadı. Görsel denetimden geçmeden UI-REF-03 yok.
