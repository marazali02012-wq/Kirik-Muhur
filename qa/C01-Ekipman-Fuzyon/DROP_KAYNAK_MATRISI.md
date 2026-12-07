# C01 — Yıldızlı ekipman kaynak matrisi (V30a + P0-Q01, HTML 8ba4e037)

Kural (kullanıcı, 07.12.2026; ikinci tur netleştirmesi): doğrudan boss/kule ödülünde yıldızlı ekipman **yalnız 2★**; 1★ düşmez; 3★, 4★, 5★ yalnız füzyon. Yıldızlı zar 1/3/4/5★ ise 2★'a çevrilir (K4+; K<4'te 2★ yasal olmadığından 0★). Yıldızsız (0★) düşüş ve diğer tüm alanlar değişmez. Eski eşya silinmez/düşürülmez.
Envanter yöntemi: istemcide tek ekipman kurucusu `km332Make` (3 çağıran) + ganimet nesnesi üreten fonksiyonlar; sunucuda `grant_item(... 'gear.*')` çağıran 2 yol. Ölçüm: gerçek Chromium (kanit/log) ve yerel PostgreSQL 16.

## İstemci (tek dosya HTML)

| # | Yol | Fonksiyon | Tabanda en yüksek doğrudan yıldız (ölçülen) | C01 adayında | Kanıt |
|---|---|---|---|---|---|
| K1 | B1/B2/B3 boss ganimeti | `km27Loot` ← `km3107Loot` ← `km3107Grant` | 3★ (Sv35+; zorlanmış zar). 20000 gerçek zar Sv150: 1★ 89, 2★ 53, **3★ 15** | yalnız 2★ (1★/3★→2★) | B01, B01b |
| K2 | Mühür Kulesi kat ödülü (her 5. kat, f>5) | `km3107Loot` (tower) | 500 katta 2★ 37, **3★ 41, 4★ 21** | 2★ 99 | B02 |
| K3 | Mühür Kulesi günlük ödülü | `km3163DailyGear` ← `km3159Claim` | Sv500: 2★ 183, **3★ 206, 4★ 104** | yalnız 2★ | B03 |
| K4 | Kişisel / elit / dünya bossu, ekipman ve kaynak kasası | `km3107Loot` | 0★ | 0★ (değişmedi) | B03b |
| K5 | Açık dünya yer ganimeti | `km332Loot` → `km332Pick` → `km332Make(slot,tier,rar)` | 0★ (yıldız parametresi verilmez; Kadim 0★ olabilir) | değişmedi | kod okuma |
| K6 | Hata ayıklama API'si `gearMake` | `km332Make(slot,t,r)` | 0★ | değişmedi | kod okuma |
| K7 | Füzyon (eski menü) rar 5/6 | `km3162Fuse` | 0★→1★, 1★→2★ (füzyon, izinli) | değişmedi | — |
| K8 | Füzyon rar 7 (2★→3★) | `km3162Fuse` | 3★ füzyonla (izinli) | C01 makbuzlu işlem `kmC01Fuse`'a yönlendirildi | B07 |
| K9 | Füzyon rar 8 (3★→4★, "Pembe") | `km3162Fuse` | **Rün Taşı olmadan 4★ üretiyordu** | kilitli (onay bekliyor) | B04, B15 |
| K10 | Füzyon rar 9 (4★→5★, "Prizmatik") | `km3162Fuse` | Taşsız açıktı (K20+ ve Sv400) | kilitli | B04 |
| — | Sandık / mağaza / etkinlik / görev ödülü | — | V30a'da ekipman üreten başka yol bulunamadı (`km332Make` başka çağıran yok) | — | `grep km332Make(` |

## Sunucu (online/, yerel PostgreSQL 16; bulut Supabase yok)

| # | Yol | Fonksiyon | Tabanda | C01 aday göçünde | Kanıt |
|---|---|---|---|---|---|
| S1 | Boss zaferi ganimeti (B1/B2/B3, loot-v1 star_w 5500/3000/1200/270/30) | `km_private.loot_roll` ← `km_boss_fight_finish` | Sv300 4★, Sv500 5★ (zorlanmış); 5000 zarda 3★+ var | yalnız 2★; diğer tüm alanlar özgünle birebir (S02b) | S01, S02, S02b |
| S2 | Parça üretimi (TASLAK O39, varsayılan kapalı) | `km_gear_fragment_craft` → `grant_kadim` | yasal en yüksek yıldıza kadar (5★) | 3★+ `KM_LOCKED`, parça tüketilmez | S03 |
| S3 | B3 garanti sayacı (TASLAK O39, varsayılan kapalı) | `pity_on_loot` → `grant_kadim` | yasal en yüksek − 1 (Sv400: 4★) | en çok 2★ | S04 |
| S4 | Kayıt aktarımı (import) | 0002 | ekipman yıldızı aktarmıyor (kod okuma) | — | — |

**Not:** `online_loot_production=false` — sunucu ganimeti henüz canlı üretimde değil; aday yine de kuralı sunucu ve istemcide aynı yapar.

## Yeni kurala uymayan eski test beklentileri (ChatGPT alanı, değiştirilmedi)
Bkz. [TEST_BEKLENTI_ONERISI.md](TEST_BEKLENTI_ONERISI.md).

## Ekonomi etkisi
2★ arzının korunması 200 tohumlu Monte Carlo ile ölçüldü: [sim/EKONOMI_2YILDIZ.md](sim/EKONOMI_2YILDIZ.md). Seçilen yöntem A (yıldızlı zarı 2★'a çevir) taban 2★ arzının altına düşmüyor; B (yalnız 2★ zarını koru) düşürüyor ve reddedildi.
