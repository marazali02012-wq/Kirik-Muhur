# C03 — Üç sekme ve ani kapanma kayıt stresi

Aday: `302ae564801efae099fa2693416a0252edf90363` (V30a yoldaş maliyet adayı), tam HTML SHA256 `ed2f8667c02eaa7fe00beffac17a9328b143a6ad888004451069f8a14f78a760`. Oyun kodu veya ZIP bu QA çalışmasında değişmedi.

- **Üç sekme**: Aynı kök, gerçek Chromium, aynı tarayıcı profili. İlk sekmede denenmiş pelerin açma işleminde native terminal bildirimi tutulurken iki yarışan sekme aynı anda açıldı; yalnız ilk sekme yazabilirdi. Native onay, native ret veya ilk sekmeyi terminal bildirimini almadan kapatma, her birinde 360 ve 412. **6/6:** ikinci/üçüncüden yalnız birine yazma yetkisi gitti; diğerleri reddedildi. Native onaylı tek harcama 1900 altın/92 toz ve pelerin; ret 2000/100, pelerin yok. Güncel kayıt, yerel kopya ve ekran eşleşti.
- **İlk koşunun sınırı:** Altı tarayıcı paralelken üç koşuda sayfa süreci çöktü; tarayıcı kaynak sorunu ihtimali var, nedeni kesin gösterilmedi. İlk sonuçlar ayrı; kalan üç tek tek tekrar edildi, üçü de geçti. Bu, çok yoğun tarayıcı/cihaz yükü için kapasite sonucu değildir.
- [Üç sekme ham sonuç](C03-THREE-SONUC.json), [ilk paralel koşu](C03-THREE-INITIAL.json), [test](three_tab_probe.py). Canlı çevrimiçi hesap, fiziksel Android ve sunucu kabulü değil.

- **Ani tarayıcı süreci sonlanması 412, 2/2:** Yalnız deneye ayrılan Chromium süreci SIGKILL (çıkış -9) ile kapatıldı. Native sonuç artık kesinleşmişken oyuna bildirim verilmeden, ekran ve yerel kopya hâlâ eskiyken durduruldu. Aynı geçici profili yeniden açınca onaylı pelerin ve tek harcama kurtarıldı, tekrar satın alma reddedildi. Native ret ile kapatınca pelerin alınmamış ve bakiye 2000/100 kaldı. Her iki durumda üç katman eşit. Bilgisayar/telefon güç kaybı veya işletim sistemi diski garantisi değildir.
- İlk CDP koşusu touch destekli profil talep ettiği için düğmeden önce durdu; aynı gerçek düğme Click ile yeniden denenip 2/2 geçti. [Ham ani kapanış sonuçları](C03-PROCESS-SONUC.json), [kontrol kodu](process_exit_probe.py).
- Açık: native işlemin **sonuçlanmasından önce** süreç kapanması, gerçek Android ve birleşik P0 kabulü. Mevcut aday ZIP aynen kaldı.
