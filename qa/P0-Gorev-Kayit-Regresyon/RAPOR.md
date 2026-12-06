# P0 satır 27 — Görev / kayıt güvenliği regresyonu (V25)

| ID | sürüm | durum | test | Android | oyun kodu |
|---|---|---|---|---|---|
| P0-27-REG | V25 (`9625eaef…`) | Chromium'da GEÇTİ | 4 eski Q02/Q03 testi (393×852), göç 4×16/16, T01 kayıt doğrulama 4×14/14, ölüm penceresi 4×6/6 | BEKLİYOR (fiziksel cihaz yok) | **değişmedi** (yalnız test eklendi) |

Bu turda oyun kodu değiştirilmedi. Amaç, önceki sürümlerde kapatılmış görev/kayıt güvenliğinin V25'te bozulmadığını kanıtlamak ve göç için eksik olan testi eklemekti.

## Kapsam (KOMUT satır 27)

| Madde | Test | Sonuç |
|---|---|---|
| Görev durdurma / devam, otomatik rota (dokunmatik parmakla durur, Devam ile ikinci hedefe gider, yeniden açılışta duraklatma korunur) | `FBX15-P0-Q03-Dokunmatik-Gorevi-Durdur/q03_touch_suspend.py` | GEÇTİ (`stoppedOnStart`, `keptAfterReload`, 2 hedef) |
| Yan görev duraklatılmışken XP Arenası + XP Zindanı, ardından göreve dönüş ve NPC teslimi | `FBX15-P0-Q03-Arena-Zindan-Goreve-Donus/q03_resume_from_pve.py` | GEÇTİ (iki zafer, ödül = `km3132Prize`, görev durumu korundu, tek makbuz) |
| NPC teslimi sırasında kayıt yazılamazsa geri alma | `FBX15-P0-Q02-Kayit-Reddi/q02_atomic_side.py` | GEÇTİ (ret: `ok:false`, disk kaydı aynı, ödül yok; sonraki teslimde ödül tek kez; tekrar teslim 2× reddedildi) |
| Çanta doluyken ödül → Ödül postası; kayıt hatasında geri alma; tek alım | `FBX15-P0-Q02-Dolu-Canta-Odul-Postasi/q02_full_bag_mail.py` | GEÇTİ (`mailOnAward`, `failureRollback`, `claimedOnce`) |
| Yeni oyun niyeti | `FBX15-P0-Niyet-V15-Kontrol` (reg25 içinde), ayrıca göç testi M3 | GEÇTİ |
| Sürüm göçü (eski anahtarlar) | **yeni** `test_migration.py` | 4 genişlik × 16/16 |
| Ölüm / dirilme | **yeni** `../P0-Q01-Dogal-Zincir/olum_penceresi.py` | 4 genişlik × 6/6 |

## Yeni: sürüm göçü testi (`test_migration.py`)
Oyunun kendi yükleme sırası kullanılır: önce güncel anahtar, sonra `kirikMuhurQuestFlowV323Test` → `kirikMuhurQuestFlowV32` → `kirikMuhurStep3TestV1`.
- **M1**: Her eski anahtar tek başına verilir. Doğrulananlar:
  - aynı görev, altın ve makbuz yüklenir;
  - checkpoint güncel anahtara yazılır;
  - eski anahtar bayt bayt korunur;
  - yeniden açılışta aynı ilerleme gelir ve makbuz tekrarı yoktur.
- **M2**: Güncel ve eski anahtar birlikte verilir; eski kayıt daha ileri görünse bile güncel kayıt kazanır.
- **M3**: Yeni oyun niyeti (`kirikMuhurV324Fresh=1`) varken eski kayıt canlanmaz; oyun karakter seçimiyle açılır.
- **M4**: Bozuk eski kayıtta oyun çökmez ve ham veri silinmez.
- **RED** (kodu bozulmuş kopyalar):
  - Göç listesi kaldırılınca test 7/16'ya düşer ([log](red_goc-393.log)).
  - Yeni oyun koruması kaldırılınca M3 düşer, sonuç 15/16 ([log](red_fresh-393.log)).

## Yeni: ölüm penceresi (`olum_penceresi.py`)
Doğal zincir testi 13. görevde kahramanı ölü buldu. Ölüm, bölgedeki düşmanın gerçek vuruşuyla oluyordu. Sorulan soru şuydu: "YENİLDİN" penceresi oyuncunun erişebildiği bir yolla kapanıp kahraman dirilme düğmesi olmadan ölü kalabilir mi?

Denenen yollar:
- arka plana dokunma;
- Escape;
- tarayıcı geri;
- görünen 13 HUD düğmesi (Harita, Çanta, Karakter, Beceri, Görev, Boss, Zindan, Arena, Etkinlik, menü…);
- sayfayı kapatıp açma.

Sonuç: hiçbir yol pencereyi kapatmıyor. HUD düğmeleri `state.mode==='game'` şartına, geri işleyicisi de `mode==='dead'` korumasına bağlı. Kapatıp açınca kahraman köyde ve canlı başlıyor. **Kök neden:** Doğal zincirdeki "ölü takılı kalma", testin kendi `closeModal()` çağrısından çıkan bir yapaydı; oyun hatası değil. Test aracı düzeltildi ve artık gerçek "Fener Köyü'nde yeniden doğ" düğmesine basıyor.

## Yeni: T01 kayıt tipi / teslim zinciri doğrulaması (`test_t01_kayit_dogrulama.py`, KOMUT satır 28)
Oyunun gerçek açılış yoluyla (`restore` → `km203AuditSave` / `km3177Block`) bozuk kayıt varyantları denendi.

**Reddedilen 8 varyant:**
- görev sayacı metin (`"16"`) veya boolean;
- seviye `1e999` (Infinity) veya negatif;
- altın negatif veya metin;
- görev sayacı makbuzlardan ileride (9999);
- teslim zincirinde boşluk (`mission-3` eksik).

Her birinde dünyaya girilmez: Başla düğmesi "KAYIT KONTROLÜ GEREKLİ" olarak kapalı kalır. Ham kayıt bayt bayt aynı kalır. İlerleme ve ödül uydurulmaz.
- Tip hatalarında `_eksikYedek` yedeği alınır. "YENİ MACERA OLUŞTUR"dan sonra da yedek korunur.
- Teslim zinciri hatalarında yedek anahtarı oluşmaz, ama "Yeni macera" seçeneği de sunulmaz. Yalnız kayıtsız inceleme var. Bu incelemede altın değiştirilip kayıt denense bile ham kayıt değişmez.

**Temizlenerek yüklenen 2 zararsız varyant:** kesirli seviye (3.5 → 3) ve tekrar eden makbuz (tekilleştirilir).

**Bölge kimliği:** Bilinmeyen ve prototip bölge kimlikleri (`unknown`, `__proto__`, `constructor`, `toString`, boş) reddedilir. 3.202 denetimindeki "bilinmeyen bölge açık dönüyor" kusuru V25'te yok.

**RED:** `km203AuditSave` devre dışı bırakılınca test 11/14'e düşer ([log](red_t01-393.log)). Görev 9999 veya eksik zincirle oyun açılıyor ve ham kayıt eziliyor.

**Gözlem (onay gerektirir, değiştirilmedi):** Açılış ekranının alt satırı hâlâ "Yerel kayıt · 3.231-P0.8-FBX10 TEST" yazıyor; çalışan sürüm V25. Oyuncuya görünen metin olduğu için onaysız değiştirilmedi.

## Eski testleri çalıştırma (`run_legacy.py`)
Test gövdeleri değiştirilmedi. Sarmalayıcı yalnız şunları yapar:
1. Taze kalıcı profile seed kaydını yazar.
2. Tarayıcı yolunu (`/tmp/chromium`) bu ortamdakiyle değiştirir.
3. Eski doğal Q01 profiline uyum için seed'i şöyle ayarlar:
   - Sv 9 / 807 XP;
   - `lv335-5` makbuzu eklenir, ödül verilmez.

   Gerekçe: V14'ten beri XP Arenası Sv 2 istiyor; seed ise Sv 1.
4. `q03_resume_from_pve` için tek uyarlama yapar:
   - V9/V14'ten beri XP ödülü Sv 9 kahramanı Sv 10'a çıkarıyor.
   - Eski testin "altın/makbuz değişmez" beklentisi yerine fark yalnız oyunun kendi seviye ödülüyse kabul edilir (`KM335_LVREW` altını + `lv335-N`).
   - Diğer korunan alanlar aynen kontrol edilir.

Çalıştırılamayanlar (eski HTML hash'ine kilitli, açıkça kaydedildi):
- `fbx15-p0-q03-npc-durdur-devam/q03_pause_npc.py`
- `FBX15-P0-Kayit-Sekme/yeni-oyun-atomik-niyet/run_regression.sh` (18 vaka; `prior.py` HTML_OK listesi)

Bunların V25'teki karşılığı: niyet V15 testi (reg25), göç M3 ve dokunmatik durdur/devam testi.

Çalıştırma: `run_all.sh <html> <out>` → `EXIT 0`.

## Açık
- Fiziksel Android: BEKLİYOR.
- T01–T08: T01 açılış doğrulaması ve bölge reddi burada kanıtlandı. Açık kalanlar:
  - kalıcı içerik/ödül kimlikleri (characterId, rewardId);
  - T03 hikâye/kaynak grafiği;
  - T05 gerçek sunucu;
  - iki cihaz senkronu: gerçek sunucu yok, **tamamlandı denmez**.
- Q01 doğal zincir raporu: [../P0-Q01-Dogal-Zincir/RAPOR.md](../P0-Q01-Dogal-Zincir/RAPOR.md).
