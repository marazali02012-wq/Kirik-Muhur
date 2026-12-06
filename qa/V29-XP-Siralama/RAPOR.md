# V29 — XP ve seviye sıralaması düzeltmesi (rapor)

V27 üzerine kuruldu. V28'in günlük seviye tavanı ve XP Zindanı koşu tavanı **iptal edildi**. Gerekçe: `qa/V28-XP-Ekonomi/IPTAL.md`.

## Komut maddeleri
| Madde | Durum | Kanıt |
|---|---|---|
| Günlük toplam XP'ye yapay sınır yok | **Uygulandı.** Oyun: `km1106CapAt` = 500, av bütçesi yok. Sunucu: `level_cap` = 500 | test 1.1–1.2, 2.1; sunucu N06/X03 |
| XP belli seviyede durmaz | **Uygulandı.** Tek tavan Sv500; Peri ayrı (100) | 1.2, 3.3 |
| XP Zindanı koşu tavanı uygulanmaz | **Uygulandı** (koşu tavanı yok) | 5.0c, 5.2; RED `kref_yok` |
| Giriş hakları ve savaş süreleri korunur | **Korundu.** Günlük 2 hak, 150 sn, zorluk tablosu aynı | 5.0d |
| Kaynakların birlikte dengesi | **Simüle edildi.** Kaynaklar: av, otomatik savaş, ana ve yan görev, zindan, çevrim dışı | `sim29.py`, `v29_sonuc.json` |
| Referans oyun araştırması | Offline Grinding ve EXP Potion **doğrulandı**. Trial Field, Level Sack ve sıralama kuralları **bulunamadı** | `ARASTIRMA.md` |
| İlk 200 akıcı, sonrası ağır | **Uygulandı** (`v29_egri.json`) | efor monoton ↑ (0,061 → 0,638) |
| 500 + 100 Peri | **Korundu** | 3.3, 3.4 |
| 6 profil ayrı simülasyon | **Yapıldı** | Aşağıdaki tablo |
| Herkes aynı sürede maksimuma ulaşmaz | **Evet.** 24 saatlik profil 32 gün, 30 dakikalık profil 228 gün | Aşağıdaki tablo |
| 180–210 gün yalnız referans | Düzenli (1 sa) oyuncu: P50 **195** (P10–P90 176–214) | `v29_sonuc.json` |
| Zindandaki 7 katın kök nedeni | **Bulundu ve düzeltildi.** Yapay tavan yerine öldürme başı K_z ile | Aşağıda |
| Seviye sıralaması güç sıralamasından ayrı | **Sunucuda** | `SIRALAMA.md` §1 |
| Seviye → XP → ulaşma zamanı | **Sunucuda** | R01 |
| İlk üçe unvan/binek/kanat/pet/sandık | **Tasarlandı. Miktarlar TASLAK** | `SIRALAMA.md` §5 |
| İlk 100 + kendi sırası | **Sunucuda** | R02 |
| Açılış ve haftalık ayrı | **Sunucuda** | R05, R07 |
| Sunucu doğrulamalı tek sefer ödül | **Sunucuda** | R05, R06 |
| Sahte XP / kayıt düzenleme / çift oturum / ödül çoğaltma | **Test edildi** | R03–R06 |
| Ödül miktarı simülasyonsuz kesinleşmez | **Kesinleşmedi** (TASLAK işareti) | `reward_status` |
| 3A–3E kilidi; sıralama ana oyuna aktarılmaz | **Aktarılmadı.** Oyunda sıralama ekranı yok | patch: sıralama düzenlemesi yok |
| Ana index.html ve kullanıcı kayıtları | **Dokunulmadı.** Kayıt anahtarı aynı | patch; `kirikMuhurQuestFlowV324Test` |

## Kök neden: XP Zindanı'nda 7 kat
V26 öldürme başı formülü `Lt·95·0,8·zXP / 9` koşu başına yaklaşık 9 öldürme varsaydı. Ölçülen zaferlerde öldürme sayısı çok daha yüksek:

| Zorluk | Öldürme |
|---|---|
| Normal | 63 |
| Zor | 60–93 (tipik 76) |
| Kâbus | 69 |
| Cehennem | 49 |

Koşu ödülü bu yüzden V25 koşu ödülünün 7–8 katına çıktı.

**V29 düzeltmesi:** öldürme başı = `floor(Lt·95·8·round(zXP·100) / (1000·K_z))`, K = [63, 76, 69, 49].
- Tipik zafer ≈ V25 koşu ödülü (±%3; test 5.0b, sunucu X05).
- Daha çok öldüren daha çok alır; koşu tavanı yok.
- Oyun ve sunucu tam sayı aritmetiğiyle birebir aynıdır: 1–500 × 4 zorluk = 2000 nokta, fark 0.

| Sv | V26 (2 koşu/gün) | V29 | V25 koşu ödülü ×2 |
|---|---|---|---|
| 50 | 80 104 | 9 424 | 9 500 |
| 150 | 262 200 | 40 964 | 41 040 |

## Simülasyon (tavansız, 6 profil, gün, P50)
| Profil | Sv50 | Sv100 | Sv200 | Sv300 | Sv400 | Sv500 (P10–P90) | Peri 100 (Sv500'den sonra) |
|---|---|---|---|---|---|---|---|
| 30 dk | 11 | 29 | 65 | 107 | 160 | 228 (211–245) | 39 |
| 1 sa | 7 | 20 | 49 | 86 | 133 | 195 (176–214) | 39 |
| 2 sa | 4 | 12 | 35 | 63 | 102 | 155 (136–175) | 39 |
| 4 sa | 2 | 7 | 22 | 42 | 71 | 112 (95–130) | 39 |
| 8 sa | 2 | 4 | 13 | 26 | 45 | 74 (61–89) | 41 |
| 24 sa | 1 | 2 | 5 | 11 | 19 | 32 (25–40) | 55 |

Varsayımlar (TAHMİN olarak işaretli olanlar `sim29.py` içinde):
- Av hızı ve öldürme başı XP ölçümden alındı.
- 18 dakika içerik payı TAHMİN.
- Cehennem zaferi Sv150'de 49 öldürme; Sv300'de kaybedildi. Aradaki düşüş doğrusal varsayıldı (TAHMİN).
- EXP iksiri yok.

Bulgu: Sv200 üstünde zindanın günlük payı Kâbus'ta düzleşir (~34 bin XP). Cehennem, v14 ekipmanla kazanılamıyor. Denge kolu tavan değil, Cehennem zorluğudur. Ayarlamadan önce ekonomi ve güç simülasyonu gerekir.

## TEST (bu oturumda çalıştırıldı)
| Paket | Sonuç |
|---|---|
| `test_v29.js` × 320/360/393/412 | **25/25 × 4** |
| RED mutantlar (`red29.py`): günlük sınır, av bütçesi, K_z, ölçek, canlı yenileyici | **5/5 yakalandı** (her biri ≥1 FAIL) |
| V27 boss testi (`test_v27.js`, V29 üstünde) | 44/44 |
| Regresyon 12 test (360), [ayrıntı aşağıda](#regresyon) | 11 tam geçti; `calendar` 12/13 |
| Sunucu `npm test` (yerel PostgreSQL emülasyonu) | **57/57** (R01–R07 dahil) |
| Sunucu 0005 geri alma → yeniden uygulama | Doğrulandı |

### Regresyon
- 11 test tam geçti: `material_ledger` 35/35, `star_colour` 32/32, `companion_wing` 32/32, `resource_vault` 13/13, `xp_arena_difficulty` 19/19, `daily_hunt` 22/22, `flying_shoes` 21/21, `reward_centre_v21` 11/11, `reward_centre` 18/18, `sweep` 13/13, `offline_training` **20/20**.
- `calendar` 12/13: bilinen V27 değişikliği (kişisel boss 3 → 2 hak).
- `offline_training` V28'de 19/20 idi; günlük sınır kalkınca düzeldi.
- `reward_centre` ilk koşuda 15/18 verdi. O koşu başka bir tarayıcı testiyle paralel çalıştı. Tek başına tekrarda V29 18/18, V27 18/18. Paralel yük altında zamanlamaya duyarlı (güvenilmez) test olarak not edildi.

Testin yakaladığı gerçek hata: XP Zindanı ayrıntısında, her saniye çalışan canlı yenileyici "Normal av XP" satırını `0/9007199254740991` olarak yeniden yazıyordu. Yamaya eklenen düzenlemeyle düzeltildi. Yama bu gösterimin bir daha dönmemesini kendisi denetliyor.

## /GÖRSEL-DENETİM
Ekran görüntüleri `kanit/`: `zindan-ayrinti`, `zindan-sonuc`, `xp-cubugu` × 4 genişlik.
- 320 px: ayrıntı satırları ("36 XP · koşu tavanı yok · süre boyunca dalga", "Günlük sınır yok · en yüksek Sv 500") kırılarak sığıyor, taşma yok.
- Zafer: "+612 XP · 17 öldürme" doğru (17 × 36).
- HUD: Sv150 "XP 1234/39681" = need(150).
- Eski "her gün +10" ve "x/y bugün" bütçe metni yok (test 2.3).

## X10 (on bakış açısı)
1. **Yeni oyuncu:** İlk 50 seviye 30 dakikalık oyuncuda 11 gün. Günlük sınır kalktığı için engel yok.
2. **Düzenli oyuncu:** 195 gün (referans 180–210 içinde). Zorunlu bir sınır değil.
3. **Uzun oturumlu oyuncu:** 24 saatlik profil 32 gün. Sınır yok; sıralamada avantaj sağlar (ALT3).
4. **Eski kayıt:** Seviye korunur. XP ve banka bir kez yeni ihtiyaç oranıyla ölçeklenir. Banka seviyeye işlenir, toplam XP korunur (3.1).
5. **Hileci (istemci):** Yerel ilerleme yerel kalır. Sunucu sıralaması yalnız doğrulanmış içerikten beslenir (R03, R04).
6. **Hileci (çok cihaz):** Ödül kilit + PK + once_key ile tek sefer (R06).
7. **Ekonomi:** Ödül miktarları TASLAK. EXP iksiri eklenmedi.
8. **Sunucu ölçeği:** 0005'te sıralama tam tarama yapıyordu: 50k karakterde ilk 100 377 ms, kendi sıra 590 ms. Migration 0006 (`rank_key` + hesap başına `rank_best` + kısmi dizin) ile 1,9 ms / 19 ms oldu. Ölçüm yerel PG'de yapıldı (`bench-rank.jsonl`). Bulutta ölçülmedi.
9. **Erişilebilirlik:** Düğmeler ≥ 44 px; metin 320 px'te taşmıyor.
10. **Geri alınabilirlik:** `patch_v29_xp.py --revert` V27 SHA'sını birebir verir. `db/0005_down.sql` sınandı.

## ALT3 — 24 saatlik oyuncunun sıralamayı ele geçirmesi
Seçenekler `SIRALAMA.md` §8'de.
- Önerilen: **B. av XP'sini sunucuda doğrulamak**, ödüllü sıralamanın ön koşulu olarak.
- Açılış yarışında A, haftalıkta C değerlendirilsin. Karar kullanıcınındır.

## Açık işler
- Gerçek Supabase test projesinde 0005 çalıştırılmadı. Yalnız yerel emülasyonda sınandı.
- Fiziksel Android: **BEKLİYOR**.
- Sıralama ekranı oyuna eklenmedi (3A–3E kilidi).
