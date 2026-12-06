# V29b derin sistem denetimi paketi + 222 referans denetimi — birleşik kayıt

**Paket:** `Kirik_Muhur_Derin_Sistem_Denetimi_V29b.zip` (kullanıcı yüklemesi, 41 dosya). `SHA256SUMS.txt` 41/41 doğru. Paket olduğu gibi `paket/` klasöründe; eski `04_TAKIP.csv` silinmedi ve değiştirilmedi.

**Paketin baktığı HEAD:** `6a2e19a`. Sonrasında dört commit var: V29c, V29d, görsel arama ve 222 denetimi (`0aebca8`). Bu birleştirme V29d test adayının (sha `3bdb8a39…`) çalışan kodu üzerinde yapıldı.

Ana `index.html`, kayıt anahtarı, main ve canlı sürüm değiştirilmedi. Oyuna yama yapılmadı.

## 1. Paketin istediği "gerçek veri" adımı — yapıldı

`araclar/tablolar.js` oyunu gerçek tohum kayıtla açar ve oyunun kendi sabitlerini dışa aktarır (`kanit/tablolar_v29d.json`, sayfa hatası 0). `araclar/sablon_doldur.py` paketin boş şablonlarını bu veriyle doldurur. Kanıtsız yüzde yazılmadı; her satırın kanıt sütunu kod sabitini ya da ölçümü gösterir.

| Şablon | Satır | İçerik |
|---|---|---|
| items.csv | 240 | 24 kademe × 10 yuva. Sv şartı, güçlendirme tavanı, temel stat formülü, kaynak |
| boss.csv | 531 | 500 kule katı, B1/B2/B3 × 8 aile, mahzenler, XP içerikleri, elit/dünya. Ücret, hak, yeniden doğma, çarpanlar |
| loot.csv | 55 | Koddaki olasılıklar (KOD) + 24 boss × 10 000 örnekle oyunun kendi `km27Loot` işlevinin ölçümü (ÖLÇÜLDÜ) |
| recipes.csv | 12 | Yıldız füzyonu, nadirlik füzyonu, güçlendirme, Sınav Mührü, pet/binek |
| source_sink.csv | 35 | Altın ve 5 malzemenin bütün kaynak ve tüketicileri, seviye aralığıyla |
| sim_results.csv | 72 | Hedefli ekipman bekleme P50/P90 (analitik, bağımsız sabit p). **TASLAK, gerçek oynanış değil** |
| unknowns.csv | 10 | Kanıtı olmayan ya da bu turda ölçülmeyen sorular |
| 04_TAKIP_GUNCEL.csv | 26 | Paketin takip satırları. Eski sütunlar korundu; 222 eşlemesi, sınıflama (BUG/EKSİK/DENGE/…), V29d kanıtı ve son durum eklendi |
| ESLEME.csv | 67 | 222 denetiminin her sistemi → paket satırları. Bağlanmayan sistem 0 (`birlestir.py` aksi hâlde hata verir) |

## 2. FACT CHECK — paketin "DENETLE" dediği iddialar

`birlesik_dogrula.py` sonucu: **16/16 doğrulandı**.

| İddia (paket) | V29d gerçeği | Sonuç |
|---|---|---|
| O23 yıldız renkleri şartnameye aykırı olabilir | Görünen renkler `KM_GEAR_STAR_NAMES`: Beyaz/Turuncu/Kırmızı/Yeşil/Çok renkli; `kmGearStar` bunları kullanıyor. `KM3164_STARS` içinde eski Altın/Kızıl/Pembe/Prizmatik alanları duruyor ama hiçbir yerde okunmuyor | **O23 kapandı.** Ölü alan temizliği küçük iş (nit) |
| "Açık kapasite 30" kuralı | Kullanıcı 30'u az buldu (ANA_DUZEN 1058). Uygulanan: 42 açık, çanta 42+7×6=84, depo 42+5×6=72 | 30 kuralı **eski**, uygulanmıyor |
| 10 yuva | `KM332_SLOT_ORDER` 10 yuva (`legs` dahil) | Doğru |
| O27 Sınav Mührü Sv×40 fiyatı | V29d: 10 kırık + **200 sabit altın** (üretim ekranı). Sv×40 formülü kodda yok | Bu adayda **geçerli değil**. Ana index için ayrıca doğrulanmalı |
| V29b B2 %35 iki zar | Ölçüm: 0,345–0,358 (24 000 B2 örneği) | Doğru |
| Forge/füzyon oranları doğrulanmalı | Füzyon **%100 deterministik**; başarısızlık ve koruma yok. Girdi: aynı yuva, kademe ve yıldız, güçlendirilmemiş eşya | Doğrulandı. Başarısızlık eklenip eklenmeyeceği kullanıcı kararı |
| Yatırım aktarımı (paket S05) | Güçlendirme eşyada değil **yuvada** (`state.slotEn`). Eşya değişince yatırım yerinde kalır | Ayrı aktarım gerekmiyor |
| Zorluk yalnız XP mi | XP ×1/1,25/1,5/1,8 + **yalnız ilk zafer** 400/1500/4000 altın | 222 raporundaki ifade buna göre düzeltildi |

### Kendi önceki iddiamın düzeltmesi

222 raporunun ilk sürümü "`mount_evo` düşüyor ama tüketicisi yok" diyordu. **Yanlıştı.** `km334CanUp`/`km334PetUp`, pet ve binek seviye yükseltmesinde ruh tozu yerine 1 adet evrim özü harcıyor.

Doğrusu şu: tüketici pet ya da binek Sv10'a ulaşınca biter, ama kaynak (B2) süresiz düşmeye devam eder. `DENETIM_222.md` ve `sistemler.py` düzeltildi.

## 3. Yeni bulgular (ölçülmüş)

1. **4★ ve 5★ ekipman hiçbir bossdan düşmez.**
   - Boss aileleri en çok Sv150'ye, yani en çok R10'a kadar çıkıyor. 4★ için en az R12, 5★ için en az R20 gerekiyor.
   - 24 boss × 10 000 örnek ölçümünde 4★/5★ sayısı 0.
   - R11–R24 ekipmanın boss dışı tek doğrudan kaynağı kule günlük ödülü: günde 1 parça, kademe = min(Sv, en yüksek kat Sv), yuva gün sırasıyla döner.
   - Sonuç: Sv151–500 arası ekipman ilerlemesi günde 1 parçaya bağlı. 10 yuvayı yeni kademeye taşımak en az 10 gün sürer.
2. **Hedefli ekipman beklemesi uzun.** Analitik, bağımsız sabit p varsayımıyla:
   - B3 (günde 2 giriş), belirli yuva Kadim 1★: P50 175 gün, P90 580 gün.
   - B3, belirli yuva Kadim 3★: P50 801 gün, P90 2 659 gün.
   - B1, belirli yuva Kadim 3★: P50 6 226, P90 20 680 öldürme.
   - Füzyon alternatifi (5× aynı yuva ve kademe) hızlandırmıyor. Paketin 05 §6 kabulü ("şanssız oyuncu kalıcı tıkanmıyor") **karşılanmıyor**.
3. **Kaynak ömrü tüketici ömründen uzun.** Evrim özleri pet ya da binek Sv10'dan sonra birikir (`source_sink.csv`).

## 4. ALT3 — paket 05 §1 ganimet modelleri

> **V30 DÜZELTMESİ (06.12.2026):** Bu bölümdeki "B3 Kadim 1★ P50 176 gün" ölçümü yalnız boss kaynağını sayıyor ve yanıltıcı.
> - Kule günlük ekipmanı (`km3163DailyGear`) aynı yuvaya ≤10 günde 2★ Kadim veriyor.
> - Gerçek sorun tersi: **kule baskın, boss ekipmanı neredeyse etkisiz.** Mevcut kuralla tam 5★ 1s oyuncuda P50 gün ≈285'te geliyor.
> - N=3/5 ve garanti eşiği 120/200 sonucu ≤4 gün değiştiriyor. Belirleyici kol kule yıldız kuralı.
> - Ölçüm: [EKONOMI_V30.md](../V30-Ekonomi/EKONOMI_V30.md), 10 000 oyuncu × 730 gün.

Bu bölüm **TASLAK**; uygulanmadı ve kullanıcı onayı ister. Referans oranı kopyalanmadı.

Ölçüm `araclar/ganimet_modelleri.py` ile yapıldı (`kanit/ganimet_modelleri.json`):
- 10 000 sanal oyuncu, tohum 1.
- B3 R10, günde 2 giriş.
- Hedef: belirli yuvada Kadim 1★.
- Model A'nın Monte Carlo sonucu analitik değerle uyuşuyor: P50 176/175 gün, P90 591/580 gün.

| Model | İçerik | P10 / P50 / P90 gün | Yorum |
|---|---|---|---|
| A (mevcut) | Bağımsız rastgele | 28 / 176 / 591 | Şanssız oyuncu 1,5 yıldan uzun bekliyor |
| B, N=3 | A + başka yuvaya düşen Kadim 1★ → "mühür parçası"; 3 parça = seçilen yuva | 20 / 60 / 127 | Tekrar düşüşler değer kazanır, rastgelelik kalır |
| B, N=5 | Aynı, 5 parça | 27 / 98 / 185 | |
| C, eşik 40 | A + kişisel garanti: 40 girişte seçilen yuvada garanti | 20 / 20 / 20 | Fazla cömert; nadirlik anlamını yitirir |
| C, eşik 80 | Aynı, 80 giriş | 27 / 40 / 40 | |

**Öneri:**
- **B (N=3–5)** ile **C (eşik 120 ya da üstü)** birlikte kullanılsın: parça dönüşümü ana yol, garanti yalnız en kötü durum için güvence.
- Kesin N ve eşik kullanıcı kararıdır (O39).
- Ganimet modeli ile ekipman gelişim maliyeti (O36) birlikte çözülmeli.

**Kabul testi** (onaylanırsa):
- Parça ve sayaç sunucuda tutulur; istemci yazamaz.
- Eşikte garanti verilir, sayaç sıfırlanır.
- Kayıt göçünde parça ve sayaç korunur.
- 10 000 örnekte P90 seçilen hedefin altında kalır.
- Çift istek ya da saat geri alma ile ek parça alınamaz (RED).

## 5. Sınıflama özeti (04_TAKIP_GUNCEL.csv, 26 satır)

| Sınıflama | Satır |
|---|---|
| DENGE | 5 (S05, S07–S10) |
| EKSİK | 5 (+1 EKSİK/ONAY: S02) |
| İLERİ | 3 |
| SUNUCU | 4 |
| ENGEL | 2 |
| ONAY | 1 |
| DOĞRULANMADI | 2 (S01, S11) |
| DOĞRULANDI | 1 (S04) |
| GÖRSEL | 1 |
| EKONOMİ | 1 |

BUG: 0. Oyuncuyu etkileyen hata bulunmadı. H01 (iç etiket) ve ölü renk alanları "nit" düzeyinde.

## 6. Bu turda yapılmayanlar (dürüst kayıt)

- **10 000 sanal oyunculu, 30/90/180/365/730 günlük tam profil simülasyonu** (paket 05 §5) yapılmadı. Yapılan: boss başına 10 000 ganimet örneği, analitik bekleme süresi ve tek hedef için 10 000 oyunculu ganimet modeli karşılaştırması.
- **Doğal savaş kalibrasyonu** yeniden koşulmadı: Cehennem Sv300, Arena 0,6–9,9 sn, görev 13 ölüm riski.
- **Takvim ve ödül merkezi regresyonu** V29d üzerinde tekrar koşulmadı.
- **Referans sitelerinin alt bağlantıları** (paket 03, K1–K8 ve M1–M4) bu turda yeniden açılmadı. Kesin KFS düşme oranı bilinmiyor; kopyalanmayacak.
- **Fiziksel Android:** BEKLİYOR. **Drive yedeği:** araç sınırı, ENGEL.

## 7. Yeniden çalıştırma

```
node araclar/tablolar.js <v29d.html> <seed.json> kanit/tablolar_v29d.json
python3 -I araclar/sablon_doldur.py kanit/tablolar_v29d.json V29b-Birlesik
python3 -I araclar/birlestir.py V29b-Birlesik/paket V29b-Birlesik
python3 -I araclar/birlesik_dogrula.py kanit/tablolar_v29d.json
python3 -I araclar/ganimet_modelleri.py kanit/ganimet_modelleri.json
```
