# P0 — QA dalı ile Claude dalının karşılaştırılması (05.12.2026)

Komut: [KOMUT_EKSIK_SISTEMLER_05122026.md](KOMUT_EKSIK_SISTEMLER_05122026.md), P0 madde 1: "Son Claude dalı ile QA dalındaki XP giriş/orta savaş/sonuç kayıt yamalarını karşılaştır; bağımsız testlerden geçen değişiklikleri ortak sürüme kontrollü al. Ayrı QA prototipini doğrudan üretim kabulü sayma."

## Dallar
| Dal | Baş | Oyun HTML zinciri |
|---|---|---|
| `ccr-73eb4179-ft2htl` (bu dal) | V21 adayı | V2 → … → V15 → V16 (giriş iadesi) → … → V20 → V21 |
| `kirik-muhur-3-224-superpowers-qa` | `eba392e` | V4 → HUD `dcf04728…` → yalnız QA köprüleri |

- Ortak taban `3643c71`. QA dalında bu dalda olmayan 3 commit var: `75cacc6` (orta savaş), `cd5aa1a` (sonuç), `eba392e` (seviye ve süre sonu).
- Üçü de yalnız `?qa=xp-initial` adresiyle açılan sentetik mod için.
- Kendi raporları:
  - "Yeni aday HTML … gerçek oyuna birleştirilmedi";
  - "Aktif oyun değildir";
  - açık işler: gerçek zamanlı Devam, diğer sınıflar, XP Zindanı, iki sekme yarışı, Android.

## Karar: ortak sürüme alınmadı
1. **Farklı taban:**
   - Yamalar hash kilitli ve `dcf04728…` (HUD) zinciri üzerine kurulu.
   - Bu zincirde 08.1–12.2, Kule 500, V16 iadesi ve G04 yok. [DRIVE_GITHUB_ESITLEME](DRIVE_GITHUB_ESITLEME_2026-12-05.md) tablosu V15'in bu zincirden ileri olduğunu gösteriyor.
   - Yamalar V20/V21'e uygulanamaz; çapaları yeni koda göre yeniden yazmak gerekir.
2. **Yalnız QA modu:** yamalar sentetik, dondurulmuş tek dövüşü (erkek Muhafız, tek Nöbetçi, 40 ms adım) kaydediyor. Normal oyuna eklenen davranış yok, yani oyuncuya etkisi yok.
3. **Örtüşen RED zaten kapalı:**
   - XP giriş hakkı kaybını bu dalda V16 kapatıyor: dövüş başlamadan kapanırsa iade ediliyor, günde mod başına bir kez, saat geri alma korumalı.
   - QA dalı aynı soruna rezervasyon ve günlük yaklaşımıyla bakıyor. İkisini birden almak aynı hakkı iki farklı kayıtla yönetmek olur; çift iade riski doğar.
   - V16 iade politikası hâlâ kullanıcı onayı bekliyor.
4. **Orta savaştan devam:** bir dövüşü yarıda kaydedip sürdürmek yeni bir sistem. QA raporunun kendisi bunu "gerçek zamanlı oynanabilir Devam kabul edilmedi" diye işaretliyor. Ayrı tasarım ve kullanıcı kararı gerektirir.

## Bu dalda kalan P0 açıkları (ayrı iş)
- **XP Arena/Zindan bitiş anında kapanma:** sonuç ekranı ve ödül yazılırken sekme kapanırsa ne olduğu bu dalda sınanmadı. QA dalı bu sınırı sentetik modda sınadı; aynı senaryo gerçek V21 akışında ayrı test olarak yazılmalı (P0-XP-SONUC).
- **Fiziksel Android:** yapılmadı.

Durum: P0 karşılaştırma **KONTROLLU_TEST_GECTI değil, İNCELENDİ**. Kod alınmadı. Bu karar gerekçeli ve geri alınabilir.


## Güncelleme 06.12.2026 — QA dalındaki yeni işler ve V25
QA dalının başı `ed3524b`. Bu dalda olmayan yeni commit'ler:
- `3431e27` / `5e78d70`: XP Arena doğal süre ve doğal sonuç.
- `e9a26d7`: XP Zindanı aktif sekme kapanışı, stok RED.
- `f6abfac`: XP Zindanı ilk sahne köprüsü.

Karar değişmedi; QA köprüleri doğrudan alınmadı:
- Hepsi `dcf04728…` tabanında ve yalnız `?qa=xp-initial` / `?qa=xp-dungeon-initial` sentetik modunda çalışıyor.
- Raporları "oynanabilir devam değildir" diyor.

**Kullanılanlar:**
- Stok RED, V24'te aynen yeniden üretildi.
- Ödül + dünya + aktif kaydın tek işlemde yazılması: V25'te tek kayıt JSON'u, zafer kaydı işaretsiz.
- Aynı kabul kimliği: devam, girişteki `entry1104` kimliğini taşıyor.
- Kör iade yok.

**Kullanıcı kararı:** kullanıcı 06.12.2026'da "XP Zindanı aktif savaş sırasında kapanınca mücadele kayboluyor. Kök nedenini çöz." dedi. Böylece yukarıdaki 4. maddedeki karar ("Orta savaştan devam ... kullanıcı kararı") verilmiş oldu. Uygulama: [V25 rapor](../qa/P0-XP-Mucadele-Devam/RAPOR.md).
