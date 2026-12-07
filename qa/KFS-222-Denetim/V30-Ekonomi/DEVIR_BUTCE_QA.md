# V30a — Ekonomi doğrulama devri (2026-12-07)

Kaynak: Claude dalı `68a755ef50af7b79d11f91f47522f8ea24e5ffa0`. Bu dal yalnız QA/simülasyon düzeltmesi için ayrıldı. Ana index.html, oyun kayıtları, migration, ganimet ve canlı değerler değişmedi.

## Kök neden ve RED kanıtı
1. Füzyonun her yuvası aynı altın bakiyesine göre ayrı ayrı satın alma yapıyordu. 200 altın / 200 birim fiyat / 10 uygun yuva örneğinde eski hesap 2000 altın harcıyor; yeni hesap 200 altınla tek işlem yapıyor. Ortak bütçe deterministik yuva sırasına göre tüketilir. Yuva sırası bir simülasyon varsayımıdır; oyun davranışına yeni kural getirmez.
2. Güçlendirme toz ters formülü mevcut seviye için fazladan `enh` terimi içeriyordu. Sv10 güçlendirmede 110 toz gereken 11. seviyeyi 10 tozla alınabilir sayıyordu. Düzeltilen formül gerçek maliyetin üçgensel toplamının tersidir.

## Uygulama ve test
- `sim_ekonomi.py`: iki ayrı bütçe yardımcı fonksiyonu; iki gerçek çağrı noktası düzeltildi.
- `test_budget_v30.py`: kaynak dosyadan AST ile yalnız bu iki fonksiyonu çıkarır; oyun tabloları olmadan çalışır.
- Yerel NumPy testinde aynı fonksiyon gövdeleriyle iki RED örneği, 10.000 rastgele füzyon bütçesi, 10.000 rastgele toz bütçesi ve 20.200 tam sınır kontrolü geçti. Depodan geri okunan yardımcı fonksiyonlar yerelde kullanılanlarla aynı. GitHub CI çalıştırılmadı.
- Tüm 33/730 günlük simülasyon henüz yeniden çalıştırılmadı: çalışma ortamında GitHub DNS erişimi yok; bağlayıcı yalnız metin okuma/yazmayı sağlıyor. Önceki 522 günlük tam 5★ sonucu düzeltilmiş simülasyon sonucu olarak kullanılamaz. Eski çıktılar silinmedi.
- Çalıştırma: `python qa/KFS-222-Denetim/V30-Ekonomi/test_budget_v30.py`. Ardından ilgili veri ve plan dosyalarıyla `sim_ekonomi.py` çalıştır; yeni çıktıyı farklı dosya adıyla sakla ve negatif bakiye denetimini tüm günlere ekle.

## Sıradaki doğrulamalar
- Günlük boss, kule, arena, hikâye ve açık dünya sürelerini aynı zaman bütçesinde tut; özellikle 30 dk ve düzensiz oyuncuda gerçek kazanma oranını kullan. Mevcut modelin ideal zafer varsayımı ve sabit av süresi ölçümle doğrulanmalı.
- B3 garanti sayacında aynı gün birden çok girişin sırası, Kadim düşüşünden sonraki sayım ve yasal yıldızı 0 olan kademeler sunucu kuralıyla karşılaştırılmalı.
- Kademe değişiminde yedeklerin gerçekten silinmesi ile oyuncunun doğal envanter davranışı ayrılmalı; eldeki eşyayı güç kaybına yol açarak kuşanma ihtimali test edilmeli.
- 33 senaryo / 10.000 profil / 730 gün yeniden çalıştırılmadan O39/O40/O41 değerleri kesinleşmez. 3A–3E kilidi korunur. Fiziksel Android, bulut Supabase ve Drive yedeği açık kalır.
