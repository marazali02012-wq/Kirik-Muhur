# Kırık Mühür — zorunlu geliştirme ve yedekleme kuralları
Kullanıcı talimatı, 01.12.2026: Her gelişmeyi kaydet; tam HTML'yi bir daha kaybetme.
- Her sürümün tam çalışan HTML'sini ve tek index.html içeren ZIP'ini sürüm numarasıyla ayrı sakla. Sadece yama, rapor, ekran görüntüsü veya eski index.html yeterli değildir.
- GitHub'da sürüm, kaynak/yama, test raporu, açık hata, SHA256, boyut, kalıcı tam kaynak/ZIP bağlantısı ve sonraki adım kaydı zorunlu. Mümkünse tam kaynağı ayrı sürüm dalında veya sürüm varlığında sakla; ana index'i onaysız değiştirme. Büyük dosya aktarımı engellenirse Google Drive'daki Kirik Muhur Yedekleri klasörüne tam ZIP yükle; yüklemeyi okuyarak doğrula. Eski yedeği silme/üzerine yazma.
- ZIP CRC ve HTML SHA256 doğrulanmadan yeni sürüme geçme. Kalıcı yedek başarısızsa açıkça bildir, başarılı diye gösterme. Test edilmemiş değişiklikleri tamamlanmış sayma.
- Öncelik: P0 otomatik görev durdurma hatası, ardından ana kontrol listesi 08.1–15; G01 çizim geçici olarak beklemede. Arena Forge ve Forge Studio'ya dokunma.
## Kurtarılan kaynak 3.230 (01.12.2026)
Kullanıcı yüklemesi: Kirik_Muhur_3_230_HTML.zip; 54,418,247 bayt, CRC başarılı. ZIP SHA256 cca5ba68800b5f6353b1ad5fd9c5ffed07c3fecc83d668f8cf583a79b0b59834. İçindeki index.html 72,725,423 bayt, SHA256 066c559f6ace2352ea3bcb6787823ce09c85b6e0b5e32998e5268564fd94e8e7; qa/3.230/RAPOR.md ile eşleşiyor.
Kalıcı yedek: https://drive.google.com/file/d/1kN52Y7Zv3j0xN0-oOllq8dDp157FQd-x/view?usp=drivesdk ; Drive dosya listesinde boyut doğrulandı. ChatGPT Library kotası dolu. GitHub'a bu committe tam HTML baytları değil bu kurtarma kaydı yazıldı. 3.231–3.243 henüz tam kaynak olarak kurtarılmadı; mevcut yamalar ve hash zinciriyle doğrulanarak ilerlenmeli.

## Her geliştirme turunda zorunlu referans ve QA — 01.12.2026
- Kullanıcı talimatı: Kung Fu Saga resmi mağaza sayfasını ve ilgili web görsellerini her tur yeniden oku/incele; ilgili ekran ve işlevi Replica Recon ile karşılaştır, Replica Test ile önce hatayı yeniden üret, sonra düzelt ve test et. Replica Diff çalıştırılabiliyorsa önce/sonra karşılaştır. Çalıştırılamadıysa sebebi bildir; elle görsel denetim otomatik diff değildir. Referans görsellerini oyuna kopyalama; özgün varlıkları ve gelecek ikon/çerçeve yerlerini koru. Güncel kaynak, testler, tam HTML ZIP yedeği ve rapor zorunlu. Sıra dışı özellik ve harcama yok.

## Tam kaynak kaydı — 01.12.2026
3.231-P0.6 (HTML SHA256 3fa9ec11617c0eab5d03631a207e3325ef82db7715eb5752d7b9111bd7fda84d) ve 3.231-P0.7 (HTML SHA256 0863bd0997db706c6cf5386a7d26d5510174dd0c908b7365a95490c863bb6540) tam ZIP'leri iki parça olarak releases/ altında saklanır; birleştirme ve hash değerleri BIRLESTIRME.txt ve SHA256SUMS.txt içindedir. Güncel çalışma temeli P0.7. 3.232, 3.241, 3.242 yamaları depoda yok; 3.243 ancak 3.242 HTML'i ile uygulanır.

## Güncel birleşik geliştirme temeli — 01.12.2026
Kırık Mühür 3.231-P0.8-FBX08, P0.7 ekipman düzeltmelerinin FBX08 üzerine uygulanmış halidir. Bundan sonraki görevler için P0.7 veya FBX08 tek başına değil, bu doğrulanmış birleşik HTML'i kullan. HTML SHA256 2825f2c961c52a5d40e2ad5fd4f7806fedfe1be8735374631431f26b05901ebf; tam ZIP 56240691 bayt SHA256 0045338fd5901019135b11c44c48a06b78d270ee3353f9f0f231d5f166929f54. Drive https://drive.google.com/file/d/1abzLyzcPWBjO4lbNLK2AfxnGOVqg3Dr9/view ; kaynak/test/rapor paketi https://drive.google.com/file/d/1Fs_vmJsNa4-TjDcIyx4V1vfT5kQ8ch14/view . 50/50 kontrollü test başarılı. Mobil kasma, çökme, çift görüntü ve 08.1 doğal akış açık; üçüncü saldırıya geçme. Ana index değiştirilmedi. Rapor qa/3.231-P0.8-FBX08/RAPOR.md.

## Güncel temel 3.231-P0.8-FBX09 — 01.12.2026
Tam tek ZIP: https://drive.google.com/file/d/1uchGe6a5wnFf7vNgbVE0YhsWSLGTm6Rr/view ; HTML SHA256 130afab19e4ddd907b4f54b3cac47c68b0a20ac018fb459aaab6a4497c4f10d6. QA: qa/3.231-P0.8-FBX09/RAPOR.md. Önce fiziksel Android kasma/çökme/çift görüntü doğrula, üçüncü saldırıya geçme. Kullanıcının açık izni olmadan ZIP bölünmez; büyükse Drive'dan tek tam ZIP verilir.

## FBX10 test temeli — 01.12.2026
Tam tek ZIP: https://drive.google.com/file/d/1uwifG_shnecLCSZOpTBWnb8wUokXZ7x7/view ; HTML SHA256 f0e659cf7d553b43fd1f1fd68326455f0d958900acfae1e432d10a6864514239. QA qa/3.231-P0.8-FBX10/RAPOR.md. Köy/orman geçişi iyileşti, arena ilk yükleme 99.8 ms ve fiziksel Android doğrulaması açık. Üçüncü saldırıya geçme. ZIP bölünmez.

## 04.12.2026 — FBX15-G01 ekipman test adayı
Tam FBX15 hash zincirinden oluşturulan ayrı aday. Oyun ZIP SHA-256 `d3292d8f2af156538de12f3eb455197dd9d36f8d8b8fdbd1ed4e7dd569683bbb`, HTML SHA-256 `8f0eb4fefbfd4d918665c0a1be0a0f3a6c1eda13d72de22da6c2135f0d5a68a6`. 123/123 yerel regresyon; ayrı gerçek oyun çanta ve kuşanma QA. [Rapor](qa/3.231-FBX15-G01-Ekipman/RAPOR.md). Fiziksel Android ve canlı yayın yapılmadı. Tam tek index.html ZIP'i özel Drive yedeğinde doğrulandı.

## 04.12.2026 — FBX15 G01 Görsel-3D test adayı
HTML `0230affc6bff015471602542ebd91165bce6044bc41758f5fdb2ae966c0cbd72`; Drive tam ZIP `ab5770b0951da5ba50d1576d14508d2ff8248399de3a1e652926999583baa409`. 58 G01 görseli, kadın tılsımında gerçek 3D model önizlemesi. [Tam sonuç](qa/3.231-FBX15-G01-Gorsel-3D/RAPOR.md). Canlı, ana dal ve fiziksel Android değişmedi.

## 04.12.2026 — Karakter netliği test adayı
Aday HTML `4487029234b7ac0de402b99d6411daa6e5358c6af7d8c9b490bfc147113ab2dd`; özel Drive tam ZIP `e005a2d63061fc98aad141ad17bbab7be18e6797d6c6cb362dd4fa180e5652a2`. 123/123 regresyon ve altı oyuncu görünümünde çizim testleri. [Rapor](qa/3.231-FBX15-Karakter-Netlik/RAPOR.md). Canlı ve fiziksel Android yok.

## 04.12.2026 — FBX15 Sahne Sanatı test adayı
HTML `0b6478a2c353ffb70ff7785e3f525badc97ff4e68a40bc950785e67320ca382a`; tek index.html özel Drive ZIP `3e9fe7abf542df96fd1720c3a0834fd383265b17565a4432c8ee264773770d4b`. Üç özgün 3D dekor 2.5D oyuna bağlandı; çarpışmalar değişmedi. [Rapor](qa/3.231-FBX15-Sahne-Sanat/RAPOR.md). Fiziksel Android ve dört ileri dış bölge açık.

## 04.12.2026 — Yeni 3D Kadro test adayı
HTML `708b1c8e776efe0cfb378a2977eca3c510c4b66dd65a4f77413dd2868104dd97`; özel Drive tek index.html ZIP `ec053744f90c58d9ba7d872f498a68837877f64f17a55005789b788c0f8685e6`. 21 özgün animasyonlu model, 1056 kare ve 123/123 regresyon. [Rapor](qa/3.231-FBX15-3D-Kadro/RAPOR.md). Binek ve kalan boss/yaratıklar ile fiziksel Android açık; canlıya yayınlanmadı.

## 04.12.2026 — Kolos/Tilki ayrıntı testi
HTML `7073f7687b3aff5886556f9d0f07d5099a44b3922952e76fd1475f3d5258413a`; tek index.html özel Drive ZIP `364e855a03252a9e18a1dae3c4ffc5943418aee512f5cc344bd7918bced00db1`. Yalnız iki model yeniden yapıldı; 19 atlas aynı, 123/123 regresyon. [Rapor](qa/3.231-FBX15-Kolos-Tilki-Detay/RAPOR.md). Binek/diğer modeller, fiziksel Android ve canlı açık.

## 05.12.2026 — Güncel P0 test temeli (Claude dalı `ccr-73eb4179-ft2htl`)
FBX15-P0-Yeni-Oyun-Niyeti: HTML SHA256 `c22315f49290b4cc4a61b90e4e4118f9fbbfe7c91689b1b98e4abbcc0bef1cef`, ZIP `dc866f7f06725c50db71f9eae96faddb92b3c7f0c12d4c89c7e1073787d4c836`; iki parça `releases/FBX15-P0-Yeni-Oyun-Niyeti/`. Zincir: Dirilme-Rotası (`08b69bf7…`, git'te) → `qa/FBX15-P0-Kayit-Sekme/cift-ret/patch_handoff_retry.py` (V2 `880ed0bd…`) → `qa/FBX15-P0-Kayit-Sekme/yeni-oyun-atomik-niyet/patch_reset_intent.py`. Sonraki yamalar bu HTML üzerine kurulmalı. Drive yüklemesi yapılmadı; fiziksel Android açık. [Rapor](qa/FBX15-P0-Kayit-Sekme/yeni-oyun-atomik-niyet/RAPOR.md).
Güncel test temeli V5 (05.12.2026): HTML `82b30d82b68bd84c8029afe12dd0de5359371313b4e81ce778e5add1683061f3`, ZIP `9ecc97a3f288077247717c273f74ffdf6e9076a3bae5f92a9118b9a2063b4dd8`, `releases/FBX15-P0-Q03-Gecit-PvE-HUD/`. Zincir V3 → `qa/FBX15-P0-PvE-Sonuc-HUD/patch_pve_hud.py` → `qa/FBX15-P0-Q03-Gecit-Kenar/patch_gate_edge.py`.
Önceki test temeli V6 (05.12.2026): HTML `887ed0ecac9042441f78040f17e00ddd2a6042fdf18ebe53165fea04e2c57cac`, ZIP `5c962df60e268b6435e184c98647b6c95ae36540b8b2ec05129d6649239ae926`, `releases/08.1-V6-Nitelik/`. Zincir V5 → `qa/08.1-E04-Ust-Nitelik/patch_tr_percent.py`.
Önceki test temeli V7 (05.12.2026): HTML `24c21db2d508be520e4e8ab8ed302094f85640cb551b827617d03c345f61f1d6`, ZIP `71f61706e4ad7d78340f455b965a9702ff68431db0317e4486b1232d20369950`, `releases/08.1-V7-Malzeme/`. Zincir V6 → `qa/08.1-Malzeme-Tablosu/patch_material_truth.py`.
Önceki test temeli V8 (05.12.2026): HTML `5b1eb20e9f1199a0cff7a04a66cf5bcab859d2cd3b4f2712738fb8d10b8e7f66`, ZIP `71c458b53003910cb5dc1b6f1085f8effb50231696d23a41b299a0ab25078351`, `releases/08.2-V8-Yildiz/`. Zincir V7 → `qa/08.2-Yildiz-Renk/patch_star_names.py`.
Önceki test temeli V9 (05.12.2026): HTML `30ad1b0b678120f139573ec9e7407ddb06aa0f11ab37ad6e48725a9cd806e9fc`, ZIP `5548e64558d50590a6df38f7b1924a73e8d181bde544ca90bfa0cee8928431a5`, `releases/11.1-V9-XP-Zorluk/`. Zincir V8 → `qa/11.1-XP-Zindan-Zorluk/patch_xp_difficulty.py`.
Önceki test temeli V10 (05.12.2026): HTML `a7bdaafd405f24274bb0ef0976131e11c717b903eff9417e6f41eac1d1bb925d`, ZIP `d9cc3434c4358392b1b04c7c48ad1f356e21ba14d01c0d113fccb25412c014bc`, `releases/12.1-V10-Cevrimdisi/`. Zincir V9 → `qa/12.1-Cevrimdisi-Egitim/patch_offline_training.py`.
Önceki test temeli V11 (05.12.2026): HTML `cf1ef934e84e1fb5a4a8a864ce830de08b0be27f6fe6661039f6db39df925c81`, ZIP `574f801c89f07957c325df71a0b92ebc7ee384d5381d9d52dfc555e3258625d3`, `releases/10.1-V11-Ucan-Ayakkabi/`. Zincir V10 → `qa/10.1-Ucan-Ayakkabi/patch_flying_shoes.py`.
Güncel test temeli V17 (05.12.2026): HTML `f45f98a810e49968011df0c2a0516d96bb3b590075183afafab8c813501653cb`, ZIP `f03ea69a2737b5117b4fb4fea337b89ad7688361792717e699d49d2835ebe2a5`, `releases/G01-Rol-Pilot-V17/`. Zincir V16 → `qa/G01-Rol-Pilot/patch_g01_role.py` (G01 Kahraman ekranı ikonları; sanat onayı bekliyor). Önceki V16 (05.12.2026): HTML `29868a824f805e1fe961547202be4026fb3d4b3aa5b0f39778d7e5346881c3fe`, ZIP `5b6dd565939e9aad90b212694d211a35c4df27d54f5fd0f6580726bc3e0b4c4e`, `releases/FBX15-P0-XP-Giris-Iadesi-V16/`. Zincir V15 → `qa/FBX15-P0-XP-Giris-Iadesi/patch_entry_refund.py` (XP giriş hakkı iadesi, onay bekliyor). Önceki V15 (05.12.2026): HTML `dd4224a4027f0faaff8678e2493dbaee1a042922802f9537eb6150a2b386e2d4`, ZIP `075abf38bb6b1f01f4877fdc9a0c8e7ff39106874365f9050e8aae2fb5d01fff`, `releases/11.1-V15-Zindan-Bileti/`. Zincir V14 → `qa/11.1-Zindan-Bileti/patch_dungeon_ticket.py`. Önceki V14: `releases/11.1-V14-XP-Arena-Zorluk/`. Kung Fu Saga Play kimliği `com.rxsjus.an.watt`.
Tam ZIP saklama (kullanıcı isteği 05.12.2026, "GitHub'a at"): V10, V11, V12 tam ZIP'leri bölünmeden `releases/<sürüm>/` içinde; GitHub'dan geri indirilip boyut ve SHA-256 eşleşti. GitHub Releases bu oturum türünde kapalı (403). Drive bağlayıcısı çağrı başına ~7,5 MB taşır; tam ZIP Drive'a tek dosya olarak yüklenemedi; V10–V12 (ve sonrakiler) 7 MB parçalar + birleştirme notuyla "Kirik_Muhur_Vxx_TEST_parcali" klasörlerinde (kullanıcı isteği "parça parça at").
