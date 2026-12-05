# Kırık Mühür: eski ve yeni görevlerin Kung Fu Saga referansıyla denetimi
Tarih: 4 Aralık 2026. Bu çalışma mekanik ve akış karşılaştırmasıdır. Fikri mülkiyet, görsel, diyalog, karakter, alan adı, ekonomi değeri kopyalanmaz.

## Kaynaklar ve güven sınırı
- [Kung Fu Saga resmî Google Play sayfası](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt): oyun ve yayıncı referansı. Mağaza tanıtımı belirli görev adımlarının veya zamanlamanın kanıtı değildir.
- [Kaydı çeken oyuncunun ilk ana görev oynanış notu](https://medium.com/@anonnftgroup/part-2-of-the-kung-fu-saga-beginner-series-e61cf774daeb): ekrandaki ana görev satırına dokunma, kısa otomatik rota, NPC konuşması, savaş, ödül ve ilerleme; erken binek ile bir dalga dövüşü örnekleri. Yayıncı dokümanı değildir. [Video bağlantısına](https://youtu.be/sx9Jm2SDStg) web aracından erişilemedi; kare ya da zaman kodu doğrulanmış gibi kullanılmaz.
- [Aynı oynanış serisi, zindan ve geliştirme](https://medium.com/@anonnftgroup/kung-fu-saga-beginner-guide-part-3-first-skytower-fate-chest-and-the-forge-80b5d3f8a05a): iki ekipmanlık bir geliştirme yan hedefinin 2/2 tamamlanması. [Görev listesi ve ödül görevleri](https://medium.com/@anonnftgroup/part-5-of-the-kung-fu-saga-beginner-series-1cc2c43b926b): ayrı yan görev sayacı ve NPC'den alınan günlük ödül görevi örneği. Döneme/hesaba bağlı rakamlar şartnameye taşınmaz.
- [Kullanıcının ekranlarının metin denetimi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/e826d1e223a3d7e11a56c2c3898cf353bf5b3cac/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md): 006 NPC ve ödül alanları; 046–050 ahır/toplama/teslim/açılış; 073 av adı, gerçek 4/15 sayaç, Git ve Ana/Yan; 088/091 geliştirme ve zindan hedefleri; 098 günlük NPC. Bu satırlar önceki ekran okumasıdır, yeni canlı oyun testi değildir.

## Karşılaştırma ve uygulanacak kontrol
| Akış | Referansta görülen/bildirilen | Kırık Mühür ve sonraki kontrol |
|---|---|---|
| Görevi başlat ve sürdür | Ana görev satırına dokununca sonraki hedefe gidilir. | Tek etkin takip, durdur/devam ve yeni girişte duraklamanın korunması mevcut. Eski görev de yeni görev gibi UI üzerinden tıklanarak kontrol edilir; zorunlu otomatik devam eklenmez. |
| Hedef ve ilerleme | Av/nesne/NPC ve sayı ayrı; ana/yan ayrımı. | Doğru tür veya nesne ile artan gerçek sayaç. Mini haritada kilitli/ölü hedef gizlendi. Büyük harita da aynı hedef kaynağından gerçek konumu göstermeli; rastgele en yakın dekor/kapı hedef sayılmamalı. |
| Teslim ve ödül | Görev türüne göre gerçek NPC teslimi ve ayrı ödül bilgisi; binek örneğinde görev ödülü/açılma ayrı görünür. | Ana → varsa seviye → binek akışı ve tek makbuz sınandı. Kilit/ödül/duraklama eski görevlerde de korunmalı. Tutar, süre veya NPC adı kopyalanmaz. |
| Farklı hedef tipleri | Konuşma, av, toplama, kısa dalga mücadelesi; ekipman geliştirme yan görevi. | 16 başlangıç ana/12 NPC yan görevi doğal Chromium testlerinden geçti. Mevcut erken görevleri örneklemek için tekrar aynı türü eklemek yerine eksik çeşitlilik önce listeye ve aşama kapısına işlenir. Sahte ekran veya gerçekten verilmeyen ödül yok. |
| Günlük ve ileri akış | NPC'ye bağlı ödül görevleri ve ilerleme görünür; örnek kayıtta 20 tur. | Kırık Mühür'ün kendi günlük hak, ekonomi ve açılış şartları korunur. 20 tur, ücretli hızlandırma, yeni pazar veya canlı özellik eklenmez. |

## Her oturumun kısa kanıt listesi
1. İlgili eski veya yeni görevin türünü ve en yakın Kung Fu Saga kaynağını not et. Kaynakta görünmeyen kısma “doğrulanmadı” yaz.
2. Kabul → yol → sayaç/hedef → NPC → tek ödül → yeniden giriş zincirini, düzeltme gerekiyorsa gerçek önce/sonra doğrula.
3. Mini/büyük harita, görev kartı ve NPC işaretinin aynı somut hedefi anlattığını kontrol et. Başka bölgede oyuncuyu yanıltan yerel işaret çıkarmasın.
4. Yeni kontrol aynı sınıftaki en az bir eski görevi kapsasın. Önceki kanıt varsa hangi sürümde geçerli olduğunu yaz; test etmediğini yeniden geçilmiş sayma.
5. Kullanıcının şeffaf paneli, KayKit çizgisi, aşama kilitleri, ekonomik kuralları ve mobil hedefleri önceliklidir. Gerçek cihaz ayrıca doğrulanır.

Bu kayıt mevcut oyun kodunu değiştirmez. Q03 fiziksel Android ve P0 kabulü açık; sıradaki teknik çalışma büyük bölge haritasının hedef denetimidir.
