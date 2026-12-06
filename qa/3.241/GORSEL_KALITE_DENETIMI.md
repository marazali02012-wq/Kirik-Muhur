# 3.241 — Görsel kalite kabul denetimi (29.11.2026)
Kullanıcı önceliği: Yazı ağırlıklı ve düzensiz menüler yerine görsel, bağlantılı, ferah RPG arayüzü. Ana sıra 08.1 korunur; bu çalışma genel QA'dır, yeni oyun sistemi veya tema değişikliği değildir.
Temel HTML SHA256 779890d3a1e50eb377bfc445eb3da78d10f011d58f11148d59828d07ae28f617. Gerçek Chromium kayıtsız, kontrollü seviye100 ve örnek ekipman; 19 ekran, dört viewport (320x568,360x800,393x852,412x915), toplam 76 DOM ölçümü. 19 gerçek 360x800 ekran görüntüsü alındı ve kolaj incelendi. Sayfa hatası 0; ölçülen ana panel yatay taşması 0/76. Alt iç kaydırıcıların tümü ölçülmedi, dört boyutun her birinde ekran görüntüsü alınmadı. Doğal oynanış ve fiziksel Android kabulü değildir.
360x800: 195 görünür düğme; 36 img/svg/canvas/.km357icon içeren, 159 diğer. 16/19 ekranda bu tür görsel düğme yok; metin sembolleri ve CSS görselleri sayım kapsamı dışında. Bu, sanat kalitesi yüzdesi değildir.
| Ekran | 360px panel kaydırma (px) | 320px panel kaydırma (px) | Görsel inceleme |
|---|---:|---:|---|
| Rol |255|389|Karakter görseli var, metin/kutular ve alt içerik sıkışık; referansın büyük model/alt bağlantı düzeni gerisinde |
| Çanta |0|0|İç liste ayrı kaydırmalı; görsel ekipman var, alt navigasyon daha iyi, yoğun metin ve küçük görsel alan |
| Demirci |0|0|İkonlu alt şerit var; içerik iç kaydırmalı, sahne ve ikon kalitesi kısmi |
| Mücevher |138|385|10 görsel yuva iyileşti; kaynak, taş ve üretim blokları fazla uzun |
| Setler |90|320|Metin listesi, set görsel hiyerarşisi zayıf |
| Füzyon |88|367|Yazılı yuva seçimleri, filtreler ve tarif alanları sıkışık |
| Görev |14|154|Uzun kart ve bilgi tekrarları, ödül ikonları zayıf |
| Beceri |5|252|Metin ağırlıklı beceri düğmeleri |
| Gelişim |0|62|Birçok alt kategori, sembol/yazı ağırlıklı |
| Yoldaş |216|464|Model mevcut, fazla detay ve üst sekmeler |
| Harita |0|115|Küçük dokunma hedefleri |
| Boss |0|10|Küçük hedefler, görsel içerik kısmi |
| Kule |134|378|Uzun yazılı kat/ödül listesi |
| Zindan |0|0|İllüstrasyon yerine metinli kartlar |
| Etkinlik |69|316|Yazılı görev listeleri |
| Sosyal |0|0|Metinli girişler; gerçek online kabulü yok |
Açılış/karakter/dünya da incelendi: mevcut özgün KayKit sanat çizgisi korunmalı; açılış manzarası, karakter önizlemesi ve dünya görselliği var, ancak nihai sanat ve HUD kabulü verilmez.
360px ölçümde 40px altı kenarı olan 15 görünür düğme: harita 5, boss 5, kule 2, zindan 1, sosyal 2. Bu otomatik gösterge tek başına dokunmatik hata kararı değildir.
Referans: kullanıcının Kung Fu Saga Rol ve Çanta düzeni, gerçek model ve ikonlu yatay bağlantılar; AppQuantum Dragon Trail analizinde ayrı sosyal arayüz ve ana oyunla bütünleşik AFK kontrolleri. https://www.appquantum.com/news/february-2023/appquantum-deconstructs-dragon-trail-hunter-world-what-makes-this-classic-mmorpg-tick.html ; https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865 . Referans grafikleri ve sayıları kopyalanmaz; bilinmeyen gelecek menüleri uydurulmaz.
## Kalite takibi ve önerilen kabul sırası
1. 08.1 içinde Rol, Mücevher, Setler, Füzyon: gerçek ikonlar, görsel hiyerarşi, kısa etiket, ortak bağlanmış menüler ve içerik düzeni. Çanta/Demirci mevcut geliştirmeleri korunur. Yeni mekanik yok.
2. Diğer önceliklerde kendi referansıyla ekranın içerik tasarımı ve gerçek işlevi birlikte geliştirilir; bütün ekranlara tek tip kart basılmaz.
3. Her sürüm için aynı örnek durum ve boyutta önce/sonra görüntü; görünür ikonlu düğme oranı, tekrar eden menü sayısı, ana/alt kaydırma, çakışma, hedef boyutu, gerçek işlev kontrolü ayrı raporlanır. Sayısal benzerlik sanatsal kabul değildir. Görsel kalite onayı olmadan tamamlandı denmez.
4. Fiziksel Android/FPS/kalıcı kayıt açık; 19 görüntü bütün oyun durumlarının denetimi değildir. Replica Diff bu temel turda çalıştırılmadı. Oyun kodu ve main değiştirilmedi.
