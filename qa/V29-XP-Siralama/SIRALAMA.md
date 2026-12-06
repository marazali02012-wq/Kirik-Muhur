# V29 — Seviye sıralaması ve sezon ödülleri (tasarım)

**Durum:** Sunucuda uygulandı ve test edildi (migration `20261206000005_v29_xp_siralama.sql`). **Oyuna AKTARILMADI.** Gerekçe: 3A–3E aşama kilidi. Ekran, aşama kabulünden sonra eklenecek.

**Ödül miktarları TASLAKTIR.** Kodlar yalnız mekanizmayı sınar. Ekonomi simülasyonu yapılmadan miktar ve nadirlik kesinleşmez. Sonuç yanıtında `reward_status: TASLAK_EKONOMI_SIMULASYONU_YOK` işareti döner.

## 1. Seviye sıralaması savaş gücünden ayrıdır
| | Seviye sıralaması (V29) | Savaş gücü |
|---|---|---|
| Ölçüt | Seviye → Peri → mevcut XP → ulaşma zamanı | Ekipman, yetenek, yoldaş toplamı |
| Kaynak | Sunucudaki `km_character` (yalnız sunucu yazar) | İstemci hesaplar (henüz sunucuda yok) |
| RPC | `km_rank_level`, `km_rank_level_me` | — |

Güç sıralaması bu sürümde yok. Güç istemcide hesaplanır, sunucu doğrulaması olmadan sıralamaya konmaz.

## 2. Sıralama kuralı (komut maddesi)
1. Seviye (büyük önce). 500'ü geçmiş karakterde ikinci ölçüt Peri seviyesidir.
2. Eşitlikte mevcut XP (Peri'de Peri XP'si).
3. Hâlâ eşitse **seviyeye ulaşma zamanı**: erken ulaşan önde.
4. Son olarak karakter kimliği (kararlı sıra).

Ayrıntılar:
- `level_reached_at` yalnız seviye ya da Peri arttığında sunucu saatiyle yazılır.
  - XP değişimi bu zamanı değiştirmez.
  - Dışarıdan yazılan değer tetikleyicide eski değere döner. Test R03'te sahip rolüyle bile denendi.
- **Hesap başına tek karakter** sıralanır (en iyisi). Bu, 3 yuva ile ilk 100'ü doldurmayı ve ödülü çoğaltmayı önler. Diğer karakter sorgulandığında `KM_RANK_OTHER_CHARACTER` döner.

## 3. Gösterim
- `km_rank_level(limit)`: en çok 100 satır. Satırda yalnız sıra, ad, sınıf, seviye, Peri, XP ve ulaşma zamanı vardır. Kullanıcı kimliği dönmez.
- `km_rank_level_me(karakter)`: oyuncunun kendi sırası ve toplam sıralı oyuncu sayısı. İlk 100 dışında olsa da döner. Başkasının karakteri sorgulanırsa `KM_FORBIDDEN` döner.

## 4. Sıralamaya giremeyenler
- **Aktarılmış kayıt** (`km_import_commit`): seviye yerel kayıttan gelir ve doğrulanmamıştır. Rekabet sıralamasına girmez; oyun içinde kullanılabilir.
- **Yönetici dışlaması**: `rank_excluded` alanı. Hile incelemesi içindir ve yalnız sahip yazar.

## 5. Açılış yarışı ve haftalık sıralama (ayrı değerlendirme)
| | Açılış seviye yarışı | Haftalık sıralama |
|---|---|---|
| Ölçüt | **Bitiş anındaki** seviye durumu | Haftada doğrulanmış yollarla kazanılan XP |
| Kaynak | `km_private.progress_log` (her ilerleme değişiminin sunucu saatli kaydı) | `km_ledger` 'xp' − tavanda kırpılan |
| Bitişten sonra yükselen | Sayılmaz (test R05) | Pencere dışı sayılmaz (test R07) |
| Defter dışı değişim | Kayıt geçmişte görünür. Oyuncu yazamaz. | **Puan üretmez** (test R07) |
| Önerilen ilk üç | Unvan + binek + kanat + pet + sandık | Süreli unvan + sandık |
| 4–10 / 11–100 | Sandık (gümüş / bronz) | Sandık (bronz / küçük) |

**Haftalık ilk üçe kalıcı binek/kanat/pet verilmez.** Her hafta kalıcı eşya enflasyon yaratır ve aynı oyuncular birikimle tekelleşir. Bu bir öneridir; ekonomi simülasyonuyla birlikte onaylanmalıdır.

## 6. Ödül tek sefer (sunucu doğrulaması)
`km_rank_claim_reward(sezon, karakter, idem)` şu sırayla çalışır:
1. Karakter satır kilidi (`lock_character`) alınır. Aynı karakterin talepleri sıraya girer.
2. Aynı idempotency anahtarı aynı makbuzu döndürür (ağ tekrarı).
3. Sezon kapalı olmalıdır. Açıksa `KM_RANK_OPEN` döner.
4. Karakter dondurulmuş listede (`km_rank_snapshot`) olmalıdır. Değilse `KM_RANK_NOT_ELIGIBLE` döner.
5. `km_rank_claim` birincil anahtarı (sezon, karakter) **ve** `km_receipt` tekil `once_key = rank:<sezon>` birlikte ikinci ödülü reddeder (`KM_ALREADY_CLAIMED`).
6. Eşyalar `grant_item` ile makbuza bağlı verilir. Çanta doluysa posta kutusuna gider.

Sezon kapatma (`km_private.rank_close`) şöyle çalışır:
- Yalnız sahip ya da servis rolü çağırır. İstemci çağıramaz (R03).
- Bitişten önce reddedilir.
- İkinci çağrı hiçbir şeyi değiştirmez.

## 7. RED TEAM (sınanan saldırılar)
| Saldırı | Sonuç | Test |
|---|---|---|
| Sahte XP: istemci `km_character.level/xp` günceller | `permission denied` | R03 |
| Sahte XP: deftere satır ekler | `permission denied` | R03 |
| Kayıt düzenleme: profil yoluyla xp/level/peri/bank yazar | `KM_INPUT` | R03 |
| Kayıt düzenleme: yerel kaydı yüksek seviyeyle aktarır | Sıralamaya girmez | R04 |
| Ulaşma zamanını geriye çeker | Değişmez (sahip bile) | R01, R03 |
| Bitişten sonra yükselip ödül alır | Listede yok | R05 |
| Sezon kapanmadan ödül ister | `KM_RANK_OPEN` | R05 |
| Çift oturum: 6 eşzamanlı talep, farklı anahtar | 1 başarılı, 5 `KM_ALREADY_CLAIMED`, 5 eşya | R06 |
| Aynı anahtarla tekrar | Aynı makbuz (`replayed`) | R05 |
| Başkasının karakteri adına talep | `KM_FORBIDDEN` | R05 |
| İstemci ödül tablosuna yazar | `permission denied` | R03 |
| İstemci sezonu kapatır | `permission denied` | R03 |
| Alt karakterlerle ilk 100'ü doldurur | Hesap başına tek karakter | R04 |

**Açık risk (çözülmedi):** Normal av ve çevrim dışı XP **sunucuda doğrulanmıyor**. Sunucunun XP kaynakları yalnız doğrulanmış içeriklerdir: görev, XP Zindanı, Arena, boss.

Bu nedenle bugün sunucu sıralaması, oyunun yerel ilerlemesinin **alt kümesini** ölçer. Av ve çevrim dışı XP sunucuya taşınmadan sıralama ödülü canlıya açılmamalıdır. Bkz. ALT3-B.

## 8. ALT3 — 24 saat oynayan profil sıralamayı ele geçirir mi?
Simülasyonda (`v29_sonuc.json`) Sv500'e ulaşma (P50):

| Oynama süresi | Gün |
|---|---|
| 24 saat | 32 |
| 8 saat | 74 |
| 1 saat | 195 |

Açılış yarışı bu yüzden pratikte otomatik savaş süresi yarışıdır.

| Seçenek | Ne yapar | Artı | Eksi |
|---|---|---|---|
| **A. Olduğu gibi** | Tavansız; sıralama süreyi ödüllendirir | Komutla birebir (yapay tavan yok) | Açılış yarışı AFK süresine bağlı |
| **B. Sunucu av doğrulaması (önerilen)** | Av öldürmeleri, zindandaki gibi olay akışıyla sunucuda sayılır | Hız hilesi ve sahte XP kapanır; sıralama gerçek ilerlemeyi ölçer | Sunucu yükü; istemci değişikliği 3A–3E sonrasına kalır |
| **C. Haftalık ödülü azalan getiriyle puanla** | Haftalık puan: ilk X XP tam, sonrası √ | Kısa oyuncu haftalıkta yarışır; XP kazanımı sınırsız kalır | Puan ile XP ayrışır; oyuncuya anlatılması gerekir |

Öneri: **B (zorunlu ön koşul) + açılış yarışında A, haftalıkta C** değerlendirilsin. C ekonomi simülasyonu ister. Karar kullanıcınındır (`docs/ONAY_BEKLEYENLER.md`).

## 9. FACT CHECK
- Referans oyunun Trial Field, Level Sack ve sıralama ödül kuralları kamuya açık kaynakta **bulunamadı** (`ARASTIRMA.md`). Bu tasarım onlara dayanmaz.
- Doğrulanan iki sistem kaynak göstererek kullanıldı: çevrim dışı kasma (süre kartları) ve EXP iksiri (1,5×, 1 saat).
  - Bu sürümde EXP iksiri karşılığı **eklenmedi**: ekonomi simülasyonu yok.
- Bütün test sayıları bu oturumda yerel PostgreSQL emülasyonunda çalıştırıldı (`sunucu_npm_test.log`). Gerçek Supabase projesinde 0005 henüz çalıştırılmadı.
