# BZ-K04: Mevcut boss, varlık ve kayıt envanteri (06.12.2026)

**Kaynak:** V26 test adayı `a01dd0bf…`. Döküm gerçek tarayıcıda, oyunun çalışma anındaki tablolardan alındı (360 px, Chromium): [envanter.json](envanter.json).

**Not:** Bu rapor kod değiştirmez. Yeni boss sistemi (B1/B2/B3) için başlangıç noktasıdır.

## 1. Var olan boss içerikleri (`KM3102_BOSSES`, kule hariç)

| id | Ad | Tür | Sv | Açılış | Süre (sn) | Günlük | Yeniden doğma |
|---|---|---|---:|---:|---:|---|---:|
| `seal_trial` | Mühür Denemesi | individual (kişisel) | 3 | 0 | 300 | 3 | — |
| `ash_elite` | Kül Lordu | elite | 15 | 10 | 480 | sınırsız | 3600 sn |
| `world_colossus` | Kadim Kolos | world | 18 | 10 | 600 | sınırsız | 1800 sn |
| `iron_vault` | Demir Mahzen | gearvault | 50 | görev 46 | 180 | 2 | — |
| `res_vault` | Hazine Mahzeni | resvault | 25 | görev 12 | 180 | 2 | — |
| `xp_arena`, `xp_dungeon` | XP Arenası / Zindanı | — | — | — | 90 / 150 | 3 / 2 | — |

**Mühür Kulesi:** 500 kat; her 5 katta büyük boss (toplam 100). Büyük boss adları: Mühür Devi, Taş Yargıcı, Köz Hükümdarı, Ufuk Kolosu. Asker boss adları: 6 tür.

**Boss 3D portreleri** (`KM_CAST_CAM`): `muhur-kolosu`, `kul-lordu`, `kadim-kolos`. Bunlar KayKit tabanlı özgün varlıklardır.

## 2. Yeni katalog (01 §5) ile mevcut varlık eşleşmesi

| Yeni ID | Aday | Mevcut karşılık | Not |
|---|---|---|---|
| KM-B020 | Diken Kurdu | Normal yaratık `thorn` (ölçek 1,12) | Boss ölçeği, yetenek döngüsü ve loot ayrı tanımlanmalı. |
| KM-B035 | Orman Gölgesi | **Bu adla bir varlık yok.** Normal yaratık `shade` ("Gölge") var. | Ad ve model kararı gerekiyor; `shade` adaydır. |
| KM-B050 | Taş Yargıcı | Kule büyük boss adı ve görseli (`individual` dev görseli) | Model var; kule kimliğinden ayrı katalog kimliği gerekir. |
| KM-B065 | Demir Nöbetçisi | Normal yaratık `terraceBlade` | Boss ölçeği gerekir. |
| KM-B080 | Kristal Bekçisi | Normal yaratık `crystalGolem` | Boss ölçeği gerekir. |
| KM-B100 | Kül Lordu | Elit `ash_elite`: **Sv15, 60 dk** + `kul-lordu` portresi | Yeni katalogda Sv100, 30 dk. **İçerik kimliği ayrılmalı.** Eski elitin 60 dk kuralı yeni katalog yüzünden değişmez (03 §C). |
| KM-B125 | Mühür Devi | Kule büyük boss adı + `muhur-kolosu` portresi | Model var. |
| KM-B150 | Kadim Kolos | Dünya bossu `world_colossus`: **Sv18, 30 dk** + `kadim-kolos` portresi | Yeni katalogda Sv150, 60 dk. Kimlik ayrılmalı. |

**Sonuç:**
- 8 ailenin 7'si için model ya da yaratık zaten var.
- Hiçbiri yeni katalogdaki seviye, süre ve ganimetle tanımlı değil.
- Orman Gölgesi için yalnız `shade` adayı var.
- Yeni çizim gerekiyorsa ayrı varlık işi olarak açılır; mevcut model tekrar çizilmez.

## 3. Kayıttaki ilgili alanlar (kayıt anahtarı `kirikMuhurQuestFlowV324Test` değişmez)

| Alan | Örnek | Anlamı |
|---|---|---|
| `bossLife` | `{id: {day, used, readyAt, lastAt, wins}}` | İçerik başına günlük kullanım ve yeniden doğma zamanı. **İstemci saati** ile tutuluyor. |
| `bossWallet` | `{day, lastAt, tickets: 6, cards: 0, giftDay}` | Kişisel boss biletleri (6) ve yenileme kartları. İlk günlük zafer 1 kart verir. |
| `coins`, `materials` | 4509, 3 | Altın ve temel malzeme (ruh tozu). |
| `gear`, `gearSeq`, `equipment` | 10 yuva | Eşya örnekleri: `{name, slot, icon, rarity 1–5, tier 1–24, req, ench, stars, batk, bdef}`. |
| `mail200` | `[]` | Ödül postası (çanta doluysa). |
| `pet`, `mount`, `petLv`, `mountLv` | — | Yoldaş ve binek. |

**Eşya kademesi (R):**
- `KM332_TIER` 24 kademe içerir: Çırak … Ebedi.
- Giyme seviyesi `KM3163_REQ`: 1, 6, 11, 16, 21, sonra 50'den başlayıp 25'er artarak 500'e kadar.

## 4. Çelişkiler ve açık kararlar

1. **Yıldız renkleri (yeni onay O23).**
   - Mevcut oyun yıldızı yalnız nadirlik 5 eşyalarda kullanıyor (`KM3164_STARS`). Renkler: 1 Altın, 2–3 Kızıl, 4 Pembe, 5 Prizmatik. Her yıldız belli bir R kademesinden sonra açılıyor (3/4/5/12/20).
   - Kullanıcının yeni kuralı (02 §B): 1★ beyaz, 2★ turuncu, 3★ kırmızı, 4★ yeşil, 5★ çok renkli.
   - Aynı paket "mevcut eşya ve füzyon kuralları değişmeden korunur" diyor. Bu yüzden renk eşlemesi ve yıldızın bütün nadirliklere açılması onay gerektiriyor.
   - **Yapılan:** Sunucu ganimet tablosunda yıldız ayrı alan olarak tutulur ve yalnız ilgili R kademesinde yasal olan yıldızlar üretilir.
2. **Mühür Denemesi:** Şu an 3 günlük hak, 6 bilet, girişte 2 bilet + 1 hak. Yeni kural 2 hak istiyor. Göç (BZ-B301): yeni günden itibaren 2 hak; o gün zaten kullanılan hak düşürülmez; mevcut biletler korunur.
3. **Yeniden doğma saati:** `bossLife.readyAt` istemci saatine bağlı. Yeni kural sunucu saati istiyor (BZ-S03). Yerel mod bu alanı göstermek için kullanmaya devam eder.
4. **Demir Mahzen (`iron_vault`):** Mevcut ekipman zindanı (Sv50, günde 2). B1 ayrı içeriktir ve sınırsızdır; Demir Mahzen silinmez.

## 5. Sonraki adım

Sunucu şeması (BZ-S01–S07), mevcut cüzdan, makbuz ve hak altyapısının üzerine kurulacak (migration 0004):
- boss kataloğu, bölgeler ve sürümlü ganimet tablosu;
- sunucu saatli spawn ve generation;
- atomik admission;
- yalnız sunucuda yazılabilen VIP yetkisi;
- sunucu RNG makbuzu.
