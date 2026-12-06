# RED, XP Zindanı doğal 40 ms
İlk aday, ilk sahneden deterministik replay yaptığında güvenli ret verdi fakat aynı savaşı geri yükleyemedi. 360 piksel gerçek Chromium: XP/hak korunmuş olsa da, kare ~33'te devam eden koşuda Gölge 126 / Taş Nöbetçi 96 ve bekleyen normal saldırı vardı; yeni sekmede kısa replay Gölge 115 / Taş Nöbetçi 66, bekleyen saldırı yok ve RNG farklıydı. Aday zincire alınmadı.
 
Kök neden `attack()` içindeki `km347Ready('attack')`: gerçek Muhafız atlası hazırsa gecikmeli `kmNormalStart`, hazır değilse doğrudan `kmNormalImpact`. Aralıksız hızlı replay, ekranın normal çalışması sırasında tamamlanan atlasın yükleme sınırından geçmedi. Bu görsel fark değil; RNG ve isabet sırası değişiyordu. Çözüm RNG toleransı veya çarpışmayı gevşetmek değil, yalnız QA'da aynı gerçek atlası hem başlangıçta hem yeniden açılışta önceden decode etmek ve onsuz ilerlememek. Gerçek oyun, eksik varlık fallback'i ve normal saat aynen.
 
İlk QA düğmesi alt menüyü örtüyordu; ikinci konum Gölge'yi örtüyordu. Son konum sahnenin boş alt-sağ kısmında; kontrol sadece QA sorgusunda çiziliyor.
