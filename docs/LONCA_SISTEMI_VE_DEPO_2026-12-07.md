# Kırık Mühür — Lonca sistemi ve ortak depo
07.12.2026 | Tasarım şartnamesi / açık işler. Kullanıcının kesin isteği: lonca ve lonca deposu birlikte kurulacak. Kod uygulanmış değildir.

## Referanslar ve mevcut durum
- Kung Fu Saga ana referans: [ekran 089, 103, 127, 153](https://github.com/marazali02012-wq/Kirik-Muhur/blob/referans/kung-fu-saga/referanslar/kung-fu-saga/157_154_EKRAN_METIN_DENETIMI.md): lonca listesi, üye kapasitesi, başvuru/kurma, güç sıralaması, takvim ve lonca düellosu. Ekran 181 liderlik devri; iç depo tarifinin ayrıntısı doğrulanmadı.
- [MIR4 resmi lonca rehberi](https://forum.mir4global.com/post/46): üyelik/başvuru, personel/finans/diplomasi/savaş yetkileri, ortak kaynak deposu, bağış ve kişisel lonca parası, gelişim teknolojileri, haftalık işbirliği bossu, mağaza.
- [Black Desert Mobile resmi rehberi](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=4): lonca görevlerinden puan, EXP, ortak fon ve boss çağırma kaynağı. [Lonca savaşı](https://www.world.blackdesertm.com/Ocean/Wiki?wikiNo=61).
- [Kırık Mühür sistem matrisi](https://github.com/marazali02012-wq/Kirik-Muhur/blob/claude/new-session-5q0boy/qa/KFS-222-Denetim/SISTEM_MATRISI.csv): S60 lonca, S63 sohbet, S62 takım, S42 savaş sunucu bekliyor. Bunlar çalışır özellik olarak kabul edilmeyecek.

## L01–L05: temel lonca
- [ ] L01 Kurma: benzersiz ad, amblem, açıklama, kurucu, seviye ve altın maliyeti. İlk aday Sv50, 5.000 oyun altını; simülasyonla ayarlanacak. Gerçek sunucu kimliği ve atomik ücret.
- [ ] L02 Liste, arama, başvuru, açık/onaylı üyelik, davet, seviye/güç şartı. Bir karakter tek lonca. Kabulde son kapasite kontrolü.
- [ ] L03 Üyeler: lider, yardımcı, subay, üye; ayrı personel/finans/depo/savaş yetkileri. Liderlik devri, ayrılma, çıkarma, fesih ve aktif olmayan lider politikası. Yetki değişimleri kayıtlı.
- [ ] L04 Lonca seviyesi: ortak XP, üye kapasitesi, depo genişletme, görev/boss/araştırma açılışı. Taslak: başlangıç 20 üye, 40 depo yuvası; her lonca seviyesi +2 üye/+5 yuva; Sv10 tavanında 38 üye/85 yuva. Bunlar referans değeri değil; kapasite testi ve ekonomiyle ayarlanır.
- [ ] L05 Lonca ekranı: Genel / Üyeler / Depo / Bağış / Görev / Gelişim / Boss / Mağaza / Savaş / Kayıt. Kilitli işlevin gerçek sebebi gösterilir; sahte çevrim içi lonca yok.

## L06–L10: ortak lonca deposu (kuruluşla birlikte)
- [ ] L06 Kişisel çanta/depo ile ortak lonca deposu farklı envanterler. Lonca oluşturulunca aynı sunucu işlemi içinde boş ortak depo ve kasa yaratılır. Üyeler erişebilir; arayüzde ekipman, malzeme, bilet, özel eşya, işlem geçmişi sekmeleri.
- [ ] L07 Eşya yatırma: yalnız takas/bağışa uygun, kuşanılmamış eşyalar. Bağlı/görev eşyaları, hak ve kişisel VIP bakiyesi taşınmaz. Yatırılan eşya ortak mülke dönüşür; onay ekranı bunun geri alınamayacağını açıklar. Kimlik, kademe, kalite, yıldız, yığın ve statlar korunur. 3–5★ doğrudan ganimet yaratılmaz; önceden füzyonlanmış eşyanın depo uygunluğu ayrı kural.
- [ ] L08 Eşya çekme: üye isteği → yetkili onayı → atomik çantaya aktarım. Basit malzemeler için günlük kota ile otomatik çekim seçeneği ayrıca test; nadir taş/ekipman için yetkili onayı. Yeni üyelerde 24 saat bekleme ve çekim kotası taslak. Kendi isteğine tek başına onay vererek kota aşma yok. Dolu çanta, yetersiz depo, rol kaybı ve loncadan ayrılma durumunda işlem reddedilir, eşya kaybolmaz.
- [ ] L09 Ortak kasa: altın ve lonca geliştirme kaynağı. Kişisel katkı puanı ile ortak altın birbirine çevrilemez; kişisel altın olarak sınırsız çekim yok. Ortak kaynaklar seviye/teknoloji, boss çağırma, mağaza stoğu ve depo büyütmede harcanır. Lonca bossundan ortak malzeme gelirse doğrudan kasa/depo kaydı, kişisel ödül ayrı.
- [ ] L10 Denetim kaydı: yatıran, alan, onaylayan, eşya/adet, önce/sonra bakiye, tarih/sunucu saati, işlem ID. Üyeler kendi loncasına ait kayıtları görebilir. Lider devri, üye çıkışı veya fesihte eşya kopyalanmaz; fesihte geri dağıtım politikası netleşmeden dolu depo ile fesih engellenir.

## L11–L16: lonca ekonomisi ve etkinlikler
- [ ] L11 Günlük bağış: oyun altını, ruh tozu, uygun malzeme. Ortak lonca XP ve hazine; kişisel Lonca Katkı Puanı (yeni para birimi). Günlük kota ve dönüşüm tablosu; yatır-çek döngüsüyle puan üretilemez (çekim katkı vermez; bağış için tek tüketim makbuzu).
- [ ] L12 Lonca görevleri: av, zindan, boss, günlük/haftalık ortak hedef; kişisel katkı ve ortak XP. Yalnız sunucu doğrulanmış ilerleme, tek ödül. Saat 00:00 TSİ ve haftalık Pazartesi sıfırlama taslağı.
- [ ] L13 Araştırma: lonca seviyesi/kapasite, depo, saldırı, savunma, can gibi sınırlı bonuslar. Güç/XP bonusları PvP ve ekonomi dengesini bozmamalı. Sınırsız katlanma yok.
- [ ] L14 Lonca bossu: ortak görev puanından çağırma hakkı, lider/savaş yetkilisi çağırır; ayrı harita/oturum; tek aktif boss. Gelişim zindanına ek hak vermez. Kişisel katılım ödülü + ortak depo ganimeti. Normal lonca üyeleri için ödül eşitliği, katkı eşikleri ve haftalık hak simülasyona bağlı. Doğrudan yıldızlı ganimet yalnız 2★; Rün Taşı ve diğer nadir malzeme oranları ayrı.
- [ ] L15 Lonca mağazası: kişisel katkı puanıyla alım, ürün başına günlük/haftalık kota; geliştirme taşı, evrim özü, XP iksiri, bilet, seçmeli kutu adayları. Oyunda tüketicisi olmayan eşya satılmaz. Ortak hazine ile kişisel puan defteri ayrı.
- [ ] L16 Lonca savaşı: eşleştirme/güç bandı, kayıt/katılım, süre, sonuç, sezon sıralaması, kişisel ve ortak ödül; gerçek PvP ve sunucu doğrulaması sağlanmadan açılmaz. Sohbet, duyuru, takım, bildirim, moderasyon ve raporlama ile bağlantı. İleri diplomasi/ittifak ayrı açık iş.

## A0 bağımlılığı / veri ve test sözleşmesi
Sunucu tablosu adayları: guild, guild_member, guild_application, guild_role_permission, guild_storage_item, guild_storage_request, guild_ledger, guild_treasury, guild_contribution, guild_research, guild_quest, guild_boss_run, guild_reward_receipt. Adlar mevcut şema incelenmeden sabitlenmez. Gerçek uygulama yetkili server işlemi; istemci bakiye, rol, ödül yazamaz. RLS üyelik ve rol doğrulaması; transaction/row lock, benzersiz işlem kimliği ve idempotency. Her para/eşya hareketinde toplam adet korunur (kayıtlı bağış, tüketim, yeni ganimet haricinde).
Kabul: iki üye son eşyayı eşzamanlı çekerse yalnız biri başarılı; rol düşürme sonrası eski oturum yetkisiz; tekrar paket/çift tıklama tek işlem; dolu çanta/kayıt hatası rollback; üye olmadan depoya erişim yok; bağlı eşya reddi; yeni üye/alternatif hesap bağış-çekim istismarı; lider devrinde kasa korunur; boss ödülü tek; yeniden bağlanma/sunucu saati güvenliği; 320/360/393/412 ekran ve gerçek iki Android cihaz testi.
İlk teslim aşaması L01–L10 (lonca ve depo birlikte); ardından L11–L15 ekonomi/boss; L16 PvP. Mevcut oyun kodu, kişisel depo, kayıt anahtarı ve VIP kuralları korunur. Kesin kullanıcı kararları dışında sayılar TASLAK. Kaynak: [ana eksikler](KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md), [MMO karşılaştırması](MMO_CAPRAZ_REFERANS_SISTEMLERI_2026-12-07.md).
