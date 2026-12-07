# C05 — Pet, binek, kanat, evrim ve beceriler (İZOLE ADAY)

**Durum:** İZOLE TEST GEÇTİ · KABUL BEKLİYOR. Ana oyuna alınmadı, yayın hazır değil.

- **Taban:** C04 adayı. HTML SHA256 `532e129d…87ea`; depo HEAD `9731daf`. Dal: `claude/new-session-asfkbr`.
- **Dokunulmayanlar:**
  - ana `index.html`, main, ChatGPT'nin P0 dalı, `online/`;
  - kayıt anahtarı ve kayıt alanları. **C05 yeni kayıt alanı eklemez.**
  - yoldaş/kanat seviye, maliyet ve evrim kapısı kuralları (V30a).
- **Referans:** Kung Fu Saga yalnız sistem mantığı için kullanıldı. Beceri adları ve görünüm özgündür.
- **Oranlar:** Tüm beceri oranları **ADAY**.

## 1. Envanter (yamadan önce, kod okuması)

| Sistem | Mevcut (C04 tabanı) | Eksik |
|---|---|---|
| Ruh Tilkisi (pet) | Sv 1–100. Hasar `(4+2·Sv)·km30PetMul`, aralık 3,4→2,3 sn. Sv3/6/9 yetenekleri: sıçrama, can çalma, her 3. vuruş ×2. Evre/yıldız göstergesi var. | Sv9'dan sonra yetenek yok; evrimin savaşta karşılığı yok. |
| Ay Işığı Geyiği (binek) | Sv 1–100. Hız çarpanı Sv10'da durur (1,82). Kalıcı can `km30MHp`. Otomatik in/bin. | Sv10 sonrası hız gelişimi yok; yetenek yok. |
| Kanatlar (3 tür) | Sv 1–100, `km30WBonus` istatistiği, set (2 kanat ≥3), şekil (≥3). Mühür Darbesi: takılı kanat Sv5, boss ×1,05. | Evre yetenekleri yok. |
| Evrim | Her 10 seviyede öz kapısı (`km30Gate` = 3·L/10 öz). Evre = ⌊(L−1)/10⌋+1. | Kapının ne açtığı ve kaynağı ekranda yok. Ekranda "Pet evrimi … Geliştirilecek" yer tutucusu var. |
| Oyuncu becerileri | KM333: 4 beceri, en çok Sv10. | C05'te değiştirilmedi. |

## 2. Eklenenler (`km_c05_adapter.js`)

Her yoldaş türü Evre 2/4/6/8/10'da (yoldaş Sv 11/31/51/71/91) birer **evrim becerisi** açar. Evreye ulaşmak için mevcut öz kapısı (Sv10/30/50/70/90) zaten ödenmiş olmalıdır. Beceri ayrıca satın alınmaz.

| Evre | Ruh Tilkisi | Ay Işığı Geyiği | Takılı kanat |
|---|---|---|---|
| 2 | Kor Pençe: hasar +%5 | Ay Adımı: binekli hız +0,03 | Tüy Zırhı: kanat SAV +%10 |
| 4 | Çevik Ruh: aralık −0,1 sn | Gümüş Boynuz: binek canı +%10 | Gök Vuruşu: kanat SAL +%10 |
| 6 | Ruh Sıçraması: hasar +%8 | Rüzgâr Yelesi: hız +0,03 | Bulut Örtüsü: kanat CAN +%15 |
| 8 | Sezgi: aralık −0,1 sn | Ay Kalkanı: binek canı +%15 | Mühür Darbesi II: boss ×1,05 → ×1,08 |
| 10 | Dokuz Kuyruk: hasar +%10 | Dolunay: hız +0,04, can +%10 | Gök Mührü: kanat SAL/SAV/CAN +%10 |

Çarpanlar bileşiktir. Pet aralığının tabanı 2,0 sn.

**Motor bağlantıları** (yeniden yazma yok, ad üzerinden sarıcı):
- Pet: `km334PetDmg` ve `km334PetCd`, savaş döngüsü `tick()` içinde.
- Binek: `km334MountMul` ve `km334MountHp`, `baseStats` içinde.
- Kanat: `km3134Bonus`, `baseStats` içinde.

**Tek çapa düzenleme:**
- `deal()` içindeki Mühür Darbesi çarpanı `kmC05BossMul()` üzerinden okunur.
- Beceri yoksa değer aynen 1,05 kalır. Ters kontrol: yama geri alınınca taban birebir geri gelir.

**Evrim yolu paneli** (pet, binek ve kanat ekranları, "Oyuna dön"ün üstünde):
- 5 beceri; açık ya da kilitli, açılış Sv'si ile;
- gerçek etki satırı (sarılmış işlevlerden okunur);
- sonraki kapı: Sv, gereken öz, eldeki öz, gereken karakter Sv'si, açılacak beceri;
- özün gerçek kaynakları: C02 B2 boss ganimeti %35, C03 20 tur sandığı, C03 aylık giriş, C03 dükkân (1/gün, 5/hafta).

## 3. Testler (gerçek Chromium, Playwright, `test/c05_browser.js`)

| Koşu | Sonuç | Log |
|---|---|---|
| GREEN 320 / 360 / 393 / 412 | **12/12 × 4** | `kanit/log/c05-W.txt` |
| RED (aynı beklentiler, C04 tabanı, 360) | **1/12** (yalnız H99) | `kanit/log/RED-c04-taban-360.txt` |

Öne çıkan ölçümler (360; Sv460 kahraman fikstürü):
- **H03 gerçek `tick()`:** tilki vuruşu Sv10'da 2171, Sv91'de 5510. Değer `km334PetDmg` ile birebir. Sonraki aralık 2,1 sn.
- **H04 binek:** hız çarpanı 1,82 → 1,92 (Sv91). Binek canı 120 → 167. `baseStats` hızı = sınıf hızı × çarpan.
- **H05 kanat:** Sv91'de SAL 101 → 122, SAV 50 → 61, CAN 404 → 511. `baseStats` farkı birebir. Sv10'da değişiklik yok.
- **H06 gerçek `deal()`** (kritik kapalı): boss vuruşu Sv5 kanatla 1562 (×1,05), Sv71 kanatla 1692 (×1,08). Değerler `km215Damage` ile birebir.
- **H07:** Sv10 → 11, öz olmadan reddedilir. 3 Tilki Evrim Özü ile gerçek `km334PetUp` → yalnız "Kor Pençe" açılır, öz 0'a iner.
- **H09 RED TEAM:** metin, negatif, kesirli ya da boş `petLv` → Evre 1. `1e9` → en çok Evre 10. Pet kapalıysa beceri yok.
- **H10:** yeniden yüklemede beceriler kayıtlı seviyeden yeniden türetilir.

**Regresyon** (c05.html `fec62af4…`, 360):

| Paket | Sonuç |
|---|---|
| C01 tarayıcı | 22/22 |
| C01 savaş | 18/18 + S99 |
| C02 | 20/20 |
| C04 | 21/21 |
| V27 | 44/44 |
| V29b | 19/19 |
| V30 yoldaş/kanat (`yoldas_test.js`) | 10/10 (C04 tabanında da 10/10) |
| C03 | 6 paralel tarayıcı altında **24/25** (E11). Tek başına tekrarda **25/25**. |

C03 E11, C04 RAPOR §4'teki kayıt dayanıklılığı yarışıdır (`ls:0`, `idb:true`); C05 ile ilgisi yoktur.

## 4. Görsel denetim (`kanit/ekran/`, 4 genişlik × 3 ekran)

**Ekranlar:** `c05-pet`, `c05-binek`, `c05-kanat`.

**Otomatik denetim:** kartlar ≥44 px; yatay taşma yok.

**Elle bakılıp düzeltilen:** İlk yerleşimde panel "Oyuna dön" düğmesinin altına düşüyordu. Düğmenin üstüne alındı.

**Açık:** Eski "Pet evrimi ve ekipmanı · Geliştirilecek" yer tutucusu ana ekranda duruyor. Ana ekran metnine dokunulmadı.

## 5. Denge tablosu (`sim/sim_c05.py` → `sim/sonuc_c05.md`)

- **Formüller:** oyun kodundan birebir.
- **Karakter Sv:** yoldaş seviyesinin en düşük açılış değeri (5·L).

| Yoldaş Sv | Pet DPS katı | Kanat SAL eki / seviye SAL temeli | Binekli hız | Boss katı |
|---|---|---|---|---|
| 11 | ×1,05 | %0 | 1,85 (taban 1,82) | ×1,05 |
| 31 | ×1,10 | %0,9 | 1,85 | ×1,05 |
| 51 | ×1,19 | %0,8 | 1,88 | ×1,05 |
| 71 | ×1,24 | %0,8 | 1,88 | ×1,08 |
| 91 | ×1,37 | %1,5 | 1,92 | ×1,08 |

**Yorum:**
- En büyük tek seviyelik pet DPS sıçraması %10'dur (evre geçişinde).
- Kanat ekleri karakterin seviye temeline göre %2'nin altındadır.
- **Ekonomi etkisi yok:** yeni maliyet, kaynak ya da kayıt alanı eklenmedi.
- **Ücretsiz/VIP farkı yok:** beceriler herkes için aynı evrim kapısına bağlı. Öz arzındaki fark C02/C03 raporlarındadır.

## 6. Açık parametreler (ADAY)

| Kod | Konu |
|---|---|
| O-C05-P1 | Beceri oranları ve evre eşikleri (2/4/6/8/10). |
| O-C05-P2 | Pet aralık tabanı 2,0 sn. |
| O-C05-P3 | Mühür Darbesi II %8. Takılı kanat şartı mevcut kural gibi. |
| O-C05-P4 | Pet ekipmanı, aktif yoldaş becerisi, beceri kitabı. Şartnamede 13.3'e bağlı; bu adayda yok. |
| O-C05-P5 | Özgün detaylı yoldaş/kanat modelleri ve animasyonları yok (mevcut önizlemeler korunur). |

## 7. Dosyalar ve doğrulama

| Dosya | SHA256 (ilk 16) |
|---|---|
| `patch_c05.py` | 59e851b8cc927ed0 |
| `km_c05_adapter.js` | cd57b1bb9b9efed3 |
| `test/c05_browser.js` | 19490d1b3931b180 |
| `sim/sim_c05.py` | 81a00c7d5990bdcc |

**Aday:**
- **HTML:** `c05.html`, SHA256 `fec62af4b594f497897399ab843e0b28b109b0b63262a0a3fde094b879e7fc19`, CRC32 `c72ed8ad`, 71.177.616 bayt.
- **ZIP:** `Kirik_Muhur_C05_V30a_Yoldas_ADAY.zip`, tek `index.html`, SHA256 `6b84aad1822b3077fc2f4ee78ff53a3f5e1de9d53da972623b5ee2740abfc5c3`, CRC32 `f749ea7e`, 53.279.505 bayt.

**Yeniden üretim:**
- Komut: `qa/C05-Pet-Binek-Kanat-Evrim/build_candidate.sh ÇIKTI`.
- Zincir V30a → C01 → C05; temiz klasörde 13/13 `sha256sum -c` OK.

**Yapılmayanlar (yapılmış gösterilmez):**
- Fiziksel Android: **BEKLİYOR**.
- Sunucu testi yok.
- Drive yedeği yok.
