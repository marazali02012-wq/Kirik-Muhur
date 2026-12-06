# Arşiv VM regresyonu · 4 Aralık 2026

Aktif dal `kirik-muhur/fbx15-p0-savas-duraklatma`. Test edilen son oyun FBX15-P0-Dirilme-Rotası, HTML SHA-256 `08b69bf794ef6a15eabfc48dea5a35e5582f2a7b3bd51a55bb43a2c5868e9ab6`. [Tam TEST paketi](../../releases/FBX15-P0-Dirilme-Rotasi/BIRLESTIRME.md).

## Kök neden, ALT3 ve test

Dokuz eski test dosyası oyun fonksiyonlarını HTML'den parçalar halinde VM'e yüklüyor. Güncel fonksiyonlar ortak `kmHasOwn` yardımcısını çağırıyor. Bu tanım eski testlerin kestiği blokların dışında kaldığı için iki önceki HTML koşusunda da 39 test `ReferenceError` ile durmuştu. [Başarısız önceki sonuç](../FBX15-P0-Savas-Duraklatma/existing-base.tap).

Test başına taklit, tüm oyun betiğini VM'de başlatma ve bağımlılığı aday HTML'den yükleme değerlendirildi. Ortak yükleyici üçüncü yolu kullanıyor. Testlerin doğrulamaları ve oyun dosyaları korundu. `KM_QA_HTML` ile açık bir sürüm seçilebiliyor. Bu değişken verilmezse test kendi sürüm klasöründeki `index.html` yolunu kullanıyor.

Node 24.22.3 ile güncel FBX15-P0-Dirilme-Rotası **50/50**, eski 3.231-P0.7 **50/50**. Kapsam ödül sunumu, ganimet, rollback, ekipman uygunluğu, demirci, mücevher, savaş niteliği hesapları ve füzyon. Geçmişteki başarısız sonuçlar saklandı. [Güncel TAP](fbx15-dirilme.tap), [eski sürüm TAP](p0.7.tap).

```bash
KM_QA_HTML="$PWD/releases/FBX15-P0-Dirilme-Rotasi/index.html" \
  node --test qa/3.{224,226,228,233,234,235,236,237,238}/tests/*.test.cjs
```

Mevcut motor parçaları ve kontrollü kayıt bağımlılıkları test edildi. Görsel değişiklik yapılmadı. Önceki gerçek oyun kanıtı [Dirilme Rotası raporunda](../FBX15-P0-Dirilme-Rotasi/RAPOR.md). Oyun kaynağı ve doğrulanmış ZIP önceki sürüme ait. Sırada ileri ana görev teslimi, kayıt reddi ve tek ödül regresyonu. Fiziksel Android kabulü açık.
