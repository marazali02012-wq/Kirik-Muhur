# Denetimler (V28 komutu madde 10, 11, 12, 13 — V29 durumuyla)

## 1. Bölge 3–7 eksik boss listesi (uygulanmadı; yalnız liste)
**Kaynaklar.**
- Oyun: `KM27_REG`, `KM27_FAM` (V29b).
- Sunucu: `km_boss_region`, `km_boss_catalog` (migration 0004).
- Plan: `qa/BOSS-E08-Icerik/PLAN.md` §3.

**Bugünkü durum.**
- 8 aile var (Sv20–150) ve hepsi bölge 1–2'de.
- Bölge 3–7 menüde "YAKINDA" görünüyor, düğmeleri kapalı. Sunucuda bu bölgelerin ücreti var, katalog satırı yok.
- Her aile B1/B2/B3 türevlerini aynı tanımdan üretir (`km27Def`). Bu yüzden eksik olan şey **aile** sayısıdır.

| Bölge | Sv | Mevcut aile | Gereken (E08 önerisi) | Önerilen seviye yuvaları | B2 malzeme havuzu | Görsel / model | Durum |
|---|---|---|---|---|---|---|---|
| 3 Kül Yaylası | 151–200 | 0 | 3 | Sv160, 180, 200 | Önerilmedi | Model yok; yön: kor çatlaklı kabuk ([V29c](../V29-Gorsel-Icerik/GORSEL_ICERIK.md)) | EKSİK |
| 4 Kristal Derin | 201–300 | 0 | 4 | Sv220, 245, 270, 300 | Önerilmedi | Model yok; yön: kristal, soğuk iç ışık ([V29c](../V29-Gorsel-Icerik/GORSEL_ICERIK.md)) | EKSİK |
| 5 Sis Kalesi | 301–400 | 0 | 4 | Sv320, 345, 370, 400 | Önerilmedi | Model yok; yön: sisli kiremit-zırh ([V29c](../V29-Gorsel-Icerik/GORSEL_ICERIK.md)) | EKSİK |
| 6 Son Mühür | 401–500 | 0 | 4 | Sv420, 445, 470, 500 | Önerilmedi | Model yok; yön: arena, mühür parçası ([V29c](../V29-Gorsel-Icerik/GORSEL_ICERIK.md)) | EKSİK |
| 7 Peri Diyarı | Peri 1–100 | 0 | 4 | Peri 10, 40, 70, 100 | Önerilmedi | Model yok; yön: su/lotus vurgu ([V29c](../V29-Gorsel-Icerik/GORSEL_ICERIK.md)) | EKSİK |

**Toplam: 19 aile eksik.**
- Ara seviye yuvaları (245, 270, 345…) bu denetimin önerisidir; E08 yalnız bant uçlarını verdi.
- Her aile için şunlar gerekir: ad, model, saldırı türü, yeniden doğma süresi, B2 havuzu.
  - Yeniden doğma: Sv50 = 10 dk ve Sv100 = 30 dk kesin kural; diğerleri TASLAK.

**Bağımlılıklar.**
- Adlar ve görsel yön: O19 ve O29.
- Bölge hikâye zinciri E08 §3: zincirin son görevi bölge bossunu tanıtır.
- Görsel üretimi referans oyundan bağımsız olmalı.

**Karar:** Liste hazır, uygulama kullanıcı onayından sonra yapılır.

## 2. 3A–3E aşama kabulü denetimi
Kaynak: `docs/KIRIK_MUHUR_PROJE_OMURGASI_KARAR_2026-11-19.md`.
- Hiçbir aşama kabul edilmedi.
- Otomatik kanıt aşama kabulü değildir. Kabul için fiziksel Android ve kullanıcı onayı gerekir.

| Aşama | Ölçüt (özet) | Elimizdeki otomatik kanıt | Eksik | Durum |
|---|---|---|---|---|
| 3A Çekirdek motor | Dokunmatik yürüyüş, hedef, savaş, NPC, kayıt, sınıflar, Android | 4 genişlikte gerçek oyun testleri (V26–V29b), dokunmatik bağlam | Fiziksel Android | **AÇIK** |
| 3B Harita/görev | NPC, bölge geçişi, tekrarsız zincir | V26 görev testleri; E08 planı | Sv36 sonrası zincir yok (E08, O29) | **KABUL YOK** |
| 3C Güçlenme/ekonomi | Seviye, XP, güç, forge, pet/binek dengesi | V29 tavansız XP simülasyonu (6 profil); V29b malzeme kullanımı test edildi | Ödül/malzeme ekonomi simülasyonu; O26 → O30; O34 | **KABUL YOK** |
| 3D Kalıcılık/regresyon | Eski kayıt, uzun oyun, çift ödül, kapat-aç | V29 eski kayıt ölçeklemesi (3.1–3.2); kurcalanmış kayıt testleri; sunucu tek-sefer RED | Cihazda kapat-aç, uzun oturum | **BEKLİYOR** |
| 3E Görsel/HUD/giriş | Özgün sahne, HUD, Android'de onay | 320–412 ekran görüntüsü denetimleri | Android onayı | **BEKLİYOR** |

**Kural ihlali denetimi.**
- Aşama 4 (zindan/boss) belgede "3A–3E sonrası" olarak duruyor.
- Boss işi kullanıcının 06.12.2026 boss komutuyla yalnız **test adayı** paketlerinde yapıldı (V27, V29b). Ana `index.html`'e alınmadı (O28, O30, O34 bekliyor).
- Sıralama ekranı oyuna eklenmedi (O33).

## 3. Uzak Supabase altyapısı gereksinimleri (açılmadı)
**Durum: ENGELLİ.** Bu oturumda Supabase hesabı ya da anahtarı yok. Ücretli hizmet açılmadı.

Açılırsa yapılacaklar:
1. **Proje.** Ücretsiz katmanda ayrı bir proje (`kirik-muhur-test`) açılır. Forge Studio ve Arena Forge projelerine **dokunulmaz**.
   - Ücretsiz kota doluysa proje açılmaz; yerel geliştirme sürer.
   - Kota sınırları açılış günü panelden okunmalı. Bu belgede sayı yazılmadı, doğrulanmadı.
2. **Anahtarlar.** `anon` anahtarı istemciye, `service_role` anahtarı yalnız sunucu ve test ortamı ayarına girer. Hiçbiri depoya, HTML'e, ZIP'e ya da günlüğe girmez.
3. **Migration sırası.** `20261206000001` … `000006` sırayla uygulanır. Geri alma `online/db/000N_down.sql` ters sırayla.
   - Yalnız staging; canlıda geri dönüş istemci bayrağıyla yapılır.
4. **Kabul (yerelde geçenlerin bulutta tekrarı).**
   - `npm test`'in uzak karşılığı: `test:e2e` (GoTrue + REST + RLS).
   - Supabase lint ve advisors temiz olmalı.
   - Sıralama ölçümü (`bench-rank.js`) bulutta yeniden alınmalı.
5. **Üretimde boş kalacaklar.**
   - `km_private.clock` (test saati).
   - `rank_season` kayıtları: yönetici açar.
6. **Büyüme riskleri.**
   - `km_private.progress_log` (0005) her XP değişiminde bir satır yazar. Saklama politikası gerekir; öneri: açılış sezonu kapandıktan sonra eski satırları özetle ve sil.
   - `km_private.rate` tablosu temizlenmiyor.
7. **Erişim.**
   - Sezon açma/kapama yalnız `service_role` ya da sahip tarafından yapılır.
   - İstemci rolüne `km_private` şemasında hiçbir yetki verilmez. N05 testi her migration'da bunu denetler.

## 4. Android
- **Fiziksel Android: BEKLİYOR.** Cihaz erişimi yok. Emülasyon ve masaüstü Chromium sonuçları fiziksel test sayılmaz.
- Cihaz bağlanınca sırayla denenecekler:
  1. V29b paketini aç; eski kayıtla açılışı dene (V29 ölçekleme).
  2. B2 zaferi; malzemenin çantaya girmesi; yükseltme.
  3. XP Zindanı 150 sn koşusu; ekranı kapatıp açma.
  4. 320/360 dp ekranlarda menü taşması.
  5. Uygulamayı öldürüp yeniden açma (3D).

## 5. Drive yedeği (V26, V27, V29, V29b)
**Durum: ENGELLİ.**
- Drive bağlayıcısı dosyayı içerik parametresi olarak alıyor. Tek çağrı yaklaşık 7,5 MB sınırında.
- 53 MB paket bu yolla 8 parça demektir. Her parçanın içeriği bu oturumun bağlamından geçmek zorunda; bu, oturum bağlamına sığmaz.
- Paketler GitHub dalında, 27 MB'lık parçalar hâlinde, SHA/CRC ile duruyor (`releases/P0-V29-XP-Siralama/`, `releases/P0-V29b-B2-Malzeme/`).

Çözüm seçenekleri (kullanıcı):
- **(a)** Paketleri GitHub dalından indirip Drive'a elle yüklemek.
- **(b)** Drive için dosya yolundan yükleme yapabilen bir araç bağlamak.
