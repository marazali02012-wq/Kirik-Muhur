# C01 — Rün Taşı ve prizmatik füzyon: açık tarif araştırması (FACT CHECK)
07.12.2026 · Durum: **AÇIK** (üretime alınmadı). Bu belge kod değildir; `km_c01_core.js` içindeki `red3_pink`, `pink_prism`, `pet_red3_pink` ve `inner_red_pink` tarifleri `status:'pending'` ve sayısal alanları `null` olarak kalır.

## 1. Kaynaklar ve güvenilirlik
| Kaynak | Tür | Ne kanıtlar |
|---|---|---|
| `referans/kung-fu-saga` dalı · `158_68_YENI_EKRAN_METIN_DENETIMI.md` satır 021/175, 031/185, 032/186, 033/187 | Referans ekran metni (birincil, depoda) | Özel taşların işlevi ve kaynakları |
| Aynı dal · `157_154_EKRAN_METIN_DENETIMI.md` satır 001, 135–138, 094 | Referans ekran metni | Füzyon ekranı, 5 giriş, başarı göstergesi, pet 5★ açılımı |
| [App Store sürüm geçmişi](https://apps.apple.com/us/app/kung-fu-saga-martial-path/id1660688865) | Resmi | Pembe 1–3★ "Moodsoul" ekipman sınıfının var olduğu |
| Web araması 07.12.2026 (3 sorgu, standart + genişletilmiş) | İkincil | Pembe/prizmatik **normal ekipman** tarifi için açık kaynak **bulunamadı** |

## 2. Kesin olan (ekran metninden)
1. **Normal ekipman:** özel taş "3 yıldız kırmızı ekipmanı **3 yıldız** kutsal kıyafete füzyon için" (175/186). Hedefte **yıldız sayısı değişmiyor**, yalnız kalite/renk değişiyor. Bu, kullanıcının "renk ve yıldız sistemini ayrı tut" kuralını doğrular: renk ekseni yıldız ekseninden bağımsız ilerler.
2. **Taş kaynakları:** Dünya Boss ve Kişisel Boss (175), Shanhai Vadisi Boss (185), Çoklu Savaş (187). Mağaza limitleri haftalık 1 ya da kalıcı 1. Yani taş **nadir ve sınırlı** bir kaynak.
3. **Aileler birbirine karışmaz:** normal ekipman (175/186), canavar/pet ekipmanı (185) ve iç zırh (187) için üç ayrı taş var. Çekirdekteki `STONE_FAMILY` ayrımı ve `stoneFits()` testi bununla uyumlu.
4. **Füzyon ekranı (135–138):** 5 giriş yuvası, "Hızlı Ekle" ve "daha fazla eşya, daha yüksek şans" yazısı var. Başarı yüzdesi görünüyor (0% ve 100% örnekleri). Aksesuarlarda 3 aktif ve 2 kilitli yuva var (137).
5. **Pet 5★:** 25 renkli 4★ pet ekipmanına **sahip olmak** 5★ füzyonu açıyor (001). Bu 25 adedin tüketildiği **kanıtlanmadı**.
6. **Pembe 1–3★** ekipman ayrı bir sınıf olarak var (App Store). Pembe kalitenin 1★'dan yeniden başlayan ayrı bir yıldız tablosu olabileceğini gösterir, ama normal ekipman için doğrulanmadı.

## 3. Bilinmeyen (üretime girmez)
| Alan | Durum | Çekirdekteki değer |
|---|---|---|
| Kırmızı 3★ → Pembe: girdi eşya sayısı | Bilinmiyor; kullanıcı 9'u geri çekti | `count:null` |
| Hedef yıldız | Referans **3★ korunur** diyor (madde 2.1); kullanıcı kararı yok | `stars:null` |
| Rün Taşı adedi | Bilinmiyor | `stone.count:null` |
| Başarı oranı ve ek girdinin oranı artırması | Referans değişken oran gösteriyor; kullanıcının 2★→3★ kuralı **deterministik** (5→1) | `successRate:null` |
| Seviye/kademe koşulu | Bilinmiyor | `minTier/minLevel:null` |
| Rün Taşı kaynağı ve haftalık sınırı | Referans: boss + haftalık 1 | C02/C03 kararı |
| Pembe → Prizmatik (normal ekipman) | **Açık kaynakta yok**; yalnız pet tarafında "renkli 4★" var | tamamı `null` |
| İç zırh / pet tarifleri | Taş var; adet ve oran yok | tamamı `null` |

## 4. Öneri (karar kullanıcının; kod yazılmadı)
- **O-C01-R1:** Kırmızı 3★ + Rün Taşı → Pembe **3★** (yıldız korunur, renk yükselir). Referansla birebir; mevcut 3★ yatırımını silmez.
- **O-C01-R2:** Başarı oranı ya %100 (2★→3★ ile tutarlı, kayıp yok) ya da kullanıcının vereceği tablo. "Başarısızlıkta girdiler yanar" kuralı kullanıcı onayı olmadan önerilmez.
- **O-C01-R3:** Rün Taşı yalnız boss ve etkinlikten gelir, satış yoktur (T06). Haftalık sınır C03 ekonomi simülasyonuyla belirlenir.
- **O-C01-R4:** Prizmatik geçiş, ayrı bir taş ve ayrı bir onayla açılır. Kaynak bulunana kadar kilitli kalır.

## 5. Testlerle bağ
- `test/core.test.js`: bekleyen tarif `RECIPE_PENDING` döner, taş ailesi karışmaz.
- `test/c01_browser.js` B04/B13/B15: 3★→4★ ve 4★→5★ üretimde kapalı. Rün Taşı sekmesi parametreleri "onay bekliyor" olarak gösterir; füzyon düğmesi yoktur.
