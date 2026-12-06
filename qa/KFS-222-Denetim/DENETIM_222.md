# Kırık Mühür — 222 referans ekranına göre derin sistem denetimi

Tarih: 06.12.2026 · Denetlenen yapı: V29d test adayı (sha `3bdb8a39…752f1e`, 71 067 125 bayt). Ana `index.html`, kayıt anahtarı `kirikMuhurQuestFlowV324Test` ve canlı sürüm **değiştirilmedi**. 3A–3E aşama kilidi korunmuştur. Bu turda oyuna yama yapılmadı.

Sistem bazında tam liste ve her boşluğun alanları — referans ekran, kod konumu, çözüm ve kabul testi — üretilmiş [DENETIM_222_TABLOLAR.md](DENETIM_222_TABLOLAR.md) dosyasındadır. Aynı içerik [SISTEM_MATRISI.csv](SISTEM_MATRISI.csv) ve ekran bazında [KATALOG_222.csv](KATALOG_222.csv) dosyalarında da var.

> **Birleştirme (06.12.2026):** V29b derin denetim paketi bu denetimle birleştirildi. Ayrıntılar, doldurulmuş veri şablonları ve düzeltmeler: [V29b-Birlesik/BIRLESIK_RAPOR.md](V29b-Birlesik/BIRLESIK_RAPOR.md).

## 1. Kaynaklar ve sınır

`referans/kung-fu-saga` dalındaki `referanslar/kung-fu-saga/` klasörü okundu:

| Belge | Kullanım |
|---|---|
| README.md, EKRAN_INCELEMESI.md | 1–47 görsel ve ilk inceleme |
| 150_EKRAN_TAM_INCELEME_VE_UYGULAMA.md, 151_154_EK_REFERANSLAR.md | 1–154 ekranın sistem tanımları |
| 155_ileri_seviye_web_referanslari.md | 155–222 web kaynaklı ileri sistemler |
| 156_YAZILI_EKRAN_OKUMA.md | Yazılı ekran okumaları |
| 157_154_EKRAN_METIN_DENETIMI.md | 001–154 satır satır özet (katalogda ayrıştırıldı) |
| 158_68_YENI_EKRAN_METIN_DENETIMI.md | 155–222 satır satır özet (katalogda ayrıştırıldı) |

`referans/kung-fu-saga-01` … `-10` dallarının her biri GitHub API ile tek tek açıldı. Her dalda yalnız `PARCA.md` var; ZIP ya da görsel yok.

Drive'da `KFS_Referans_01–10.zip` ve `kunfu referans.zip` bulunamadı.

> **Görsel sınırı:** 222 ekranın 47'sinin görüntüsü elimizde. Kalan 175 ekran, yukarıdaki yazılı kayıtlardan denetlendi. Görselle doğrulanamayan düzen ayrıntıları "yazılı kayıttan" sayılır, görsel kanıt sayılmaz. Görseller yüklenirse GÖRSEL-DENETİM bölümü genişletilir.

Önceki derin denetimler bu rapora birleştirildi:
- `docs/KFS_155_222_EKSIK_SISTEMLER_3_211.md` (KFS-E01..E37)
- `docs/KFS_EK_SISTEM_DENETIMI_2026-12-01.md` (EK01–06)
- `docs/KFS_MALZEME_KAYNAK_KULLANIM_YOLU.md` (Y01–Y11)
- `docs/KOMUT_TUM_SISTEMLER_ONLINE_06122026/` (matris)

## 2. Yöntem (FACT CHECK iki yönlü)

Ölçüm araçları `araclar/` klasöründe. Hepsi yeniden çalıştırılabilir; HTML ve kanıt yolları parametre olarak verilir.

1. **Tek kaynak:** `sistemler.py` 67 sistemi tanımlar (S01–S67). Her sistemin referans ekranları, önceki denetim numarası, durumu, kod kanıtı, eksiği, çözümü, kabul testi ve aşaması burada durur. 222 ekranın her biri en az bir sisteme bağlıdır. `denetle.py` bağlanmamış ekran kalırsa hata verir.
2. **Kodda var kanıtı:** Her sistemin `var` işaretleri V29d kodunda aranır (base64 hariç). Bulunmazsa "TAM/KISMİ" iddiası düşer.
3. **Kodda yok kanıtı:** YOK denen sistemlerin `yok` işaretleri aranır. Örnekler: `İksir`, `Festival`, `Sınırlı Etkinlik`. Kodda bulunursa "YOK" iddiası düşer.
4. **Oyun içi durum:** Playwright gerçek tohum kayıtla (Sv1, 16/46 görev) oyunu açar. `girisler.js` merkezdeki bütün girişlerin durumunu okur (`km3124Entries` + `km3126Status`). Beklenen önek tutmazsa hata verilir.
5. **Ters denetim (RED TEAM):** Oyunda "Mekanik hazırlanıyor" ya da "Sunucu gerekli" görünen her giriş bir sisteme kayıtlı olmalıdır; kayıtsız giriş hata sayılır.
6. **Oyuncuya görünen etiket:** `etiket_ara.js` her kategori × sekme görünümünü açar ve görünen metni arar. Sonuç: `kanit/oyuncuya_gorunen_hazirlaniyor.txt`.

**Son çalıştırma:** 178 kontrol, **0 hata**. Sonuç dosyası: `denetim_sonucu.json`.

## 3. Sonuç özeti

| Durum | Sistem | Ekran (en kötü durum) |
|---|---|---|
| TAM — oynanabilir ve kabul edilebilir | 12 | 34 |
| KISMİ — var ama yüzeysel ya da ileri aşaması eksik | 31 | 107 |
| EKSİK — giriş var, mekanik yok | 2 | 8 |
| YOK — hiç yapılmamış | 13 | 36 |
| SUNUCU — sunucu olmadan yapılamaz (A0/A6) | 8 | 32 |
| KAPSAM DIŞI — ücretli ve VIP satışı (T06) | 1 | 5 |

Bayraklar:
- **İLERİ (13):** İleri seviyede yetersiz. Örnekler: pet, binek ve kanat 10. seviyede biter; beceriler 10'da biter; yetenek 45'te biter; kader taşında 3 yuva var; ileri evrim yok.
- **EKONOMİ (3):** S22 demirci, S43 günlük, S47 seviye ödülü.

**TAM olanlar:**
- Hikâye kartı ve bölge sineması, dış HUD, NPC ve otomatik devam.
- Çanta, depo ve eritme.
- Pasif kitaplar, disiplin hedefleri.
- Demirci (mekanik tam, ekonomisi hatalı).
- Mühür Kulesi (500 kat).
- Kişisel boss ve bilet, ödül merkezi.
- Çevrim dışı eğitim (20 saat tavan), uçan ayakkabı.

**Oyuncuya görünen yer tutucular** (oyun içi ölçüm): Solo Arena, Hikâye zindanları, Katmanlı uçurum, Kesintisiz mücadele, Enstrüman, Gizli silah, Savaş ruhları, Dönüşüm, Unvanlar. Bunların hepsi bir sisteme kayıtlıdır: S41, S35, S37, S28, S33, S13.

### Bulgu H01 — iç durum etiketi tutarsız (oyuncuya görünmüyor)

Merkezin iç durum işlevi `km3126Status`, yetenek ağacını (`talent`) ve kostümleri (`costumes`) "Mekanik hazırlanıyor" sayıyor.

- **Kök neden:** `km196Rule` içinde bu iki giriş için kural yok, bu yüzden temel kurala düşülüyor.
- **Oyuncu etkisi yok:** İki ekran da çalışıyor. Beceri sekmesinde "✦ Yetenek ağacı · N puan ›" düğmesi açılıyor. Kostüm ekranı büyüme sekmesinde açılıyor. Etiket hiçbir görünümde görünmüyor (`etiket_ara.js` ile ölçüldü).
- **Karar:** İki satırlık düzeltme denendi. Test, düzeltmenin yalnız iç etiketi değiştirdiğini ve oyuncu ekranını değiştirmediğini gösterdi. Bu yüzden ayrı sürüm çıkarılmadı. Düzeltme, bir sonraki onaylı yamaya eklenmek üzere burada kayıtlıdır:
  ```
  if(id==='talent')return known(!!w.classId,'Karakter',()=>km3135UI('tal'),'Yetenek ağacı · '+km3135Free()+' puan');
  if(id==='costumes')return known(!!w.classId,'Karakter',()=>km3134UI('costume'),'Kostüm koleksiyonu · yalnız görünüm');
  ```
- **Kabul testi:** `km3126Status` iki giriş için "Oynanabilir" döner. Diğer 39 girişin durumu değişmez.

## 4. Önceki denetimlerin güncel durumu

| Önceki madde | Güncel karşılık |
|---|---|
| KFS-E01 (yuva düzeni, bacak) | **Kapandı.** `KM332_SLOT_ORDER` artık 10 yuva (`legs` dahil). Ekonomi hesabı 10 yuvayla yapıldı. |
| KFS-E02..E36 | Her biri bir sistemin `onceki_denetim` alanında. Bkz. SISTEM_MATRISI.csv. |
| KFS-E37 (her panel ayrı görsel düzen) | Kısmen. V29c/V29d parşömen arayüzü (O35). Panel başına görsel karşılaştırma 47 görselle sınırlı (§9). |
| EK01 | S58 (YOK) |
| EK02 | S14 |
| EK03 (mevsim/iklim) | 222 ekranda karşılığı yok. G03'te kalır. |
| EK04 | S47 |
| EK05 | S39 |
| EK06 | S01 |
| Y01 | S22–S24: malzeme → demirci/mücevher. Var; ekonomi bulgusu §5. |
| Y02 | S36, S40: yeşim → bilet → XP zindanı; kişisel boss bileti. Var (KM1103 10 parça → 1 bilet). |
| Y03 | S53 (YOK), S54 (TAM): EXP iksiri yok, çevrim dışı var. |
| Y04 | S14, S15: pet/binek malzemesi var. Evrim yok. `pet_evo`/`mount_evo` yalnız 1–10 seviye yükseltmesinde toz yerine harcanır; 10. seviyede kullanım yeri biter. |
| Y05 | S16, S25, S39: B2 kanat malzemesi ve set taşı kısmen var. |
| Y06 | S41, S42, S31: arena, onur ve iç zırh yok ya da sunucu gerekli. |
| Y07 | S32: canavar ekipmanı YOK. |
| Y08 | S11, S26: Wuxun kısmen var; ikili/üçlü kader füzyonu yok. |
| Y09 | S57: hazine avı. KARAR gerekli (şans ve yasal şartlar). |
| Y10 | S61, S60, S65: sosyal, lonca ve ad değiştirme. Sunucu ya da KARAR gerekli. |
| Y11 | S50–S52: mağaza, ayrı defterler ve sandıklar. YOK ya da KISMİ. |

## 5. 500+100 seviyelik ekonomi (ölçülmüş, referanstan kopyalanmamış)

`ekonomi_500.py` önce kod içindeki formül dizgilerinin aynen var olduğunu doğrular. Formül değişmişse hesap başlamaz. Sonuç: `kanit/ekonomi_500.json`.

- **XP:** 1→500 toplam 36 699 366. Peri 1→100 toplam 9 310 950.
- **Demirci gideri:** `km335Cost` = altın 20·(l+1)·kademe, toz 1+l. Tavan min(100, 5·kademe). 24 kademe Sv500'e kadar.
- **Sabit günlük gelir:** Görev 150 + günlük ödül 250, üstüne seviye bağımlı av/zindan. Sv1'de 400, Sv500'de 9 180 altın.

| Sv | Kademeli yol (10 yuva) altın | Günlük sabit altın | Yalnız sabit gelirle gün |
|---|---|---|---|
| 50 | 405 000 | 1 980 | 204 |
| 100 | 940 000 | 2 780 | 338 |
| 200 | 3 086 000 | 4 380 | 705 |
| 300 | 7 200 000 | 5 980 | 1 204 |
| 400 | 13 922 000 | 7 580 | 1 837 |
| 500 | 13 922 000 | 9 180 | 1 517 |

### Bulgular

> **V30 DÜZELTMESİ (06.12.2026):** Bu bölüm av altınını saymıyordu.
> - E04 ölçümü: ≈8,1 altın/öldürme, 25–50 öldürme/dk.
> - Simülasyonda altın kaynağı: av %42–47, sabit %39–44, boss %9–19.
> - Bu yüzden "açığı yalnız B1 kapatıyor" ve "Sv300 kademeli yol ≈1204 gün" iddiaları **yanlış**. Altın açığı yok.
> - Gerçek dengesizlik: ruh tozu fazlası (730. günde ≈970 bin, tüketimsiz).
> - O36 buna göre yeniden yazıldı. Ayrıntı: [EKONOMI_V30.md](V30-Ekonomi/EKONOMI_V30.md) §6.

1. **Demirci gideri ile sabit gelir oranı yükseldikçe bozuluyor.**
   - Sv50'de ~204 gün kabul edilebilir.
   - Sv300'de ~3,3 yıl, Sv400'de ~5 yıl.
   - Açığı yalnız B1 öldürme altını (Sv altını/öldürme, tavansız) kapatıyor. Sv500'de 48 480 öldürme gerekiyor.
   - Sonuç: uzun vadede ekonomi tek bir oyun süresi kaynağına bağlı. **EKONOMİ bayrağı S22.**
2. **Sabit tavanlar 500 seviyeye yetmiyor.**
   - Pet, binek ve kanat 10 seviye. Tam pet ya da binek toplam yalnız 1 800 altın.
   - Beceri 10 seviye (4 beceri toplam 5 400 altın).
   - Yetenek 45 puan, kader taşı 3 yuva.
   - Seviye ödülleri yalnız Sv5/10/15'te.
   - Sonuç: Sv15 sonrası yeni hedef yok. **İLERİ bayrakları.**
3. **Günlük görev ödülleri sabit** (30–100 altın) ve seviyeyle ölçeklenmiyor. **S43.**
4. **Demir Mahzen kademesi Sv100'de sabitleniyor** (`KM3167_GEAR`). Sv100–500 arası yeni ekipman kaynağı yok.
5. **B2 evrim özleri (`pet_evo`, `mount_evo`) yalnız pet/binek 1–10 seviye yükseltmesinde ruh tozunun yerine geçer** (`km334CanUp`). Pet/binek Sv10'a ulaşınca bu malzemeler birikir ve değeri sıfırlanır. *(Düzeltme: bu raporun ilk sürümü "tüketicisi yok" diyordu; V29b paketiyle birleştirmede kodda tüketici bulundu, iddia düzeltildi.)*

6. **Ekipman kaynağı R10'da kesiliyor.** Boss aileleri en çok Sv150'ye (R10) kadar çıkıyor; 4★/5★ hiçbir bossdan düşmüyor (24 × 10 000 örnek). R11–R24 için tek kaynak kule günlük 1 parça. Belirli yuva Kadim 1★, B3'te P90 591 gün. Ayrıntı ve ALT3 ganimet modelleri: V29b-Birlesik/BIRLESIK_RAPOR.md, karar O39.

### Önerilen çözüm (uygulanmadı, KARAR)

- Demirci altın formülü kademe ile doğrusal yerine azalan çarpanla: 20·(l+1)·kademe^0,8.
- Günlük ve seviye ödülleri Sv bandıyla ölçeklensin.
- Seviye ödülleri her 25 seviyede, 500'e kadar.
- Pet, binek ve kanat için evrim kademeleri; Demir Mahzen kademesi Sv500'e uzasın.

Hedef: Sv300 kademeli yol en çok ~365 gün, düzenli oyuncu profiliyle. **Kabul testi:** `ekonomi_500.py` yeni formülle Sv300 ≤ 365 gün ve Sv500 ≤ 600 gün verir. B1 öldürme payı toplam gelirin %50'sini geçmez.

## 6. X10 — en kritik 10 boşluk

| # | Sistem | Neden kritik | Aşama |
|---|---|---|---|
| 1 | S22/S43/S47 ekonomi | 300+ seviyede ilerleme durur | A1–A2 |
| 2 | S50–S52 mağaza, defter, sandık | Y11; kaynakların harcanacağı yer yok | A2 |
| 3 | S53 EXP iksiri / dünya seviyesi | Geride kalan oyuncu için yakalama yok | A1 |
| 4 | S35 hikâye zindanı | Merkezde görünen yer tutucu | A4 |
| 5 | S37 kaynak zindanı zorlukları | Zorluk yalnız XP çarpanı ve bir kerelik ilk zafer ödülü veriyor (`KM3132_DIFF`) | A4 |
| 6 | S14–S16 pet, binek, kanat evrimi | 10. seviye sonrası hedef yok; evrim özleri Sv10'dan sonra değersiz | A3 |
| 7 | S26 kader taşı füzyonu | 3 yuvadan sonra ilerleme yok | A5 |
| 8 | S48 başarılar | Uzun vadeli hedef yok | A5 |
| 9 | S41 arena | Görünen yer tutucu; sunucu doğrulamalı olmalı | A6 |
| 10 | S56 kaynak kurtarma | Kaçırılan gün kalıcı kayıp | A1 |

## 7. RED TEAM

- **Ekonomi istismarı:** B1 öldürme altını tavansız ve oyuncu bildirimine açık.
  - Sunucu savaş doğrulaması (migration 0004/0005) yalnız sunucu modunda geçerli.
  - Kabul: sunucu modunda öldürme sayısı istemciden alınmaz. RPC testi `online/` altında; yerel modda sıralamaya yazılmaz.
- **Yer tutucu güveni:** "Mekanik hazırlanıyor" girişleri ödül vermemeli. Denetim, bu girişlerin `mode` taşımadığını oyun içinde doğruladı.
- **Sahte YOK:** "YOK" iddiaları kodda arama ile kanıtlandı (13 sistem). Arama dizgisi farklı bir adla yazılmış bir sistemi kaçırabilir. Bu risk, oyun içi etiket taramasıyla ikinci kez kapatıldı.
- **Kopyalama riski:** Referans ad, metin ve görsel oyuna girmedi. Bu turda oyuna hiç kod girmedi.

## 8. KÖK NEDEN

1. **Merkez kayıt tablosu ile kural tablosu ayrı** (`KM3124_GROUPS` ve `km196Rule`). Yeni sistem eklenince kural eklemek unutuluyor (H01). Çözüm: tek tablo, ya da her giriş için kural zorunlu kılan test (`denetle.py` ters denetimi).
2. **Tavanlar ilk 15–100 seviye düşünülerek konmuş.** 500+100 hedefi sonradan geldi. Bütün `*_MAX` sabitleri Sv500'e göre yeniden ölçülmeli.
3. **Malzeme tüketicisi kaynaktan daha kısa ömürlü** (evrim özleri B2'den süresiz düşer, tüketici pet/binek Sv10'da biter). Çözüm: her malzeme için tüketicinin seviye aralığını kaynağın aralığıyla karşılaştıran test (`V29b-Birlesik/source_sink.csv`).

## 9. ALT3 — üç seçenek

| Seçenek | İçerik | Artı | Eksi |
|---|---|---|---|
| ALT1 | Önce ekonomi (S22/S43/S47) + mağaza/defter (S50–S51) | Var olan sistemleri uzun ömürlü yapar | Yeni içerik gelmez |
| ALT2 | Önce görünen yer tutucular (S35, S37, S41) | Oyuncu boşluk görmez | Ekonomi bozukken ödül eklemek açığı büyütür |
| **ALT3 (önerilen)** | A1 ekonomi + A2 mağaza, ardından A3 evrimler, sonra yer tutucular | Kaynak → tüketici zinciri önce kurulur; her yeni sistemin ödülü ölçülmüş ekonomiye bağlanır | Görünen yer tutucular daha uzun kalır |

## 10. Aşama sırası (3A–3E kilidi korunur)

- **A0:** Sunucu istemci bağlantısı (S01, S02).
- **A1:** Günlük, giriş, seviye ödülleri, EXP iksiri, kurtarma (S43–S47, S53, S56).
- **A2:** Demirci ekonomisi, mücevher, füzyon, mağaza, defter, sandık (S09, S10, S22–S24, S50–S52).
- **A3:** Pet, binek, kanat ve dekor (S12, S14–S16).
- **A4:** Zindanlar, boss ve harita (S06, S35–S37, S39, S67).
- **A5:** İleri ekipman katmanları, unvan, başarı, Peri (S11, S13, S17–S19, S25–S34, S48, S58).
- **A6:** Sunuculu sistemler (S38, S41, S42, S59–S63, S65).
- **A7:** Ayarlar (S64).
- **KARAR gerekli:** S57 (hazine avı ve şans), S61 (ilişki/evlilik kapsamı), demirci formülü. Bkz. `docs/ONAY_BEKLEYENLER.md` O36–O38.

Her aşama ancak önceki aşamanın kabul testleri geçtikten sonra açılır. 3A–3E kabulü bu denetimle değiştirilmedi.

## 11. TEST

| Test | Sonuç |
|---|---|
| `denetle.py` (178 kontrol: işaret var/yok, oyun içi durum, ters kayıt, 222 ekran bağlantısı) | **Geçti** (0 hata) |
| `ekonomi_500.py` formül dizgisi doğrulaması | **Geçti** |
| `girisler.js` oyun içi giriş envanteri (V29d) | Ölçüldü: `kanit/girisler.json` |
| `etiket_ara.js` oyuncuya görünen yer tutucular | Ölçüldü: 9 giriş |
| Fiziksel Android | **BEKLİYOR** (cihaz yok) |

## 12. GÖRSEL-DENETİM

- **47 görselli ekran:** Karşılık gelen sistemler yukarıda. V29c/V29d parşömen arayüzü O35'te onay bekliyor.
- **175 yazılı ekran:** Düzen karşılaştırması yapılamadı. Yalnız sistem ve akış denetlendi. Bu ekranlar için yapılan her düzen yorumu yazılı kayda dayanır, görsel doğrulanmış sayılmaz.
- Referans görselleri oyuna girmedi. Piksel karşılaştırma referansa karşı yapılmadı (CLAUDE.md kuralı).

## 13. Yeniden çalıştırma

```
python3 -I araclar/denetle.py <v29d.html> kanit/girisler.json <ref_belgeleri_klasoru> .
python3 -I araclar/ekonomi_500.py <v29d.html> kanit/ekonomi_500.json
python3 -I araclar/raporla.py .
node araclar/girisler.js <html> <seed.json> > kanit/girisler.json
node araclar/etiket_ara.js <html> <seed.json> "Mekanik hazırlanıyor"
```
